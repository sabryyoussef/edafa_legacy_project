from odoo import _, api, fields, models
from odoo.exceptions import UserError


class LegacyGroupAccount(models.Model):
    _name = "legacy.group.account"
    _description = "Legacy Groups Account Posting"
    _order = "create_date desc"

    name = fields.Char(readonly=True, default="New")
    period_id = fields.Many2one(
        "legacy.account.period", required=True, ondelete="restrict"
    )
    group_id = fields.Many2one("legacy.work.group", required=True, index=True)
    date_from = fields.Date(required=True)
    date_to = fields.Date(required=True)
    state = fields.Selection(
        [("draft", "Draft"), ("posted", "Posted")],
        default="draft",
        required=True,
    )
    line_ids = fields.One2many("legacy.group.account.line", "posting_id")
    line_count = fields.Integer(compute="_compute_line_count")
    total_hours = fields.Float(compute="_compute_totals", store=True)
    total_amount = fields.Float(compute="_compute_totals", store=True)

    @api.depends("line_ids")
    def _compute_line_count(self):
        for rec in self:
            rec.line_count = len(rec.line_ids)

    @api.depends("line_ids.hours", "line_ids.amount")
    def _compute_totals(self):
        for rec in self:
            rec.total_hours = sum(rec.line_ids.mapped("hours"))
            rec.total_amount = sum(rec.line_ids.mapped("amount"))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = (
                    self.env["ir.sequence"].next_by_code("legacy.group.account")
                    or "GA"
                )
        return super().create(vals_list)

    def action_load_from_dayworks(self):
        Line = self.env["legacy.group.account.line"]
        Daywork = self.env["legacy.daywork"]
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Cannot reload a posted groups account."))
            rec.line_ids.unlink()
            dayworks = Daywork.search(
                [
                    ("work_date", ">=", rec.date_from),
                    ("work_date", "<=", rec.date_to),
                    ("state", "in", ("confirmed", "printed")),
                ]
            )
            for dw in dayworks:
                for line in dw.line_ids.filtered(
                    lambda l: l.group_id == rec.group_id
                ):
                    Line.create(
                        {
                            "posting_id": rec.id,
                            "work_date": dw.work_date,
                            "employee_id": line.employee_id.id,
                            "project_id": (
                                line.project_1_id.id if line.project_1_id else False
                            ),
                            "hours": (line.project_1_hours or 0)
                            + (line.project_2_hours or 0)
                            + (line.overtime_hours or 0),
                            "amount": line.amount or 0,
                        }
                    )

    def action_post(self):
        for rec in self:
            if not rec.line_ids:
                raise UserError(_("Load lines from day works before posting."))
        self.write({"state": "posted"})
        for rec in self:
            self.env["legacy.report.posted"].create(
                {
                    "name": rec.name,
                    "report_code": "group_account",
                    "date_from": rec.date_from,
                    "date_to": rec.date_to,
                }
            )


class LegacyGroupAccountLine(models.Model):
    _name = "legacy.group.account.line"
    _description = "Legacy Groups Account Line"
    _order = "work_date, employee_id"

    posting_id = fields.Many2one(
        "legacy.group.account", required=True, ondelete="cascade", index=True
    )
    work_date = fields.Date(required=True)
    employee_id = fields.Many2one("legacy.employee", required=True)
    project_id = fields.Many2one("legacy.project")
    hours = fields.Float(digits=(16, 2))
    amount = fields.Float(digits=(16, 2))
