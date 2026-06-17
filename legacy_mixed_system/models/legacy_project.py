from odoo import api, fields, models

LEGACY_ACTIVE_PROJECT_STATUS = 7


class LegacyProject(models.Model):
    _name = "legacy.project"
    _description = "Legacy Project"
    _order = "code"

    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True)
    status_code = fields.Integer(
        string="Legacy Status",
        help="Legacy filter: status=7 means active/selectable.",
    )
    active = fields.Boolean(default=True)

    _code_unique = models.Constraint(
        "unique(code)",
        "Project code must be unique.",
    )

    def _is_legacy_active(self):
        self.ensure_one()
        return bool(self.active and self.status_code == LEGACY_ACTIVE_PROJECT_STATUS)

    @api.model
    def _get_legacy_active_domain(self):
        return [("active", "=", True), ("status_code", "=", LEGACY_ACTIVE_PROJECT_STATUS)]
