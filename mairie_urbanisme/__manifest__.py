# -*- coding: utf-8 -*-
{
    'name': 'SAMA MAIRIE - Urbanisme',
    'version': '18.0.1.0.0',
    'category': 'Public Administration',
    'summary': 'Gestion de l\'urbanisme municipal pour le Sénégal',
    'description': """
        Module de gestion complète de l'urbanisme municipal conforme 
        à la réglementation sénégalaise.
        
        Fonctionnalités principales:
        ===========================
        * Gestion des dossiers d'urbanisme
        * Autorisations et permis de construire
        * Certificats d'urbanisme (CUI/CUO)
        * Contrôles et inspections de chantier
        * Tableaux de bord et reporting
        * Workflow de validation hiérarchique
        * Conformité réglementaire sénégalaise
        
        Interface moderne:
        ==================
        * Vues Kanban pour le suivi des dossiers
        * Dashboard avec métriques en temps réel
        * Graphiques d'analyse et de performance
        * Édition en masse et filtres avancés
        
        Conformité technique:
        ====================
        * Compatible Odoo 18 Community Edition
        * Intégration avec le module mairie_citoyen
        * Respect des délais réglementaires
        * Notifications automatiques
        * Archivage numérique sécurisé
    """,
    'author': 'SAMA Solutions',
    'website': 'https://sama-solutions.com',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'mail',
        'contacts',
        'portal',
        'website',
        'mairie_citoyen',  # Dépendance vers le socle SAMA MAIRIE
    ],
    'data': [
        # Sécurité
        'security/urbanisme_groups.xml',
        'security/ir.model.access.csv',
        
        # Données de base
        'data/urbanisme_sequence.xml',
        'data/urbanisme_data.xml',
        'data/mail_templates.xml',
        
        # Vues
        'views/urbanisme_menus.xml',
        'views/urbanisme_dossier_views.xml',
        'views/urbanisme_autorisation_views.xml',
        'views/urbanisme_inspection_views.xml',
        'views/urbanisme_dashboard.xml',
        
        # Rapports
        'views/urbanisme_reports.xml',
    ],
    'demo': [
        'demo/urbanisme_demo.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'mairie_urbanisme/static/src/js/urbanisme_dashboard.js',
            'mairie_urbanisme/static/src/css/urbanisme_style.css',
        ],
    },
    'images': ['static/description/banner.png'],
    'installable': True,
    'auto_install': False,
    'application': True,
    'sequence': 10,
}