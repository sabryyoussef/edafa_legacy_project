# -*- coding: utf-8 -*-
import calendar
from datetime import date

from odoo import _, api, fields, models
from odoo.exceptions import UserError

READONLY_CARD_STATES = ("printed",)


class LegacyCardBatch(models.Model):
    _inherit = "legacy.card.batch"

    @api.model
    def _classic_month_range(self, year, month):
        year = int(year)
        month = int(month)
        last_day = calendar.monthrange(year, month)[1]
        date_from = date(year, month, 1)
        date_to = date(year, month, last_day)
        return date_from, date_to, last_day

    @api.model
    def _classic_batch_to_dict(self, batch, index=0, total=0):
        if not batch:
            return False
        date_from = batch.date_from
        return {
            "id": batch.id,
            "name": batch.name,
            "month": date_from.month if date_from else 1,
            "year": date_from.year if date_from else 2000,
            "date_from": fields.Date.to_string(batch.date_from),
            "date_to": fields.Date.to_string(batch.date_to),
            "state": batch.state,
            "readonly": batch.state in READONLY_CARD_STATES,
            "category": "",
            "employee_code": "",
            "employee_name": "",
            "short_name": "",
            "salary": 0.0,
            "overtime": 0.0,
            "to_group": "",
            "contract": "",
            "abs": 0.0,
            "abs_days": 0,
            "total": sum(batch.line_ids.mapped("total_amount")),
            "line_count": len(batch.line_ids),
            "daily_hours": {},
            "current_index": index,
            "total_records": total,
        }

    @api.model
    def _classic_navigation_meta(self, batch):
        ids = self.search([], order="date_from asc, id asc").ids
        total = len(ids)
        if not batch or batch.id not in ids:
            return 0, total
        return ids.index(batch.id) + 1, total

    @api.model
    def _classic_employee_month_grid(self, employee, year, month):
        date_from, date_to, last_day = self._classic_month_range(year, month)
        grid = {str(d): 0.0 for d in range(1, last_day + 1)}
        if not employee:
            return grid, 0.0, 0.0

        Daywork = self.env["legacy.daywork"]
        dayworks = Daywork.search(
            [
                ("work_date", ">=", date_from),
                ("work_date", "<=", date_to),
                ("state", "in", ("confirmed", "printed", "draft")),
            ]
        )
        total_hours = 0.0
        overtime_hours = 0.0
        for dw in dayworks:
            for line in dw.line_ids.filtered(lambda l: l.employee_id == employee):
                day_key = str(dw.work_date.day)
                hours = (
                    (line.project_1_hours or 0)
                    + (line.project_2_hours or 0)
                    + (line.overtime_hours or 0)
                )
                grid[day_key] = grid.get(day_key, 0.0) + hours
                total_hours += hours
                overtime_hours += line.overtime_hours or 0
        return grid, total_hours, overtime_hours

    @api.model
    def get_cards_classic_by_id(self, batch_id):
        batch = self.browse(batch_id)
        if not batch.exists():
            return False
        index, total = self._classic_navigation_meta(batch)
        data = self._classic_batch_to_dict(batch, index, total)
        return data

    @api.model
    def get_first_card_batch(self):
        batch = self.search([], order="date_from asc, id asc", limit=1)
        if not batch:
            return False
        index, total = self._classic_navigation_meta(batch)
        return self._classic_batch_to_dict(batch, index, total)

    @api.model
    def get_last_card_batch(self):
        batch = self.search([], order="date_from desc, id desc", limit=1)
        if not batch:
            return False
        index, total = self._classic_navigation_meta(batch)
        return self._classic_batch_to_dict(batch, index, total)

    @api.model
    def get_previous_card_batch(self, batch_id):
        batch = self.browse(batch_id)
        if not batch.exists():
            return False
        prev = self.search(
            [
                "|",
                ("date_from", "<", batch.date_from),
                "&",
                ("date_from", "=", batch.date_from),
                ("id", "<", batch.id),
            ],
            order="date_from desc, id desc",
            limit=1,
        )
        if not prev:
            return False
        index, total = self._classic_navigation_meta(prev)
        return self._classic_batch_to_dict(prev, index, total)

    @api.model
    def get_next_card_batch(self, batch_id):
        batch = self.browse(batch_id)
        if not batch.exists():
            return False
        nxt = self.search(
            [
                "|",
                ("date_from", ">", batch.date_from),
                "&",
                ("date_from", "=", batch.date_from),
                ("id", ">", batch.id),
            ],
            order="date_from asc, id asc",
            limit=1,
        )
        if not nxt:
            return False
        index, total = self._classic_navigation_meta(nxt)
        return self._classic_batch_to_dict(nxt, index, total)

    @api.model
    def get_cards_classic_for_employee_month(self, payload):
        payload = payload or {}
        year = int(payload.get("year") or date.today().year)
        month = int(payload.get("month") or date.today().month)
        employee_code = (payload.get("employee_code") or "").strip()
        if not employee_code:
            raise UserError(_("Employee code is required."))
        employee = self.env["legacy.employee"].search(
            [("code", "=", employee_code)], limit=1
        )
        if not employee:
            raise UserError(
                _("Employee code %(code)s does not exist.") % {"code": employee_code}
            )

        date_from, date_to, last_day = self._classic_month_range(year, month)
        batch = self.search(
            [("date_from", "=", date_from), ("date_to", "=", date_to)], limit=1
        )
        if not batch:
            batch = self.create(
                {"date_from": date_from, "date_to": date_to, "state": "draft"}
            )

        grid, total_hours, overtime_hours = self._classic_employee_month_grid(
            employee, year, month
        )
        index, total = self._classic_navigation_meta(batch)
        data = self._classic_batch_to_dict(batch, index, total)
        data.update(
            {
                "employee_code": employee.code,
                "employee_name": employee.name,
                "short_name": employee.name[:20] if employee.name else "",
                "overtime": overtime_hours,
                "total": total_hours,
                "daily_hours": grid,
                "days_in_month": last_day,
            }
        )
        return data

    @api.model
    def save_cards_classic(self, payload):
        payload = payload or {}
        year = int(payload.get("year") or date.today().year)
        month = int(payload.get("month") or date.today().month)
        date_from, date_to, _last_day = self._classic_month_range(year, month)

        batch = self.browse(payload.get("id")) if payload.get("id") else self.env["legacy.card.batch"]
        if batch and batch.state in READONLY_CARD_STATES:
            raise UserError(_("Printed card batches cannot be edited."))

        vals = {"date_from": date_from, "date_to": date_to}
        if batch:
            batch.write(vals)
        else:
            existing = self.search(
                [("date_from", "=", date_from), ("date_to", "=", date_to)], limit=1
            )
            if existing:
                batch = existing
                batch.write(vals)
            else:
                batch = self.create(vals)

        employee_code = (payload.get("employee_code") or "").strip()
        if employee_code:
            employee = self.env["legacy.employee"].search(
                [("code", "=", employee_code)], limit=1
            )
            if employee:
                batch.action_generate()
                line = batch.line_ids.filtered(
                    lambda l: l.employee_id == employee
                )[:1]
                if line:
                    line.write(
                        {
                            "total_hours": float(payload.get("total") or 0),
                            "total_amount": float(payload.get("salary") or 0),
                        }
                    )

        index, total = self._classic_navigation_meta(batch)
        return {"ok": True, "batch": self._classic_batch_to_dict(batch, index, total)}

    @api.model
    def delete_card_batch_classic(self, batch_id):
        batch = self.browse(batch_id)
        if not batch.exists():
            raise UserError(_("Card batch not found."))
        if batch.state != "draft":
            raise UserError(_("Only draft card batches can be deleted."))
        batch.unlink()
        return {"ok": True}

    @api.model
    def search_cards_classic(self, payload):
        payload = payload or {}
        domain = []
        if payload.get("year") and payload.get("month"):
            date_from, date_to, _ = self._classic_month_range(
                payload["year"], payload["month"]
            )
            domain = [("date_from", "=", date_from), ("date_to", "=", date_to)]
        batches = self.search(domain, order="date_from asc, id asc")
        results = []
        for idx, batch in enumerate(batches, start=1):
            results.append(self._classic_batch_to_dict(batch, idx, len(batches)))
        return {"ok": True, "results": results, "count": len(results)}

    @api.model
    def classic_cards_go_all(self, batch_id):
        batch = self.browse(batch_id)
        if not batch.exists():
            raise UserError(_("Card batch not found."))
        batch.action_generate()
        index, total = self._classic_navigation_meta(batch)
        return {"ok": True, "batch": self._classic_batch_to_dict(batch, index, total)}

    @api.model
    def classic_get_print_all_action(self, batch_id):
        batch = self.browse(batch_id)
        if not batch.exists():
            raise UserError(_("Card batch not found."))
        if not batch.line_ids:
            batch.action_generate()
        return batch.action_print_all()

    @api.model
    def classic_get_print_employee_action(self, batch_id, employee_code):
        batch = self.browse(batch_id)
        if not batch.exists():
            raise UserError(_("Card batch not found."))
        if not batch.line_ids:
            batch.action_generate()
        employee = self.env["legacy.employee"].search(
            [("code", "=", (employee_code or "").strip())], limit=1
        )
        line = batch.line_ids.filtered(lambda l: l.employee_id == employee)[:1]
        if not line:
            raise UserError(_("No card line for this employee. Run Go All first."))
        return batch.action_print_employee()
