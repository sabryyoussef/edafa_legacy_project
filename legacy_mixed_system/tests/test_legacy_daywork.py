from odoo.exceptions import UserError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install", "legacy_daywork")
class TestLegacyDaywork(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Daywork = cls.env["legacy.daywork"]
        cls.Line = cls.env["legacy.daywork.line"]
        cls.Employee = cls.env["legacy.employee"]
        cls.Project = cls.env["legacy.project"]
        cls.Group = cls.env["legacy.work.group"]

        cls.employee = cls.Employee.create({"code": "E001", "name": "Test Employee"})
        cls.project_active = cls.Project.create(
            {"code": "P10", "name": "Active Project", "status_code": 7}
        )
        cls.project_inactive = cls.Project.create(
            {"code": "P99", "name": "Closed Project", "status_code": 1}
        )
        cls.group_active = cls.Group.create({"code": "G1", "name": "Group 1"})

    def test_create_daywork(self):
        daywork = self.Daywork.create(
            {
                "work_date": "2025-05-17",
                "status_on": True,
                "hours": 8.0,
            }
        )
        self.assertTrue(daywork.name.startswith("DW"))
        self.assertEqual(daywork.state, "draft")

    def test_duplicate_work_date(self):
        self.Daywork.create({"work_date": "2025-05-18"})
        with self.assertRaises(Exception):
            self.Daywork.create({"work_date": "2025-05-18"})

    def test_add_lines_and_confirm(self):
        daywork = self.Daywork.create({"work_date": "2025-05-19"})
        self.Line.create(
            {
                "daywork_id": daywork.id,
                "employee_id": self.employee.id,
                "group_id": self.group_active.id,
                "project_1_id": self.project_active.id,
                "project_1_hours": 4.0,
                "emp_status": "A",
            }
        )
        daywork.action_confirm()
        self.assertEqual(daywork.state, "confirmed")

    def test_cannot_edit_after_confirm(self):
        daywork = self.Daywork.create({"work_date": "2025-05-20"})
        self.Line.create(
            {
                "daywork_id": daywork.id,
                "employee_id": self.employee.id,
            }
        )
        daywork.action_confirm()
        with self.assertRaises(UserError):
            daywork.write({"hours": 9.0})

    def test_cannot_add_line_after_confirm(self):
        daywork = self.Daywork.create({"work_date": "2025-05-21"})
        self.Line.create(
            {
                "daywork_id": daywork.id,
                "employee_id": self.employee.id,
            }
        )
        daywork.action_confirm()
        with self.assertRaises(UserError):
            self.Line.create(
                {
                    "daywork_id": daywork.id,
                    "employee_id": self.employee.id,
                }
            )

    def test_confirm_requires_employee(self):
        daywork = self.Daywork.create({"work_date": "2025-05-22"})
        self.Line.create({"daywork_id": daywork.id})
        with self.assertRaises(Exception):
            daywork.action_confirm()

    def test_inactive_project_rejected(self):
        daywork = self.Daywork.create({"work_date": "2025-05-23"})
        with self.assertRaises(Exception):
            self.Line.create(
                {
                    "daywork_id": daywork.id,
                    "employee_id": self.employee.id,
                    "project_1_id": self.project_inactive.id,
                }
            )

    def test_print_actions_exist(self):
        daywork = self.Daywork.create({"work_date": "2025-05-24"})
        self.Line.create(
            {
                "daywork_id": daywork.id,
                "employee_id": self.employee.id,
            }
        )
        action = daywork.action_print_day_list()
        self.assertEqual(action.get("type"), "ir.actions.report")
        self.assertEqual(daywork.state, "printed")

    def test_reset_to_draft(self):
        daywork = self.Daywork.create({"work_date": "2025-05-25"})
        self.Line.create(
            {
                "daywork_id": daywork.id,
                "employee_id": self.employee.id,
            }
        )
        daywork.action_confirm()
        daywork.action_reset_draft()
        self.assertEqual(daywork.state, "draft")
        daywork.write({"hours": 7.0})
