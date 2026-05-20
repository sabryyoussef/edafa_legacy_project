# Legacy Screen Inventory (VB6 → Odoo)

Evidence: `bridge/collected/LEGACY_EVIDENCE/source/*.FRM`, `vb6_source_inventory.txt`.

Screenshots: **PENDING** under `docs/legacy/screenshots/` (naming convention below).

## First workflow screens

| # | Legacy form | Caption | Odoo view | Screenshot file |
|---|-------------|---------|-----------|-----------------|
| 01 | `MAIN.FRM` | Payroll System | Menu only (hub) | `01_main_menu.png` PENDING |
| 02 | `DAYSWORK.FRM` | Day Works | `legacy.daywork` form/tree | `02_dayworks_form.png` PENDING |
| 03 | Search (F11) | In-form search by date | Search view on `work_date` | `03_dayworks_search.png` PENDING |
| 04 | Print preview | Printer output | PDF report action | `04_report_preview.png` PENDING |

## Day Works form — controls mapped

| Legacy control | Purpose | Odoo field |
|----------------|---------|------------|
| `txtDateDay/Mon/Yea` | Work date | `work_date` |
| `lblDay` | Weekday | computed `day_name` |
| `txtStatus` | ON/OFF | `status_on` |
| `txtHours` | Header hours | `hours` |
| `txtNote` | Note | `note` |
| `grdWorks` | Employee/project grid | `line_ids` (One2many) |
| F1–F12 buttons | Add/Edit/Delete/Save/Nav | Form buttons + statusbar |

## Grid columns (`grdWorks` → `legacy.daywork.line`)

| Col | Legacy field | Odoo field |
|-----|--------------|------------|
| 0 | `IDEmp` | `employee_code` |
| 1 | (name lookup) | `employee_name` |
| 2 | Status `S` | `emp_status` |
| 3–6 | Project 1 | `project1_code`, `project1_name`, `hour_pro1`, `flag_pro1` |
| 7–10 | Project 2 | `project2_*` |
| 11–14 | Overtime | `project_ov_*` |
| 15–17 | W row | `w_flag`, `project_w_code`, `amount` |

## Launch path

1. `Mixed.exe` default → `frmRepCards`, `frmGroupsAcc`, `frmDayWorks` (all shown)
2. `Mixed.exe DayWorks` → Day Works only (`MIXED.BAS`)
3. Main menu `cmdDayWorks` → `Shell mixed.exe DayWorks` (`MAIN.FRM`)

## Full application surface (deferred)

90+ `.frm` files — see `vb6_source_inventory.txt`. Modules: Accounts, Balance, Reports, System, Nondaywk, Pass.
