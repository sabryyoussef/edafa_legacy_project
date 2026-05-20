# Legacy Mixed Classic UI

VB6-style **OWL** screens on top of `legacy_mixed_system`. Same database models and business rules; different user experience (keyboard shortcuts, teal layout, single-screen grids).

**Depends on:** `legacy_mixed_system`, `web`  
**Does not replace** standard Odoo menus — both UIs coexist.

---

## User guide

### Prerequisites

1. **legacy_mixed_system** installed and master data present (employees, projects, groups).
2. **legacy_mixed_classic** installed; restart Odoo after first install (assets).
3. User has access to **Legacy Payroll** menus.

### Opening classic screens

| Screen | Menu path |
|--------|-----------|
| Day Works Classic | Legacy Payroll → Day Works → **Day Works Classic** |
| Cards Reports Classic | Legacy Payroll → Cards Reports → **Cards Reports Classic** |
| Groups Accounts Classic | Legacy Payroll → Groups Accounts → **Groups Accounts Classic** |

Direct URLs (when logged in):

- `/odoo/action-legacy_mixed_classic.action_dayworks_classic`
- `/odoo/action-legacy_mixed_classic.action_cards_reports_classic`
- `/odoo/action-legacy_mixed_classic.action_groups_accounts_classic`

---

## Day Works Classic

Full-screen replica of Mixed.exe **DayWorks** form: header (date, day name, status, hours, note) + employee grid.

### Typical session

1. Screen opens on the **latest** day work (or empty new day).
2. **F3** / **F5** / **F6** — move first / next / last record by date.
3. **F11** — search by date.
4. **F2** — edit mode (draft records only).
5. Type **employee code** in a line; Tab/out resolves name, group, flags from server.
6. Enter project codes and hours (project 1, project 2, overtime).
7. **F1** — add blank line.
8. **F8** — save (creates/updates `legacy.daywork` + lines).
9. **F9** — cancel edit (revert unsaved changes).
10. **F7** — delete current day work (with confirmation).
11. **F12** — leave screen (warns if dirty).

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

Print actions use the same PDF reports as the standard module (via report actions from the classic toolbar where implemented).

### States

Classic UI respects **draft / confirmed / printed / cancelled** on `legacy.daywork`. Locked records open read-only until reset from **Day Work Records** (standard form) if your process allows it.

Field-level mapping to Odoo: [docs/field_mapping.md](docs/field_mapping.md).

---

## Cards Reports Classic

Monthly **employee card grid** (Phase 2).

### Workflow

1. Select **year** and **month**.
2. Open or create the batch for that period.
3. Fill or adjust employee rows in the grid.
4. **Go All** — populate/update all employees for the month (server batch logic).
5. Save and **print** card batch PDF (same reports as standard Cards).

### When to use

- Operators trained on Mixed.exe Cards screen.
- Fast keyboard-driven month-end card preparation.

---

## Groups Accounts Classic

Group account header + **lines loaded from day works** (Phase 2).

### Workflow

1. Set period/group filters on the header.
2. **Load lines** — pull eligible day-work aggregates into the grid.
3. Review amounts; **save** and **post** per company rules.

### When to use

- Group supervisors posting hours before accounts close.
- Side-by-side comparison with legacy Groups Accounts form layout.

---

## Use cases

| Scenario | Classic screen |
|----------|----------------|
| **High-volume daily entry** | Day Works Classic — F-keys, minimal mouse |
| **Training legacy users** | Same key map as Mixed.exe DayWorks |
| **Dual operation** | Clerks on Classic; managers on standard list/form |
| **Month-end cards** | Cards Reports Classic + Go All |
| **Group posting day** | Groups Accounts Classic + Load lines |
| **UAT / regression** | Compare grid behavior to VB6 screenshots in [../docs/legacy_vb6_reference/](../docs/legacy_vb6_reference/) |

---

## Install & upgrade

```powershell
cd D:\odoo\odoo18
.\.venv\Scripts\python.exe .\odoo18\odoo-bin -c .\odoo_conf\edafa_legacy.conf -d edafa_legacy -i legacy_mixed_classic --stop-after-init
```

```powershell
.\.venv\Scripts\python.exe .\odoo18\odoo-bin -c .\odoo_conf\edafa_legacy.conf -d edafa_legacy -u legacy_mixed_classic --stop-after-init
```

**Restart Odoo** after install or upgrade so `web.assets_backend` reloads.

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Menu missing | Install module; refresh browser |
| Blank / old UI | Hard refresh (Ctrl+F5); confirm `-u legacy_mixed_classic` ran |
| Save rejected | Record not in draft; reset from standard Day Work form |
| Code lookup empty | Check employee/project exists in Master Data |

---

## Tests

```powershell
.\.venv\Scripts\python.exe .\odoo18\odoo-bin -c .\odoo_conf\edafa_legacy.conf -d edafa_legacy --test-enable --stop-after-init -u legacy_mixed_classic --test-tags=legacy_classic
```

```powershell
cd D:\odoo\odoo18\projects\edafa_legacy_project
$env:ODOO_URL="http://127.0.0.1:8019"
$env:ODOO_DB="edafa_legacy"
npx playwright test tests/legacy_dayworks_classic_uat.spec.ts
```

---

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
