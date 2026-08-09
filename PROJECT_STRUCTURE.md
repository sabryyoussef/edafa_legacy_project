# Edafa Legacy Project — Structure

Odoo addons stay at the **repository root** (required by `addons_path`). Documentation lives **inside each area** it describes.

```
edafa_legacy_project/
│
├── README.md                      ← Start here (project overview)
├── PROJECT_STRUCTURE.md           ← This file
│
├── legacy_mixed_system/           ← Odoo app: backend + standard UI
│   ├── README.md                  ← User guide & use cases
│   ├── docs/                      ← Technical specs, workflows, UAT
│   ├── models/ views/ reports/ …
│   └── tests/
│
├── legacy_mixed_classic/          ← Odoo addon: VB6 OWL classic UI
│   ├── README.md                  ← User guide & use cases
│   ├── docs/                      ← Field mapping, OWL notes
│   ├── static/src/legacy_screens/ ← OWL .js + .xml
│   └── tests/
│
├── migration/                     ← MDB → CSV → Odoo import
│   ├── README.md                  ← User guide
│   ├── RUN_MIGRATION.md           ← Operator runbook
│   ├── cleaned_csv/
│   └── import_scripts/
│
├── tests/                         ← Playwright browser UAT
│   └── README.md
│
└── docs/
    ├── README.md                  ← Documentation index
    ├── AGENT_INSTALL_ODOO19.md    ← Gulf Odoo 19 install
    ├── WP148_CLASSIC_UAT_TRGCC.md ← Classic UI live UAT
    └── legacy_vb6_reference/      ← Original Mixed.exe / VB6 reference
```

## Module dependency

```
legacy_mixed_system  (install first, application=True)
        ↑
legacy_mixed_classic (depends: legacy_mixed_system, web)
```

## Odoo connection — Gulf (branch `odoo-19-legacy`)

| Setting | Value |
|---------|--------|
| Odoo | **19.0** Enterprise |
| Config | `/etc/odoo/odoo.conf` |
| Database | **`trgcc`** |
| URL | http://127.0.0.1:8069 (server) · https://gpc.odoo.com.se (public) |
| Addons path includes | `/opt/localaddons/edafa_legacy_project` |

## Odoo connection — historical local Windows (Odoo 18 / `main`)

| Setting | Value |
|---------|--------|
| Config | `D:\odoo\odoo18\odoo_conf\edafa_legacy.conf` |
| Database | `edafa_legacy` |
| URL | http://127.0.0.1:8019 |
