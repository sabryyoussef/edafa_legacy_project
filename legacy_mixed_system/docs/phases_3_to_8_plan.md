# Phases 3–8 Implementation Plan

**Prerequisite:** Phase 1 signed off, Phase 2 masters + dayworks imported on staging.

## Phase 3 — Reports hub

| Item | Legacy | Odoo target |
|------|--------|-------------|
| Projects Analysis | `RepDayW.frm`, OTHREPS.MDB | Wizard + PDF |
| Posted reports | `Rep_post.mdb` | `legacy.report.*` models |
| Print parity | Menu-driven | Extend `legacy_report_*` |

**Files to add:** `models/legacy_report_*.py`, `wizard/`, `reports/`

## Phase 4 — Accounts

| Item | Legacy | Odoo target |
|------|--------|-------------|
| Accounts.mdb | Payroll periods, structures | `legacy.account.*` |
| Period boundary | `qryLastPeriod` | Computed fields + constraints |

**Stop gate:** Map `Accounts.mdb` schema export → model_mapping.md

## Phase 5 — Cards (RepCards)

| Item | Legacy | Odoo target |
|------|--------|-------------|
| `Mixed.exe RepCards` | Card listing / print | Menu + reports |
| printcards.mdb | Reference data | Import script |

## Phase 6 — Groups Accounts (GroupsAcc)

| Item | Legacy | Odoo target |
|------|--------|-------------|
| Group posting | GroupsAcc mode | `legacy.group.account.*` |
| Link to Accounts periods | Validation on post |

## Phase 7 — AutoCheck

| Item | Legacy | Odoo target |
|------|--------|-------------|
| AutoCheck mode | Rule engine | `legacy.autocheck.rule` |
| Validation UI | Errors list | Wizard + chatter |

## Phase 8 — Full parity

- Non-daywork (`nondaywk.mdb`)
- User/coloring from Reports.mdb
- End-to-end payroll hub sign-off

## Module structure (target)

```
legacy_mixed_system/
├── models/
│   ├── legacy_account_*.py      # Phase 4
│   ├── legacy_card_*.py         # Phase 5
│   ├── legacy_group_account.py  # Phase 6
│   └── legacy_autocheck.py      # Phase 7
├── wizard/
└── reports/
```

Each phase: code → tests → UAT → stakeholder sign-off before next.

---

## Implementation status (2026-05-19)

| Phase | Status | Module areas |
|-------|--------|----------------|
| 3 | **Implemented** | `legacy.report.projects.wizard`, `legacy.report.posted`, Projects Analysis PDF |
| 4 | **Implemented** | `legacy.account.period`, `legacy.account.entry`, Accounts menus |
| 5 | **Implemented** | `legacy.card.batch`, `legacy.card.line`, Cards PDF |
| 6 | **Implemented** | `legacy.group.account`, load from dayworks, post |
| 7 | **Implemented** | `legacy.autocheck.rule/run/result`, GoAll run |
| 8 | **Implemented** | `legacy.payroll.hub`, `legacy.nondaywork`, full menu tree |

**Version:** `18.0.2.0.0` — upgrade module on `edafa_legacy` DB.

**Tests:** `--test-tags=legacy_daywork,legacy_phases`

**Note:** Full legacy parity for 90+ Rep*.frm reports and live Accounts.mdb schema mapping remains future enhancement; core workflows per phase are in Odoo.
