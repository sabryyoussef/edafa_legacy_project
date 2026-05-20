# Migration Validation Report

**Source MDB:** `C:\windows_xp\bridge\exports\offline\Dayworks_fixed.mdb` (backup; 1998–2015)  
**Target DB:** `edafa_legacy`  
**Export date:** 2026-05-19  

## CSV export counts

| File | Rows |
|------|------|
| employees.csv | 510 (derived from lines) |
| projects.csv | 177 (derived) |
| groups.csv | 41 (derived) |
| daywork.csv | 6,390 |
| daywork_line.csv | 482,263 |

## Odoo counts (after import)

Run in shell:

```python
exec(open(r'.../validate_migration.py').read())
validate_migration(env)
```

_Update this table when import completes._

| Model | CSV | Odoo | Match |
|-------|-----|------|-------|
| legacy.employee | 510 | TBD | |
| legacy.project | 177 | TBD | |
| legacy.work.group | 41 | TBD | |
| legacy.daywork | 6,390 | TBD | |
| legacy.daywork.line | 482,263 | TBD | |

## Live MDB note

`Dayworks.mdb` (live, ~80 MB) could not be opened on host after hot-copy while `Mixed.exe` was running. For **full current data + EMPLOYEES table**:

1. Stop `Mixed.exe` on XP VM  
2. Copy `C:\Company1\Dayworks.mdb` to `bridge\exports\offline\`  
3. Re-run `export_mdb_to_csv.py`  
4. Re-run `import_all(env)`  
