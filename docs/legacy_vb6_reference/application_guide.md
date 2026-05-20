# Mixed.exe / Gulf Enterprises Payroll System — Application Guide

This document describes the legacy **VB6 + Microsoft Access (Jet)** payroll and operations suite for **Gulf Enterprises Company**. It covers architecture, screens, workflows, data model, reports, and use-case scenarios.

**Evidence sources:** VB6 source (`C:\Company1\source\`), `MIXED.BAS`, form inventories, VM screenshots (`docs/legacy/screenshots/`), and project documentation.

---

## 1. What the system is for

| Domain | Purpose |
|--------|---------|
| **Day Works** | Record each calendar day: which employees worked, on which projects, hours, overtime, groups |
| **Groups & Projects** | Organize employees and job costing |
| **Accounts** | Payroll-related buckets: advances, medication, production, materials, non-dayworks, etc. |
| **Cards / Reports** | Print and analyze payroll cards, project hours, advances, absences |
| **AutoCheck** | Automated validation/calculation pass over data |

**Typical users:** data entry clerk (daily grid), payroll clerk (accounts, periods), supervisor (reports).

---

## 2. Technical architecture

```mermaid
flowchart TB
  subgraph hub [Payroll System Hub - MAIN.FRM]
    PS[Payroll System]
    PS --> Emp[Employees]
    PS --> Grp[Groups]
    PS --> Prj[Projects]
    PS --> Lst[Lists]
    PS --> Acc[Accounts menu]
    PS --> DW[Shell Mixed.exe DayWorks]
    PS --> Rep[Shell reports.exe]
    PS --> Sys[Shell systems.exe]
  end

  subgraph mixed [Mixed.exe - runtime in Company1]
    M[Mixed.exe]
    M --> RC[Cards Reports - RepCards]
    M --> GA[Groups Accounts - GroupsAcc]
    M --> DWF[Day Works - frmDayWorks]
    M --> AC[AutoCheck]
  end

  subgraph dbs [Access databases - password 1.1]
    DWK[(Dayworks.mdb)]
    ACC[(Accounts.mdb)]
    REP[(Reports.mdb)]
    OTH[(OTHREPS.MDB)]
    BAL[(BALANCE.MDB)]
    RPC[(Rep_post.mdb)]
  end

  DWF --> DWK
  GA --> DWK
  GA --> ACC
  RC --> REP
  RC --> OTH
  AC --> DWK
```

### Runtime deployment (VM evidence)

| Item | Status |
|------|--------|
| `C:\Company1\Mixed.exe` | Present — primary runtime EXE |
| `reports.exe`, `systems.exe` | Referenced in `MAIN.FRM` — not confirmed in `Company1` root |
| Payroll System (`MAIN.FRM`) | Source exists; hub may run from full Company1 install or IDE |

### Databases (`C:\Company1\`)

| Database | Approx. size | Role |
|----------|--------------|------|
| `Dayworks.mdb` | ~80 MB | Day work, employees, projects, groups |
| `Accounts.mdb` | ~176 MB | Payroll periods, account structures |
| `Reports.mdb` | ~220 MB | User, UI colors, report config |
| `OTHREPS.MDB` | ~991 MB | Report filter definitions (`qryWhere_*`) |
| `Rep_post.mdb` | ~59 MB | Posted report data |
| `BALANCE.MDB` | ~10 MB | Balances |
| `nondaywk.mdb`, `Comdata.mdb`, `OTHERS.MDB` | Various | Specialized data |

**Jet password** (from `MIXED.BAS`): `1.1` on Dayworks, Accounts, Reports, OTHREPS.

**Safety:** Do not copy or attach MDB files while `Mixed.exe` is running (`.ldb` lock files present).

---

## 3. Application entry points

### 3.1 Payroll System hub (`MAIN.FRM`)

**Caption:** Payroll System  
**Branding:** Gulf Enterprises Company  
**Layout:** Olive/green window with large icon buttons.

| Button | Key | Action |
|--------|-----|--------|
| Employees | F1 | Open `frmEmployees` |
| Groups | F2 | Open `frmGroups` |
| Projects | F3 | Open `frmProjects` |
| Reports | F4 | `Shell reports.exe` |
| Lists | F5 | Open `frmLists` |
| System | F6 | `Shell systems.exe` |
| DayWorks | F7 | `Shell Mixed.exe DayWorks` |
| Accounts | F8 | Open `frmAccounts` (Accounts hub) |
| Quit | F12 | Exit |

### 3.2 Mixed.exe command-line modes (`MIXED.BAS`)

| Launch command | Windows shown | Screenshot file |
|----------------|---------------|-----------------|
| `Mixed.exe` (no args) | Cards Reports + Groups Accounts + Day Works | `01_main_menu.png` |
| `Mixed.exe DayWorks` | Day Works only | `02_dayworks_form.png` |
| `Mixed.exe RepCards` | Cards Reports | `05_cards_reports.png` |
| `Mixed.exe GroupsAcc` | Groups Accounts | `06_groups_accounts.png` |
| `Mixed.exe AutoCheck` | AutoCheck | `07_autocheck.png` |
| `Mixed.exe RepCardsCalc` | Cards Reports + auto `GoAll` | `08_repcards_calc.png` |
| `Mixed.exe RepCards` + employee id | Cards + `CalledEmpSummary` for one employee | Parameterized |

On exit, `CheckExit()` terminates the process when the launched form(s) close.

---

## 4. Core module: Day Works

**Form:** `frmDayWorks` — caption **Day Works**  
**Database:** `Dayworks.mdb`  
**VB source:** `DAYSWORK.FRM`  
**Odoo equivalent (phase 1):** `legacy.daywork`, `legacy.daywork.line`

### 4.1 Screen layout

| UI area | Controls | Purpose |
|---------|----------|---------|
| Header | `txtDateDay/Mon/Yea`, weekday label | Work date |
| Header | `txtStatus` | ON / OFF |
| Header | `txtHours`, `txtNote` | Day totals and notes |
| Grid | `grdWorks` | Employee / project lines |
| Toolbar | F1–F12 buttons | Add, Edit, Delete, Save, Nav, Search, Quit |
| Menus | Records, Move, Tools, Print, Help | Same actions + extras |

### 4.2 Data model

#### Header: table `DAYWORK` (one row per calendar date)

| Column | UI | Meaning |
|--------|-----|---------|
| `TheDate` | Date fields | Primary key — the workday |
| `Status` | ON/OFF | Day open or closed |
| `Hours` | Hours box | Header hours |
| `note` | Note | Free text |

**Query:** `SELECT * FROM DAYWORK ORDER BY TheDate`

#### Detail: table `DayWork_List` (many rows per date)

| Area | Fields |
|------|--------|
| Employee | `IDEmp`, name lookup, status `S` |
| Group | `IDGroup` |
| Project 1 | `IDPro1`, `NamePro1`, `HourPro1`, `FPro1` |
| Project 2 | `IDPro2`, `NamePro2`, `HourPro2`, `FPro2` |
| Overtime | `IDProOV`, `NameProOV`, `HourProOV`, `FProOV` |
| W row | `IDProW`, `NameProW`, `AMOUNT` |
| Group transfer | `ToGrpPro1`, `ToGrpPro2`, `ToGrpPro3` |

**Save behavior:** `DELETE FROM DayWork_List WHERE TheDate = …` then re-insert all grid rows. Rows where project column = `X` are not saved.

#### Lookup tables

| Table | Key fields | Filter (from code) |
|-------|------------|-------------------|
| `EMPLOYEES` | `ID`, `shortname`, `STATUS` | Status checked on save |
| `projects` | `ID`, `shortname`, `status` | Active: `status = 7` |
| `groups` | `ID`, `shortname`, `enddate` | Active: `enddate IS NULL` |

### 4.3 Operator workflow

```mermaid
sequenceDiagram
  participant Op as Operator
  participant DW as Day Works form
  participant DB as Dayworks.mdb

  Op->>DW: Open Mixed.exe DayWorks
  DW->>DB: Load DAYWORK for date
  Op->>DW: F11 Search or F3-F6 navigate date
  Op->>DW: F1 Add / edit grid rows
  Op->>DW: F8 Save
  DW->>DB: Update DAYWORK header
  DW->>DB: Delete and re-insert DayWork_List
  Op->>DW: Menu Print
  DW->>Op: Printer output ID Name S
```

| Step | Action | System |
|------|--------|--------|
| 1 | Open Day Works | Connect `Dayworks.mdb`, show current date record |
| 2 | Navigate date | F3 First, F4 Previous, F5 Next, F6 Last, F11 Search |
| 3 | Edit grid | Enter employee, group, projects, hours |
| 4 | Validate | Per-row checks before save |
| 5 | Save F8 | `SaveControls` + `SaveLists` |
| 6 | Print | Menu Print — columns ID, Name, S |
| 7 | Print All | Full grid to printer |

### 4.4 Sub-screens (dialogs)

| Form (source) | Menu / trigger | Purpose |
|---------------|----------------|---------|
| `frmDayWorkInGrp` (`DAYINGRP.FRM`) | Tools / logic | Work in group |
| `frmDayWorkChgGrp` (`DAYCHGGR.FRM`) | Tools → Change group | Change employee group |
| `frmDayWorkReturn` (`Dayretur.frm`) | Tools → Return | Return processing |
| `frmDayWorkWatchMan` (`DAYWATCH.FRM`) | Logic | Watchman variant |

### 4.5 Day Works use cases

| ID | Scenario | Actor | Outcome |
|----|----------|-------|---------|
| DW-01 | Enter today's attendance | Clerk | `DAYWORK` + lines saved |
| DW-02 | Correct a past day | Supervisor | Edit date, re-save lines |
| DW-03 | Find day by date | Clerk | F11 Search |
| DW-04 | Print daily roster | Supervisor | Print / Print All |
| DW-05 | Change employee group | Clerk | Tools → Change group |
| DW-06 | Process return day | Clerk | Return dialogs |
| DW-07 | Reject inactive employee | System | `EMPLOYEES.STATUS` when project `D` |
| DW-08 | Enforce payroll period | System | `qryLastPeriod` from Accounts |

---

## 5. Other Mixed.exe modules

### 5.1 Cards Reports (`RepCards`)

| Item | Detail |
|------|--------|
| Launch | `Mixed.exe RepCards`, default startup, `RepCardsCalc` |
| Role | Payroll cards print and employee summaries |
| Batch | `RepCardsCalc` calls `frmRepCards.GoAll` |
| Single employee | `Mixed.exe RepCards&lt;empId&gt;` → `CalledEmpSummary` |
| Databases | `Reports.mdb`, `OTHREPS.MDB`, `Rep_post.mdb` |

**Use cases:** print monthly cards; recalculate all cards; reprint one employee.

### 5.2 Groups Accounts (`GroupsAcc`)

| Item | Detail |
|------|--------|
| Launch | `Mixed.exe GroupsAcc` |
| Role | Group-level accounting (Dayworks + Accounts) |
| Screenshot | `06_groups_accounts.png` |

**Use cases:** group posting; period-end group review.

### 5.3 AutoCheck

| Item | Detail |
|------|--------|
| Launch | `Mixed.exe AutoCheck`, `AutoCheckCalc` |
| Role | Data validation / automated checks |
| Batch | `AutoCheckCalc` → `GoAll` |
| Screenshot | `07_autocheck.png` |

**Use cases:** pre-payroll validation; batch check after entry.

---

## 6. Accounts hub (`frmAccounts`)

Opened from Payroll System F8 — **not** from default `Mixed.exe`.

| Button | Area |
|--------|------|
| Production | Production accounting |
| Temp. yearly ac. | Temporary yearly accounts |
| Indemnity | Indemnity |
| Gr. under account | Groups under account |
| Labours' Spends | Labour spending |
| General Spends | General spending |
| Materials / Woods | Material categories |
| DayWorks Emps | Dayworks employees in accounts context |
| Advance List / Single Advance | Employee advances |
| Medication | Medical entries |
| Non DayWorks | Non-daywork pay (`nondaywk.mdb`) |
| Groups | Account file groups |

**Use cases:** post advances; non-daywork entries; account group maintenance; payroll adjustments.

---

## 7. Master data (Payroll System hub)

Maintained from hub forms (full install; not all launched by `Mixed.exe` alone):

| Module | Source form | Data |
|--------|-------------|------|
| Employees | `EMPS.FRM`, `frmEmployees` | IDs, names, status |
| Groups | `Grups.frm`, `frmGroups` | Work groups |
| Projects | `Projs.frm`, `frmProjects` | Job codes |
| Lists | `LISTS.FRM`, `frmLists` | Reference codes |
| System | `systems.exe` | Configuration |
| Reports | `reports.exe`, `Rep*.frm` | Report launcher |

**Scale:** 90+ `.frm` files under `C:\Company1\source\` — far larger than Mixed.exe entry points alone.

---

## 8. Reports ecosystem

### 8.1 Day Works in-form reports

| Report | Trigger | Output |
|--------|---------|--------|
| Print | Menu Print (`mnuPrint_Click`) | Courier New 10pt; columns **ID, Name, S** |
| Print All | Menu Print All | Extended grid columns |

### 8.2 Projects Analysis (`RepDayW.frm`)

| Item | Detail |
|------|--------|
| Caption | Projects Analysis Reports |
| Filters | Start/end date; employees; groups; projects; flags |
| Order | ID or Name |
| Data | `OTHREPS.MDB`, `Rep_post.mdb` |

### 8.3 Other report forms (from source inventory)

| Form | Likely topic |
|------|--------------|
| `RepWork`, `RepWrkGp` | Work / work by group |
| `RepGena`, `RepGenW` | General reports |
| `Repabsen` | Absences |
| `Repadvan`, `Repadva2` | Advances |
| `Repmedic`, `Repmedi2` | Medication |
| `Repprojs`, `Reppros` | Projects |
| `Rep_CaDa`, `Rep_CaPr`, `Rep_CarP` | Card variants |
| `Re_payro` | Payroll |
| `RepIqaPa` | Payroll (regional naming) |

See also: [reports_inventory.md](reports_inventory.md).

---

## 9. Use-case catalog by role

### Daily operations clerk

1. Start **Day Works** (`Mixed.exe DayWorks`).
2. Open or create **today's date**.
3. Fill **employee grid** (ID, group, projects, hours).
4. **Save** (F8).
5. **Print** list for site manager.

### Payroll supervisor (month-end)

1. Open **Payroll System** — verify Employees, Groups, Projects.
2. Run **AutoCheck** / `AutoCheckCalc`.
3. Open **Accounts** — advances, medication, non-dayworks.
4. Launch **Reports** — payroll, cards, project analysis.
5. Run **RepCardsCalc** for all cards.

### Group accountant

1. Open **Groups Accounts** (`GroupsAcc`).
2. Post group entries against **Accounts.mdb** periods.
3. Reconcile with **Dayworks** totals.

### Auditor (read-only)

1. Navigate dates in Day Works without saving.
2. **Print All** for full column audit trail.
3. Run **Projects Analysis** with date range filters.

### IT / administrator

1. Maintain `Reports.mdb` → `USER` table (`TheUser` on startup).
2. `coloring` table controls form colors.
3. Backup MDBs only when **Mixed.exe is stopped**.

---

## 10. Business rules (from VB6 code)

| Rule | Evidence |
|------|----------|
| One `DAYWORK` record per calendar date | Navigation on `TheDate` |
| Save replaces all lines for that date | `DeleteLists` + insert loop |
| Project code `X` rows excluded from save | `UCase(grdWorks) <> "X"` |
| Inactive employee check | `EMPLOYEES.STATUS` when `IDPro1 = "D"` |
| Active projects only | `status = 7` |
| Active groups only | `enddate IS NULL` |
| Payroll period boundary | `qryLastPeriod` from Accounts |
| DB password | `;PWD=1.1` in `OpenDatabase` |

---

## 11. Odoo replacement status (`legacy_mixed_system`)

| Legacy area | Odoo status |
|-------------|-------------|
| Day Works header + lines | **Implemented** — `legacy.daywork`, `legacy.daywork.line` |
| Employees, projects, groups | **Stub** master models |
| Day list Print (3 columns) | **PDF report** |
| Workflow draft → confirmed → printed | **Implemented** |
| Cards Reports, GroupsAcc, AutoCheck | **Not yet** |
| Accounts hub | **Not yet** |
| Payroll System hub | **Not yet** |
| 90+ analysis reports | **Not yet** |

See: [model_mapping.md](../odoo_mapping/model_mapping.md), [workflows/01_dayworks_create_print.md](workflows/01_dayworks_create_print.md).

---

## 12. Related project files

| Document | Path |
|----------|------|
| Visual index + screenshots | [../index.html](../index.html) |
| Screenshots | [screenshots/](screenshots/) |
| DB schema | [db_schema.md](db_schema.md) |
| Screen inventory | [screen_inventory.md](screen_inventory.md) |
| Reports inventory | [reports_inventory.md](reports_inventory.md) |
| Workflow 01 | [workflows/01_dayworks_create_print.md](workflows/01_dayworks_create_print.md) |
| Odoo mapping | [../odoo_mapping/model_mapping.md](../odoo_mapping/model_mapping.md) |
| User manual (Odoo) | [../user_manual_legacy_mixed.md](../user_manual_legacy_mixed.md) |
| VB6 source (copy) | `bridge/collected/LEGACY_EVIDENCE/source/` |

---

## 13. Documentation limitations

- MDB **column types** and full table lists are partial — inferred from VB6, not offline schema export.
- **Payroll System**, `reports.exe`, and `systems.exe` are documented from source; VM deploy confirmed **Mixed.exe** only in `C:\Company1\`.
- Sub-forms and individual **Rep\*** report layouts are identified by filename, not fully reverse-engineered.
- VM screenshots are **full desktop** captures via `vmrun captureScreen`, not per-window crops.

---

*Last updated from project evidence — May 2026.*
