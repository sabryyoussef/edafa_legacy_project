# WP #148 — Classic UI read-only UAT (`trgcc`)

| Item | Value |
|------|--------|
| **Date** | 2026-08-09 |
| **OpenProject** | WP #148 (documentation/UAT; OP not updated in this pass) |
| **Branch** | `odoo-19-legacy` |
| **Odoo** | 19.0+e-20251019 |
| **DB** | `trgcc` |
| **Host** | `edafa_gcc` · tunnel `127.0.0.1:18069` → `:8069` |
| **Modules** | `legacy_mixed_system` 19.0.1.0.0 · `legacy_mixed_classic` 19.0.1.0.0 |
| **Mode** | Read-only (no create/edit/confirm/post/delete/save) |
| **Verdict** | **PARTIAL** |

## Verdict rationale

All three Classic screens **open, render, and show expected controls** with no access/OWL failures.  
**PARTIAL** (not full PASS) because `trgcc` has **no Legacy master data** (0 employees, 0 projects, 0 day works) — viewing existing business records and navigation across real dates could not be proven.

## Environment proof

- Apps home shows **Legacy Payroll** alongside standard apps; company label **GCC**.
- Screenshot: [../legacy_mixed_system/docs/screenshots/odoo/classic/00_trgcc_home_apps.png](../legacy_mixed_system/docs/screenshots/odoo/classic/00_trgcc_home_apps.png)

## Screen results

| Screen | Status | Action URL used | Resolved URL | Screenshot |
|--------|--------|-----------------|--------------|------------|
| Day Works Classic | **PASS** (empty data) | `/odoo/action-legacy_mixed_classic.action_dayworks_classic` | `/odoo/action-968` | [01_dayworks_classic.png](../legacy_mixed_system/docs/screenshots/odoo/classic/01_dayworks_classic.png) |
| Cards Reports Classic | **PASS** (empty data) | `/odoo/action-legacy_mixed_classic.action_cards_reports_classic` | `/odoo/action-969` | [02_cards_reports_classic.png](../legacy_mixed_system/docs/screenshots/odoo/classic/02_cards_reports_classic.png) |
| Groups Accounts Classic | **PASS** (empty data) | `/odoo/action-legacy_mixed_classic.action_groups_accounts_classic` | `/odoo/action-970` | [03_groups_accounts_classic.png](../legacy_mixed_system/docs/screenshots/odoo/classic/03_groups_accounts_classic.png) |

### Checks performed (each screen)

- [x] Menu / direct action opens  
- [x] Page renders Classic teal OWL UI  
- [x] Navigation / toolbar controls present  
- [x] No access error  
- [x] No OWL/pageerror in automation  
- [ ] Existing business records viewed — **N/A (empty DB)**  

## Errors found

None blocking. Notes:

1. **Empty training data** on `trgcc` for Legacy models.  
2. Groups Accounts write buttons (**Load Lines**, **Post**, **Save**, …) stay disabled until a document is loaded — expected.  
3. Odoo 19 redirects XMLID action URLs to numeric `/odoo/action-<id>` — documented as normal.

## Documentation follow-up (this commit)

- Root README: Odoo 19 / `trgcc` first; Windows Odoo 18 moved to historical section  
- Classic + system user guides updated  
- Screenshots added under `legacy_mixed_system/docs/screenshots/odoo/classic/`  

## Recommendation for WP #148

**Documented + smoke-UAT proven** for Classic UI availability on Odoo 19 / `trgcc`.  
Still needs a **data-backed UAT** (seed or migrate master data + sample day works) before calling business workflows fully proven. No development defect found in this read-only pass.
