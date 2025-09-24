# -*- coding: utf-8 -*-
{
    'name': 'SAMA MAIRIE - Fiscalité',
    'version': '18.0.1.0.0',
    'category': 'Public Administration',
    'summary': 'Module de gestion fiscale municipale pour les collectivités locales sénégalaises',
    'description': """
Module de Gestion Fiscale Municipale
=====================================

Ce module permet la gestion complète de la fiscalité municipale selon la réglementation sénégalaise :

Fonctionnalités principales :
-----------------------------
* Gestion des contribuables (particuliers, professionnels, collectivités)
* Types de taxes municipales (urbanisme, foncières, professionnelles, services)
* Émission et suivi des avis d'imposition
* Gestion des paiements multi-modes (espèces, chèque, virement, mobile money)
* Système de relances automatiques (amiables, mises en demeure, contentieux)
* Calculs automatiques des majorations selon la réglementation
* Intégration avec le module urbanisme pour calcul automatique des taxes
* Tableaux de bord avec indicateurs clés de performance
* Rapports de recouvrement et d'encaissements

Conformité réglementaire :
--------------------------
* Code Général des Impôts du Sénégal
* Code des Collectivités Locales
* Barèmes officiels des taxes municipales
* Procédures de recouvrement conformes

Interface moderne :
-------------------
* Vues Kanban pour suivi visuel
* Dashboard avec 6 KPI principaux
* Graphiques d'analyse et de performance
* Édition en masse et filtres avancés

Sécurité :
----------
* 4 groupes utilisateurs (Utilisateur, Agent, Caissier, Responsable)
* Droits d'accès granulaires par modèle
* Audit trail complet sur toutes les opérations
    """,
    'author': 'SAMA MAIRIE Development Team',
    'website': 'https://github.com/sama-mairie',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'mail',
        'contacts',
        'portal',
        'website',
        'mairie_citoyen',
        'mairie_urbanisme',
    ],
    'data': [
        # Securite
        'security/fiscalite_groups.xml',
        'security/ir.model.access.csv',
        
        # Donnees de base
        'data/fiscalite_sequence.xml',
        'data/fiscalite_types_taxes.xml',
        'data/fiscalite_baremes.xml',
        'data/fiscalite_data.xml',
        'data/mail_templates.xml',
        
        # Vues
        'views/fiscalite_menus.xml',
        'views/fiscalite_dashboard.xml',
        'views/fiscalite_contribuable_views.xml',
        'views/fiscalite_avis_imposition_views.xml',
        'views/fiscalite_paiement_views.xml',
        'views/fiscalite_type_taxe_views.xml',
        'views/fiscalite_bareme_views.xml',
        'views/fiscalite_zone_views.xml',
        'views/fiscalite_propriete_views.xml',
        'views/fiscalite_activite_views.xml',
        'views/fiscalite_exoneration_views.xml',
        'views/fiscalite_relance_views.xml',
        'views/fiscalite_reports.xml',
        
        # Wizards
        'wizard/wizard_generation_avis_views.xml',
        'wizard/wizard_envoi_relances_views.xml',
        'wizard/wizard_export_donnees_views.xml',
        
        # Rapports
        'report/fiscalite_reports.xml',
        'report/report_quittance_paiement_template.xml',
        'report/report_avis_imposition_template.xml',
    ],
    'demo': [],
    
    'assets': {
        'web.assets_backend': [
            'mairie_fiscalite/static/src/css/fiscalite.css',
        ],
    },
    
    'images': ['static/description/banner.png'],
    'installable': True,
    'auto_install': False,
    'application': True,
    'sequence': 20,
    
    'external_dependencies': {
        'python': ['xlsxwriter'],
    },
    
    'post_init_hook': '_post_init_hook',
    'uninstall_hook': '_uninstall_hook',
}