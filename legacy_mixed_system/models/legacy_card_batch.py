from odoo import _, api, fields, models
from odoo.exceptions import UserError


class LegacyCardBatch(models.Model):
    _name = "legacy.card.batch"
    _description = "Legacy Cards Report Batch"
    _order = "create_date desc"

    name = fields.Char(readonly=True, default="New")
    date_from = fields.Date(required=True)
    date_to = fields.Date(required=True)
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("generated", "Generated"),
            ("printed", "Printed"),
        ],
        default="draft",
        required=True,
    )
    line_ids = fields.One2many("legacy.card.line", "batch_id")
    line_count = fields.Integer(compute="_compute_line_count")

    @api.depends("line_ids")
    def _compute_line_count(self):
        for rec in self:
            rec.line_count = len(rec.line_ids)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = (
                    self.env["ir.sequence"].next_by_code("legacy.card.batch") or "CB"
                )
        return super().create(vals_list)

    def action_generate(self):
        Line = self.env["legacy.card.line"]
        Daywork = self.env["legacy.daywork"]
        for batch in self:
            batch.line_ids.unlink()
            dayworks = Daywork.search(
                [
                    ("work_date", ">=", batch.date_from),
                    ("work_date", "<=", batch.date_to),
                    ("state", "in", ("confirmed", "printed")),
                ]
            )
            by_emp = {}
            for line in dayworks.line_ids:
                if not line.employee_id:
                    continue
                eid = line.employee_id.id
                if eid not in by_emp:
                    by_emp[eid] = {"hours": 0.0, "amount": 0.0}
                by_emp[eid]["hours"] += (
                    (line.project_1_hours or 0)
                    + (line.project_2_hours or 0)
                    + (line.overtime_hours or 0)
                )
                by_emp[eid]["amount"] += line.amount or 0
            for emp_id, totals in by_emp.items():
                Line.create(
                    {
                        "batch_id": batch.id,
                        "employee_id": emp_id,
                        "total_hours": totals["hours"],
                        "total_amount": totals["amount"],
                    }
                )
            batch.state = "generated"

    def action_print_all(self):
        self.ensure_one()
        if not self.line_ids:
            raise UserError(_("Generate card lines first."))
        self.write({"state": "printed"})
        self.env["legacy.report.posted"].create(
            {
                "name": self.name,
                "report_code": "card_batch",
                "date_from": self.date_from,
                "date_to": self.date_to,
            }
        )
        return self.env.ref(
            "legacy_mixed_system.action_report_legacy_card_batch"
        ).report_action(self, config=False)

    def action_print_employee(self):
        self.ensure_one()
        if not self.line_ids:
            raise UserError(_("Generate card lines first."))
        return self.env.ref(
            "legacy_mixed_system.action_report_legacy_card_employee"
        ).report_action(self.line_ids[:1], config=False)


class LegacyCardLine(models.Model):
    _name = "legacy.card.line"
    _description = "Legacy Card Line"
    _order = "employee_code"

    batch_id = fields.Many2one(
        "legacy.card.batch", required=True, ondelete="cascade", index=True
    )
    employee_id = fields.Many2one("legacy.employee", required=True, index=True)
    employee_code = fields.Char(related="employee_id.code", store=True)
    employee_name = fields.Char(related="employee_id.name", store=True)
    total_hours = fields.Float(digits=(16, 2))
    total_amount = fields.Float(digits=(16, 2))
