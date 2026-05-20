# Migration Plan — Access MDB → Odoo 18

**Environment:** Staging only. Never import to production without sign-off.

---

## Phase A — Read-only extraction

| Step | Action |
|------|--------|
| A1 | Stop `Mixed.exe` on VM (no `.ldb` locks) |
| A2 | Copy `C:\Company1\Dayworks.mdb` → `migration/raw_csv/source/` |
| A3 | Export tables (Access, mdb-tools, or Python pyodbc): `DAYWORK`, `DayWork_List`, `EMPLOYEES`, `projects`, `groups` |
| A4 | SHA256 hash each export file |
| A5 | Document row counts in `migration/validation_report.md` |

**Password:** `;PWD=1.1`

---

## Phase B — CSV cleaning

Output: `migration/cleaned_csv/`

| File | Transforms |
|------|------------|
| daywork.csv | Parse TheDate → ISO date; Status → 1/0 |
| daywork_line.csv | Map IDEmp → employee code; null HourPro → 0 or empty |
| employees.csv | Trim codes; map STATUS |
| projects.csv | Set status_code; active if status=7 |
| groups.csv | end_date; active if enddate empty |

---

## Phase C — Import order

1. `legacy.employee`  
2. `legacy.project`  
3. `legacy.work.group`  
4. `legacy.daywork` (header only)  
5. `legacy.daywork.line` (via ORM script with daywork_id lookup by work_date)

---

## Phase D — Odoo import methods

| Method | Use |
|--------|-----|
| Base import (UI) | Small samples / UAT |
| `migration/import_scripts/import_dayworks.py` | Batch staging (to create) |
| Server action | One-off fixes |

**Line linking:** For each `DayWork_List` row, find `legacy.daywork` where `work_date = TheDate`.

---

## Phase E — Validation

| Check | Legacy | Odoo |
|-------|--------|------|
| DAYWORK count | COUNT(*) | search_count on legacy.daywork |
| DayWork_List count | COUNT(*) | search_count on legacy.daywork.line |
| Distinct dates | COUNT(DISTINCT TheDate) | read_group |
| Sample date 2005-05-17 | Manual grid | Open form + compare PDF |

---

## Phase F — Rollback

- Staging DB restore snapshot before import  
- Or unlink all records with `legacy_migrated=True` flag (add in Phase 1)

---

## Files (repo)

```
migration/
├── raw_csv/
├── cleaned_csv/
├── import_scripts/
│   └── README.md
└── validation_report.md

docs/legacy_mixed_system/migration/
└── csv_column_mapping.md          # to add in Phase 1
```

---

## Stop gate

- [ ] Row counts match within 0% (or documented exceptions for `X` rows)  
- [ ] 10 sample dates manually compared  
- [ ] Report PDF matches legacy Print for same date  
