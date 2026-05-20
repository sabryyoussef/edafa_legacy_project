"""
Phase 1 automated UAT — run from Odoo shell:

  odoo-bin shell -c odoo_conf/edafa_legacy.conf -d edafa_legacy --no-http
  >>> exec(open(r'D:/odoo/odoo18/projects/edafa_legacy_project/migration/import_scripts/run_phase1_uat.py').read())
  >>> run_phase1_uat(env)
"""
from odoo.exceptions import UserError


def run_phase1_uat(env):
    results = []
    Daywork = env["legacy.daywork"]
    Line = env["legacy.daywork.line"]
    Employee = env["legacy.employee"]
    Project = env["legacy.project"]
    Group = env["legacy.work.group"]

    def check(name, ok, detail=""):
        results.append({"test": name, "ok": ok, "detail": detail})
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))

    emp = Employee.search([("code", "=", "UAT001")], limit=1)
    if not emp:
        emp = Employee.create({"code": "UAT001", "name": "UAT Employee"})
    proj = Project.search([("code", "=", "UATP7")], limit=1)
    if not proj:
        proj = Project.create(
            {"code": "UATP7", "name": "UAT Active Project", "status_code": 7}
        )
    proj_bad = Project.search([("code", "=", "UATX1")], limit=1)
    if not proj_bad:
        proj_bad = Project.create(
            {"code": "UATX1", "name": "UAT Closed Project", "status_code": 1}
        )
    grp = Group.search([("code", "=", "UATG1")], limit=1)
    if not grp:
        grp = Group.create({"code": "UATG1", "name": "UAT Group"})
    grp_end = Group.search([("code", "=", "UATG2")], limit=1)
    if not grp_end:
        grp_end = Group.create(
            {"code": "UATG2", "name": "UAT Ended Group", "end_date": "2020-01-01"}
        )

    # Use a unique date to avoid collisions with prior test data
    work_date = "2099-06-15"
    Daywork.search([("work_date", "=", work_date)]).unlink()

    dw = Daywork.create({"work_date": work_date, "status_on": True, "hours": 8.0})
    check("create_daywork_draft", dw.state == "draft" and dw.name.startswith("DW"))

    Line.create(
        {
            "daywork_id": dw.id,
            "employee_id": emp.id,
            "group_id": grp.id,
            "project_1_id": proj.id,
            "project_1_hours": 4.0,
            "emp_status": "A",
        }
    )
    Line.create(
        {
            "daywork_id": dw.id,
            "employee_id": emp.id,
            "project_1_id": proj.id,
            "project_1_hours": 4.0,
            "emp_status": "B",
        }
    )
    check("two_lines_added", len(dw.line_ids) == 2)

    dw.action_confirm()
    check("confirm_state", dw.state == "confirmed")

    try:
        dw.write({"hours": 9.0})
        check("lock_header_after_confirm", False, "write should have failed")
    except UserError:
        check("lock_header_after_confirm", True)

    try:
        Line.create({"daywork_id": dw.id, "employee_id": emp.id})
        check("lock_lines_after_confirm", False, "create should have failed")
    except UserError:
        check("lock_lines_after_confirm", True)

    dw.action_reset_draft()
    check("reset_to_draft", dw.state == "draft")
    dw.write({"hours": 7.0})
    check("edit_after_reset", dw.hours == 7.0)

    dw.action_confirm()
    action = dw.action_print_day_list()
    check(
        "print_short_action",
        action.get("type") == "ir.actions.report"
        and action.get("report_name") == "legacy_mixed_system.report_legacy_daywork_list",
    )
    check("print_sets_state", dw.state == "printed")

    dw.action_reset_draft()
    dw.action_confirm()
    action_full = dw.action_print_day_full()
    check(
        "print_all_action",
        action_full.get("type") == "ir.actions.report"
        and "report_legacy_daywork_full" in (action_full.get("report_name") or ""),
    )

    dw_cancel = Daywork.create({"work_date": "2099-06-16"})
    Line.create({"daywork_id": dw_cancel.id, "employee_id": emp.id})
    dw_cancel.action_cancel()
    check("cancel_from_draft", dw_cancel.state == "cancelled")

    dw_dom = Daywork.create({"work_date": "2099-06-17"})
    try:
        Line.create(
            {
                "daywork_id": dw_dom.id,
                "employee_id": emp.id,
                "project_1_id": proj_bad.id,
            }
        )
        check("inactive_project_blocked", False)
    except Exception:
        check("inactive_project_blocked", True)

    try:
        Line.create(
            {
                "daywork_id": dw_dom.id,
                "employee_id": emp.id,
                "group_id": grp_end.id,
            }
        )
        check("ended_group_blocked", False)
    except Exception:
        check("ended_group_blocked", True)

    report = env.ref("legacy_mixed_system.action_report_legacy_daywork_list")
    try:
        pdf, _fmt = report._render_qweb_pdf(report.id, [dw.id])
        check("short_pdf_render", bool(pdf) and len(pdf) > 100)
    except Exception as exc:
        check("short_pdf_render", False, str(exc))

    report_full = env.ref("legacy_mixed_system.action_report_legacy_daywork_full")
    try:
        pdf_full, _fmt = report_full._render_qweb_pdf(report_full.id, [dw.id])
        check("full_pdf_render", bool(pdf_full) and len(pdf_full) > 100)
    except Exception as exc:
        check("full_pdf_render", False, str(exc))

    passed = sum(1 for r in results if r["ok"])
    failed = [r for r in results if not r["ok"]]
    print(f"\n=== UAT: {passed}/{len(results)} passed ===")
    if failed:
        for r in failed:
            print(f"  FAILED: {r['test']} {r['detail']}")
    return {"passed": passed, "total": len(results), "results": results}
