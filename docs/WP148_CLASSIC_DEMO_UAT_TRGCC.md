# WP #148 — Classic UI demo-data UAT (`trgcc`)

| Item | Value |
|------|--------|
| **Date** | 2026-08-09 / 2026-08-10 |
| **DB** | `trgcc` only (not `entgcc`) |
| **Branch** | `odoo-19-legacy` |
| **Odoo** | 19.0+e-20251019 |
| **Modules** | `legacy_mixed_system` · `legacy_mixed_classic` |
| **Overall verdict** | **PARTIAL** |
| **Client-demo readiness** | **READY** (with noted UI caveats) |

Machine registry of created IDs: [WP148_DEMO_REGISTRY_TRGCC.json](WP148_DEMO_REGISTRY_TRGCC.json).

---

## Client story (non-technical)

**Gulf Enterprises — August 2026 demo week**

1. **Ahmed Hassan** works on **Project Alpha** and **Project Beta**  
   - 5 Aug: 6h Alpha + 2h Beta + 1h overtime Alpha (**9h**)  
   - 6 Aug: 8h Alpha  
   - Month total for Ahmed: **17h**
2. **Fatima** works 8h Alpha (5 Aug). **Omar** works 4h Alpha + 4h Beta (5 Aug). **Sara** (Crew Beta) works 5h Beta + 2h OT (6 Aug).
3. **Day Works** records each calendar day.
4. **Cards Reports** summarizes each employee’s hours for August (`Go All`).
5. **Groups Accounts** loads Crew Alpha lines from those Day Works (**33h** total; Sara stays in Crew Beta).

---

## Demo data created (`DEMO-WP148-` prefix)

| Type | Codes / names |
|------|----------------|
| Employees | `DEMO-WP148-E01` Ahmed Hassan · `E02` Fatima Ali · `E03` Omar Nasser · `E04` Sara Khalid |
| Projects | `DEMO-WP148-P1` Alpha · `P2` Beta · `P3` Gamma (spare); `status_code=7` |
| Groups | `DEMO-WP148-G1` Site Crew Alpha · `G2` Site Crew Beta |
| Period | `DEMO-WP148-2026-08` (2026-08-01 … 2026-08-31), current |
| Day works | `DW000001` 2026-08-05 · `DW000002` 2026-08-06 (both **confirmed**) |
| Card batch | `CB00001` Aug 2026 · state **generated** · 4 lines |
| Group account | `GA00001` group G1 · state **draft** · 4 lines · **not posted** |

No pre-existing Legacy records were present; nothing outside this prefix was modified.

---

## Calculation proof (expected vs actual)

| Check | Expected | Actual | Source |
|-------|----------|--------|--------|
| Ahmed 5 Aug hours | 9 | 9 | daywork line / Classic + standard form |
| Ahmed 6 Aug hours | 8 | 8 | daywork line |
| Ahmed month (Cards) | 17 | **17.00** | `legacy.card.line` + standard Cards form |
| Fatima / Omar / Sara | 8 / 8 / 7 | 8 / 8 / 7 | card lines |
| Group G1 hours | 33 | **33.00** | `legacy.group.account.total_hours` |
| Group G1 line count | 4 | 4 | excludes Sara (G2) |

Amounts (`total_amount`) are **0.00** because demo day-work lines did not set monetary `amount` — hours are the proof metric.

---

## Persistence proof

Created/verified via Odoo shell on **`trgcc`** using Classic Python APIs:

- `legacy.daywork.save_daywork_classic` → records + lines  
- `action_confirm` → Cards/Groups eligibility  
- `legacy.card.batch.classic_cards_go_all` → generated lines  
- `legacy.group.account.save_group_account_classic` + `load_group_account_lines_classic`  
- Reload: `get_daywork_by_date`, standard form `web_read`, DB counts  

Posting was **not** executed (irreversible lock on training GA without unpost).

---

## Screen results + screenshots

