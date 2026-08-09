# Legacy Mixed Classic UI

VB6-style **OWL** screens on top of `legacy_mixed_system`. Same database models and business rules; different user experience (keyboard shortcuts, teal layout, single-screen grids).

| Item | Value |
|------|--------|
| **Depends on** | `legacy_mixed_system`, `web` |
| **Odoo (branch `odoo-19-legacy`)** | **19.0** |
| **Gulf target DB** | **`trgcc`** |
| **Does not replace** | Standard Odoo menus — both UIs coexist |

Live Classic screenshots (read-only smoke UAT on `trgcc`, 2026-08-09):

| Screen | Screenshot |
|--------|------------|
| Day Works Classic | [01_dayworks_classic.png](../legacy_mixed_system/docs/screenshots/odoo/classic/01_dayworks_classic.png) |
| Cards Reports Classic | [02_cards_reports_classic.png](../legacy_mixed_system/docs/screenshots/odoo/classic/02_cards_reports_classic.png) |
| Groups Accounts Classic | [03_groups_accounts_classic.png](../legacy_mixed_system/docs/screenshots/odoo/classic/03_groups_accounts_classic.png) |
| Apps home (Legacy Payroll visible) | [00_trgcc_home_apps.png](../legacy_mixed_system/docs/screenshots/odoo/classic/00_trgcc_home_apps.png) |

Smoke UAT: [docs/WP148_CLASSIC_UAT_TRGCC.md](../docs/WP148_CLASSIC_UAT_TRGCC.md).

---

## Client Demo / Proven Workflow (`trgcc`)

Populated end-to-end demo using prefix **`DEMO-WP148-`** (employees, projects, day works → Cards Go All → Groups Load Lines).

| Doc | Link |
|-----|------|
| **Demo UAT report** | [docs/WP148_CLASSIC_DEMO_UAT_TRGCC.md](../docs/WP148_CLASSIC_DEMO_UAT_TRGCC.md) |
| **Record registry (cleanup)** | [docs/WP148_DEMO_REGISTRY_TRGCC.json](../docs/WP148_DEMO_REGISTRY_TRGCC.json) |
| **Screenshot pack** | [docs/screenshots/odoo/classic/demo/](../legacy_mixed_system/docs/screenshots/odoo/classic/demo/) |

**Story:** Ahmed Hassan works Alpha/Beta in early August; Day Works records the days; Cards totals Ahmed at **17h** for the month; Groups Accounts for Crew Alpha loads **33h** from those Day Works (Sara stays in Crew Beta).

**Known fix included:** Classic F3/F5/F6 navigation on Odoo 19 (`loadRecord` args nesting) — required for Classic browse of saved records.

---

## User guide

### Prerequisites

1. **legacy_mixed_system** installed and (ideally) master data present (employees, projects, groups).
2. **legacy_mixed_classic** installed; restart Odoo after first install (assets).
3. User has access to **Legacy Payroll** menus.

On Gulf training DB `trgcc`, master data may be empty — Classic screens still open and render; entry/print workflows need employees/projects first.

### Opening classic screens

| Screen | Menu path |
|--------|-----------|
| Day Works Classic | **Legacy Payroll → Day Works → Day Works Classic** |
| Cards Reports Classic | **Legacy Payroll → Cards Reports → Cards Reports Classic** |
| Groups Accounts Classic | **Legacy Payroll → Groups Accounts → Groups Accounts Classic** |

### Direct action URLs (Odoo 19)

XMLID URLs work and redirect to numeric action IDs (e.g. `/odoo/action-968`). Prefer XMLID form in docs/bookmarks:

| Screen | URL (when logged in) |
|--------|----------------------|
| Day Works Classic | `/odoo/action-legacy_mixed_classic.action_dayworks_classic` |
| Cards Reports Classic | `/odoo/action-legacy_mixed_classic.action_cards_reports_classic` |
| Groups Accounts Classic | `/odoo/action-legacy_mixed_classic.action_groups_accounts_classic` |

Verified on **Odoo 19.0+e / `trgcc`** (2026-08-09): XMLID URLs open the Classic OWL clients without access errors.

---

## Day Works Classic

Full-screen replica of Mixed.exe **DayWorks**: header (date, day name, status, hours, note) + employee grid.

**Purpose:** High-volume daily attendance / hours entry with F-keys.

**Screenshot:** ![Day Works Classic](../legacy_mixed_system/docs/screenshots/odoo/classic/01_dayworks_classic.png)

### Main controls

- Header: **Date**, **Day**, **ON** status, **Hours**, **Note**
- Grid columns: employee ID/name/S · Project-1 · Project-2 · Overtime
- Status line: record position, mode, employee count
- Odoo state badge: `draft` / confirmed / printed / cancelled

### Safe read-only workflow (UAT)

1. Open **Day Works Classic** from the menu (or XMLID URL).
2. Confirm title **Gulf Enterprises Company** and toolbar buttons render.
3. Use **First / Next / Last / Search** only to navigate existing dates — do not Save/Delete/Print on production unless instructed.
4. Locked (confirmed/printed) records open read-only until reset from standard **Day Work Records**.

### Typical data-entry session (writes data — not for production UAT)

1. Screen opens on the **latest** day work (or empty new day).
2. **F3 / Previous / F5 / F6** — navigate by date.
3. **F11** — search by date.
4. **F2** — edit mode (draft only).
5. Type **employee code**; Tab resolves name/group from server.
6. Enter project codes and hours.
7. **F1** — add blank line · **F8** — save · **F9** — cancel edit · **F7** — delete · **F12** — quit.

### Keyboard shortcuts

