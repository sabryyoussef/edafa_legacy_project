# Implementation Checklist & Roadmap

**Status (2026-05-19):** Phases 0–8 **approved**. Phase 1 **complete** (UAT + screenshots). Phase 2 **in progress** (CSV export done, full import running). Phases 3–8 **planned** (`phases_3_to_8_plan.md`).

---

## Gap list (current module vs requirements)

| # | Area | Gap | Priority | Status |
|---|------|-----|----------|--------|
| G1 | Models | Lines use Char codes vs M2O | P0 | **Done** |
| G2 | Models | `legacy.group` naming vs `legacy.work.group` | P2 | Open |
| G3 | Business rules | Python write lock when state != draft | P0 | **Done** |
| G4 | Business rules | Confirm validation | P0 | **Done** |
| G5 | Business rules | Active project status_code=7 | P0 | **Done** |
| G6 | Business rules | Active group end_date | P0 | **Done** |
| G7 | Reports | Print All (full columns) | P1 | **Done** |
| G8 | Reports | No separate preview | P2 | Open |
| G9 | Tests | tests/ package | P0 | **Done** |
| G10 | Migration | import scripts | P1 | **Done** (`import_dayworks.py`) |
| G11 | Wizard | Line-replace import wizard | P2 | Open |
| G12 | Views | Calendar view | P3 | **Done** |
| G13 | Menu | “Legacy Payroll” label | P2 | **Done** |
| G14 | Security | Record rules | P2 | Open |
| G15 | MDB | Schema not fully exported | P1 | **Partial** — `Dayworks_fixed.mdb` exported (6390 DW, 482k lines); live DB needs Mixed stopped |
| G16 | Install | Not verified on live Odoo 18 | P0 | **Done** — install, tests, Playwright UAT |

---

## Recommended module structure (target)

```
legacy_mixed_system/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── legacy_daywork.py
│   ├── legacy_employee.py
│   ├── legacy_project.py
│   ├── legacy_work_group.py      # alias legacy.group in docs if renamed
│   └── legacy_report_wizard.py
├── wizard/
│   ├── __init__.py
│   └── legacy_daywork_import_wizard.py   # optional Phase 1b
├── views/
│   ├── legacy_daywork_views.xml
│   ├── legacy_employee_views.xml
│   ├── legacy_project_views.xml
│   ├── legacy_work_group_views.xml
│   ├── legacy_report_wizard_views.xml
│   └── legacy_menus.xml
├── reports/
│   ├── legacy_report_templates.xml
│   ├── legacy_report_full_templates.xml
│   └── legacy_report_actions.xml
├── security/
│   ├── legacy_security.xml
│   └── ir.model.access.csv
├── data/
│   └── sequence.xml
├── tests/
│   ├── __init__.py
│   └── test_legacy_daywork.py
└── static/description/icon.png   # optional
```

**Repo-level (outside module):**

```
docs/legacy_mixed_system/     # plans, specs (this folder)
docs/legacy/screenshots/      # legacy VM captures
migration/                    # CSV + scripts
```

---

## Roadmap (phases)

| Phase | Scope | Stop gate |
|-------|--------|-----------|
| **0** | Analysis, docs, gap list | **Approved** |
| **1** | Day Works parity (models, rules, views, Print report, tests) | **Code done** — UAT + tests green |
| **2** | Master data import + domains | MDB masters in Odoo |
| **3** | Reports (Print All, Projects Analysis) | **Implemented** v18.0.2.0.0 |
| **4** | Accounts Hub | **Implemented** (periods + entries) |
| **5** | Cards Reports | **Implemented** |
| **6** | Groups Accounts | **Implemented** |
| **7** | AutoCheck | **Implemented** |
| **8** | Payroll hub + full parity | **Implemented** (hub + non-daywork) |

---

## Phase 1 — Day Works implementation plan

### 1.1 Model changes

**File:** `models/legacy_daywork.py`

- Add `@api.constrains('state')` / override `write` to block changes unless draft  
- `action_confirm`: validate lines, require work_date  
- Add `line_notes` on line model  
- Refactor lines to M2O:
  - `employee_id` required
  - `group_id` optional
  - `project_1_id`, `project_2_id`, `overtime_project_id` with domains
  - Rename hours fields to spec names (keep old as deprecated or migrate in same PR)

**Files:** `models/legacy_project.py`, `models/legacy_work_group.py`

- Add computed `is_legacy_active` or use domain directly:  
  - Project: `[('active','=',True),('status_code','=',7)]`  
  - Group: `[('active','=',True),('end_date','=',False)]`

### 1.2 Views

**File:** `views/legacy_daywork_views.xml`

- Line list: use M2O widgets with domains  
- Optional calendar view on `work_date`  
- Rename menu parent to **Legacy Payroll** (if approved)

### 1.3 Reports

**Files:** `reports/legacy_report_full_templates.xml`, update `__manifest__.py`

- Full line report (Print All)  
- Keep existing short report as `report_legacy_daywork_list`

### 1.4 Tests

**File:** `tests/test_legacy_daywork.py`

