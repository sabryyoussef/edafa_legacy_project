from odoo import fields, models


class LegacyReportDayworkWizard(models.TransientModel):
    _name = "legacy.report.daywork.wizard"
    _description = "Legacy Day Work Report Wizard"

    date_from = fields.Date(required=True)
    date_to = fields.Date(required=True)
    daywork_id = fields.Many2one("legacy.daywork")

    def action_print_report(self):
        self.ensure_one()
        domain = [
            ("work_date", ">=", self.date_from),
            ("work_date", "<=", self.date_to),
        ]
        if self.daywork_id:
            domain = [("id", "=", self.daywork_id.id)]
        dayworks = self.env["legacy.daywork"].search(domain, order="work_date")
        if not dayworks:
            dayworks = self.env["legacy.daywork"]
        return self.env.ref(
            "legacy_mixed_system.action_report_legacy_daywork_list"
        ).report_action(dayworks, config=False)
