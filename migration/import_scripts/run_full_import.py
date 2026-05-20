"""Run full migration import — invoked from Odoo shell stdin."""
exec(open(r"D:/odoo/odoo18/projects/edafa_legacy_project/migration/import_scripts/import_dayworks.py", encoding="utf-8").read())
import_all(env)
exec(open(r"D:/odoo/odoo18/projects/edafa_legacy_project/migration/import_scripts/validate_migration.py", encoding="utf-8").read())
validate_migration(env)
