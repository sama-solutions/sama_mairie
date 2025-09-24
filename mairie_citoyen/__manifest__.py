# -*- coding: utf-8 -*-
{
    'name': 'Mairie Citoyen',
    'version': '18.0.1.0.0',
    'category': 'Municipal Management',
    'summary': 'Module de gestion des citoyens pour la mairie',
    'description': """
Module de Gestion des Citoyens pour Mairie
==========================================

Ce module permet la gestion complète des citoyens d'une municipalité :

Fonctionnalités principales :
* Gestion des informations citoyens (CIN, état civil, adresse, profession)
* Génération de cartes de citoyen avec QR code
* Gestion des types de cartes (Citoyen, Association, Entreprise)
* Système de renouvellement avec calcul de taxes
* Intégration avec le module members pour les associations et entreprises

Architecture modulaire compatible Odoo 18 Community Edition.
    """,
    'author': 'SAMA Transparent State Solutions - Solutions Transparentes pour État, Mamadou Mbagnick DOGUE, Rassol DOGUE',
    'website': 'https://www.mairie.local',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'mail',
        'contacts',
        'portal',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/carte_types_data.xml',
        'data/public_interface_data.xml',
        'views/public_interface_views.xml',
        'views/mairie_citoyen_views.xml',
        'views/mairie_carte_views.xml',
        'views/menu_views.xml',
        'views/landing_templates.xml',
        'report/carte_citoyen_report.xml',
        'views/portal_templates.xml',
    ],
    
    'demo': [
        'data/demo_data.xml'
    ],
    'installable': True,
    'auto_install': False,
    'application': True,
    'sequence': 10,
}# -*- coding: utf-8 -*-
{
    'name': 'Mairie Citoyen',
    'version': '18.0.1.0.0',
    'category': 'Municipal Management',
    'summary': 'Module de gestion des citoyens pour la mairie',
    'description': """
Module de Gestion des Citoyens pour Mairie
==========================================

Ce module permet la gestion complète des citoyens d'une municipalité :

Fonctionnalités principales :
* Gestion des informations citoyens (CIN, état civil, adresse, profession)
* Génération de cartes de citoyen avec QR code
* Gestion des types de cartes (Citoyen, Association, Entreprise)
* Système de renouvellement avec calcul de taxes
* Intégration avec le module members pour les associations et entreprises

Architecture modulaire compatible Odoo 18 Community Edition.
    """,
    'author': 'SAMA Transparent State Solutions - Solutions Transparentes pour État, Mamadou Mbagnick DOGUE, Rassol DOGUE',
    'website': 'https://www.mairie.local',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'mail',
        'contacts',
        'portal',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/carte_types_data.xml',
        'data/public_interface_data.xml',
        'views/public_interface_views.xml',
        'views/mairie_citoyen_views.xml',
        'views/mairie_carte_views.xml',
        'views/menu_views.xml',
        'views/landing_templates.xml',
        'report/carte_citoyen_report.xml',
        'views/portal_templates.xml',
    ],
    
    'demo': [
        'data/demo_data.xml'
    ],
    'installable': True,
    'auto_install': False,
    'application': True,
    'sequence': 10,
}