#!/usr/bin/env python3
"""Validate migration CSV vs Odoo staging — run in Odoo shell after import_all."""


def validate_migration(env, sample_dates=None):
    """Return dict of counts and sample checks."""
    Employee = env["legacy.employee"]
    Project = env["legacy.project"]
    Group = env["legacy.work.group"]
    Daywork = env["legacy.daywork"]
    Line = env["legacy.daywork.line"]

    report = {
        "employees": Employee.search_count([]),
        "projects": Project.search_count([]),
        "groups": Group.search_count([]),
        "dayworks": Daywork.search_count([]),
        "lines": Line.search_count([]),
        "samples": [],
    }

    dates = sample_dates or []
    if not dates:
        samples = Daywork.search([], order="work_date desc", limit=5)
        dates = [d.work_date.isoformat() for d in samples]

    for d in dates:
        work_date = d if hasattr(d, "year") else __import__("datetime").date.fromisoformat(str(d)[:10])
        dw = Daywork.search([("work_date", "=", work_date)], limit=1)
        report["samples"].append(
            {
                "work_date": str(work_date),
                "found": bool(dw),
                "lines": len(dw.line_ids) if dw else 0,
                "state": dw.state if dw else None,
            }
        )

    print("=== Migration validation ===")
    for k, v in report.items():
        if k != "samples":
            print(f"  {k}: {v}")
    print("  sample dates:")
    for s in report["samples"]:
        print(f"    {s}")
    return report
