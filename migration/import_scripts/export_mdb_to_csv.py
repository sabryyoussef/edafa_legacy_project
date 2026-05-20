#!/usr/bin/env python3
"""Export offline Dayworks.mdb to migration/cleaned_csv/."""
import csv
import sys
from datetime import date, datetime
from pathlib import Path

try:
    import pyodbc
except ImportError:
    print("Install: pip install pyodbc")
    sys.exit(1)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MDB = Path(r"C:\windows_xp\bridge\exports\offline\Dayworks_offline.mdb")
FALLBACK_MDB = Path(r"C:\windows_xp\bridge\exports\offline\Dayworks_fixed.mdb")
OUT_DIR = ROOT / "cleaned_csv"
PASSWORD = "1.1"

EXPORTS = [
    (
        "employees.csv",
        "SELECT ID AS code, shortname AS name, STATUS AS active_legacy FROM EMPLOYEES",
    ),
    (
        "projects.csv",
        "SELECT ID AS code, shortname AS name, status AS status_code FROM projects",
    ),
    (
        "groups.csv",
        "SELECT ID AS code, shortname AS name, enddate AS end_date FROM groups",
    ),
    (
        "daywork.csv",
        "SELECT TheDate AS work_date, Status AS status_on, Hours AS hours, note FROM DAYWORK",
    ),
    (
        "daywork_line.csv",
        """
        SELECT TheDate AS work_date, IDEmp AS employee_code, IDGroup AS group_code,
               IDPro1 AS project1_code, HourPro1 AS hour_pro1, '' AS emp_status
        FROM DayWork_List
        """,
    ),
]

EXPORTS_MINIMAL = [
    (
        "daywork.csv",
        "SELECT [THEDATE] AS work_date, [STATUS] AS status_on, [HOURS] AS hdr_hours, [NOTE] AS note_text FROM [DAYWORK]",
    ),
    (
        "daywork_line.csv",
        """
        SELECT [TheDate] AS work_date, [IDEmp] AS employee_code, [IDGroup] AS group_code,
               [IDPro1] AS project1_code, [HourPro1] AS hour_pro1, [FlagNum] AS emp_status
        FROM [DAYWORK_LIST]
        """,
    ),
]


def connect(mdb_path: Path):
    drivers = [
        f"DRIVER={{Microsoft Access Driver (*.mdb, *.accdb)}};DBQ={mdb_path};PWD={PASSWORD};",
    ]
    last = None
    for cs in drivers:
        try:
            return pyodbc.connect(cs)
        except pyodbc.Error as exc:
            last = exc
    raise RuntimeError(f"No Access ODBC driver: {last}")


def serialize(val):
    if val is None:
        return ""
    if isinstance(val, bool):
        return "1" if val else "0"
    if isinstance(val, (datetime, date)):
        return val.strftime("%Y-%m-%d")
    return str(val).strip()


def table_names(cur):
    return {r.table_name.upper() for r in cur.tables(tableType="TABLE")}


def export_query(cur, filename, sql, out_dir):
    path = out_dir / filename
    cur.execute(sql)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for row in rows:
            w.writerow([serialize(v) for v in row])
    print(f"{filename}: {len(rows)} rows")
    return len(rows)


def build_masters_from_lines(out_dir):
    """When EMPLOYEES/projects/groups tables missing, derive codes from lines."""
    line_path = out_dir / "daywork_line.csv"
    if not line_path.exists():
        return
    with line_path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    emps = sorted({r["employee_code"] for r in rows if r.get("employee_code")})
    projs = sorted({r["project1_code"] for r in rows if r.get("project1_code") and r["project1_code"].upper() != "X"})
    groups = sorted({r["group_code"] for r in rows if r.get("group_code")})

    with (out_dir / "employees.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["code", "name", "active_legacy"])
        for c in emps:
            w.writerow([c, c, "1"])

    with (out_dir / "projects.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["code", "name", "status_code"])
        for c in projs:
            w.writerow([c, c, "7"])

    with (out_dir / "groups.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["code", "name", "end_date"])
        for c in groups:
            w.writerow([c, c, ""])

    print(f"Derived masters: {len(emps)} employees, {len(projs)} projects, {len(groups)} groups")


def main():
    mdb = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_MDB
    if not mdb.exists():
        mdb = FALLBACK_MDB
    out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else OUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    if not mdb.exists():
        print(f"MDB not found: {mdb}")
        sys.exit(1)

    print(f"Source: {mdb}")
    conn = connect(mdb)
    cur = conn.cursor()
    tabs = table_names(cur)

    if "EMPLOYEES" in tabs:
        for filename, sql in EXPORTS:
            try:
                export_query(cur, filename, sql, out_dir)
            except pyodbc.Error as exc:
                print(f"SKIP {filename}: {exc}")
    else:
        print("Minimal export (DAYWORK + lines only)")
        for filename, sql in EXPORTS_MINIMAL:
            export_query(cur, filename, sql, out_dir)
        build_masters_from_lines(out_dir)

    conn.close()
    print(f"Done -> {out_dir}")


if __name__ == "__main__":
    main()
