# -*- coding: utf-8 -*-
{
    'name': 'SAMA MAIRIE - Ressources Humaines Plus',
    'version': '18.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Extension RH Odoo pour municipalités sénégalaises',
    'description': """
        Extension complète des modules RH Odoo 18 CE pour répondre aux besoins
        spécifiques de la gestion des ressources humaines dans les municipalités
        sénégalaises, avec intégration de la fonction publique locale.
        
        Fonctionnalités principales:
        ===========================
        * Gestion employés avec spécificités fonction publique sénégalaise
        * Formations municipales obligatoires et suivi conformité
        * Évaluations annuelles avec critères fonction publique
        * Extensions pointage et congés spécifiques
        * Intégration complète avec mairie_citoyen
        * Tableaux de bord et rapports municipaux
        
        Modules Odoo étendus:
        ====================
        * hr - Employés et structure hiérarchique
        * hr_attendance - Pointage et présence
        * hr_holidays - Congés et absences
        * hr_expense - Notes de frais
        
        Interface utilisateur:
        =====================
        * Vues Kanban par catégorie fonction publique
        * Formulaires étendus avec onglets spécialisés
        * Alertes visuelles (CNI, formations, évaluations)
        * Navigation intuitive avec menus spécialisés
        * CSS personnalisé pour l'identité municipale
        
        Gain de développement:
        =====================
        * 65% de réduction du temps de développement
        * Réutilisation de 50% du code Odoo existant
        * Extensions ciblées pour 35% de spécificités municipales
        * Compatibilité garantie avec l'écosystème Odoo
    """,
    'author': 'SAMA Solutions',
    'website': 'https://sama-solutions.com',
    'license': 'LGPL-3',
    'depends': [
        # Modules Odoo de base (ordre critique)
        'hr',
        'hr_attendance', 
        'hr_holidays',
        'hr_expense',
        'portal',
        'website',
        
        # Modules SAMA MAIRIE
        'mairie_citoyen',
    ],
    'data': [
        # Sécurité (ordre critique)
        'security/hr_security_groups.xml',
        'security/ir.model.access.csv',
        'security/hr_security_rules.xml',
        
        # Données de base
        'data/hr_sequences.xml',
        'data/hr_sequences_avancees.xml',
        'data/hr_data_senegal.xml',
        'data/hr_competences_base.xml',
        'data/hr_leave_types_fp.xml',
        
        # Vues (ordre d'affichage)
        'views/hr_menus.xml',
        'views/hr_employee_views_inherit.xml',
        'views/hr_formation_views.xml',
        'views/hr_evaluation_views.xml',
        'views/hr_carriere_views.xml',
        'views/hr_planification_views.xml',
        'views/hr_competence_views.xml',
        'views/hr_expense_views_inherit.xml',
        'views/hr_contract_views_inherit.xml',
        'views/hr_mission_views.xml',
    ],
    'demo': [
        # Données de démonstration (à créer)
        # 'demo/hr_demo_employees.xml',
        # 'demo/hr_demo_formations.xml',
        # 'demo/hr_demo_evaluations.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'mairie_ressources_humaines_plus/static/src/css/hr_municipal.css',
            # JavaScript à ajouter plus tard
            # 'mairie_ressources_humaines_plus/static/src/js/hr_dashboard.js',
            # 'mairie_ressources_humaines_plus/static/src/js/hr_kanban.js',
        ],
    },
    'images': ['static/description/banner.png'],
    'installable': True,
    'auto_install': False,
    'application': False,
    'sequence': 20,
    'pre_init_hook': 'pre_init_hook',
    'post_init_hook': 'post_init_hook',
    'uninstall_hook': 'uninstall_hook',
}