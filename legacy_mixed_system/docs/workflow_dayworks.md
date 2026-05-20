# Workflow — Day Works (Legacy vs Odoo)

---

## Legacy workflow

```mermaid
stateDiagram-v2
    [*] --> OpenDate: Open form / navigate
    OpenDate --> Editing: F1 Add / F2 Edit
    Editing --> Saved: F8 Save
    Saved --> Editing: F2 Edit
    Saved --> Printed: Menu Print
    OpenDate --> [*]: F12 Quit
```

| Step | User | System |
|------|------|--------|
| 1 | Open `Mixed.exe DayWorks` | Load DAYWORK + qryDayWork_List |
| 2 | F3–F6 / F11 | Change date |
| 3 | Edit grid | In-memory rows |
| 4 | F8 Save | UPDATE DAYWORK; DELETE+INSERT DayWork_List |
| 5 | Print | Printer: ID, Name, S |
| 6 | Print All | Printer: full columns |

**No explicit “confirmed” state in legacy** — save is immediate to MDB.

---

## Odoo workflow (target)

```mermaid
stateDiagram-v2
    [*] --> draft
    draft --> confirmed: Confirm
    confirmed --> printed: Print PDF
    confirmed --> draft: Reset to Draft
    printed --> draft: Reset to Draft
    draft --> cancelled: Cancel
    confirmed --> cancelled: Cancel
    cancelled --> draft: Reset to Draft
```

| State | Editable | Actions |
|-------|----------|---------|
| draft | Yes | Confirm, Cancel |
| confirmed | No (unless reset) | Print, Reset to Draft, Cancel |
| printed | No | Reset to Draft |
| cancelled | No | Reset to Draft |

---

## Button mapping

| Legacy | Odoo |
|--------|------|
| F8 Save | Save (standard) + Confirm to lock |
| F8 implicit persist | Confirm validates and locks |
| Menu Print | Print → PDF + state=printed |
| F9 Cancel | Cancel (state) / Discard changes (UI) |
| — | Reset to Draft |

---

## Validation on Confirm (Phase 1 to add)

1. `work_date` required  
2. At least zero lines allowed (legacy allows empty grid?) — verify with stakeholder  
3. Each line: `employee_id` required  
4. If `project_1_id`: `project_1_hours` >= 0  
5. Sum hours optional check vs header `hours`  
6. Active employee/project/group only  

---

## Screenshot validation

| Step | Legacy screenshot | Odoo screenshot (UAT) |
|------|-------------------|------------------------|
| Open | 02_dayworks_form.png | `odoo/02_dayworks_form.png` TBD |
| Print | 04 / printer | `odoo/04_report_preview.png` TBD |
