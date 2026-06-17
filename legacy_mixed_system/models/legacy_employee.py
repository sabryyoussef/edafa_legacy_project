from odoo import fields, models


class LegacyEmployee(models.Model):
    _name = "legacy.employee"
    _description = "Legacy Employee"
    _order = "code"

    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True)
    active_legacy = fields.Boolean(
        string="Legacy Active",
        default=True,
        help="Maps to EMPLOYEES.STATUS in legacy DB when imported.",
    )
    active = fields.Boolean(default=True)

    _code_unique = models.Constraint(
        "unique(code)",
        "Employee code must be unique.",
    )
