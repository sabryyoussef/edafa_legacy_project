# -*- coding: utf-8 -*-
from odoo import _, api, fields, models
from odoo.exceptions import UserError

READONLY_GA_STATES = ("posted",)


class LegacyGroupAccount(models.Model):
    _inherit = "legacy.group.account"

    @api.model
    def _classic_line_to_dict(self, line, sequence=0):
        return {
            "id": line.id,
            "sequence": sequence,
            "emp_status": "",
            "project_code": line.project_id.code if line.project_id else "",
            "employee_code": line.employee_id.code if line.employee_id else "",
            "employee_name": line.employee_id.name if line.employee_id else "",
            "work": fields.Date.to_string(line.work_date) if line.work_date else "",
            "work_name": line.project_id.name if line.project_id else "",
            "unit": "",
            "cost": 0.0,
            "qty": line.hours or 0.0,
            "total": line.amount or 0.0,
        }

    @api.model
    def _classic_posting_to_dict(self, posting, index=0, total=0):
        if not posting:
            return False
        group = posting.group_id
        period = posting.period_id
        lines = [
            self._classic_line_to_dict(line, (idx + 1) * 10)
            for idx, line in enumerate(posting.line_ids)
        ]
        return {
            "id": posting.id,
            "name": posting.name,
            "serial": posting.name,
            "group_name": group.name if group else "",
            "short_name": group.code if group else "",
            "start_date": fields.Date.to_string(posting.date_from),
            "end_date": fields.Date.to_string(posting.date_to),
            "period": period.name if period else "",
            "period_id": period.id if period else False,
            "avg": (
                (posting.total_hours / len(posting.line_ids))
                if posting.line_ids
                else 0.0
            ),
            "works_start_date": fields.Date.to_string(posting.date_from),
            "works_end_date": fields.Date.to_string(posting.date_to),
            "contract": "",
            "group_code": group.code if group else "",
            "add": 0.0,
            "subt": 0.0,
            "total": posting.total_amount or 0.0,
            "total_hours": posting.total_hours or 0.0,
            "state": posting.state,
            "readonly": posting.state in READONLY_GA_STATES,
            "group_id": group.id if group else False,
            "lines": lines,
            "line_count": len(lines),
            "current_index": index,
            "total_records": total,
        }

    @api.model
    def _classic_navigation_meta(self, posting):
        ids = self.search([], order="date_from asc, id asc").ids
        total = len(ids)
        if not posting or posting.id not in ids:
            return 0, total
        return ids.index(posting.id) + 1, total

    @api.model
    def get_first_group_account(self):
        posting = self.search([], order="date_from asc, id asc", limit=1)
        if not posting:
            return False
        index, total = self._classic_navigation_meta(posting)
        return self._classic_posting_to_dict(posting, index, total)

    @api.model
    def get_last_group_account(self):
        posting = self.search([], order="date_from desc, id desc", limit=1)
        if not posting:
            return False
        index, total = self._classic_navigation_meta(posting)
        return self._classic_posting_to_dict(posting, index, total)

    @api.model
    def get_previous_group_account(self, posting_id):
        posting = self.browse(posting_id)
        if not posting.exists():
            return False
        prev = self.search(
            [
                "|",
                ("date_from", "<", posting.date_from),
                "&",
                ("date_from", "=", posting.date_from),
                ("id", "<", posting.id),
            ],
            order="date_from desc, id desc",
            limit=1,
        )
        if not prev:
            return False
        index, total = self._classic_navigation_meta(prev)
        return self._classic_posting_to_dict(prev, index, total)

    @api.model
    def get_next_group_account(self, posting_id):
        posting = self.browse(posting_id)
        if not posting.exists():
            return False
        nxt = self.search(
            [
                "|",
                ("date_from", ">", posting.date_from),
                "&",
                ("date_from", "=", posting.date_from),
                ("id", ">", posting.id),
            ],
            order="date_from asc, id asc",
            limit=1,
        )
        if not nxt:
            return False
        index, total = self._classic_navigation_meta(nxt)
        return self._classic_posting_to_dict(nxt, index, total)

    @api.model
    def get_group_account_classic(self, posting_id):
        posting = self.browse(posting_id)
        if not posting.exists():
            return False
        index, total = self._classic_navigation_meta(posting)
        return self._classic_posting_to_dict(posting, index, total)

    @api.model
    def save_group_account_classic(self, payload):
        payload = payload or {}
        posting = self.browse(payload.get("id")) if payload.get("id") else self.env["legacy.group.account"]
        if posting and posting.state in READONLY_GA_STATES:
            raise UserError(_("Posted groups account cannot be edited."))

        group_code = (payload.get("group_code") or "").strip()
        if not group_code:
            raise UserError(_("Group code is required."))
        group = self.env["legacy.work.group"].search([("code", "=", group_code)], limit=1)
        if not group:
            raise UserError(_("Group code %(code)s does not exist.") % {"code": group_code})
        if not group._is_legacy_active() and not posting:
            raise UserError(_("Group %(code)s is not active.") % {"code": group_code})

        period_id = payload.get("period_id")
        if not period_id and payload.get("period"):
            period = self.env["legacy.account.period"].search(
                [("name", "=", payload["period"])], limit=1
            )
            period_id = period.id if period else False
        if not period_id:
            period = self.env["legacy.account.period"].search(
                [("is_current", "=", True)], limit=1
            )
            period_id = period.id if period else False
        if not period_id:
            raise UserError(_("Payroll period is required."))

        if not payload.get("start_date") or not payload.get("end_date"):
            raise UserError(_("Start and end dates are required."))

        vals = {
            "period_id": period_id,
            "group_id": group.id,
            "date_from": payload["start_date"],
            "date_to": payload["end_date"],
        }
        if posting:
            posting.write(vals)
        else:
            posting = self.create(vals)

        if payload.get("reload_lines"):
            posting.action_load_from_dayworks()

        index, total = self._classic_navigation_meta(posting)
        return {"ok": True, "posting": self._classic_posting_to_dict(posting, index, total)}

    @api.model
    def load_group_account_lines_classic(self, posting_id):
        posting = self.browse(posting_id)
        if not posting.exists():
            raise UserError(_("Groups account not found."))
        if posting.state != "draft":
            raise UserError(_("Only draft records can reload lines."))
        posting.action_load_from_dayworks()
        index, total = self._classic_navigation_meta(posting)
        return {"ok": True, "posting": self._classic_posting_to_dict(posting, index, total)}

    @api.model
    def post_group_account_classic(self, posting_id):
        posting = self.browse(posting_id)
        if not posting.exists():
            raise UserError(_("Groups account not found."))
        posting.action_post()
        index, total = self._classic_navigation_meta(posting)
        return {"ok": True, "posting": self._classic_posting_to_dict(posting, index, total)}

    @api.model
    def delete_group_account_classic(self, posting_id):
        posting = self.browse(posting_id)
        if not posting.exists():
            raise UserError(_("Groups account not found."))
        if posting.state != "draft":
            raise UserError(_("Only draft groups account can be deleted."))
        posting.unlink()
        return {"ok": True}

    @api.model
    def search_group_account_classic(self, payload):
        payload = payload or {}
        domain = []
        if payload.get("group_code"):
            group = self.env["legacy.work.group"].search(
                [("code", "=", payload["group_code"])], limit=1
            )
            if group:
                domain.append(("group_id", "=", group.id))
        if payload.get("start_date"):
            domain.append(("date_from", ">=", payload["start_date"]))
        if payload.get("end_date"):
            domain.append(("date_to", "<=", payload["end_date"]))
        postings = self.search(domain, order="date_from asc, id asc")
        results = []
        for idx, posting in enumerate(postings, start=1):
            results.append(self._classic_posting_to_dict(posting, idx, len(postings)))
        return {"ok": True, "results": results, "count": len(results)}

    @api.model
    def resolve_group_account_period_list(self):
        periods = self.env["legacy.account.period"].search([], order="date_start desc")
        return [
            {"id": p.id, "name": p.name, "date_start": fields.Date.to_string(p.date_start)}
            for p in periods
        ]
