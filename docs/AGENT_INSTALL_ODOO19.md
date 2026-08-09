# Agent Handoff — Clone & Install Odoo 19 Legacy Modules

Use this document as the full prompt for another agent tasked with cloning and installing the legacy payroll modules on the test/training database.

---

## Task

Clone the **Odoo 19 legacy payroll modules** from GitHub and install them on the **test/training database** of the current Odoo 19 server.

**Do not** modify production data on `entgcc` unless explicitly asked.

---

## Repository (confirmed pushed)

| Item | Value |
|------|--------|
| **Repository** | https://github.com/sabryyoussef/edafa_legacy_project |
| **Branch** | `odoo-19-legacy` |
| **Branch URL** | https://github.com/sabryyoussef/edafa_legacy_project/tree/odoo-19-legacy |
| **Commit (Odoo 19 upgrade)** | `00096caf9c6fb69d63e1ca50952e95a5bd4586bd` |
| **Branch tip** | Follow `git log -1` on `odoo-19-legacy` (docs/UAT commits land after `00096ca`) |
| **PR to main (optional)** | https://github.com/sabryyoussef/edafa_legacy_project/pull/new/odoo-19-legacy |
| **README** | https://github.com/sabryyoussef/edafa_legacy_project/blob/odoo-19-legacy/README.md |
| **Classic UAT evidence** | [WP148_CLASSIC_UAT_TRGCC.md](WP148_CLASSIC_UAT_TRGCC.md) |

> **Important:** `main` is still Odoo 18. Use branch **`odoo-19-legacy`** only for Gulf Odoo 19 / `trgcc`.

---

## Target environment

| Item | Value |
|------|--------|
| **Odoo** | 19.0+e (Enterprise) |
| **Config** | `/etc/odoo/odoo.conf` |
| **URL** | http://127.0.0.1:8069 |
| **Test DB** | **`trgcc`** ← install here |
| **Production DB** | `entgcc` — do not touch |
| **Addons path must include** | `/opt/localaddons/edafa_legacy_project` |

Expected `addons_path` line in `/etc/odoo/odoo.conf`:

```ini
addons_path = /usr/lib/python3/dist-packages/odoo/addons,/opt/localaddons,/opt/localaddons/edafa_legacy_project
```

---

## Modules (install in this order)

| # | Module | Description | Version |
|---|--------|-------------|---------|
| 1 | `legacy_mixed_system` | Main payroll app (required first) | `19.0.1.0.0` |
| 2 | `legacy_mixed_classic` | VB6-style classic OWL UI (optional) | `19.0.1.0.0` |

Module paths on branch:

- https://github.com/sabryyoussef/edafa_legacy_project/tree/odoo-19-legacy/legacy_mixed_system
- https://github.com/sabryyoussef/edafa_legacy_project/tree/odoo-19-legacy/legacy_mixed_classic

---

## Step 1 — Clone branch `odoo-19-legacy`

```bash
cd /opt/localaddons

# Fresh clone
git clone -b odoo-19-legacy https://github.com/sabryyoussef/edafa_legacy_project.git edafa_legacy_project

# OR update existing clone
cd /opt/localaddons/edafa_legacy_project
git fetch origin
git checkout odoo-19-legacy
git pull origin odoo-19-legacy

# Verify branch tip
git log -1 --oneline
# Must be on odoo-19-legacy (Odoo 19). Tip moves as docs/fixes are pushed.

chown -R odoo:odoo /opt/localaddons/edafa_legacy_project
```

Confirm `/etc/odoo/odoo.conf` includes `/opt/localaddons/edafa_legacy_project` in `addons_path`.

---

## Step 2 — Install on test database `trgcc`

```bash
# 1) Core app (required first)
sudo -u odoo python3 /usr/bin/odoo \
  -c /etc/odoo/odoo.conf \
  -d trgcc \
  -i legacy_mixed_system \
  --stop-after-init

# 2) Classic UI (optional)
sudo -u odoo python3 /usr/bin/odoo \
  -c /etc/odoo/odoo.conf \
  -d trgcc \
  -i legacy_mixed_classic \
  --stop-after-init
```

