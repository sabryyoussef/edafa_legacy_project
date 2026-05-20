# Field mapping: VB6 / Mixed.exe → legacy_mixed_system → classic UI

| Legacy / VB6 concept | Odoo model | Odoo field | Classic UI |
|---------------------|------------|------------|------------|
| DAYWORK date | `legacy.daywork` | `work_date` | Date |
| Weekday (EN) | `legacy.daywork` | `day_name` | Day (computed) |
| Weekday (AR) | — | `_classic_arabic_day_name()` | Day display |
| Status ON/OFF | `legacy.daywork` | `status_on` | Status checkbox |
| Header hours | `legacy.daywork` | `hours` | Hours |
| Header note | `legacy.daywork` | `note` | Note |
| Workflow state | `legacy.daywork` | `state` | Footer / readonly |
| Employee ID | `legacy.daywork.line` | `employee_id` / `employee_code` | EMPLOYEES.ID |
| Employee name | `legacy.daywork.line` | `employee_name` | EMPLOYEES.NAME |
| Employee S | `legacy.daywork.line` | `emp_status` | EMPLOYEES.S |
| Group | `legacy.work.group` | `group_id` / `group_code` | resolve API only |
| Project 1 | `legacy.daywork.line` | `project_1_id` | PROJECT-1 |
| Project 2 | `legacy.daywork.line` | `project_2_id` | PROJECT-2 |
| Overtime | `legacy.daywork.line` | `overtime_project_id` | OVER TIME |
| Flags | `legacy.daywork.line` | `flag_pro_1`, `flag_pro_2`, `flag_pro_ov` | F columns |
| Line note | `legacy.daywork.line` | `notes` | (future) |
| Skip row X | `legacy.daywork.line` | `skip_row` | project code `X` |

**Active rules:** project `status_code == 7`; group `end_date` empty and `active`.

**Reports (reused):** `legacy_mixed_system.action_report_legacy_daywork_list`, `action_report_legacy_daywork_full`.

## Cards Reports Classic (Phase 2)

| Classic UI | Backend |
|------------|---------|
| Month / Year | `legacy.card.batch` `date_from` / `date_to` |
| Employee grid | Aggregated from `legacy.daywork.line` by day |
| Go All | `legacy.card.batch.action_generate()` |
| Print All | `action_report_legacy_card_batch` |

## Groups Accounts Classic (Phase 2)

| Classic UI | Backend field |
|------------|---------------|
| Serial | `legacy.group.account.name` |
| Short Name / Group | `legacy.work.group.code` |
| Period | `legacy.account.period` |
| Start / End | `date_from` / `date_to` |
| Table lines | `legacy.group.account.line` |
| Load Lines | `action_load_from_dayworks()` |
| Post | `action_post()` |