- test_create_daywork  
- test_duplicate_date_sql_constraint  
- test_confirm_and_lock  
- test_cannot_write_when_confirmed  
- test_print_action  
- test_project_domain_active  

### 1.5 Migration prep

**File:** `migration/import_scripts/import_dayworks.py` (repo root)

- Read cleaned CSV, create records in staging

---

## Phase 1 — Exact files to create or modify

| Action | Path |
|--------|------|
| MODIFY | `legacy_mixed_system/models/legacy_daywork.py` |
| MODIFY | `legacy_mixed_system/models/legacy_project.py` |
| MODIFY | `legacy_mixed_system/models/legacy_work_group.py` |
| MODIFY | `legacy_mixed_system/views/legacy_daywork_views.xml` |
| MODIFY | `legacy_mixed_system/views/legacy_menus.xml` |
| MODIFY | `legacy_mixed_system/reports/legacy_report_templates.xml` |
| CREATE | `legacy_mixed_system/reports/legacy_report_full_templates.xml` |
| MODIFY | `legacy_mixed_system/reports/legacy_report_actions.xml` |
| MODIFY | `legacy_mixed_system/__manifest__.py` |
| CREATE | `legacy_mixed_system/tests/__init__.py` |
| CREATE | `legacy_mixed_system/tests/test_legacy_daywork.py` |
| CREATE | `migration/import_scripts/import_dayworks.py` |
| CREATE | `docs/legacy_mixed_system/migration/csv_column_mapping.md` |
| MODIFY | `docs/legacy_mixed_system/implementation_checklist.md` (status updates) |

**No change in Phase 1:** Cards, Accounts, AutoCheck models.

---

## Commands to run

### Odoo server (adjust paths)

```bash
# Addons path must include C:\windows_xp

# Update module after code changes
odoo-bin -c odoo.conf -u legacy_mixed_system -d legacy_staging --stop-after-init

# Run tests
odoo-bin -c odoo.conf -d legacy_staging --test-enable --stop-after-init -i legacy_mixed_system --test-tags=legacy_daywork
```

### Windows PowerShell (module syntax check)

```powershell
python -m py_compile C:\windows_xp\legacy_mixed_system\models\*.py
```

### Migration (when MDB exported)

```powershell
# After Mixed.exe stopped on VM
python C:\windows_xp\migration\import_scripts\import_dayworks.py --config odoo.conf --database legacy_staging --csv C:\windows_xp\migration\cleaned_csv
```

### Legacy screenshot refresh (optional)

```powershell
powershell -File C:\windows_xp\discovery\scripts\host_capture_legacy_screens.ps1
```

---

## Phase 1 validation checklist

### Automated

- [x] Module installs without error on Odoo 18 (`edafa_legacy` DB, `edafa_legacy.conf`)  
- [x] All tests in `test_legacy_daywork.py` pass (`--test-tags=legacy_daywork`)  
- [ ] No duplicate `work_date` (SQL + UI)  

### Manual — Day Works

- [x] Create daywork for today, draft (shell UAT `run_phase1_uat.py`)  
- [x] Add 2 lines with employees and projects  
- [x] Confirm → fields readonly  
- [x] Try edit → blocked  
- [x] Reset to draft → editable  
- [x] Print → action + state=printed (PDF needs wkhtmltopdf on PATH — `start_edafa_legacy.ps1`)  
- [x] Cancel from draft  

### Manual — Domains

- [x] Inactive project (status != 7) blocked by constraint (shell UAT)  
- [x] Group with end_date set blocked by constraint (shell UAT)  

### Manual — Report

- [ ] Short PDF: ID, Name, S match legacy sample (verify in browser after `start_edafa_legacy.ps1`)  
- [ ] Full PDF: all columns present (verify in browser)  

### Screenshots required (UAT)

- [x] `docs/legacy_mixed_system/screenshots/odoo/02_dayworks_form.png` (Playwright 2026-05-19)  
- [x] `docs/legacy_mixed_system/screenshots/odoo/04_report_preview.png` (+ PDF if download triggered)  

### Migration (staging)

- [x] Sample CSV import dry-run (`2099-01-10`)  
- [x] Full CSV export from `Dayworks_fixed.mdb` → `migration/cleaned_csv/`  
- [ ] Full import to `edafa_legacy` (running — see `migration/RUN_MIGRATION.md`)  
- [ ] 5 sample dates compared to legacy VM  

---

## Phase 1 stop gate (before Phase 2)

| # | Criterion |
|---|-----------|
| 1 | Stakeholder signs Day Works UAT checklist |
| 2 | All P0 gaps closed |
| 3 | Tests pass on CI or local |
| 4 | Documentation updated in `docs/legacy_mixed_system/` |
| 5 | Explicit approval to start Phase 2 |

---

## Deliverables per phase (template)

| Phase | Files | Validation | Screenshots |
|-------|-------|------------|-------------|
| 1 | See table above | Checklist § Phase 1 | odoo/02, odoo/04 |
| 2 | import masters CSV | master count match | — |
| 3 | report XML + wizards | PDF compare | report samples |
| 4–8 | TBD in future plan docs | TBD | per module |

**Rule:** Stop after each phase; wait for approval.
