# Edafa Legacy Project

Odoo 18 replacement for **Mixed.exe** — Gulf Enterprises payroll (Day Works, Cards, Groups Accounts, Accounts).

## Quick start

| Step | Action |
|------|--------|
| 1 | Start server: `D:\odoo\odoo18\odoo_conf\start_edafa_legacy.ps1` |
| 2 | Open http://127.0.0.1:8019 |
| 3 | Database: **edafa_legacy** |
| 4 | Install modules (once): see [Install](#install) below |

## Modules

| Module | What it is | User guide |
|--------|------------|------------|
| **legacy_mixed_system** | Main payroll app — Odoo forms, PDF reports, security | [legacy_mixed_system/README.md](legacy_mixed_system/README.md) |
| **legacy_mixed_classic** | VB6-style OWL screens on top of the same data | [legacy_mixed_classic/README.md](legacy_mixed_classic/README.md) |
| **migration/** | Import historical data from Access `.mdb` | [migration/README.md](migration/README.md) |

## Who uses what?

| Role | Typical path |
|------|----------------|
| **Daily payroll clerk** | Day Works Classic (familiar keys) or Day Work Records (Odoo form) |
| **Supervisor / review** | Standard list/calendar views, Confirm, Print PDF |
| **IT / migration** | `migration/` scripts + validation |
| **Developer** | Module `docs/`, [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) |

## Install

```powershell
cd D:\odoo\odoo18

# Core app (required first)
.\.venv\Scripts\python.exe .\odoo18\odoo-bin -c .\odoo_conf\edafa_legacy.conf -d edafa_legacy -i legacy_mixed_system --stop-after-init

# Classic VB6 UI (optional, depends on above)
.\.venv\Scripts\python.exe .\odoo18\odoo-bin -c .\odoo_conf\edafa_legacy.conf -d edafa_legacy -i legacy_mixed_classic --stop-after-init
```

Then **start the server** (install uses `--stop-after-init` and exits):

```powershell
.\odoo_conf\start_edafa_legacy.ps1
```

## Upgrade after code changes

```powershell
.\.venv\Scripts\python.exe .\odoo18\odoo-bin -c .\odoo_conf\edafa_legacy.conf -d edafa_legacy -u legacy_mixed_system,legacy_mixed_classic --stop-after-init
```

Restart Odoo after upgrading **legacy_mixed_classic** (JavaScript/CSS assets).

## Project layout

See [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md).

## Documentation

- [docs/README.md](docs/README.md) — full documentation index  
- [docs/legacy_vb6_reference/](docs/legacy_vb6_reference/) — original Mixed.exe reference  

## Tests

```powershell
# Odoo unit tests
.\.venv\Scripts\python.exe .\odoo18\odoo-bin -c .\odoo_conf\edafa_legacy.conf -d edafa_legacy --test-enable --stop-after-init -u legacy_mixed_system,legacy_mixed_classic --test-tags=legacy_daywork,legacy_classic

# Browser smoke tests (server must be running)
cd projects\edafa_legacy_project
$env:ODOO_URL="http://127.0.0.1:8019"
$env:ODOO_DB="edafa_legacy"
npx playwright test tests/
```

Details: [tests/README.md](tests/README.md).

## Source context

Original system: **Mixed.exe** on Windows XP / Access `.mdb` (Dayworks.mdb, Accounts.mdb).  
Discovery workspace: `c:\windows_xp` (screenshots, VB6 sources).  
This folder is the **Odoo working copy**.
