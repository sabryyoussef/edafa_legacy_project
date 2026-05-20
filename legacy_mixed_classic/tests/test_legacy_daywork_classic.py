from odoo.exceptions import UserError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install", "legacy_classic")
class TestLegacyDayworkClassic(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Daywork = cls.env["legacy.daywork"]
        cls.Employee = cls.env["legacy.employee"]
        cls.Project = cls.env["legacy.project"]
        cls.Group = cls.env["legacy.work.group"]

        cls.employee = cls.Employee.create({"code": "EC01", "name": "Classic Employee"})
        cls.project = cls.Project.create(
            {"code": "PC01", "name": "Classic Project", "status_code": 7}
        )
        cls.project_closed = cls.Project.create(
            {"code": "PC99", "name": "Closed", "status_code": 1}
        )
        cls.group = cls.Group.create({"code": "GC01", "name": "Classic Group"})

    def test_resolve_codes(self):
        emp = self.Daywork.resolve_employee_by_code("EC01")
        self.assertTrue(emp["ok"])
        pro = self.Daywork.resolve_project_by_code("PC01")
        self.assertTrue(pro["ok"])
        grp = self.Daywork.resolve_group_by_code("GC01")
        self.assertTrue(grp["ok"])

    def test_inactive_project_rejected(self):
        res = self.Daywork.resolve_project_by_code("PC99")
        self.assertFalse(res["ok"])

    def test_save_and_replace_lines(self):
        payload = {
            "work_date": "2099-06-01",
            "status": True,
            "hours": 8,
            "note": "classic test",
            "lines": [
                {
                    "employee_code": "EC01",
                    "emp_status": "A",
                    "project_1_code": "PC01",
                    "project_1_hours": 4,
                    "flag_pro_1": "F",
                }
            ],
        }
        result = self.Daywork.save_daywork_classic(payload)
        self.assertTrue(result["ok"])
        daywork = self.Daywork.browse(result["daywork"]["id"])
        self.assertEqual(len(daywork.line_ids), 1)

        payload["lines"] = [
            {
                "employee_code": "EC01",
                "project_1_code": "PC01",
                "project_1_hours": 6,
            }
        ]
        result2 = self.Daywork.save_daywork_classic(payload)
        daywork.invalidate_recordset()
        self.assertEqual(len(daywork.line_ids), 1)
        self.assertEqual(daywork.line_ids.project_1_hours, 6.0)

    def test_skip_project_x_row(self):
        payload = {
            "work_date": "2099-06-02",
            "status": True,
            "hours": 8,
            "lines": [
                {
                    "employee_code": "EC01",
                    "project_1_code": "X",
                    "project_1_hours": 4,
                }
            ],
        }
        result = self.Daywork.save_daywork_classic(payload)
        daywork = self.Daywork.browse(result["daywork"]["id"])
        self.assertEqual(len(daywork.line_ids), 0)

    def test_duplicate_date_blocked(self):
        self.Daywork.save_daywork_classic(
            {"work_date": "2099-06-03", "status": True, "hours": 8, "lines": []}
        )
        with self.assertRaises(UserError):
            self.Daywork.save_daywork_classic(
                {"work_date": "2099-06-03", "status": True, "hours": 8, "lines": []}
            )

    def test_confirmed_readonly_classic_save(self):
        result = self.Daywork.save_daywork_classic(
            {
                "work_date": "2099-06-04",
                "status": True,
                "hours": 8,
                "lines": [
                    {
                        "employee_code": "EC01",
                        "project_1_code": "PC01",
                        "project_1_hours": 2,
                    }
                ],
            }
        )
        daywork = self.Daywork.browse(result["daywork"]["id"])
        daywork.action_confirm()
        with self.assertRaises(UserError):
            self.Daywork.save_daywork_classic(
                {
                    "id": daywork.id,
                    "work_date": "2099-06-04",
                    "status": True,
                    "hours": 9,
                    "lines": [],
                }
            )

    def test_navigation_by_date(self):
        self.Daywork.save_daywork_classic(
            {"work_date": "2099-07-01", "status": True, "hours": 8, "lines": []}
        )
        self.Daywork.save_daywork_classic(
            {"work_date": "2099-07-03", "status": True, "hours": 8, "lines": []}
        )
        nxt = self.Daywork.get_next_daywork("2099-07-01")
        self.assertEqual(nxt["work_date"], "2099-07-03")
        prev = self.Daywork.get_previous_daywork("2099-07-03")
        self.assertEqual(prev["work_date"], "2099-07-01")

    def test_get_by_date(self):
        self.Daywork.save_daywork_classic(
            {"work_date": "2099-08-10", "status": True, "hours": 7, "lines": []}
        )
        data = self.Daywork.get_daywork_by_date("2099-08-10")
        self.assertTrue(data)
        self.assertEqual(data["hours"], 7)
