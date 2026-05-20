from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

DRAFT_STATE = "draft"


class LegacyDaywork(models.Model):
    _name = "legacy.daywork"
    _description = "Legacy Day Work"
    _order = "work_date desc, id desc"

    name = fields.Char(readonly=True, copy=False, default="New")
    work_date = fields.Date(required=True, index=True)
    day_name = fields.Char(compute="_compute_day_name", store=True)
    status_on = fields.Boolean(
        string="Status ON",
        default=True,
        help="Legacy DAYWORK.Status: ON/OFF",
    )
    hours = fields.Float(digits=(16, 2))
    note = fields.Text()
    line_ids = fields.One2many("legacy.daywork.line", "daywork_id", copy=True)
    line_count = fields.Integer(compute="_compute_line_count")
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("confirmed", "Confirmed"),
            ("printed", "Printed"),
            ("cancelled", "Cancelled"),
        ],
        default="draft",
        required=True,
        copy=False,
    )

    _sql_constraints = [
        (
            "work_date_unique",
            "unique(work_date)",
            "Only one day work record per date is allowed.",
        ),
    ]

    @api.depends("work_date")
    def _compute_day_name(self):
        for rec in self:
            rec.day_name = rec.work_date.strftime("%A") if rec.work_date else False

    @api.depends("line_ids")
    def _compute_line_count(self):
        for rec in self:
            rec.line_count = len(rec.line_ids)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = (
                    self.env["ir.sequence"].next_by_code("legacy.daywork") or "DW"
                )
        return super().create(vals_list)

    def _check_editable(self):
        for rec in self:
            if rec.state != DRAFT_STATE:
                raise UserError(
                    _("Day work %(name)s is locked in state %(state)s. Reset to draft to edit.")
                    % {"name": rec.name, "state": dict(rec._fields["state"].selection)[rec.state]}
                )

    def write(self, vals):
        if not self.env.context.get("legacy_force_write"):
            locked = self.filtered(lambda r: r.state != DRAFT_STATE)
            if locked:
                allowed = {"state"}  # workflow buttons only
                if not set(vals).issubset(allowed):
                    locked._check_editable()
        return super().write(vals)

    def unlink(self):
        self._check_editable()
        return super().unlink()

    def _validate_before_confirm(self):
        for rec in self:
            if not rec.work_date:
                raise UserError(_("Work date is required."))
            if rec.state == "cancelled":
                raise UserError(_("Cancelled records cannot be confirmed."))
            for line in rec.line_ids:
                if not line.employee_id:
                    raise ValidationError(
                        _("Each line must have an employee (date %(date)s).")
                        % {"date": rec.work_date}
                    )
                line._validate_hours()

    def action_confirm(self):
        self._validate_before_confirm()
        self.write({"state": "confirmed"})

    def action_printed(self):
        self.write({"state": "printed"})

    def action_cancel(self):
        self.write({"state": "cancelled"})

    def action_reset_draft(self):
        self.write({"state": DRAFT_STATE})

    def action_print_day_list(self):
        self.ensure_one()
        self.action_printed()
        return self.env.ref(
            "legacy_mixed_system.action_report_legacy_daywork_list"
        ).report_action(self, config=False)

    def action_print_day_full(self):
        self.ensure_one()
        self.action_printed()
        return self.env.ref(
            "legacy_mixed_system.action_report_legacy_daywork_full"
        ).report_action(self, config=False)


class LegacyDayworkLine(models.Model):
    _name = "legacy.daywork.line"
    _description = "Legacy Day Work Line"
    _order = "sequence, id"

    daywork_id = fields.Many2one(
        "legacy.daywork", required=True, ondelete="cascade", index=True
    )
    daywork_state = fields.Selection(related="daywork_id.state", store=True)
    sequence = fields.Integer(default=10)

    employee_id = fields.Many2one("legacy.employee", string="Employee", index=True)
    employee_code = fields.Char(related="employee_id.code", store=True, readonly=True)
    employee_name = fields.Char(related="employee_id.name", store=True, readonly=True)
    emp_status = fields.Char(string="S", size=8)

    group_id = fields.Many2one("legacy.work.group", string="Group", index=True)
    group_code = fields.Char(
        related="group_id.code", string="Group Code", store=True, readonly=True
    )

    project_1_id = fields.Many2one(
        "legacy.project",
        string="Project 1",
        domain="[('active', '=', True), ('status_code', '=', 7)]",
    )
    project_1_hours = fields.Float(string="Hours P1", digits=(16, 2))
    flag_pro_1 = fields.Char(string="Flag P1", size=8)

    project_2_id = fields.Many2one(
        "legacy.project",
        string="Project 2",
        domain="[('active', '=', True), ('status_code', '=', 7)]",
    )
    project_2_hours = fields.Float(string="Hours P2", digits=(16, 2))
    flag_pro_2 = fields.Char(string="Flag P2", size=8)

    overtime_project_id = fields.Many2one(
        "legacy.project",
        string="OT Project",
        domain="[('active', '=', True), ('status_code', '=', 7)]",
    )
    overtime_hours = fields.Float(string="OT Hours", digits=(16, 2))
    flag_pro_ov = fields.Char(string="Flag OT", size=8)

    w_flag = fields.Boolean(string="W Row")
    amount = fields.Float(digits=(16, 2))
    notes = fields.Text()
    skip_row = fields.Boolean(
        help="Legacy rows with project code X were not saved.",
    )

    @api.constrains("group_id")
    def _check_active_group(self):
        for line in self:
            if line.group_id and not line.group_id._is_legacy_active():
                raise ValidationError(
                    _("Group %(code)s is not active (legacy enddate rule).")
                    % {"code": line.group_id.code}
                )

    @api.constrains("project_1_id", "project_2_id", "overtime_project_id")
    def _check_active_projects(self):
        for line in self:
            for project in (
                line.project_1_id,
                line.project_2_id,
                line.overtime_project_id,
            ):
                if project and not project._is_legacy_active():
                    raise ValidationError(
                        _("Project %(code)s is not active (legacy status must be 7).")
                        % {"code": project.code}
                    )

    def _validate_hours(self):
        self.ensure_one()
        if self.project_1_id and self.project_1_hours < 0:
            raise ValidationError(_("Project 1 hours cannot be negative."))
        if self.project_2_id and self.project_2_hours < 0:
            raise ValidationError(_("Project 2 hours cannot be negative."))
        if self.overtime_project_id and self.overtime_hours < 0:
            raise ValidationError(_("Overtime hours cannot be negative."))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            daywork = self.env["legacy.daywork"].browse(vals.get("daywork_id"))
            if daywork and daywork.state != DRAFT_STATE:
                raise UserError(_("Cannot add lines when day work is not in draft."))
        return super().create(vals_list)

    def write(self, vals):
        for line in self:
            if line.daywork_id.state != DRAFT_STATE:
                raise UserError(_("Cannot edit lines when day work is not in draft."))
        return super().write(vals)

    def unlink(self):
        for line in self:
            if line.daywork_id.state != DRAFT_STATE:
                raise UserError(_("Cannot delete lines when day work is not in draft."))
        return super().unlink()
