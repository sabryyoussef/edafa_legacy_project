from odoo import _, api, models


class LegacyPayrollHub(models.TransientModel):
    """Payroll System hub — mirrors MAIN.FRM navigation (Phase 8)."""

    _name = "legacy.payroll.hub"
    _description = "Legacy Payroll Hub"

    @api.model
    def action_open_hub(self):
        """Open hub form with a transient record (required for Odoo 18 web client)."""
        hub = self.create({})
        return {
            "type": "ir.actions.act_window",
            "name": _("Payroll Hub"),
            "res_model": self._name,
            "res_id": hub.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_dayworks(self):
        return self.env.ref("legacy_mixed_system.action_legacy_daywork").read()[0]

    def action_accounts_periods(self):
        return self.env.ref(
            "legacy_mixed_system.action_legacy_account_period"
        ).read()[0]

    def action_cards(self):
        return self.env.ref("legacy_mixed_system.action_legacy_card_batch").read()[0]

    def action_groups_account(self):
        return self.env.ref(
            "legacy_mixed_system.action_legacy_group_account"
        ).read()[0]

    def action_autocheck(self):
        return self.env.ref("legacy_mixed_system.action_legacy_autocheck_run").read()[0]

    def action_projects_report(self):
        return self.env.ref(
            "legacy_mixed_system.action_legacy_report_projects_wizard"
        ).read()[0]

    def action_employees(self):
        return self.env.ref("legacy_mixed_system.action_legacy_employee").read()[0]

    def action_projects(self):
        return self.env.ref("legacy_mixed_system.action_legacy_project").read()[0]

    def action_groups(self):
        return self.env.ref("legacy_mixed_system.action_legacy_work_group").read()[0]
