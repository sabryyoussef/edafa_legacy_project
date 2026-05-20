# Legacy System Analysis (Odoo Migration Input)

Condensed from `docs/legacy/application_guide.md`. Full narrative lives there.

---

## 1. System modules

### Payroll System Hub (`MAIN.FRM`)

- **Caption:** Payroll System  
- **Role:** Navigation hub for master data and launching satellite EXEs  
- **Actions:** Employees F1, Groups F2, Projects F3, Reports F4 → `reports.exe`, Lists F5, System F6 → `systems.exe`, DayWorks F7 → `Mixed.exe DayWorks`, Accounts F8 → `frmAccounts`  
- **Odoo phase:** Phase 8 (hub parity)

### Day Works (`DAYSWORK.FRM` / `Mixed.exe DayWorks`)

- **DB:** `Dayworks.mdb`  
- **Header:** `DAYWORK` (date, status ON/OFF, hours, note)  
- **Lines:** `DayWork_List` (employee, group, 2 projects, OT, W row)  
- **Save:** DELETE all lines for date + re-INSERT from grid  
- **Odoo phase:** **Phase 1 (current focus)**

### Cards Reports (`RepCards`)

- **Launch:** `Mixed.exe RepCards`, `RepCardsCalc`  
- **DB:** Reports.mdb, OTHREPS.MDB, Rep_post.mdb  
- **Odoo phase:** Phase 5

### Groups Accounts (`GroupsAcc`)

- **Launch:** `Mixed.exe GroupsAcc`  
- **DB:** Dayworks + Accounts  
- **Odoo phase:** Phase 6

### AutoCheck

- **Launch:** `Mixed.exe AutoCheck`, `AutoCheckCalc`  
- **Odoo phase:** Phase 7

### Accounts Hub (`frmAccounts`)

- Production, advances, medication, non-dayworks, etc.  
- **DB:** `Accounts.mdb`  
- **Odoo phase:** Phase 4

### Reports ecosystem

- In-form: Day Works Print / Print All  
- External: 90+ `Rep*.frm`, Projects Analysis (`RepDayW.frm`)  
- **Odoo phase:** Phase 3

---

## 2. Databases

| File | Password | Used by |
|------|----------|---------|
| Dayworks.mdb | 1.1 | Day Works, lookups |
| Accounts.mdb | 1.1 | Accounts, periods |
| Reports.mdb | 1.1 | USER, coloring |
| OTHREPS.MDB | 1.1 | Report filters |
| Rep_post.mdb | — | Posted reports |
| BALANCE.MDB | — | Balances |

**Rule:** Never copy MDB while `Mixed.exe` is running.

---

## 3. Business rules (traceable)

| ID | Rule | VB evidence |
|----|------|-------------|
| BR-01 | One daywork per calendar date | DAYWORK navigation |
| BR-02 | Save replaces all lines for date | `DeleteLists` + insert |
| BR-03 | Skip rows with project `X` | SaveLists |
| BR-04 | Active projects: status=7 | Load combo |
| BR-05 | Active groups: enddate null | Load combo |
| BR-06 | Employee status check | EMPLOYEES.STATUS |
| BR-07 | Payroll period boundary | qryLastPeriod |

---

## 4. Screenshots index

| File | Module |
|------|--------|
| 01_main_menu.png | Mixed default |
| 02_dayworks_form.png | DayWorks |
| 05_cards_reports.png | RepCards |
| 06_groups_accounts.png | GroupsAcc |
| 07_autocheck.png | AutoCheck |
| 08_repcards_calc.png | RepCardsCalc |

Path: `docs/legacy/screenshots/`
