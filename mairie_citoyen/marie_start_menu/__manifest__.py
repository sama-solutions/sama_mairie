# -*- coding: utf-8 -*-
{
    'name': 'INASANI Dashboard - Landing Page Visuelle',
    'version': '1.0.0',
    'category': 'Healthcare/Regulation',
    'summary': 'Tableau de bord visuel avec cartes composites pour INASANI',
    'description': """
INASANI Dashboard - Landing Page Visuelle
==========================================

Ce module remplace la page d'accueil par défaut d'INASANI par un tableau de bord 
visuel moderne avec des cartes composites.

Fonctionnalités:
---------------
* Tableau de bord principal avec cartes pour chaque fonction
* Cartes composites avec zone principale et zone de configuration
* Navigation intuitive vers les sous-menus
* Design responsive et moderne
* Intégration complète avec l'architecture INASANI

Architecture:
------------
* Chaque carte a deux zones cliquables:
  - Zone principale: accès à la fonction ou sous-menu
  - Zone configuration: icône d'engrenage pour la configuration

Modules supportés:
-----------------
* AMM (Autorisations de Mise sur le Marché)
* Pharmacovigilance (PV)
* Médicaments
* Configuration générale
* Et tous les autres modules INASANI
    """,
    'author': 'Équipe INASANI - Ministère de la Santé du Sénégal',
    'website': 'https://sante.gouv.sn',
    'license': 'LGPL-3',
    'depends': [
        'inasani_base',
        'inasani_amm_core',
        'inasani_pv_core',
        'inasani_rama',
        'web',
    ],
    'data': [
        # Views
        'views/dashboard_templates.xml',
        'views/dashboard_menus.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'inasani_dashboard/static/src/js/dashboard_action.js',
        ],
        'web.assets_frontend': [
            'inasani_dashboard/static/src/css/dashboard.css',
        ],
    },
    'installable': True,
    'auto_install': False,
    'application': False,
    'sequence': 15,
}