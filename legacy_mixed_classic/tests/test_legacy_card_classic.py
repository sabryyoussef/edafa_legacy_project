from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install", "legacy_classic")
class TestLegacyCardClassic(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Batch = cls.env["legacy.card.batch"]
        cls.Employee = cls.env["legacy.employee"]
        cls.Daywork = cls.env["legacy.daywork"]
        cls.Line = cls.env["legacy.daywork.line"]
        cls.Project = cls.env["legacy.project"]
        cls.employee = cls.Employee.create({"code": "ECARD", "name": "Card Emp"})
        cls.project = cls.Project.create(
            {"code": "PCARD", "name": "Card Project", "status_code": 7}
        )

    def test_employee_month_grid(self):
        daywork = self.Daywork.create({"work_date": "2099-03-15", "state": "confirmed"})
        self.Line.create(
            {
                "daywork_id": daywork.id,
                "employee_id": self.employee.id,
                "project_1_id": self.project.id,
                "project_1_hours": 5.0,
            }
        )
        data = self.Batch.get_cards_classic_for_employee_month(
            {"year": 2099, "month": 3, "employee_code": "ECARD"}
        )
        self.assertEqual(data["employee_code"], "ECARD")
        self.assertEqual(data["daily_hours"].get("15"), 5.0)

    def test_go_all_generates_lines(self):
        batch = self.Batch.create(
            {"date_from": "2099-04-01", "date_to": "2099-04-30", "state": "draft"}
        )
        daywork = self.Daywork.create({"work_date": "2099-04-10", "state": "confirmed"})
        self.Line.create(
            {
                "daywork_id": daywork.id,
                "employee_id": self.employee.id,
                "project_1_id": self.project.id,
                "project_1_hours": 3.0,
            }
        )
        result = self.Batch.classic_cards_go_all(batch.id)
        self.assertTrue(result["ok"])
        self.assertGreaterEqual(result["batch"]["line_count"], 1)
