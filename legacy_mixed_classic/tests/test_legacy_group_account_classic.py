from odoo.exceptions import UserError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install", "legacy_classic")
class TestLegacyGroupAccountClassic(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Posting = cls.env["legacy.group.account"]
        cls.Period = cls.env["legacy.account.period"]
        cls.Group = cls.env["legacy.work.group"]
        cls.Daywork = cls.env["legacy.daywork"]
        cls.Line = cls.env["legacy.daywork.line"]
        cls.Employee = cls.env["legacy.employee"]
        cls.Project = cls.env["legacy.project"]

        cls.period = cls.Period.create(
            {
                "name": "2099-Q1",
                "date_start": "2099-01-01",
                "date_end": "2099-03-31",
                "is_current": True,
            }
        )
        cls.group = cls.Group.create({"code": "GACL", "name": "Classic Group"})
        cls.employee = cls.Employee.create({"code": "EGACL", "name": "GA Emp"})
        cls.project = cls.Project.create(
            {"code": "PGACL", "name": "GA Project", "status_code": 7}
        )

    def test_save_and_load_lines(self):
        daywork = self.Daywork.create({"work_date": "2099-02-10", "state": "confirmed"})
        self.Line.create(
            {
                "daywork_id": daywork.id,
                "employee_id": self.employee.id,
                "group_id": self.group.id,
                "project_1_id": self.project.id,
                "project_1_hours": 4.0,
                "amount": 100.0,
            }
        )
        result = self.Posting.save_group_account_classic(
            {
                "group_code": "GACL",
                "start_date": "2099-02-01",
                "end_date": "2099-02-28",
                "period_id": self.period.id,
            }
        )
        posting_id = result["posting"]["id"]
        load = self.Posting.load_group_account_lines_classic(posting_id)
        self.assertTrue(load["ok"])
        self.assertGreaterEqual(load["posting"]["line_count"], 1)

    def test_posted_readonly(self):
        result = self.Posting.save_group_account_classic(
            {
                "group_code": "GACL",
                "start_date": "2099-02-01",
                "end_date": "2099-02-28",
                "period_id": self.period.id,
                "reload_lines": True,
            }
        )
        posting = self.Posting.browse(result["posting"]["id"])
        if posting.line_ids:
            posting.action_post()
            with self.assertRaises(UserError):
                self.Posting.save_group_account_classic(
                    {
                        "id": posting.id,
                        "group_code": "GACL",
                        "start_date": "2099-02-01",
                        "end_date": "2099-02-28",
                        "period_id": self.period.id,
                    }
                )
