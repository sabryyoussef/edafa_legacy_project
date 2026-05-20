from odoo import fields, models


class LegacyReportProjectsWizard(models.TransientModel):
    _name = "legacy.report.projects.wizard"
    _description = "Projects Analysis Report Wizard"

    date_from = fields.Date(required=True)
    date_to = fields.Date(required=True)
    employee_ids = fields.Many2many("legacy.employee", string="Employees")
    group_ids = fields.Many2many("legacy.work.group", string="Groups")
    project_ids = fields.Many2many("legacy.project", string="Projects")
    order_by = fields.Selection(
        [("employee_code", "Employee ID"), ("employee_name", "Employee Name")],
        default="employee_code",
        required=True,
    )

    def _get_daywork_domain(self):
        self.ensure_one()
        domain = [
            ("work_date", ">=", self.date_from),
            ("work_date", "<=", self.date_to),
            ("state", "in", ("confirmed", "printed")),
        ]
        return domain

    def _filter_lines(self, lines):
        self.ensure_one()
        if self.employee_ids:
            lines = lines.filtered(lambda l: l.employee_id in self.employee_ids)
        if self.group_ids:
            lines = lines.filtered(lambda l: l.group_id in self.group_ids)
        if self.project_ids:
            lines = lines.filtered(
                lambda l: l.project_1_id in self.project_ids
                or l.project_2_id in self.project_ids
                or l.overtime_project_id in self.project_ids
            )
        return lines

    def action_print_report(self):
        self.ensure_one()
        dayworks = self.env["legacy.daywork"].search(
            self._get_daywork_domain(), order="work_date"
        )
        lines = dayworks.line_ids
        lines = self._filter_lines(lines)
        data = {
            "date_from": self.date_from.isoformat(),
            "date_to": self.date_to.isoformat(),
            "order_by": self.order_by,
            "line_ids": lines.ids,
        }
        self.env["legacy.report.posted"].create(
            {
                "name": f"Projects Analysis {self.date_from} - {self.date_to}",
                "report_code": "projects_analysis",
                "date_from": self.date_from,
                "date_to": self.date_to,
            }
        )
        return self.env.ref(
            "legacy_mixed_system.action_report_legacy_projects_analysis"
        ).report_action(lines, data=data, config=False)
