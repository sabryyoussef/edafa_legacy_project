# Gulf Legacy Payroll — Client Demo (WP #148)

Standalone web page for presenting the Legacy Payroll / Classic UI demo to the Gulf client.

## Open locally

```bash
# From this folder:
xdg-open index.html
# or open index.html in any modern browser (Chrome, Firefox, Edge)
```

No build step. No server required. Assets are local under `assets/`.

Optional local preview server:

```bash
python3 -m http.server 8765 --directory .
# then visit http://127.0.0.1:8765/
```

## Page path

`docs/client_demo/wp148/index.html`

## Source materials

| Item | Location |
|------|----------|
| Demo UAT write-up | `docs/WP148_CLASSIC_DEMO_UAT_TRGCC.md` |
| Demo registry / cleanup IDs | `docs/WP148_DEMO_REGISTRY_TRGCC.json` |
| Original screenshot set | `legacy_mixed_system/docs/screenshots/odoo/classic/demo/` |
| Copied page assets | `docs/client_demo/wp148/assets/` |

## Screenshots used on the page

- `00_demo_master_data.png`
- `01_dayworks_demo.png`
- `02_dayworks_saved_proof.png`
- `03_cards_demo.png`
- `04b_cards_standard_batch.png`
- `05_groups_accounts_demo.png`
- `06b_groups_standard_form.png`

## How to update later

1. Re-run or refresh the training demo on `trgcc` if data/screens change.
2. Copy updated PNGs into both:
   - `legacy_mixed_system/docs/screenshots/odoo/classic/demo/`
   - `docs/client_demo/wp148/assets/`
3. Adjust copy in `index.html` if hours/story change.
4. Open `index.html` and click each image (lightbox) to confirm loads.
5. Commit on branch `odoo-19-legacy`.

## Browser proof captures

Optional local proof images (generated during QA) live in `proof/`:

- `homepage_preview.jpg` — desktop hero viewport
- `homepage_mobile_preview.jpg` — mobile viewport
- `lightbox_open.jpg` — screenshot lightbox
- `status_block.jpg` — final READY status block

## Notes

- Client-facing: no credentials, IPs, SSH, or production DB names.
- Training environment may be mentioned as **trgcc**.
- Do not point this demo at production data.
