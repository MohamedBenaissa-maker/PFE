{
    'name': 'Registre de Production Cimenterie',
    'version': '11.0.1.0.0',
    'summary': 'Gestion numérique des registres de poste pour cimenterie',
    'description': """
        Module de gestion des registres de production pour cimenterie.

        - Suivi des postes (matin, après-midi, nuit)
        - Gestion des événements machines (arrêts, démarrages, incidents)
        - Saisie production et stocks par silo
        - Calcul OEE, MTBF, MTTR par équipement
        - Génération automatique de rapports PDF journaliers
        - Tableau de bord KPI temps réel
        - Planification des rotations de groupes
    """,
    'author': 'PFE Data Engineering',
    'category': 'Manufacturing',
    'depends': ['base', 'mail', 'mrp', 'stock', 'hr', 'board'],
    'data': [
        'security/cement_security.xml',
        'security/ir.model.access.csv',
        'data/cement_lines_data.xml',
        'data/cement_incident_types_data.xml',
        'data/cement_shift_schedule_data.xml',
        'data/cement_kpi_data.xml',
        'views/cement_config_views.xml',
        'views/cement_notebook_type_views.xml',
        'views/cement_shift_views.xml',
        'views/cement_register_views.xml',
        'views/cement_event_views.xml',
        'views/cement_production_views.xml',
        'views/cement_daily_report_views.xml',
        'views/cement_analytics_views.xml',
        'views/cement_kpi_dashboard_views.xml',
        'views/cement_kpi_hour_views.xml',
        'views/cement_assets.xml',
        'wizard/report_daily_wizard_view.xml',
        'wizard/shift_rotation_wizard_view.xml',
        'views/cement_menu.xml',
        'report/cement_register_report.xml',
        'report/cement_register_report_template.xml',
        'report/cement_daily_report.xml',
        'report/cement_daily_report_template.xml',
    ],
    'qweb': [
        'static/src/xml/cement_dashboard.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
