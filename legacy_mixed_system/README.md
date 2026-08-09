# Legacy Mixed System

Odoo application that replaces **Mixed.exe** (Gulf Enterprises payroll). This module is the **source of truth** for data, security, PDF reports, and standard Odoo screens.

| Item | Value |
|------|--------|
| **Branch `odoo-19-legacy`** | Odoo **19.0** · version `19.0.1.0.0` |
| **Gulf target DB** | **`trgcc`** |
| **Depends on** | `base` only |
| **Install before** | `legacy_mixed_classic` (optional classic UI) |

Classic (VB6) screens: [legacy_mixed_classic/README.md](../legacy_mixed_classic/README.md) · live shots under [docs/screenshots/odoo/classic/](docs/screenshots/odoo/classic/).

---

## User guide

### Opening the app (Gulf / Odoo 19)

1. Log in to Odoo on database **`trgcc`** (training host `edafa_gcc`, port `8069` / https://gpc.odoo.com.se when that DB is selected).
2. Open the main menu **Legacy Payroll**.

<details>
<summary>Historical local Odoo 18</summary>

Database **edafa_legacy**, URL http://127.0.0.1:8019 — Windows path `D:\odoo\odoo18\...` (not used for Gulf).

</details>

### Menu map

| Menu | Purpose |
|------|---------|
| **Payroll Hub** | Landing dashboard for payroll areas |
| **Day Works → Day Work Records** | Create/edit daily attendance grids (one record per date) |
| **Day Works → Day Work List Report** | Wizard to print day-work list PDFs |
| **Reports → Projects Analysis** | Project hours analysis wizard |
| **Reports → Posted Reports Log** | Audit of generated reports |
| **Accounts → Payroll Periods** | Accounting periods |
| **Accounts → Account Entries** | Ledger-style entries |
| **Accounts → Non Day Works** | Adjustments outside day works |
| **Cards Reports** | Monthly card batches per employee |
| **Groups Accounts** | Group-level posting from day works |
| **AutoCheck → Runs / Rules** | Validation rules and run history |
| **Master Data → Employees, Projects, Work Groups** | Reference data |

For a **VB6 keyboard layout**, use the sibling addon [legacy_mixed_classic](../legacy_mixed_classic/README.md).

---

### Day Work Records (standard UI)

**Path:** Legacy Payroll → Day Works → **Day Work Records**

#### Daily workflow

1. **Create or open** a record for the work date (only one day work per date).
2. Fill header: **Work Date**, **Status ON**, **Hours**, **Note**.
3. Add **lines**: employee, work group, project 1/2, overtime, hours, flags, notes.
4. **Save** while in **Draft**.
5. Click **Confirm** to lock the record (no line edits until reset).
6. **Print** to generate PDF and move to **Printed** (optional per process).
7. **Reset to Draft** if corrections are allowed by policy.
8. **Cancel** to mark void without deleting history.

#### States

| State | Meaning | Typical action |
|-------|---------|----------------|
| Draft | Editable | Enter data, save |
| Confirmed | Locked | Review, print |
| Printed | PDF issued | Archive / audit |
| Cancelled | Void | No further payroll use |

#### Printing

- From the form: use **Print** (day work full/list reports as configured).
- **Day Work List Report** wizard: filter by date range and print list PDF.

Technical workflow comparison with Mixed.exe: [docs/workflow_dayworks.md](docs/workflow_dayworks.md).

---

### Master data

| Model (menu) | Use |
|--------------|-----|
| **Employees** | Codes, names, status — required on every day-work line |
| **Projects** | Job codes and names for hour allocation |
| **Work Groups** | Crew/group codes linked to employees |

Keep master data **active** and up to date before peak data entry; inactive records block or confuse line entry.

---

### Cards Reports

**Path:** Legacy Payroll → **Cards Reports**

Use when payroll needs **monthly employee card batches** (legacy “Cards” module).

1. Create or open a **card batch** for year/month.
2. Build or refresh lines (employee rows, totals).
3. Post or print per your company procedure.

Classic grid UI: [Cards Reports Classic](../legacy_mixed_classic/README.md#cards-reports-classic).

---

### Groups Accounts

**Path:** Legacy Payroll → **Groups Accounts**

Use to **aggregate day-work hours by group** and prepare **group account postings**.

1. Open or create a group account document.
2. Load lines from day works (period/group filters).
3. Review totals, then post.

Classic screen: [Groups Accounts Classic](../legacy_mixed_classic/README.md#groups-accounts-classic).

---

### Accounts & AutoCheck

| Area | When to use |
|------|-------------|
| **Payroll Periods / Account Entries** | Period close, GL-style payroll accounting |
| **Non Day Works** | Bonuses, adjustments not captured in day works |
| **AutoCheck** | Automated checks before payroll sign-off (rules + run log) |

---

## Use cases

| Scenario | What to do |
|----------|------------|
| **Daily site attendance** | Day Work Records for today’s date; confirm when supervisor approves |
| **Backfill a missing day** | New day work for that date; import from migration if historical |
| **Correct yesterday’s hours** | Reset to Draft (if permitted) → edit lines → Confirm again |
| **Supervisor review** | List view filtered by date/state; open confirmed records; print PDF |
| **Month-end cards** | Cards Reports batch for the month; print employee cards |
| **Group costing** | Groups Accounts: load from day works, post to accounts |
| **Audit trail** | Posted Reports Log + confirmed/printed states on day works |
| **New hire** | Create employee in Master Data before adding to day-work lines |
| **New project code** | Create project; use on day-work lines same day |
| **Legacy parity check** | Compare PDF/list output with Mixed.exe print samples in [docs/reports/](docs/reports/) |

---

## Install & upgrade

**Gulf Odoo 19 / `trgcc`:** see [docs/AGENT_INSTALL_ODOO19.md](../docs/AGENT_INSTALL_ODOO19.md).

```bash
sudo -u odoo python3 /usr/bin/odoo -c /etc/odoo/odoo.conf -d trgcc -i legacy_mixed_system --stop-after-init
# upgrade:
sudo -u odoo python3 /usr/bin/odoo -c /etc/odoo/odoo.conf -d trgcc -u legacy_mixed_system --stop-after-init
```

<details>
<summary>Historical local Odoo 18 (Windows)</summary>

```powershell
cd D:\odoo\odoo18
.\.venv\Scripts\python.exe .\odoo18\odoo-bin -c .\odoo_conf\edafa_legacy.conf -d edafa_legacy -i legacy_mixed_system --stop-after-init
.\.venv\Scripts\python.exe .\odoo18\odoo-bin -c .\odoo_conf\edafa_legacy.conf -d edafa_legacy -u legacy_mixed_system --stop-after-init
```

</details>

---

## Security

Groups and access rights are in `security/legacy_security.xml` and `security/ir.model.access.csv`. Assign users to the appropriate **Legacy** groups in Settings → Users.

---

## Developer documentation

| Document | Topic |
|----------|--------|
| [docs/README.md](docs/README.md) | Doc index inside this module |
| [docs/screenshots/README.md](docs/screenshots/README.md) | UAT screenshots (incl. Classic on `trgcc`) |
| [docs/model_mapping.md](docs/model_mapping.md) | Access → Odoo fields |
| [docs/implementation_checklist.md](docs/implementation_checklist.md) | Phases and gaps |
| [docs/phase_0_status_report.md](docs/phase_0_status_report.md) | Current status |
| [../docs/legacy_vb6_reference/](../docs/legacy_vb6_reference/) | Original Mixed.exe reference |

---

## Tests

Gulf / browser: [../tests/README.md](../tests/README.md).

<details>
<summary>Historical local Odoo 18 unit tests</summary>

```powershell
.\.venv\Scripts\python.exe .\odoo18\odoo-bin -c .\odoo_conf\edafa_legacy.conf -d edafa_legacy --test-enable --stop-after-init -u legacy_mixed_system --test-tags=legacy_daywork
```

</details>
