# -*- coding: utf-8 -*-
{
    'name': 'SAMA MAIRIE - Services Techniques',
    'version': '18.0.1.0.0',
    'category': 'Public Administration/Municipal Services',
    'summary': 'Gestion complète des services techniques municipaux sénégalais',
    'description': """
        Module complet pour la gestion des services techniques municipaux au Sénégal.
        
        Fonctionnalités principales:
        • Gestion voirie et éclairage public
        • Maintenance des infrastructures municipales
        • Gestion des déchets et collecte
        • Entretien des espaces verts
        • Signalisation urbaine
        • Interventions d'urgence
        • Interface mobile pour équipes terrain
        • Tableaux de bord temps réel
        • Intégration SIG et géolocalisation
        
        Spécialement adapté au contexte sénégalais avec:
        • Adaptation aux conditions climatiques
        • Intégration réglementation locale
        • Workflows municipaux spécialisés
        • Support multilingue français/wolof
        
        Intégration parfaite avec l'écosystème SAMA MAIRIE:
        • Synchronisation avec mairie_citoyen pour signalements
        • Intégration budgétaire avec mairie_fiscalite
        • Gestion équipes avec mairie_ressources_humaines_plus
        
        Innovations techniques:
        • Géolocalisation intelligente des interventions
        • Planification automatique optimisée
        • Maintenance prédictive basée sur l'IA
        • Interface mobile avec mode hors-ligne
        • Calculs automatiques des coûts
        • Notifications multi-canal
        • Rapports automatisés
        
        Conformité réglementaire:
        • Code des collectivités locales sénégalais
        • Normes techniques nationales
        • Standards de sécurité publique
        • Réglementation environnementale
    """,
    'author': 'SAMA Solutions',
    'website': 'https://sama-solutions.sn',
    'license': 'LGPL-3',
    'depends': [
        # Modules Odoo de base (CE Compatible)
        'base',
        'web',
        'mail',
        'portal',
        
        # Modules Odoo étendus (CE Compatible)
        'project',
        'maintenance',
        'fleet',
        'hr',
        'hr_attendance',
        'stock',
        # 'account',  # Commenté pour compatibilité CE
        
        # Modules SAMA MAIRIE (Optionnels)
        # 'mairie_citoyen',
        # 'mairie_fiscalite', 
        # 'mairie_ressources_humaines_plus',
    ],
    'data': [
        # Sécurité (ordre important)
        'security/st_security_groups.xml',
        'security/st_security_rules.xml',
        'security/ir.model.access.csv',
        
        # Données de base
        'data/st_sequences.xml',
        'data/st_data_senegal.xml',
        'data/st_types_interventions.xml',
        'data/st_equipements_municipaux.xml',
        'data/st_zones_collecte.xml',
        'data/st_email_templates.xml',
        'data/st_cron_jobs.xml',
        
        # Vues principales (Jour 4 - Interfaces et Vues)
        'views/st_menus.xml',
        'views/st_intervention_views.xml',
        'views/st_infrastructure_views.xml',
        'views/st_dashboard_views.xml',
        
        # Vues Performance et Analytics (Jour 5)
        'views/st_performance_views.xml',
        
        # Interface mobile
        'views/st_mobile_views.xml',
        
        # Wizards
        'wizard/st_intervention_wizard_views.xml',
        'wizard/st_import_export_views.xml',
        
        # Rapports
        'report/st_intervention_report.xml',
        'report/st_performance_report.xml',
    ],
    'demo': [
        'demo/st_demo_data.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'mairie_services_techniques/static/src/css/st_backend.css',
            'mairie_services_techniques/static/src/js/st_dashboard.js',
            'mairie_services_techniques/static/src/js/st_map_widget.js',
            'mairie_services_techniques/static/src/js/st_mobile_sync.js',
        ],
        'web.assets_frontend': [
            'mairie_services_techniques/static/src/css/st_frontend.css',
            'mairie_services_techniques/static/src/js/st_mobile_app.js',
        ],
        'web.assets_qweb': [
            'mairie_services_techniques/static/src/xml/st_templates.xml',
        ],
    },
    'external_dependencies': {
        'python': ['geopy', 'shapely'],
    },
    'installable': True,
    'auto_install': False,
    'application': True,
    'sequence': 10,
    'post_init_hook': 'post_init_hook',
    'uninstall_hook': 'uninstall_hook',
    'images': ['static/description/banner.png'],
    'price': 0,
    'currency': 'EUR',
    'support': 'support@sama-solutions.sn',
    'maintainer': 'SAMA Solutions',
}