# Legacy MDB Schema (Mixed.exe / Company1)

**Status:** Partial — inferred from VB6 source (`DAYSWORK.FRM`, `MIXED.BAS`). Full column types pending offline MDB export.

**Safety:** Do not attach or copy `Dayworks.mdb` while `Mixed.exe` is running (`.ldb` lock files present).

## Database connections (from `MIXED.BAS`)

| File | Password | Role |
|------|----------|------|
| `C:\Company1\Dayworks.mdb` | `1.1` | Dayworks operations |
| `C:\Company1\Accounts.mdb` | `1.1` | Accounts / payroll periods |
| `C:\Company1\Reports.mdb` | `1.1` | Users, coloring, report config |
| `C:\Company1\OTHREPS.MDB` | `1.1` | Report WHERE clauses (`qryWhere_*`) |
| `C:\Company1\BALANCE.MDB` | — | Balance (not opened in Mixed startup) |

## Dayworks.mdb — confirmed objects (VB6)

### Table: `DAYWORK` (header, one row per calendar day)

| Column | VB evidence | Notes |
|--------|-------------|-------|
| `TheDate` | `rs!TheDate` | Primary navigation key |
| `Status` | `rs!Status` | Boolean → UI "ON"/"OFF" |
| `Hours` | `rs!Hours` | Header total hours |
| `note` | `rs!note` | Free text |

**Query used:** `SELECT * FROM DAYWORK order by thedate`

### Table: `DayWork_List` (detail lines for a date)

| Column | VB evidence |
|--------|-------------|
| `TheDate` | `rs1!TheDate` |
| `IDEmp` | Employee ID |
| `IDGroup` | Group ID |
| `IDPro1`, `NamePro1`, `HourPro1`, `FPro1` | Project 1 |
| `IDPro2`, `NamePro2`, `HourPro2`, `FPro2` | Project 2 |
| `IDProOV`, `NameProOV`, `HourProOV`, `FProOV` | Overtime project |
| `IDProW`, `NameProW`, `AMOUNT` | Special "W" row |
| `ToGrpPro1`, `ToGrpPro2`, `ToGrpPro3` | Group transfer flags |

**Queries:**

- `DayWork_List` (dynaset for save)
- `select * from qryDayWork_List where TheDate = dateserial(y,m,d)`
- `delete from DayWork_List where TheDate = dateserial(...)`

### Table: `EMPLOYEES`

| Column | VB evidence |
|--------|-------------|
| `ID` | Primary key string |
| `shortname` | Display name |
| `STATUS` | Active flag checked on save |

### Table: `projects`

| Column | VB evidence |
|--------|-------------|
| `ID` | Project code |
| `shortname` | Display |
| `status` | Filter `status=7` for active list |

### Table: `groups`

| Column | VB evidence |
|--------|-------------|
| `ID` | Group code |
| `shortname` | Display |
| `enddate` | Filter `enddate is null` for active |

### Other Dayworks objects (names only)

- `coloring` — UI colors
- `qryDWlastHours`, `qryDWemp`, `qryDWgrp` — load helpers

## Accounts.mdb

Opened by Accounts module (`ACCOUNTS.BAS`). Referenced from Dayworks:

- `qryLastPeriod` — payroll period boundary

*Full table list: PENDING offline schema export.*

## Reports.mdb

- `USER` — `TheUser` global from `rs!User`
- `coloring` — shared UI theme

## OTHREPS.MDB / Rep_post.mdb

Used by `RepDayW.frm` (Projects Analysis Reports):

- `qryWhere_Emps`, `qryWhere_Grps`, `qryWhere_pros`
- `RepDateWhere`, `coloring`

## File inventory (guest, 2026-05-19)

See `bridge/collected/LEGACY_EVIDENCE/mdb_sizes.txt`.

## Next step for full schema

1. Stop `Mixed.exe` on VM.
2. Copy `Dayworks.mdb` to `bridge/exports/offline/`.
3. Run Access schema export or `mdb-schema` → append typed columns here.
