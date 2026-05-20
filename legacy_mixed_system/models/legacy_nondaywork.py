from odoo import _, api, fields, models
from odoo.exceptions import UserError


class LegacyNondaywork(models.Model):
    _name = "legacy.nondaywork"
    _description = "Legacy Non Day Work Entry"
    _order = "work_date desc, id desc"

    name = fields.Char(readonly=True, default="New")
    employee_id = fields.Many2one("legacy.employee", required=True, index=True)
    period_id = fields.Many2one("legacy.account.period", ondelete="restrict")
    work_date = fields.Date(required=True, default=fields.Date.context_today)
    amount = fields.Float(digits=(16, 2), required=True)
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
                    self.env["ir.sequence"].next_by_code("legacy.nondaywork") or "ND"
                )
        return super().create(vals_list)

    def action_post(self):
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only draft entries can be posted."))
        self.write({"state": "posted"})
