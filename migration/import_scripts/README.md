# Migration Import Scripts

**Project root:** `D:\odoo\odoo18\projects\edafa_legacy_project`

Suggested flow:

1. `export_mdb_to_csv.ps1` — run on host after offline MDB copy to `migration/raw_csv/`
2. `clean_daywork_csv.py` — normalize dates, trim codes → `migration/cleaned_csv/`
3. `import_dayworks.py` — run via Odoo shell (`import_all(env)`)
4. Or CSV via Odoo import UI

**Password note:** Jet databases use `;PWD=1.1` (see `MIXED.BAS`).
