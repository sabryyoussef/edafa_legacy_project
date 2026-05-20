{
    "name": "Legacy Mixed System",
    "version": "18.0.2.0.0",
    "category": "Human Resources",
    "summary": "Odoo replacement for Mixed.exe (Gulf Enterprises payroll)",
    "description": """
        Phase 1: Day Works
        Phase 3: Reports hub (Projects Analysis, posted log)
        Phase 4: Accounts hub (periods, entries)
        Phase 5: Cards reports
        Phase 6: Groups accounts
        Phase 7: AutoCheck
        Phase 8: Payroll hub, non-dayworks
    """,
    "author": "Gulf Enterprises Company",
    "license": "LGPL-3",
    "depends": ["base"],
    "data": [
        "security/legacy_security.xml",
        "security/ir.model.access.csv",
        "data/sequence.xml",
        "data/legacy_sequences.xml",
        "data/legacy_autocheck_rules.xml",
        "views/legacy_employee_views.xml",
        "views/legacy_project_views.xml",
        "views/legacy_work_group_views.xml",
        "views/legacy_daywork_views.xml",
        "views/legacy_report_wizard_views.xml",
        "views/legacy_report_posted_views.xml",
        "views/legacy_account_views.xml",
        "views/legacy_card_views.xml",
        "views/legacy_group_account_views.xml",
        "views/legacy_autocheck_views.xml",
        "views/legacy_nondaywork_views.xml",
        "views/legacy_hub_views.xml",
        "reports/legacy_report_templates.xml",
        "reports/legacy_report_full_templates.xml",
        "reports/legacy_report_projects_templates.xml",
        "reports/legacy_report_card_templates.xml",
        "reports/legacy_report_actions.xml",
        "views/legacy_menus.xml",
    ],
    "application": True,
    "installable": True,
}
