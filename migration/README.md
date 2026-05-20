# Migration — Legacy MDB to Odoo

Pipeline to move historical data from **Microsoft Access** (`Dayworks.mdb`, etc.) into Odoo models owned by `legacy_mixed_system`.

**Not an Odoo module** — scripts and CSVs run on the host or via `odoo-bin shell`.

---

## User guide

### Who runs this?

| Role | Responsibility |
|------|----------------|
| **IT / DBA** | Export `.mdb`, run CSV export, execute import |
| **Payroll lead** | Sign off row counts and sample dates |
| **Developer** | Fix mapping errors, re-run validation |

### When to run

- **Initial go-live** — load employees, projects, groups, then day works (and later phases).
- **Staging refresh** — copy production MDB to test DB, re-import to `edafa_legacy` test instance only.
- **Never** run full import against production without backup and maintenance window.

### High-level steps

```
Mixed.exe / Dayworks.mdb
        ↓  export_mdb_to_csv
migration/cleaned_csv/*.csv
        ↓  import_dayworks.py (odoo shell)
legacy.daywork + legacy.daywork.line (+ masters)
        ↓  validate_migration.py
validation_report.md
```

Detailed commands: **[RUN_MIGRATION.md](RUN_MIGRATION.md)**.

---

## Folder layout

| Path | Contents |
|------|----------|
| `cleaned_csv/` | Normalized CSV exports (employees, projects, groups, daywork, daywork_line) |
| `import_scripts/` | Python/PowerShell importers and validators |
| `RUN_MIGRATION.md` | Operator runbook (VM copy, shell, timing) |
| `validation_report.md` | Last validation output (update after runs) |

Script details: [import_scripts/README.md](import_scripts/README.md).

---

## Use cases

| Scenario | Approach |
|----------|----------|
| **Proof of concept** | Import one year: `import_all(env, date_from=date(2020,1,1))` |
| **Full history** | Full `import_all(env)` — expect 30–90+ minutes for 480k+ lines |
| **Employees only** | Import master CSVs before day works |
| **Reconcile with XP VM** | `validate_migration.py` + manual spot-check on 5 dates |
| **Locked MDB** | Stop Mixed.exe on VM before copy; see RUN_MIGRATION |
| **Backup subset** | `Dayworks_fixed.mdb` (1998–2015 subset, no live EMPLOYEES table) |

---

## Prerequisites

- Python venv: `D:\odoo\odoo18\.venv`
- Odoo config: `odoo_conf\edafa_legacy.conf`
- Database: `edafa_legacy` with **legacy_mixed_system** installed
- Access to legacy files (e.g. `C:\windows_xp\bridge\exports\offline\`)

### Export CSV from MDB

```powershell
cd D:\odoo\odoo18
.\.venv\Scripts\python.exe projects\edafa_legacy_project\migration\import_scripts\export_mdb_to_csv.py "C:\path\to\Dayworks.mdb"
```

### Import (Odoo shell)

```powershell
.\.venv\Scripts\python.exe .\odoo18\odoo-bin shell -c .\odoo_conf\edafa_legacy.conf -d edafa_legacy --no-http
```

```python
exec(open(r'D:/odoo/odoo18/projects/edafa_legacy_project/migration/import_scripts/import_dayworks.py').read())
import_all(env)  # or import_all(env, date_from=__import__('datetime').date(2020, 1, 1))

exec(open(r'D:/odoo/odoo18/projects/edafa_legacy_project/migration/import_scripts/validate_migration.py').read())
validate_migration(env)
```

---

## Validation checklist

- [ ] CSV row counts match Odoo `search_count` per model
- [ ] Sample dates: line totals vs legacy VM printout
- [ ] No duplicate `work_date` on `legacy.daywork`
- [ ] Employee codes on lines resolve to `legacy.employee`
- [ ] Document results in `validation_report.md`

---

## Related documentation

- [../legacy_mixed_system/docs/migration_plan.md](../legacy_mixed_system/docs/migration_plan.md)
- [../legacy_mixed_system/docs/model_mapping.md](../legacy_mixed_system/docs/model_mapping.md)
- [../docs/legacy_vb6_reference/db_schema.md](../docs/legacy_vb6_reference/db_schema.md)