| Key | Action |
|-----|--------|
| F1 | Add line |
| F2 | Edit |
| F3 | First record |
| F5 | Next record |
| F6 | Last record |
| F7 | Delete record |
| F8 | Save |
| F9 | Cancel edit |
| F11 | Search by date |
| F12 | Quit |

Print List / Print Full use the same PDF reports as `legacy_mixed_system`.

Field mapping: [docs/field_mapping.md](docs/field_mapping.md).

---

## Cards Reports Classic

Monthly **employee card** form (Phase 2).

**Purpose:** Month-end card preparation for operators trained on Mixed.exe Cards.

**Screenshot:** ![Cards Reports Classic](../legacy_mixed_system/docs/screenshots/odoo/classic/02_cards_reports_classic.png)

### Main controls

- Header: **Gulf Enterprises Company** / **Cards Reports**
- Fields: Month, Year, Category, Employee, Name, Salary, Overtime, To Group, Contract, Abs, Abs.Days, Total
- Actions include **Go All (F4)** and standard nav/save keys (when enabled)

### Safe read-only workflow

1. Open **Cards Reports Classic**.
2. Confirm Month/Year defaults render (e.g. current month/year).
3. Do **not** run **Go All** or Save on live data during read-only UAT.

### Data-entry workflow (writes)

1. Select **year** and **month**.
2. Open/create batch for that period.
3. Adjust employee rows or **Go All** to populate.
4. Save / print card PDFs via standard reports.

---

## Groups Accounts Classic

Group account header + **lines loaded from day works**.

**Purpose:** Group supervisors posting hours before accounts close.

**Screenshot:** ![Groups Accounts Classic](../legacy_mixed_system/docs/screenshots/odoo/classic/03_groups_accounts_classic.png)

### Main controls

- Header fields: ID, Serial, Name, Short Name, Start/End Date, Period, Avg, Works Start/End, Contract, Group, Add, SubT, Total
- Lines grid: S., P.ID, NAME, WORK, WORK NAME, UNIT, COST, QTY., TOTAL
- Actions: **Load Lines**, Post, Edit/Save/Delete, navigation, Search, Quit

### Safe read-only workflow

1. Open **Groups Accounts Classic**.
2. Confirm header + empty/filled grid render; no OWL/access errors.
3. **Load Lines** / **Post** / **Save** are write actions — skip during read-only UAT.
4. When no document is loaded, write buttons may stay disabled (expected).

### Data-entry workflow (writes)

1. Set period/group filters on the header.
2. **Load lines** from day works.
3. Review amounts; **save** and **post** per company rules.

---

## Use cases

| Scenario | Classic screen |
|----------|----------------|
| **High-volume daily entry** | Day Works Classic — F-keys, minimal mouse |
| **Training legacy users** | Same key map as Mixed.exe DayWorks |
| **Dual operation** | Clerks on Classic; managers on standard list/form |
| **Month-end cards** | Cards Reports Classic + Go All |
| **Group posting day** | Groups Accounts Classic + Load lines |
| **UAT / regression** | Compare to Mixed.exe reference in [../docs/legacy_vb6_reference/](../docs/legacy_vb6_reference/) |

---

## Limitations / known gaps

| Topic | Detail |
|-------|--------|
| **Empty `trgcc` master data** | As of 2026-08-09 UAT: 0 employees / projects / day works — screens open empty; full data workflows not exercised on training DB |
| **Write actions** | Save / Delete / Go All / Load Lines / Post / Print change business data — use carefully |
| **Confirmed/printed day works** | Classic edit blocked until reset from standard form |
| **VB6 VM screenshots** | Original Mixed.exe captures still marked PENDING in `docs/legacy_vb6_reference/screen_inventory.md` |
| **Local Odoo 18 docs** | Historical Windows paths live under collapsed sections in root README — Gulf uses Odoo 19 / `trgcc` |

---

## Install & upgrade (Gulf Odoo 19)

See [docs/AGENT_INSTALL_ODOO19.md](../docs/AGENT_INSTALL_ODOO19.md).

```bash
sudo -u odoo python3 /usr/bin/odoo -c /etc/odoo/odoo.conf -d trgcc -i legacy_mixed_classic --stop-after-init
# or upgrade:
sudo -u odoo python3 /usr/bin/odoo -c /etc/odoo/odoo.conf -d trgcc -u legacy_mixed_classic --stop-after-init
```

**Restart Odoo** after install/upgrade so `web.assets_backend` reloads.

<details>
<summary>Historical local Odoo 18 install (Windows)</summary>

```powershell
cd D:\odoo\odoo18
.\.venv\Scripts\python.exe .\odoo18\odoo-bin -c .\odoo_conf\edafa_legacy.conf -d edafa_legacy -i legacy_mixed_classic --stop-after-init
```

</details>

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Menu missing | Install module; refresh browser |
| Blank / old UI | Hard refresh (Ctrl+F5); confirm `-u legacy_mixed_classic` ran |
| Save rejected | Record not in draft; reset from standard Day Work form |
| Code lookup empty | Create employee/project in Master Data first |
| XMLID URL odd | Odoo 19 may redirect to `/odoo/action-<id>` — still correct |

---

## Tests

```bash
export ODOO_URL="http://127.0.0.1:8069"
export ODOO_DB="trgcc"
npx playwright test tests/legacy_dayworks_classic_uat.spec.ts
```

## Technical layout

| Path | Role |
|------|------|
| `models/legacy_daywork_classic.py` | Day work JSON API |
| `models/legacy_card_classic.py` | Cards JSON API |
| `models/legacy_group_account_classic.py` | Groups JSON API |
| `static/src/legacy_screens/*.js` | OWL components |
| `static/src/scss/legacy_mixed.scss` | VB6 colors (#009999, etc.) |
| `views/legacy_classic_*.xml` | Actions and menus |

Standard data and reports remain in **legacy_mixed_system**.
