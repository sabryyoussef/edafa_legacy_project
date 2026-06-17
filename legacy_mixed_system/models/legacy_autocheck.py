from odoo import _, api, fields, models


class LegacyAutocheckRule(models.Model):
    _name = "legacy.autocheck.rule"
    _description = "Legacy AutoCheck Rule"
    _order = "sequence, id"

    name = fields.Char(required=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    check_type = fields.Selection(
        [
            ("missing_employee", "Line Without Employee"),
            ("inactive_project", "Inactive Project on Line"),
            ("ended_group", "Ended Group on Line"),
            ("negative_hours", "Negative Hours"),
            ("duplicate_date", "Duplicate Day Work Date"),
            ("outside_period", "Outside Current Payroll Period"),
        ],
        required=True,
    )
    severity = fields.Selection(
        [("warning", "Warning"), ("error", "Error")],
        default="warning",
        required=True,
    )

    _code_unique = models.Constraint(
        "unique(code)",
        "Rule code must be unique.",
    )


class LegacyAutocheckRun(models.Model):
    _name = "legacy.autocheck.run"
    _description = "Legacy AutoCheck Run"
    _order = "create_date desc"

    name = fields.Char(readonly=True, default="New")
    date_from = fields.Date(required=True)
    date_to = fields.Date(required=True)
    state = fields.Selection(
        [("draft", "Draft"), ("done", "Done")],
        default="draft",
        required=True,
    )
    result_ids = fields.One2many("legacy.autocheck.result", "run_id")
    error_count = fields.Integer(compute="_compute_counts")
    warning_count = fields.Integer(compute="_compute_counts")

    @api.depends("result_ids.severity")
    def _compute_counts(self):
        for rec in self:
            rec.error_count = len(rec.result_ids.filtered(lambda r: r.severity == "error"))
            rec.warning_count = len(
                rec.result_ids.filtered(lambda r: r.severity == "warning")
            )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = (
                    self.env["ir.sequence"].next_by_code("legacy.autocheck.run")
                    or "AC"
                )
        return super().create(vals_list)

    def action_run_all(self):
        Result = self.env["legacy.autocheck.result"]
        rules = self.env["legacy.autocheck.rule"].search([("active", "=", True)])
        for run in self:
            run.result_ids.unlink()
            dayworks = self.env["legacy.daywork"].search(
                [
                    ("work_date", ">=", run.date_from),
                    ("work_date", "<=", run.date_to),
                ]
            )
            period = self.env["legacy.account.period"].search(
                [("is_current", "=", True)], limit=1
            )
            for rule in rules:
                run._run_rule(rule, dayworks, period, Result)
            run.state = "done"

    def _run_rule(self, rule, dayworks, period, Result):
        self.ensure_one()
        if rule.check_type == "missing_employee":
            for dw in dayworks:
                for line in dw.line_ids.filtered(lambda l: not l.employee_id):
                    self._add_result(
                        Result, rule, _("Line without employee on %(d)s") % {"d": dw.work_date},
                        "legacy.daywork.line", line.id,
                    )
        elif rule.check_type == "inactive_project":
            for line in dayworks.line_ids:
                for project in (
                    line.project_1_id,
                    line.project_2_id,
                    line.overtime_project_id,
                ):
                    if project and not project._is_legacy_active():
                        self._add_result(
                            Result,
                            rule,
                            _("Inactive project %(c)s on %(d)s")
                            % {"c": project.code, "d": line.daywork_id.work_date},
                            "legacy.daywork.line",
                            line.id,
                        )
        elif rule.check_type == "ended_group":
            for line in dayworks.line_ids.filtered(
                lambda l: l.group_id and not l.group_id._is_legacy_active()
            ):
                self._add_result(
                    Result,
                    rule,
                    _("Ended group %(g)s") % {"g": line.group_id.code},
                    "legacy.daywork.line",
                    line.id,
                )
        elif rule.check_type == "negative_hours":
            for line in dayworks.line_ids:
                if (line.project_1_hours or 0) < 0 or (line.project_2_hours or 0) < 0:
                    self._add_result(
                        Result,
                        rule,
                        _("Negative hours for employee %(e)s") % {"e": line.employee_code},
                        "legacy.daywork.line",
                        line.id,
                    )
        elif rule.check_type == "duplicate_date":
            pass
        elif rule.check_type == "outside_period" and period:
            for dw in dayworks:
                if dw.work_date < period.date_start or dw.work_date > period.date_end:
                    self._add_result(
                        Result,
                        rule,
                        _("Date %(d)s outside period %(p)s")
                        % {"d": dw.work_date, "p": period.name},
                        "legacy.daywork",
                        dw.id,
                    )

    def _add_result(self, Result, rule, message, model, res_id):
        Result.create(
            {
                "run_id": self.id,
                "rule_id": rule.id,
                "severity": rule.severity,
                "message": message,
                "res_model": model,
                "res_id": res_id,
            }
        )


class LegacyAutocheckResult(models.Model):
    _name = "legacy.autocheck.result"
    _description = "Legacy AutoCheck Result"
    _order = "severity desc, id"

    run_id = fields.Many2one(
        "legacy.autocheck.run", required=True, ondelete="cascade", index=True
    )
    rule_id = fields.Many2one("legacy.autocheck.rule", required=True)
    severity = fields.Selection(
        [("warning", "Warning"), ("error", "Error")], required=True
    )
    message = fields.Char(required=True)
    res_model = fields.Char()
    res_id = fields.Integer()