Folder: [`legacy_mixed_system/docs/screenshots/odoo/classic/demo/`](../legacy_mixed_system/docs/screenshots/odoo/classic/demo/)

| # | File | Result |
|---|------|--------|
| 00 | [00_demo_master_data.png](../legacy_mixed_system/docs/screenshots/odoo/classic/demo/00_demo_master_data.png) | 4 DEMO employees listed |
| 01 | [01_dayworks_demo.png](../legacy_mixed_system/docs/screenshots/odoo/classic/demo/01_dayworks_demo.png) | Classic Day Works populated (after JS fix) |
| 02 | [02_dayworks_saved_proof.png](../legacy_mixed_system/docs/screenshots/odoo/classic/demo/02_dayworks_saved_proof.png) | Standard form DW000001 lines/hours |
| 03 | [03_cards_demo.png](../legacy_mixed_system/docs/screenshots/odoo/classic/demo/03_cards_demo.png) | Classic Cards batch Aug / generated |
| 04 | [04_cards_result_proof.png](../legacy_mixed_system/docs/screenshots/odoo/classic/demo/04_cards_result_proof.png) | Classic after Go All |
| 04b | [04b_cards_standard_batch.png](../legacy_mixed_system/docs/screenshots/odoo/classic/demo/04b_cards_standard_batch.png) | **Best client proof** — 4 employees + Ahmed 17h |
| 05 | [05_groups_accounts_demo.png](../legacy_mixed_system/docs/screenshots/odoo/classic/demo/05_groups_accounts_demo.png) | Classic GA header + period |
| 06 | [06_groups_loaded_proof.png](../legacy_mixed_system/docs/screenshots/odoo/classic/demo/06_groups_loaded_proof.png) | Classic 4 lines loaded |
| 06b | [06b_groups_standard_form.png](../legacy_mixed_system/docs/screenshots/odoo/classic/demo/06b_groups_standard_form.png) | Standard GA total hours 33.00 |

---

## Defects found

### DEF-1 (fixed) — Classic navigation `call_kw` arity on Odoo 19

- **Symptom:** `TypeError: get_first_daywork() takes 1 positional argument but 2 were given` / empty Classic grids / “Odoo Server Error”.
- **Cause:** `loadRecord(method, ...args)` + callers passing `[]` nested args as `[[]]`.
- **Fix:** `loadRecord(method, args = [])` in:
  - `legacy_mixed_classic/static/src/legacy_screens/dayworks_screen.js`
  - `cards_report_screen.js`
  - `groups_accounts_screen.js`
- **Deployed** on Gulf `trgcc` assets; included in this commit.
- **Blocks demo?** Was blocking Classic browse; **fixed**.

### DEF-2 (minor / by design) — Cards Classic employee grid

Classic Cards is a **single-employee month** UI; batch totals after Go All are clearest on the **standard** Cards form (`04b`). Not a calculation bug.

### DEF-3 (minor / data) — Group line TOTAL column shows 0

Maps to `amount`, not hours. Hours appear in **QTY** / `total_hours=33`. Enter amounts on day-work lines if monetary totals are required for demos.

---

## Cleanup plan (later)

On **`trgcc` only**, remove DEMO records in reverse dependency order (see registry JSON):

1. `legacy.group.account` ids in registry (draft only)  
2. `legacy.card.batch` Aug 2026 demo batch  
3. Reset day works to draft then unlink `DW000001` / `DW000002`  
4. Unlink DEMO employees / projects / groups / period `DEMO-WP148-*`  

Do **not** run cleanup against `entgcc`.

---

## WP #148 recommendation

Enough evidence to treat WP #148 as **demo-proven for training DB** and **documented**, including a real Odoo 19 Classic navigation fix.  
Keep WP open or add a follow-up if the client needs: (a) monetary amounts in the story, (b) PDF print samples, (c) Classic Cards employee-month walkthrough video. OpenProject not updated in this pass.
