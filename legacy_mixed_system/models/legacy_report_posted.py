from odoo import fields, models


class LegacyReportPosted(models.Model):
    _name = "legacy.report.posted"
    _description = "Legacy Posted Report Log"
    _order = "create_date desc"

    name = fields.Char(required=True)
    report_code = fields.Selection(
        [
            ("daywork_list", "Day Work List"),
            ("daywork_full", "Day Work Full"),
            ("projects_analysis", "Projects Analysis"),
            ("card_batch", "Cards Batch"),
            ("group_account", "Groups Account"),
        ],
        required=True,
    )
    date_from = fields.Date()
    date_to = fields.Date()
    user_id = fields.Many2one("res.users", default=lambda self: self.env.user)
    note = fields.Text()
