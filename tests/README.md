# Automated UAT tests

Browser-level smoke tests for the Edafa Legacy Odoo project using **Playwright**.

---

## User guide

### When to run

- After installing or upgrading **legacy_mixed_classic**
- Before a demo or go-live sign-off
- After OWL or menu/action XML changes

### Prerequisites — Gulf Odoo 19 (`trgcc`)

1. Odoo 19 running on `edafa_gcc` (port `8069`) with modules installed on **`trgcc`**
2. Network access (SSH tunnel example: `ssh -L 18069:127.0.0.1:8069 …`)
3. Node.js + Playwright in this folder

### Environment variables

| Variable | Gulf example | Historical local default |
|----------|--------------|--------------------------|
| `ODOO_URL` | `http://127.0.0.1:8069` (or tunnel port) | `http://127.0.0.1:8019` |
| `ODOO_DB` | **`trgcc`** | `edafa_legacy` |
| `ODOO_USER` | admin (or your user) | admin |
| `ODOO_PASSWORD` | (server secret) | admin |

### Run Classic smoke (Gulf)

```bash
export ODOO_URL="http://127.0.0.1:18069"
export ODOO_DB="trgcc"
export ODOO_USER="admin"
export ODOO_PASSWORD="***"
npx playwright test tests/legacy_dayworks_classic_uat.spec.ts
```

Screenshots from the live 2026-08-09 pass are stored in  
`legacy_mixed_system/docs/screenshots/odoo/classic/` — see [docs/WP148_CLASSIC_UAT_TRGCC.md](../docs/WP148_CLASSIC_UAT_TRGCC.md).

<details>
<summary>Historical local Odoo 18 (Windows)</summary>

1. Start: `D:\odoo\odoo18\odoo_conf\start_edafa_legacy.ps1`
2. Database **edafa_legacy**

```powershell
cd projects\edafa_legacy_project
$env:ODOO_URL="http://127.0.0.1:8019"
$env:ODOO_DB="edafa_legacy"
npx playwright test tests/
```

</details>

### Run one spec

```bash
npx playwright test tests/legacy_dayworks_classic_uat.spec.ts
npx playwright test tests/legacy_dayworks_uat.spec.ts
```

### View report

```bash
npx playwright show-report
```
