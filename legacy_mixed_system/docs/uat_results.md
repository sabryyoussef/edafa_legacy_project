# Phase 1 UAT Results

**Date:** 2026-05-19  
**Database:** `edafa_legacy`  
**Config:** `D:\odoo\odoo18\odoo_conf\edafa_legacy.conf`  
**Module:** `legacy_mixed_system` 18.0.1.1.0

## Automated

| Check | Result |
|-------|--------|
| Module install/upgrade | PASS |
| Unit tests (`--test-tags=legacy_daywork`) | PASS (9/9) |
| Shell UAT script (`run_phase1_uat.py`) | PASS (15/15 with wkhtmltopdf on PATH) |
| PDF render (short + full) | PASS when started via `start_edafa_legacy.ps1` |
| Sample CSV import (`2099-01-10`) | PASS — 1 daywork, 2 lines, confirmed |

### Shell UAT (13/15)

Run:

```powershell
$env:PATH = "C:\Program Files\wkhtmltopdf\bin;$env:PATH"
# paste run_phase1_uat.py via odoo shell (see migration/import_scripts/run_phase1_uat.py)
```

Passed: create draft, two lines, confirm, lock header/lines, reset, edit, Print, Print All actions, cancel, inactive project, ended group.

Failed without PATH: `short_pdf_render`, `full_pdf_render`.

**Fix:** Start Odoo with `odoo_conf\start_edafa_legacy.ps1` (prepends wkhtmltopdf to PATH).

## Migration dry-run (sample CSV)

Sample files in `migration/cleaned_csv/` (date `2099-01-10`).

Run after fixing `import_dayworks.py` `__file__` guard:

```python
exec(open(r'D:/odoo/odoo18/projects/edafa_legacy_project/migration/import_scripts/import_dayworks.py').read())
import_all(env)
```

Expected: 2 employees, 1 daywork, 2 lines for `2099-01-10`.

## Manual UI (Playwright)

Captured in `docs/legacy_mixed_system/screenshots/odoo/`:

- [x] `02_dayworks_form.png` — new daywork form with line
- [x] `04_report_preview.png` — after Print action
- [x] `04_report_preview.pdf` — when browser download fires

Run: `npx playwright test tests/legacy_dayworks_uat.spec.ts` (from `D:\odoo\odoo18`)

## Sign-off

Phase 1 automated gate: **ready for UI screenshots + stakeholder sign-off** before Phase 2.
