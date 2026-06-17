{
    "name": "Legacy Mixed Classic UI",
    "version": "19.0.1.0.0",
    "category": "Human Resources",
    "summary": "VB6-style classic OWL screens for Legacy Mixed Payroll",
    "author": "Gulf Enterprises Company",
    "depends": ["legacy_mixed_system", "web"],
    "data": [
        "views/legacy_classic_actions.xml",
        "views/legacy_classic_menus.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "legacy_mixed_classic/static/src/scss/legacy_mixed.scss",
            "legacy_mixed_classic/static/src/legacy_screens/dayworks_screen.xml",
            "legacy_mixed_classic/static/src/legacy_screens/dayworks_screen.js",
            "legacy_mixed_classic/static/src/legacy_screens/cards_report_screen.xml",
            "legacy_mixed_classic/static/src/legacy_screens/cards_report_screen.js",
            "legacy_mixed_classic/static/src/legacy_screens/groups_accounts_screen.xml",
            "legacy_mixed_classic/static/src/legacy_screens/groups_accounts_screen.js",
        ],
    },
    "license": "LGPL-3",
    "installable": True,
    "application": False,
}
