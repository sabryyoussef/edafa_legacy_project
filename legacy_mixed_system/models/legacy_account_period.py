from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class LegacyAccountPeriod(models.Model):
    _name = "legacy.account.period"
    _description = "Legacy Payroll Period"
    _order = "date_start desc"

    name = fields.Char(required=True)
    date_start = fields.Date(required=True)
    date_end = fields.Date(required=True)
    state = fields.Selection(
        [("open", "Open"), ("closed", "Closed")],
        default="open",
        required=True,
    )
    is_current = fields.Boolean(help="Maps to legacy qryLastPeriod / active period.")
    entry_ids = fields.One2many("legacy.account.entry", "period_id")
    entry_count = fields.Integer(compute="_compute_entry_count")

    _sql_constraints = [
        (
            "date_range_check",
            "CHECK(date_end >= date_start)",
            "Period end must be on or after start.",
        ),
    ]

    @api.depends("entry_ids")
    def _compute_entry_count(self):
        for rec in self:
            rec.entry_count = len(rec.entry_ids)

    @api.constrains("is_current")
    def _check_single_current(self):
        for rec in self.filtered("is_current"):
            if self.search_count(
                [("is_current", "=", True), ("id", "!=", rec.id)]
            ):
                raise ValidationError(_("Only one payroll period can be current."))

    def action_close(self):
        self.write({"state": "closed", "is_current": False})

    def action_set_current(self):
        self.search([("is_current", "=", True)]).write({"is_current": False})
        self.write({"is_current": True, "state": "open"})
