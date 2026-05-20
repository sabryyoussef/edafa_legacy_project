from odoo import _, api, fields, models
from odoo.exceptions import UserError

ENTRY_TYPES = [
    ("production", "Production"),
    ("temp_yearly", "Temporary Yearly Account"),
    ("indemnity", "Indemnity"),
    ("group_under", "Groups Under Account"),
    ("labour_spend", "Labours' Spends"),
    ("general_spend", "General Spends"),
    ("material", "Materials / Woods"),
    ("dayworks_emp", "DayWorks Employees"),
    ("advance", "Advance"),
    ("medication", "Medication"),
    ("non_daywork", "Non DayWorks"),
    ("group_file", "Groups (Account File)"),
]


class LegacyAccountEntry(models.Model):
    _name = "legacy.account.entry"
    _description = "Legacy Account Entry"
    _order = "entry_date desc, id desc"

    name = fields.Char(required=True, default="New")
    period_id = fields.Many2one(
        "legacy.account.period", required=True, ondelete="restrict", index=True
    )
    entry_type = fields.Selection(ENTRY_TYPES, required=True, index=True)
    employee_id = fields.Many2one("legacy.employee", index=True)
    entry_date = fields.Date(required=True, default=fields.Date.context_today)
    amount = fields.Float(digits=(16, 2))
    note = fields.Text()
    state = fields.Selection(
        [("draft", "Draft"), ("posted", "Posted")],
        default="draft",
        required=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = (
                    self.env["ir.sequence"].next_by_code("legacy.account.entry")
                    or "AE"
                )
        return super().create(vals_list)

    def action_post(self):
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only draft entries can be posted."))
        self.write({"state": "posted"})

    def action_reset_draft(self):
        self.write({"state": "draft"})
