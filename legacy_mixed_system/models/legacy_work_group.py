from odoo import api, fields, models


class LegacyWorkGroup(models.Model):
    _name = "legacy.work.group"
    _description = "Legacy Work Group"
    _order = "code"

    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True)
    end_date = fields.Date(
        help="Legacy groups with null enddate were active.",
    )
    active = fields.Boolean(default=True)

    _code_unique = models.Constraint(
        "unique(code)",
        "Group code must be unique.",
    )

    def _is_legacy_active(self):
        self.ensure_one()
        return bool(self.active and not self.end_date)

    @api.model
    def _get_legacy_active_domain(self):
        return [("active", "=", True), ("end_date", "=", False)]
