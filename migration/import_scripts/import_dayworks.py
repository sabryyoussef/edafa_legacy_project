#!/usr/bin/env python3
"""
Import legacy Dayworks CSV into Odoo staging.

Run inside Odoo shell (staging only):
  odoo-bin shell -c odoo_conf/edafa_legacy.conf -d edafa_legacy --no-http
  >>> exec(open(r'D:/odoo/odoo18/projects/edafa_legacy_project/migration/import_scripts/import_dayworks.py').read())
  >>> import_all(env)
  >>> import_all(env, date_from='2020-01-01')  # optional filter

Expects cleaned CSV files in migration/cleaned_csv/
"""
import csv
from datetime import datetime
from pathlib import Path

BATCH = 500


def _migration_root():
    try:
        return Path(__file__).resolve().parents[1]
    except NameError:
        return Path(r"D:/odoo/odoo18/projects/edafa_legacy_project/migration")


ROOT = _migration_root()
CSV_DIR = ROOT / "cleaned_csv"


def _read_csv(name):
    path = CSV_DIR / name
    if not path.exists():
        print(f"SKIP missing {path}")
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _parse_date(val):
    if not val:
        return False
    val = str(val).strip()
    if " " in val:
        val = val.split(" ")[0]
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(val, fmt).date()
        except ValueError:
            continue
    return False


def _truthy(val):
    return str(val).strip().lower() in ("1", "true", "on", "yes")


def import_masters(env):
    Employee = env["legacy.employee"]
    Project = env["legacy.project"]
    Group = env["legacy.work.group"]
    stats = {"employees": 0, "projects": 0, "groups": 0}

    for row in _read_csv("employees.csv"):
        code = (row.get("code") or "").strip()
        if not code or Employee.search_count([("code", "=", code)]):
            continue
        Employee.create(
            {
                "code": code,
                "name": (row.get("name") or code).strip(),
                "active_legacy": _truthy(row.get("active_legacy", "1")),
            }
        )
        stats["employees"] += 1

    for row in _read_csv("projects.csv"):
        code = (row.get("code") or "").strip()
        if not code or Project.search_count([("code", "=", code)]):
            continue
        Project.create(
            {
                "code": code,
                "name": (row.get("name") or code).strip(),
                "status_code": int(row.get("status_code") or 7),
            }
        )
        stats["projects"] += 1

    for row in _read_csv("groups.csv"):
        code = (row.get("code") or "").strip()
        if not code or Group.search_count([("code", "=", code)]):
            continue
        Group.create(
            {
                "code": code,
                "name": (row.get("name") or code).strip(),
                "end_date": _parse_date(row.get("end_date")) or False,
            }
        )
        stats["groups"] += 1

    env.cr.commit()
    print("Masters imported:", stats)
    return stats


def import_all(env, date_from=None, date_to=None, confirm=True, skip_lines=False):
    """Import CSV data. Use date_from/date_to to limit daywork scope."""
    Employee = env["legacy.employee"]
    Project = env["legacy.project"]
    Group = env["legacy.work.group"]
    Daywork = env["legacy.daywork"]
    Line = env["legacy.daywork.line"]

    import_masters(env)

    daywork_by_date = {}
    created_dw = 0
    for row in _read_csv("daywork.csv"):
        work_date = _parse_date(row.get("work_date") or row.get("TheDate"))
        if not work_date:
            continue
        if date_from and work_date < date_from:
            continue
        if date_to and work_date > date_to:
            continue
        daywork = Daywork.search([("work_date", "=", work_date)], limit=1)
        if not daywork:
            daywork = Daywork.create(
                {
                    "work_date": work_date,
                    "status_on": _truthy(row.get("status_on", "1")),
                    "hours": float(row.get("hours") or row.get("hdr_hours") or 0),
                    "note": (row.get("note") or row.get("note_text") or "").strip() or False,
                    "state": "draft",
                }
            )
            created_dw += 1
        daywork_by_date[work_date] = daywork

    if not skip_lines:
        batch = []
        line_count = 0
        skipped = 0
        for row in _read_csv("daywork_line.csv"):
            work_date = _parse_date(row.get("work_date") or row.get("TheDate"))
            if not work_date:
                skipped += 1
                continue
            if date_from and work_date < date_from:
                continue
            if date_to and work_date > date_to:
                continue
            daywork = daywork_by_date.get(work_date)
            if not daywork:
                daywork = Daywork.search([("work_date", "=", work_date)], limit=1)
                if not daywork:
                    skipped += 1
                    continue
                daywork_by_date[work_date] = daywork
            if daywork.state != "draft":
                if daywork.line_ids:
                    continue
                daywork.action_reset_draft()

            emp_code = (row.get("employee_code") or row.get("IDEmp") or "").strip()
            if not emp_code:
                skipped += 1
                continue
            emp = Employee.search([("code", "=", emp_code)], limit=1)
            if not emp:
                emp = Employee.create({"code": emp_code, "name": emp_code})
            grp_code = (row.get("group_code") or row.get("IDGroup") or "").strip()
            grp = Group.search([("code", "=", grp_code)], limit=1) if grp_code else False
            p1_code = (row.get("project1_code") or row.get("IDPro1") or "").strip()
            if p1_code.upper() == "X":
                skipped += 1
                continue
            p1 = Project.search([("code", "=", p1_code)], limit=1) if p1_code else False
            if p1_code and not p1:
                p1 = Project.create(
                    {"code": p1_code, "name": p1_code, "status_code": 7}
                )

            batch.append(
                {
                    "daywork_id": daywork.id,
                    "employee_id": emp.id,
                    "group_id": grp.id if grp else False,
                    "project_1_id": p1.id if p1 else False,
                    "project_1_hours": float(row.get("hour_pro1") or row.get("HourPro1") or 0),
                    "emp_status": (row.get("emp_status") or row.get("S") or "")[:8] or False,
                }
            )
            if len(batch) >= BATCH:
                Line.create(batch)
                line_count += len(batch)
                batch = []
                env.cr.commit()
                if line_count % 5000 == 0:
                    print(f"  lines imported: {line_count}")

        if batch:
            Line.create(batch)
            line_count += len(batch)
            env.cr.commit()

        print(f"Lines created: {line_count}, skipped: {skipped}")

    if confirm:
        to_confirm = Daywork.search([("state", "=", "draft"), ("line_ids", "!=", False)])
        for i, dw in enumerate(to_confirm):
            dw.action_confirm()
            if (i + 1) % 200 == 0:
                env.cr.commit()
                print(f"  confirmed: {i + 1}")
        env.cr.commit()

    print("Import complete.")
    print("  Dayworks:", Daywork.search_count([]))
    print("  Lines:", Line.search_count([]))
    print("  Employees:", Employee.search_count([]))
    print("  Projects:", Project.search_count([]))
    print("  Groups:", Group.search_count([]))
