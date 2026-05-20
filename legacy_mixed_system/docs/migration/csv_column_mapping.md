# CSV Column Mapping — MDB → Odoo

## employees.csv

| CSV column | Odoo field |
|------------|------------|
| code / ID | legacy.employee.code |
| name / shortname | legacy.employee.name |
| active_legacy / STATUS | legacy.employee.active_legacy |

## projects.csv

| CSV column | Odoo field |
|------------|------------|
| code / ID | legacy.project.code |
| name / shortname | legacy.project.name |
| status_code / status | legacy.project.status_code (7=active) |

## groups.csv

| CSV column | Odoo field |
|------------|------------|
| code / ID | legacy.work.group.code |
| name / shortname | legacy.work.group.name |
| end_date / enddate | legacy.work.group.end_date |

## daywork.csv

| CSV column | Odoo field |
|------------|------------|
| work_date / TheDate | legacy.daywork.work_date |
| status_on / Status | legacy.daywork.status_on |
| hours / Hours | legacy.daywork.hours |
| note | legacy.daywork.note |

## daywork_line.csv

| CSV column | Odoo field |
|------------|------------|
| work_date / TheDate | lookup legacy.daywork |
| employee_code / IDEmp | legacy.daywork.line.employee_id |
| group_code / IDGroup | legacy.daywork.line.group_id |
| project1_code / IDPro1 | legacy.daywork.line.project_1_id |
| hour_pro1 / HourPro1 | legacy.daywork.line.project_1_hours |
| emp_status / S | legacy.daywork.line.emp_status |

Import script: `migration/import_scripts/import_dayworks.py`
