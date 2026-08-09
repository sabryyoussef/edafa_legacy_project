# Edafa Legacy Project

Odoo replacement for **Mixed.exe** — Gulf Enterprises payroll (Day Works, Cards, Groups Accounts, Accounts).

| Item | Value |
|------|--------|
| **Current branch for Gulf** | [`odoo-19-legacy`](https://github.com/sabryyoussef/edafa_legacy_project/tree/odoo-19-legacy) |
| **Odoo version (this branch)** | **19.0** Enterprise |
| **Gulf target DB** | **`trgcc`** (training) on host `edafa_gcc` |
| **Public Gulf URL** | https://gpc.odoo.com.se |
| **`main` branch** | Still Odoo **18** local/Windows history — do **not** use for Gulf Odoo 19 |

> **If you are deploying or UAT-ing for Gulf Projects Industrial, use branch `odoo-19-legacy` and database `trgcc`.**  
> See [docs/AGENT_INSTALL_ODOO19.md](docs/AGENT_INSTALL_ODOO19.md).

---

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

---

## Gulf / Odoo 19 deployment (current)

| Item | Value |
|------|--------|
| Host | `edafa_gcc` (`160.153.177.140`, SSH port `4422`) |
| Repo path on server | `/opt/localaddons/edafa_legacy_project` |
| Branch | `odoo-19-legacy` |
| Config | `/etc/odoo/odoo.conf` |
| HTTP | port **8069** (local) · https://gpc.odoo.com.se (public) |
| Training DB | **`trgcc`** ← Legacy Payroll target for WP #148 |
| Do not touch | `entgcc` |
| Note | Public Cloudflare login may select DB **`trgulf_Mrp`** for other Gulf features; Legacy Classic UAT for this package is on **`trgcc`**. |

Install / upgrade steps: [docs/AGENT_INSTALL_ODOO19.md](docs/AGENT_INSTALL_ODOO19.md).

Classic UI UAT evidence (2026-08-09): [docs/WP148_CLASSIC_UAT_TRGCC.md](docs/WP148_CLASSIC_UAT_TRGCC.md).

---

## Historical local Odoo 18 (Windows) — retained for reference

The original development used a local Windows Odoo 18 instance (`edafa_legacy` DB on port `8019`). Those commands remain useful for historical context and are **not** the Gulf production path.

<details>
<summary>Local Windows Odoo 18 quick start (historical)</summary>

| Step | Action |
|------|--------|
| 1 | Start server: `D:\odoo\odoo18\odoo_conf\start_edafa_legacy.ps1` |
| 2 | Open http://127.0.0.1:8019 |
| 3 | Database: **edafa_legacy** |

```powershell
cd D:\odoo\odoo18

.\.venv\Scripts\python.exe .\odoo18\odoo-bin -c .\odoo_conf\edafa_legacy.conf -d edafa_legacy -i legacy_mixed_system --stop-after-init
.\.venv\Scripts\python.exe .\odoo18\odoo-bin -c .\odoo_conf\edafa_legacy.conf -d edafa_legacy -i legacy_mixed_classic --stop-after-init
.\odoo_conf\start_edafa_legacy.ps1
```

</details>

---

## Project layout

See [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md).

## Documentation

- [docs/README.md](docs/README.md) — full documentation index  
- [docs/AGENT_INSTALL_ODOO19.md](docs/AGENT_INSTALL_ODOO19.md) — Gulf Odoo 19 install handoff  
- [docs/legacy_vb6_reference/](docs/legacy_vb6_reference/) — original Mixed.exe reference (kept)  
- [docs/WP148_CLASSIC_UAT_TRGCC.md](docs/WP148_CLASSIC_UAT_TRGCC.md) — Classic UI live UAT on `trgcc`

## Tests

**Gulf / Odoo 19 (`trgcc`):**

```bash
export ODOO_URL="http://127.0.0.1:8069"   # or SSH tunnel to edafa_gcc:8069
export ODOO_DB="trgcc"
export ODOO_USER="admin"
export ODOO_PASSWORD="***"
npx playwright test tests/legacy_dayworks_classic_uat.spec.ts
```

<details>
<summary>Historical local Odoo 18 Playwright defaults</summary>

```powershell
cd projects\edafa_legacy_project
$env:ODOO_URL="http://127.0.0.1:8019"
$env:ODOO_DB="edafa_legacy"
npx playwright test tests/
```

</details>

Details: [tests/README.md](tests/README.md).

## Source context

Original system: **Mixed.exe** on Windows XP / Access `.mdb` (Dayworks.mdb, Accounts.mdb).  
Discovery workspace: `c:\windows_xp` (screenshots, VB6 sources).  
This repository is the **Odoo working copy** (Odoo 19 on branch `odoo-19-legacy`).
