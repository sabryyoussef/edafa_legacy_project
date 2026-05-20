from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install", "legacy_phases")
class TestLegacyPhases(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Period = cls.env["legacy.account.period"]
        cls.Entry = cls.env["legacy.account.entry"]
        cls.Batch = cls.env["legacy.card.batch"]
        cls.GroupAcc = cls.env["legacy.group.account"]
        cls.Run = cls.env["legacy.autocheck.run"]
        cls.Employee = cls.env["legacy.employee"]
        cls.period = cls.Period.create(
            {
                "name": "2025-01",
                "date_start": "2025-01-01",
                "date_end": "2025-01-31",
                "is_current": True,
            }
        )

    def test_account_entry_post(self):
        emp = self.Employee.create({"code": "PH1", "name": "Phase Test"})
        entry = self.Entry.create(
            {
                "period_id": self.period.id,
                "entry_type": "advance",
                "employee_id": emp.id,
                "entry_date": "2025-01-15",
                "amount": 100.0,
            }
        )
        entry.action_post()
        self.assertEqual(entry.state, "posted")

    def test_card_batch_generate(self):
        emp = self.Employee.create({"code": "PH2", "name": "Card Emp"})
        dw = self.env["legacy.daywork"].create({"work_date": "2025-01-10"})
        self.env["legacy.daywork.line"].create(
            {
                "daywork_id": dw.id,
                "employee_id": emp.id,
                "project_1_hours": 8.0,
            }
        )
        dw.action_confirm()
        batch = self.Batch.create(
            {"date_from": "2025-01-01", "date_to": "2025-01-31"}
        )
        batch.action_generate()
        self.assertEqual(batch.state, "generated")
        self.assertTrue(batch.line_ids)

    def test_autocheck_run(self):
        run = self.Run.create(
            {"date_from": "2025-01-01", "date_to": "2025-12-31"}
        )
        run.action_run_all()
        self.assertEqual(run.state, "done")

    def test_group_account_load(self):
        grp = self.env["legacy.work.group"].create({"code": "GPH", "name": "G"})
        emp = self.Employee.create({"code": "PH3", "name": "GA Emp"})
        dw = self.env["legacy.daywork"].create({"work_date": "2025-01-12"})
        self.env["legacy.daywork.line"].create(
            {
                "daywork_id": dw.id,
                "employee_id": emp.id,
                "group_id": grp.id,
                "project_1_hours": 4.0,
            }
        )
        dw.action_confirm()
        ga = self.GroupAcc.create(
            {
                "period_id": self.period.id,
                "group_id": grp.id,
                "date_from": "2025-01-01",
                "date_to": "2025-01-31",
            }
        )
        ga.action_load_from_dayworks()
        self.assertTrue(ga.line_ids)
