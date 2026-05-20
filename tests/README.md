# Automated UAT tests

Browser-level smoke tests for the Edafa Legacy Odoo project using **Playwright**.

---

## User guide

### When to run

- After installing or upgrading **legacy_mixed_classic**
- Before a demo or go-live sign-off
- After OWL or menu/action XML changes

### Prerequisites

1. Odoo running: `D:\odoo\odoo18\odoo_conf\start_edafa_legacy.ps1`
2. Database **edafa_legacy** with modules installed
3. Node.js and Playwright installed in this folder (first time: `npm init -y && npm i -D @playwright/test && npx playwright install`)

### Environment variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `ODOO_URL` | `http://127.0.0.1:8019` | Server base URL |
| `ODOO_DB` | `edafa_legacy` | Database name |
| `ODOO_USER` | (see spec files) | Login user |
| `ODOO_PASSWORD` | (see spec files) | Login password |

### Run all specs

```powershell
cd D:\odoo\odoo18\projects\edafa_legacy_project
$env:ODOO_URL="http://127.0.0.1:8019"
$env:ODOO_DB="edafa_legacy"
npx playwright test tests/
```

### Run one spec

```powershell
npx playwright test tests/legacy_dayworks_classic_uat.spec.ts
npx playwright test tests/legacy_dayworks_uat.spec.ts
```

### View report

```powershell
npx playwright show-report
```

---

## Test files

| File | Covers |
|------|--------|
| `legacy_dayworks_uat.spec.ts` | Standard Day Work Records UI |
| `legacy_dayworks_classic_uat.spec.ts` | Day Works Classic OWL screen |

---

## Use cases

| Scenario | Command |
|----------|---------|
| **CI smoke** | `npx playwright test tests/ --reporter=line` |
| **Debug classic UI** | `npx playwright test tests/legacy_dayworks_classic_uat.spec.ts --headed` |
| **Different port** | `$env:ODOO_URL="http://127.0.0.1:8069"` then run tests |

---

## Odoo unit tests (backend)

Run from repo root (no browser):

```powershell
cd D:\odoo\odoo18
.\.venv\Scripts\python.exe .\odoo18\odoo-bin -c .\odoo_conf\edafa_legacy.conf -d edafa_legacy --test-enable --stop-after-init -u legacy_mixed_system,legacy_mixed_classic --test-tags=legacy_daywork,legacy_classic
```

Module-level details:

- [../legacy_mixed_system/README.md](../legacy_mixed_system/README.md)
- [../legacy_mixed_classic/README.md](../legacy_mixed_classic/README.md)
