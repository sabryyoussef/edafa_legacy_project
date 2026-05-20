# Report Specification — Day Works

---

## Report 1: Day Work List (legacy Print)

**Technical name:** `legacy_mixed_system.report_legacy_daywork_list`  
**Status:** Implemented (minimal)

### Header

| Field | Source |
|-------|--------|
| Company | `web.external_layout` |
| Title | Day Works |
| Date | work_date |
| Day name | day_name |
| Status | status_on → ON/OFF |
| Hours | hours |
| Note | note |

### Lines (current — matches legacy Print)

| Column | Field |
|--------|-------|
| ID | employee_code |
| Name | employee_name |
| S | emp_status |

### Lines (Phase 1 extension — legacy Print All)

| Column | Field |
|--------|-------|
| Group | group_id.code |
| Project 1 | project_1_id.code |
| Hours P1 | project_1_hours |
| Project 2 | project_2_id.code |
| Hours P2 | project_2_hours |
| OT Project | overtime_project_id.code |
| OT Hours | overtime_hours |
| Amount | amount |

**Action:** Add `report_legacy_daywork_full.xml` or toggle on wizard.

---

## Report 2: Day Work List by date range

**Wizard:** `legacy.report.daywork.wizard`  
**Fields:** date_from, date_to, optional daywork_id  
**Output:** One page per daywork or combined PDF

---

## Report 3+ (future phases)

| Legacy | Odoo (planned) |
|--------|----------------|
| Projects Analysis | Phase 3 wizard + QWeb |
| RepCards | Phase 5 |
| Payroll | Phase 4/3 |

---

## UAT comparison

| Test | Legacy evidence | Odoo output |
|------|-----------------|-------------|
| Print same date | Screenshot / paper | PDF in `docs/legacy/screenshots/odoo/` |
| Column headers | ID, Name, S | Must match Print mode |
| Print All | Full grid | Phase 1b report |
