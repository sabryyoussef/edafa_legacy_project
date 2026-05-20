# -*- coding: utf-8 -*-
from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

DRAFT_STATE = "draft"
READONLY_STATES = ("confirmed", "printed", "cancelled")

ARABIC_WEEKDAYS = {
    0: "الاثنين",
    1: "الثلاثاء",
    2: "الأربعاء",
    3: "الخميس",
    4: "الجمعة",
    5: "السبت",
    6: "الأحد",
}


class LegacyDaywork(models.Model):
    _inherit = "legacy.daywork"

    # -------------------------------------------------------------------------
    # Classic UI helpers (JSON-safe dicts only)
    # -------------------------------------------------------------------------

    @api.model
    def _classic_arabic_day_name(self, work_date):
        if not work_date:
            return ""
        if isinstance(work_date, str):
            work_date = fields.Date.from_string(work_date)
        return ARABIC_WEEKDAYS.get(work_date.weekday(), "")

    @api.model
    def _classic_line_to_dict(self, line):
        return {
            "id": line.id,
            "sequence": line.sequence,
            "employee_id": line.employee_id.id or False,
            "employee_code": line.employee_code or (line.employee_id.code if line.employee_id else ""),
            "employee_name": line.employee_name or (line.employee_id.name if line.employee_id else ""),
            "emp_status": line.emp_status or "",
            "group_id": line.group_id.id or False,
            "group_code": line.group_code or (line.group_id.code if line.group_id else ""),
            "group_name": line.group_id.name if line.group_id else "",
            "project_1_code": line.project_1_id.code if line.project_1_id else "",
            "project_1_name": line.project_1_id.name if line.project_1_id else "",
            "project_1_hours": line.project_1_hours or 0.0,
            "flag_pro_1": line.flag_pro_1 or "",
            "project_2_code": line.project_2_id.code if line.project_2_id else "",
            "project_2_name": line.project_2_id.name if line.project_2_id else "",
            "project_2_hours": line.project_2_hours or 0.0,
            "flag_pro_2": line.flag_pro_2 or "",
            "overtime_code": line.overtime_project_id.code if line.overtime_project_id else "",
            "overtime_name": line.overtime_project_id.name if line.overtime_project_id else "",
            "overtime_hours": line.overtime_hours or 0.0,
            "flag_pro_ov": line.flag_pro_ov or "",
            "notes": line.notes or "",
            "skip_row": bool(line.skip_row),
        }

    @api.model
    def _classic_daywork_to_dict(self, daywork, index=0, total=0):
        if not daywork:
            return False
        return {
            "id": daywork.id,
            "name": daywork.name,
            "work_date": fields.Date.to_string(daywork.work_date),
            "day_name": daywork.day_name or "",
            "day_name_ar": self._classic_arabic_day_name(daywork.work_date),
            "status": bool(daywork.status_on),
            "hours": daywork.hours or 0.0,
            "note": daywork.note or "",
            "state": daywork.state,
            "readonly": daywork.state != DRAFT_STATE,
            "lines": [self._classic_line_to_dict(line) for line in daywork.line_ids],
            "line_count": len(daywork.line_ids),
            "current_index": index,
            "total_records": total,
        }

    @api.model
    def _classic_navigation_meta(self, daywork):
        all_ids = self.search([], order="work_date asc, id asc").ids
        total = len(all_ids)
        if not daywork or daywork.id not in all_ids:
            return 0, total
        return all_ids.index(daywork.id) + 1, total

    @api.model
    def _classic_parse_date(self, value):
        if not value:
            raise UserError(_("Date is required."))
        try:
            return fields.Date.from_string(value)
        except (TypeError, ValueError) as exc:
            raise UserError(_("Invalid date format.")) from exc

    @api.model
    def _classic_parse_hours(self, value, label="Hours"):
        if value in (None, ""):
            return 0.0
        try:
            hours = float(value)
        except (TypeError, ValueError) as exc:
            raise UserError(_("%(label)s must be numeric.") % {"label": label}) from exc
        if hours < 0:
            raise UserError(_("%(label)s cannot be negative.") % {"label": label})
        return hours

    @api.model
    def _classic_is_skip_code(self, code):
        return (code or "").strip().upper() == "X"

    @api.model
    def get_daywork_by_date(self, work_date):
        if not work_date:
            return False
        daywork = self.search([("work_date", "=", work_date)], limit=1)
        if not daywork:
            return False
        index, total = self._classic_navigation_meta(daywork)
        return self._classic_daywork_to_dict(daywork, index, total)

    @api.model
    def get_first_daywork(self):
        daywork = self.search([], order="work_date asc, id asc", limit=1)
        if not daywork:
            return False
        index, total = self._classic_navigation_meta(daywork)
        return self._classic_daywork_to_dict(daywork, index, total)

    @api.model
    def get_last_daywork(self):
        daywork = self.search([], order="work_date desc, id desc", limit=1)
        if not daywork:
            return False
        index, total = self._classic_navigation_meta(daywork)
        return self._classic_daywork_to_dict(daywork, index, total)

    @api.model
    def get_previous_daywork(self, current_date):
        current = self._classic_parse_date(current_date)
        daywork = self.search(
            [("work_date", "<", current)],
            order="work_date desc, id desc",
            limit=1,
        )
        if not daywork:
            return False
        index, total = self._classic_navigation_meta(daywork)
        return self._classic_daywork_to_dict(daywork, index, total)

    @api.model
    def get_next_daywork(self, current_date):
        current = self._classic_parse_date(current_date)
        daywork = self.search(
            [("work_date", ">", current)],
            order="work_date asc, id asc",
            limit=1,
        )
        if not daywork:
            return False
        index, total = self._classic_navigation_meta(daywork)
        return self._classic_daywork_to_dict(daywork, index, total)

    @api.model
    def resolve_employee_by_code(self, code):
        code = (code or "").strip()
        if not code:
            return {"ok": False, "error": _("Employee code is empty.")}
        employee = self.env["legacy.employee"].search([("code", "=", code)], limit=1)
        if not employee:
            return {"ok": False, "error": _("Employee code %(code)s does not exist.") % {"code": code}}
        return {
            "ok": True,
            "id": employee.id,
            "code": employee.code,
            "name": employee.name,
            "emp_status": "A" if employee.active_legacy else "I",
        }

    @api.model
    def resolve_project_by_code(self, code):
        code = (code or "").strip()
        if not code:
            return {"ok": False, "error": _("Project code is empty.")}
        if self._classic_is_skip_code(code):
            return {"ok": True, "skip": True, "code": code, "name": "", "id": False}
        project = self.env["legacy.project"].search([("code", "=", code)], limit=1)
        if not project:
            return {"ok": False, "error": _("Project code %(code)s does not exist.") % {"code": code}}
        if not project._is_legacy_active():
            return {
                "ok": False,
                "error": _("Project %(code)s is not active (legacy status must be 7).")
                % {"code": code},
            }
        return {
            "ok": True,
            "id": project.id,
            "code": project.code,
            "name": project.name,
        }

    @api.model
    def resolve_group_by_code(self, code):
        code = (code or "").strip()
        if not code:
            return {"ok": False, "error": _("Group code is empty.")}
        group = self.env["legacy.work.group"].search([("code", "=", code)], limit=1)
        if not group:
            return {"ok": False, "error": _("Group code %(code)s does not exist.") % {"code": code}}
        if not group._is_legacy_active():
            return {
                "ok": False,
                "error": _("Group %(code)s is not active (end date set or inactive).")
                % {"code": code},
            }
        return {
            "ok": True,
            "id": group.id,
            "code": group.code,
            "name": group.name,
        }

    @api.model
    def _classic_build_line_vals(self, line_payload, sequence):
        Employee = self.env["legacy.employee"]
        Project = self.env["legacy.project"]
        Group = self.env["legacy.work.group"]

        employee_code = (line_payload.get("employee_code") or "").strip()
        if not employee_code:
            return None

        employee = Employee.search([("code", "=", employee_code)], limit=1)
        if not employee:
            raise UserError(
                _("Employee code %(code)s does not exist.") % {"code": employee_code}
            )

        group_id = False
        group_code = (line_payload.get("group_code") or "").strip()
        if group_code:
            group = Group.search([("code", "=", group_code)], limit=1)
            if not group:
                raise UserError(
                    _("Group code %(code)s does not exist.") % {"code": group_code}
                )
            if not group._is_legacy_active():
                raise ValidationError(
                    _("Group %(code)s is not active (legacy enddate rule).")
                    % {"code": group_code}
                )
            group_id = group.id

        def _resolve_project(field_code, field_hours, field_flag):
            code = (line_payload.get(field_code) or "").strip()
            if not code:
                return False, 0.0, ""
            if self._classic_is_skip_code(code):
                return False, 0.0, line_payload.get(field_flag) or ""
            project = Project.search([("code", "=", code)], limit=1)
            if not project:
                raise UserError(
                    _("Project code %(code)s does not exist.") % {"code": code}
                )
            if not project._is_legacy_active():
                raise ValidationError(
                    _("Project %(code)s is not active (legacy status must be 7).")
                    % {"code": code}
                )
            hours = self._classic_parse_hours(
                line_payload.get(field_hours), label=_("Hours")
            )
            return project.id, hours, line_payload.get(field_flag) or ""

        p1_id, p1_hours, p1_flag = _resolve_project(
            "project_1_code", "project_1_hours", "flag_pro_1"
        )
        p2_id, p2_hours, p2_flag = _resolve_project(
            "project_2_code", "project_2_hours", "flag_pro_2"
        )
        ot_id, ot_hours, ot_flag = _resolve_project(
            "overtime_code", "overtime_hours", "flag_pro_ov"
        )

        skip = (
            self._classic_is_skip_code(line_payload.get("project_1_code"))
            and self._classic_is_skip_code(line_payload.get("project_2_code"))
            and self._classic_is_skip_code(line_payload.get("overtime_code"))
            and not p1_id
            and not p2_id
            and not ot_id
        )

        return {
            "sequence": sequence,
            "employee_id": employee.id,
            "emp_status": line_payload.get("emp_status") or "",
            "group_id": group_id,
            "project_1_id": p1_id,
            "project_1_hours": p1_hours,
            "flag_pro_1": p1_flag,
            "project_2_id": p2_id,
            "project_2_hours": p2_hours,
            "flag_pro_2": p2_flag,
            "overtime_project_id": ot_id,
            "overtime_hours": ot_hours,
            "flag_pro_ov": ot_flag,
            "notes": line_payload.get("notes") or "",
            "skip_row": skip,
        }

    @api.model
    def save_daywork_classic(self, payload):
        payload = payload or {}
        work_date = self._classic_parse_date(payload.get("work_date"))
        hours = self._classic_parse_hours(payload.get("hours"), label=_("Hours"))

        daywork = self.browse(payload.get("id")) if payload.get("id") else self.env["legacy.daywork"]
        if daywork and daywork.state in READONLY_STATES:
            raise UserError(
                _("Cannot save day work in state %(state)s. Reset to draft first.")
                % {"state": dict(daywork._fields["state"].selection)[daywork.state]}
            )

        header_vals = {
            "work_date": work_date,
            "status_on": bool(payload.get("status")),
            "hours": hours,
            "note": payload.get("note") or "",
        }

        if daywork:
            if daywork.state != DRAFT_STATE:
                daywork._check_editable()
            daywork.write(header_vals)
        else:
            existing = self.search([("work_date", "=", work_date)], limit=1)
            if existing:
                raise UserError(
                    _("A day work record already exists for %(date)s.")
                    % {"date": work_date}
                )
            daywork = self.create(header_vals)

        line_vals_list = []
        sequence = 10
        for line_payload in payload.get("lines") or []:
            if self._classic_is_skip_code(line_payload.get("project_1_code")):
                continue
            line_vals = self._classic_build_line_vals(line_payload, sequence)
            if line_vals:
                line_vals["daywork_id"] = daywork.id
                line_vals_list.append(line_vals)
                sequence += 10

        daywork.line_ids.unlink()
        if line_vals_list:
            self.env["legacy.daywork.line"].create(line_vals_list)

        index, total = self._classic_navigation_meta(daywork)
        return {
            "ok": True,
            "daywork": self._classic_daywork_to_dict(daywork, index, total),
        }

    @api.model
    def delete_daywork_classic(self, daywork_id):
        daywork = self.browse(daywork_id)
        if not daywork.exists():
            raise UserError(_("Day work record not found."))
        if daywork.state != DRAFT_STATE:
            raise UserError(
                _("Only draft day work records can be deleted from the classic screen.")
            )
        daywork.unlink()
        return {"ok": True}

    @api.model
    def search_daywork_classic(self, payload):
        payload = payload or {}
        domain = []
        if payload.get("work_date"):
            domain.append(("work_date", "=", payload["work_date"]))
        if payload.get("work_date_from"):
            domain.append(("work_date", ">=", payload["work_date_from"]))
        if payload.get("work_date_to"):
            domain.append(("work_date", "<=", payload["work_date_to"]))
        if payload.get("name"):
            domain.append(("name", "ilike", payload["name"]))

        dayworks = self.search(domain, order="work_date asc, id asc")
        results = []
        for idx, daywork in enumerate(dayworks, start=1):
            results.append(self._classic_daywork_to_dict(daywork, idx, len(dayworks)))
        return {"ok": True, "results": results, "count": len(results)}

    @api.model
    def classic_get_print_list_action(self, daywork_id):
        daywork = self.browse(daywork_id)
        if not daywork.exists():
            raise UserError(_("Day work record not found."))
        return daywork.action_print_day_list()

    @api.model
    def classic_get_print_full_action(self, daywork_id):
        daywork = self.browse(daywork_id)
        if not daywork.exists():
            raise UserError(_("Day work record not found."))
        return daywork.action_print_day_full()

    @api.model
    def classic_list_record_dates(self):
        """Lightweight list for navigation / search picker."""
        return [
            {
                "id": rec.id,
                "work_date": fields.Date.to_string(rec.work_date),
                "name": rec.name,
                "state": rec.state,
            }
            for rec in self.search([], order="work_date asc, id asc")
        ]