If already installed, upgrade instead:

```bash
sudo -u odoo python3 /usr/bin/odoo \
  -c /etc/odoo/odoo.conf \
  -d trgcc \
  -u legacy_mixed_system,legacy_mixed_classic \
  --stop-after-init
```

Restart or reload Odoo after install so **legacy_mixed_classic** JS/CSS assets load.

---

## Step 3 — Verify installation

```bash
sudo -u odoo python3 /usr/bin/odoo shell -c /etc/odoo/odoo.conf -d trgcc --no-http <<'PY'
for name in ['legacy_mixed_system', 'legacy_mixed_classic']:
    m = env['ir.module.module'].search([('name', '=', name)], limit=1)
    print(name, m.state, m.latest_version)
for menu in env['ir.ui.menu'].search([('name', 'ilike', 'Legacy')], limit=5):
    print('Menu:', menu.complete_name)
PY
```

**Expected:**

- `legacy_mixed_system` → `installed`, `19.0.1.0.0`
- `legacy_mixed_classic` → `installed`, `19.0.1.0.0`
- Menu: **Legacy Payroll**

### UI check

1. Open http://127.0.0.1:8069
2. Select database **`trgcc`**
3. Open app **Legacy Payroll**
4. Confirm classic menus (Day Works Classic, Cards, Groups Accounts) if `legacy_mixed_classic` is installed

---

## Odoo 19 changes already in branch

Do **not** re-port from Odoo 18. Branch `odoo-19-legacy` already includes:

| Area | Change |
|------|--------|
| Manifests | Version `19.0.1.0.0` |
| Security | `res.groups.privilege` + `privilege_id` (replaces `category_id`) |
| Users | `group_ids` instead of `groups_id` |
| Models | `_sql_constraints` → `models.Constraint` |
| Views | Search `<group>` without `expand` / `string` |

**Modified files:**

- `legacy_mixed_system/__manifest__.py`
- `legacy_mixed_system/security/legacy_security.xml`
- `legacy_mixed_system/views/legacy_daywork_views.xml`
- `legacy_mixed_system/models/legacy_employee.py`
- `legacy_mixed_system/models/legacy_work_group.py`
- `legacy_mixed_system/models/legacy_project.py`
- `legacy_mixed_system/models/legacy_daywork.py`
- `legacy_mixed_system/models/legacy_account_period.py`
- `legacy_mixed_system/models/legacy_autocheck.py`
- `legacy_mixed_classic/__manifest__.py`

---

## Constraints

- Install only on **`trgcc`** (test/training).
- Do **not** install on **`entgcc`** unless explicitly requested.
- Do not change unrelated modules in `/opt/localaddons`.
- If install fails, fix Odoo 19 compatibility in the legacy repo only; do not patch core Odoo.

---

## Optional — run tests

```bash
sudo -u odoo python3 /usr/bin/odoo \
  -c /etc/odoo/odoo.conf \
  -d trgcc \
  --test-enable --stop-after-init \
  -u legacy_mixed_system,legacy_mixed_classic \
  --test-tags=legacy_daywork,legacy_classic
```

Migration scripts (if needed):

- https://github.com/sabryyoussef/edafa_legacy_project/tree/odoo-19-legacy/migration

---

## Deliverables

Report back with:

1. Clone path, branch, and commit hash used
2. Install command exit codes
3. Module states on `trgcc`
4. Confirmation that **Legacy Payroll** app appears in UI
5. Any errors and fixes applied
6. Git commit hash if additional changes were made

---

## Quick summary

Clone [edafa_legacy_project](https://github.com/sabryyoussef/edafa_legacy_project) branch **`odoo-19-legacy`**, install `legacy_mixed_system` then `legacy_mixed_classic` on database **`trgcc`**.
