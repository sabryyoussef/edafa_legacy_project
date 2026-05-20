# Phase 1 Sign-Off — Day Works

**Project:** Edafa Legacy / Mixed.exe replacement  
**Module:** `legacy_mixed_system` 18.0.1.1.0  
**Database:** `edafa_legacy`  
**Date:** 2026-05-19  

## Scope delivered

| Legacy (Mixed.exe) | Odoo 18 |
|--------------------|---------|
| DAYWORK header per date | `legacy.daywork` |
| DayWork_List grid lines | `legacy.daywork.line` (M2O) |
| F8 Save → delete+insert lines | Draft edit + Confirm lock |
| Print (ID, Name, S) | Short PDF report |
| Print All columns | Full PDF report |
| Project status=7 filter | Domain + constraint |
| Group enddate null | Domain + constraint |
| One record per date | SQL unique `work_date` |

## Evidence

| Check | Result |
|-------|--------|
| Install / upgrade | PASS |
| Unit tests `legacy_daywork` | 9/9 PASS |
| Shell UAT `run_phase1_uat.py` | 15/15 PASS |
| Playwright screenshots | `screenshots/odoo/02_*.png`, `04_*.png` |
| Access (admin) | Legacy Mixed Manager via Settings group |

## Screenshots

- Legacy reference: `docs/legacy/screenshots/`
- Odoo UAT: `docs/legacy_mixed_system/screenshots/odoo/`

## Known differences (accepted for Phase 1)

1. **Workflow:** Odoo uses draft → confirmed → printed; legacy saves immediately to MDB.
2. **Confirm step:** Extra validation gate vs legacy F8-only save.
3. **PDF:** Requires wkhtmltopdf on PATH (`start_edafa_legacy.ps1`).

## Sign-off

| Role | Name | Date | Approved |
|------|------|------|----------|
| Business / payroll owner | | | ☐ |
| IT / Odoo admin | | | ☐ |

**Approved to start Phase 2:** ☐ Yes  ☐ No  

---

Next: Phase 2 master data + full CSV migration (`migration/import_scripts/`).
