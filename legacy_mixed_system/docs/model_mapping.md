# Model Mapping — Legacy Access → Odoo 18

**Module:** `legacy_mixed_system`

---

## Transaction models

### `DAYWORK` → `legacy.daywork`

| Legacy column | Odoo field (target) | Current module field | Notes |
|---------------|---------------------|----------------------|-------|
| TheDate | work_date | work_date | UNIQUE |
| Status | status_on | status_on | Boolean ON/OFF |
| Hours | hours | hours | |
| note | note | note | |
| — | state | state | Odoo workflow |
| — | name | name | Sequence DW###### |

### `DayWork_List` → `legacy.daywork.line`

| Legacy column | Target Odoo field | Current field | Phase 1 action |
|---------------|-------------------|---------------|----------------|
| IDEmp | employee_id (M2O) | employee_code + computed employee_id | Make M2O primary |
| shortname | (related) | employee_name | related from employee_id |
| S (col 2) | emp_status | emp_status | Keep |
| IDGroup | group_id (M2O) | group_code + computed group_id | Make M2O primary |
| IDPro1 | project_1_id | project1_code | M2O legacy.project |
| NamePro1 | (related) | project1_name | related |
| HourPro1 | project_1_hours | hour_pro1 | Rename |
| FPro1 | flag_pro_1 | flag_pro1 | Keep |
| IDPro2 | project_2_id | project2_code | M2O |
| HourPro2 | project_2_hours | hour_pro2 | Rename |
| IDProOV | overtime_project_id | project_ov_code | M2O |
| HourProOV | overtime_hours | hour_pro_ov | Rename |
| IDProW / AMOUNT | w_flag, amount | w_flag, amount | Keep |
| ToGrpPro* | to_group_* | — | Phase 1 optional |
| — | notes | — | Add Text |

---

## Master data

### `EMPLOYEES` → `legacy.employee`

| Legacy | Odoo |
|--------|------|
| ID | code |
| shortname | name |
| STATUS | active_legacy or active |

### `projects` → `legacy.project`

| Legacy | Odoo |
|--------|------|
| ID | code |
| shortname | name |
| status=7 | status_code=7, active=True |

**Domain on lines:** `[('active','=',True),('status_code','=',7)]`

### `groups` → `legacy.work.group` (spec: `legacy.group`)

| Legacy | Odoo |
|--------|------|
| ID | code |
| shortname | name |
| enddate null | end_date empty, active=True |

**Domain:** `[('active','=',True),('end_date','=',False)]`

---

## Reports mapping

| Legacy | Odoo technical name |
|--------|---------------------|
| mnuPrint_Click | `legacy_mixed_system.report_legacy_daywork_list` |
| mnuPrintAll_Click | `report_legacy_daywork_full` (to create) |
| frmRepDaywork | `legacy.report.projects.analysis.wizard` (Phase 3) |

---

## Security mapping

| Legacy | Odoo |
|--------|------|
| Reports.mdb USER | res.users link (future) |
| — | group_legacy_user, group_legacy_manager |
