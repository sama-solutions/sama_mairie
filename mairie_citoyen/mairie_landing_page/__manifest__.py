# -*- coding: utf-8 -*-
{
    'name': 'Mairie Citoyen - Landing Page',
    'version': '1.0.0',
    'category': 'Public Administration',
    'summary': 'Page d\'accueil interne pour la navigation principale',
    'description': """
Mairie Citoyen - Landing Interne & Menu Moderne
===================================

Ce module fournit un MENU interne (navigation moderne à 3 niveaux) par lequel les utilisateurs accèdent aux fonctionnalités. La landing page (page d'accueil) est gérée par le module principal mairie_citoyen (controllers/landing.py).

Structure à 3 niveaux:
---------------------
* Niveau 1: Compétences municipales et Compétences transférées
* Niveau 2: Catégories spécialisées par compétence
* Niveau 3: Actions et fonctionnalités spécifiques

Compétences Municipales:
-----------------------
* État Civil & Population
* Police & Sécurité
* Services aux Citoyens
* Gestion Interne

Compétences Transférées (9 domaines):
------------------------------------
* Urbanisme
* Environnement
* Santé & Social
* Éducation & Culture
* Développement Économique
* Domaines & Forêts
* Protection Civile
* Assainissement
* Équipements

Fonctionnalités:
---------------
* Menu interne moderne et responsive
* Navigation intuitive à 3 niveaux (menu moderne)
* Cartes interactives avec animations
* Accès rapide aux fonctionnalités
* Design adaptatif mobile/desktop
    """,
    'author': 'Équipe Mairie Citoyen',
    'website': 'https://mairie-citoyen.sn',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'web',
        # dépendances minimales CE pour charger le menu interne
        'mairie_citoyen',
    ],
    'data': [
        # Views
        'views/main_menu_templates.xml',
        'views/main_menu_menus.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'mairie_landing_page/static/src/js/main_menu_action.js',
        ],
        'web.assets_frontend': [
            'mairie_landing_page/static/src/css/main_menu.css',
        ],
    },
    'installable': True,
    'auto_install': False,
    'application': True,
    'sequence': 10,
}