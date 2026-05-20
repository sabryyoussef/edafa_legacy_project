# Workflow 01: Dayworks — Create / Search / Print

**Scope:** First Odoo implementation pass only.

## Legacy steps

| Step | Action | Evidence |
|------|--------|----------|
| 1 | Launch `Mixed.exe` or `Mixed.exe DayWorks` | `MIXED.BAS` |
| 2 | Open **Day Works** form (`frmDayWorks`) | `DAYSWORK.FRM` Caption="Day Works" |
| 3 | Navigate date (First/Prev/Next/Last or Search F11) | `DAYWORK` recordset |
| 4 | **Add F1** / edit grid rows | `DayWork_List` save |
| 5 | **Save F8** | `SaveControls` + `SaveLists` |
| 6 | **Print** menu | `mnuPrint_Click` — ID, Name, S columns |

## Odoo steps (target)

| Step | Action | Menu |
|------|--------|------|
| 1 | Install `legacy_mixed_system` | Apps |
| 2 | Legacy Mixed → Day Works → Day Work Records | |
| 3 | Create or open record by `work_date` | |
| 4 | Enter header + lines | |
| 5 | Confirm | `action_confirm` → state `confirmed` |
| 6 | Print Day Work List | Report wizard or form Print button → PDF |

## Validation matrix

| Legacy Step | Odoo Step | Screenshot | Result | Gap |
|-------------|-----------|------------|--------|-----|
| Open Day Works | Open daywork form | PENDING | PENDING | UI layout differs |
| Save day | Save record + lines | PENDING | PENDING | — |
| Print list | PDF report | PENDING | PENDING | Column set partial (3 cols vs full grid) |

## Screenshot placeholders

Save captures to:

- `docs/legacy/screenshots/02_dayworks_form.png`
- `docs/legacy/workflows/01_step_*.png`
- `docs/legacy/screenshots/04_report_preview.png`
