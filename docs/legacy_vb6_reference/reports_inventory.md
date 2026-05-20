# Legacy Reports Inventory

**Status:** First workflow only (Dayworks screen print). PDF samples PENDING operator capture.

## First workflow report (IMPLEMENTED IN ODOO STUB)

| Legacy | Evidence | Odoo equivalent |
|--------|----------|-----------------|
| Day Works → Menu **Print** (`mnuPrint_Click`) | `DAYSWORK.FRM` lines 3486–3593 | `legacy.report.daywork.list` PDF |
| Day Works → **Print All** (`mnuPrintAll_Click`) | Extended grid print (projects/OT columns) | PENDING — phase 2 |

### Print (current day grid)

- **Trigger:** Day Works form, Records → Print (or menu Print)
- **Output:** Printer device, Courier New 10pt
- **Columns printed:** Grid col 0 = ID, col 1 = Name, col 2 = Status (`S`)
- **Header:** Date, Day name (placeholders in print routine)
- **Layout:** Boxed table with vertical rules

### Projects Analysis Reports (`frmRepDaywork` / `RepDayW.frm`)

- **Caption:** "Projects Analysis Reports"
- **Filters:** Start/end date, multi-select Employees, Groups, Projects, Flags
- **Order:** ID or Name
- **Data:** `dbOthRep` WHERE queries + `dbRepPost` (`Rep_post.mdb`)
- **Odoo:** `legacy.report.wizard` stub — not first workflow

## Reports module (VB6 inventory — not yet mapped)

Forms under `C:\Company1\source\` prefixed `Rep*`:

- `RepDayW.frm` — daywork analysis
- `RepWork.frm`, `RepWrkGp.frm`, `RepGena.frm`, `RepGenW.frm`
- `Rep_CaDa`, `Rep_CaPr`, `Rep_CarP`, `RE_CARDS`, `Re_payro`, etc.

*Per-report filters and grouping: PENDING screenshots and VB print code review.*

## Evidence gaps

| Item | Path | Status |
|------|------|--------|
| Report PDF samples | `docs/legacy/reports/*.pdf` | PENDING |
| Print preview screenshots | `docs/legacy/screenshots/04_report_preview.png` | PENDING |
| Report output comparison | `migration/validation_report.md` | PENDING |
