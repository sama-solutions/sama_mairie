# -*- coding: utf-8 -*-
{
    'name': 'Mairie Citoyen - Interface Publique',
    'version': '1.0.0',
    'category': 'Public Administration',
    'summary': 'Interface publique moderne (navigation 3 niveaux) pour accéder aux fonctionnalités',
    'description': """
Mairie Citoyen - Interface Publique & Menu Moderne
===================================

Ce module fournit une INTERFACE PUBLIQUE (navigation moderne à 3 niveaux) par laquelle les utilisateurs accèdent aux fonctionnalités. La landing page (page d'accueil) est gérée par le module principal mairie_citoyen (controllers/landing.py).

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
* Interface publique moderne et responsive
* Navigation intuitive à 3 niveaux
* Cartes interactives avec animations
* Accès rapide aux fonctionnalités
* Design adaptatif mobile/desktop
    """,
    'author': 'SAMA Transparent State Solutions - Solutions Transparentes pour État, Mamadou Mbagnick DOGUE, Rassol DOGUE',
    'website': 'https://mairie-citoyen.sn',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'web',
        # dépendances minimales CE pour charger l'interface publique
        'mairie_citoyen',
    ],
    'data': [
        # Views
        'views/public_interface_templates.xml',
        'views/public_interface_menus.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'mairie_citoyen_public/static/src/js/public_interface_action.js',
        ],
        'web.assets_frontend': [
            'mairie_citoyen_public/static/src/css/public_interface.css',
        ],
    },
    'installable': True,
    'auto_install': False,
    'application': True,
    'sequence': 10,
}# -*- coding: utf-8 -*-
{
    'name': 'Mairie Citoyen - Interface Publique',
    'version': '1.0.0',
    'category': 'Public Administration',
    'summary': 'Interface publique moderne (navigation 3 niveaux) pour accéder aux fonctionnalités',
    'description': """
Mairie Citoyen - Interface Publique & Menu Moderne
===================================

Ce module fournit une INTERFACE PUBLIQUE (navigation moderne à 3 niveaux) par laquelle les utilisateurs accèdent aux fonctionnalités. La landing page (page d'accueil) est gérée par le module principal mairie_citoyen (controllers/landing.py).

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
* Interface publique moderne et responsive
* Navigation intuitive à 3 niveaux
* Cartes interactives avec animations
* Accès rapide aux fonctionnalités
* Design adaptatif mobile/desktop
    """,
    'author': 'SAMA Transparent State Solutions - Solutions Transparentes pour État, Mamadou Mbagnick DOGUE, Rassol DOGUE',
    'website': 'https://mairie-citoyen.sn',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'web',
        # dépendances minimales CE pour charger l'interface publique
        'mairie_citoyen',
    ],
    'data': [
        # Views
        'views/public_interface_templates.xml',
        'views/public_interface_menus.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'mairie_citoyen_public/static/src/js/public_interface_action.js',
        ],
        'web.assets_frontend': [
            'mairie_citoyen_public/static/src/css/public_interface.css',
        ],
    },
    'installable': True,
    'auto_install': False,
    'application': True,
    'sequence': 10,
}