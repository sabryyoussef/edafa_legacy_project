# Phase 0 — Current Status Report

**Module path:** `C:\windows_xp\legacy_mixed_system`  
**Odoo target:** 18.0  
**Date:** 2026-05-19  
**Gate:** Analysis complete — **await approval** before Phase 1 code changes.

---

## 1. Executive summary

A first-pass Odoo 18 module **`legacy_mixed_system`** already exists (~20 files). It implements a **minimal Day Works slice** (~40% of Phase 1 requirements): models, basic views, workflow buttons, a 3-column PDF report, security groups, and master-data stubs.

**Not yet present:** tests, migration scripts, M2O line fields per spec, business-rule enforcement in Python, full Print All report, active project/group domains on lines, line-replace wizard, and all post–Day Works phases.

**Legacy evidence available:** `docs/legacy/application_guide.md`, screenshots, VB6 source on bridge, partial `db_schema.md`.

---

## 2. Addon folder inventory

```
legacy_mixed_system/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── legacy_daywork.py          # legacy.daywork + legacy.daywork.line
│   ├── legacy_employee.py
│   ├── legacy_project.py
│   ├── legacy_work_group.py       # NOT legacy.group (naming gap)
│   └── legacy_report_wizard.py
├── views/
│   ├── legacy_daywork_views.xml
│   ├── legacy_employee_views.xml
│   ├── legacy_project_views.xml
│   ├── legacy_work_group_views.xml
│   ├── legacy_report_wizard_views.xml
│   └── legacy_menus.xml
├── reports/
│   ├── legacy_report_templates.xml
│   └── legacy_report_actions.xml
├── security/
│   ├── legacy_security.xml
│   └── ir.model.access.csv
├── data/
│   └── sequence.xml
└── docs/
    └── legacy_analysis.md         # short stub only
```

**Missing vs target architecture:**

| Expected | Status |
|----------|--------|
| `tests/` | **Missing** |
| `wizard/` (import/replace lines) | **Missing** |
| `migration/` inside module | **Missing** |
| `static/description/` | **Missing** (optional) |
| `docs/legacy_mixed_system/` at repo root | **Created in Phase 0** |

---

## 3. Model implementation status

### 3.1 `legacy.daywork`

| Spec field | Current field | Status |
|------------|---------------|--------|
| `work_date` | `work_date` | OK |
| `status` | `status_on` (Boolean) | **Rename/align** — legacy is ON/OFF boolean |
| `hours` | `hours` | OK |
| `note` | `note` | OK |
| `line_ids` | `line_ids` | OK |
| `state` | `state` (draft/confirmed/printed/cancelled) | OK |
| — | `name` (sequence DW######) | Extra (OK) |
| — | `day_name` computed | Extra (OK) |

**SQL:** `unique(work_date)` — matches “one record per date”.

**Workflow methods:** `action_confirm`, `action_printed`, `action_cancel`, `action_reset_draft`, `action_print_day_list` — present.

**Gaps:** No `@api.constrains` blocking writes when `state != 'draft'`; no line validation on confirm; confirm does not check employee/project hours.

### 3.2 `legacy.daywork.line`

| Spec field | Current implementation | Status |
|------------|------------------------|--------|
| `employee_id` M2O | `employee_id` computed from `employee_code` | Partial — should be required M2O on entry |
| `group_id` M2O | `group_id` computed from `group_code` | Partial |
| `project_1_id` M2O | `project1_code` + `project1_name` Char | **Gap** — use M2O + domain |
| `project_1_hours` | `hour_pro1` | Rename align |
| `project_2_id` / hours | `project2_*` Char | **Gap** |
| `overtime_project_id` / hours | `project_ov_*` Char | **Gap** |
| `amount` | `amount` | OK |
| `status` | `emp_status` | Naming gap |
| `notes` | — | **Missing** |
| — | `flag_pro1`, `w_flag`, `skip_row` | Legacy extras (keep) |

### 3.3 Master data stubs

| Spec | Current | Status |
|------|---------|--------|
| `legacy.employee` | `legacy.employee` (code, name, active) | OK stub |
| `legacy.project` | `legacy.project` + `status_code` | OK — need `active` domain = status_code==7 |
| `legacy.group` | `legacy.work.group` + `end_date` | **Rename?** + active filter |

---

## 4. Views and menus

| Item | Status |
|------|--------|
| List view | OK (`<list>` Odoo 18) |
| Form + notebook lines | OK |
| Search view + filters by state | OK |
| Calendar view | **Missing** |
| Menu “Legacy Payroll / Day Works” | Menu is **“Legacy Mixed”** — rename in Phase 1? |
| Line editable grid | OK in draft only (readonly on form) |

---

## 5. Reports

| Legacy | Current Odoo | Status |
|--------|--------------|--------|
| Print (ID, Name, S) | QWeb 3 columns | OK minimal |
| Print All (full grid) | — | **Missing** |
| Report wizard date range | `legacy.report.daywork.wizard` | OK stub |

See [report_spec.md](report_spec.md).

---

## 6. Security

| Item | Status |
|------|--------|
| `group_legacy_user` / `group_legacy_manager` | OK |
| ACL CSV | OK |
| Record rules (multi-company / own docs) | **Missing** |
| Menu access linked to groups | **Not explicit** on menuitems |

---

## 7. Migration

| Item | Status |
|------|--------|
| MDB export procedure documented | `migration/` at repo root (placeholders) |
| CSV mapping | **Missing** |
| Import scripts | **Missing** |
| Staging validation | **Missing** |

See [migration_plan.md](migration_plan.md).

---

## 8. Tests

**No `tests/` package exists.**

Required for Phase 1 completion — see [implementation_checklist.md](implementation_checklist.md).

---

## 9. Legacy documentation cross-reference

| Document | Location |
|----------|----------|
| Application guide | `docs/legacy/application_guide.md` |
| Screenshots | `docs/legacy/screenshots/*.png` |
| Index HTML | `docs/index.html` |
| Old mapping | `docs/odoo_mapping/model_mapping.md` |
| Phase 0+ plan | `docs/legacy_mixed_system/` (this folder) |

---

## 10. Install readiness (unverified)

The module has **not been verified** in a running Odoo 18 instance in this workspace. Before UAT:

1. Add addons path: `C:\windows_xp`
2. Update Apps List
3. Install **Legacy Mixed System**
4. Assign user to **Legacy Mixed Manager**

---

## 11. Stop gate

| Criterion | Met? |
|-----------|------|
| Phase 0 status documented | Yes |
| Gap list published | Yes — [implementation_checklist.md](implementation_checklist.md) |
| Phase 1 file plan published | Yes — same checklist |
| User approval to change code | **Required** |

**Do not start Phase 1 implementation until approved.**
