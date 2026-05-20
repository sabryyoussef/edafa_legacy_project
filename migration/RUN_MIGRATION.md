# Migration Runbook

## 1. Export MDB (host)

**Full live DB (best):** Stop `Mixed.exe` on XP VM, then:

```powershell
# Guest copy
vmrun -T ws -gu sakr -gp vmrun copyFileFromGuestToHost "C:\windows_xp\Windows XP Professional.vmx" "C:\Company1\Dayworks.mdb" "C:\windows_xp\bridge\exports\offline\Dayworks_offline.mdb"

# Or guest VBS (while Mixed running — may fail if locked)
# C:\windows_xp\bridge\RUN_EXPORT_DAYWORKS_CSV.cmd
```

**Backup subset (no EMPLOYEES table):** `Dayworks_fixed.mdb` — 6390 headers, ~482k lines (1998–2015).

```powershell
cd D:\odoo\odoo18
.\.venv\Scripts\python.exe projects\edafa_legacy_project\migration\import_scripts\export_mdb_to_csv.py "C:\windows_xp\bridge\exports\offline\Dayworks_fixed.mdb"
```

Output: `migration/cleaned_csv/*.csv`

## 2. Import to Odoo (staging only)

```powershell
$env:PATH = "C:\Program Files\wkhtmltopdf\bin;$env:PATH"
.\.venv\Scripts\python.exe .\odoo18\odoo-bin shell -c .\odoo_conf\edafa_legacy.conf -d edafa_legacy --no-http
```

```python
exec(open(r'D:/odoo/odoo18/projects/edafa_legacy_project/migration/import_scripts/import_dayworks.py').read())
import_all(env)  # full import — may take 30–90 min for 480k+ lines
# Or limited:
# import_all(env, date_from=__import__('datetime').date(2020, 1, 1))

exec(open(r'D:/odoo/odoo18/projects/edafa_legacy_project/migration/import_scripts/validate_migration.py').read())
validate_migration(env)
```

## 3. Validation

Compare CSV row counts vs Odoo `search_count` and 5 sample dates on legacy VM.
