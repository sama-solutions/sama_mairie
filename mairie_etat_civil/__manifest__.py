# -*- coding: utf-8 -*-
{
    'name': 'SAMA MAIRIE - État Civil',
    'version': '18.0.1.0.0',
    'category': 'Public Administration',
    'summary': 'Module de gestion de l\'état civil pour les collectivités locales sénégalaises',
    'description': """
Module de Gestion de l'État Civil
==================================

Ce module permet la gestion complète des services d'état civil selon la réglementation sénégalaise :

Fonctionnalités principales :
-----------------------------
* Gestion des actes de naissance, mariage et décès
* Registres d'état civil numérisés
* Délivrance d'extraits et copies conformes
* Publications de bans de mariage
* Mentions marginales automatisées
* Recherches dans les archives
* Statistiques démographiques
* Intégration avec la fiscalité municipale

Types d'actes gérés :
--------------------
* Actes de naissance (déclaration dans les 30 jours)
* Actes de mariage (publications de bans, célébration)
* Actes de décès (certificats, autorisations de sépulture)
* Actes de reconnaissance et d'adoption
* Mentions marginales (mariage, divorce, décès)

Conformité réglementaire :
--------------------------
* Code de la Famille sénégalais
* Code de l'État Civil
* Décrets d'application sur l'état civil
* Circulaires ministérielles
* Normes d'archivage légales

Interface moderne :
-------------------
* Vues Kanban pour suivi visuel des actes
* Dashboard avec 6 KPI principaux
* Graphiques d'analyse démographique
* Recherches avancées dans les registres
* Workflow de validation des actes

Sécurité :
----------
* 4 groupes utilisateurs (Utilisateur, Agent, Officier, Responsable)
* Chiffrement des données sensibles
* Audit trail complet sur toutes les opérations
* Signatures électroniques pour les actes officiels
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
        'mairie_fiscalite',
    ],
    'data': [
        # Sécurité
        'security/etat_civil_groups.xml',
        'security/ir.model.access.csv',
        
        # Données de base
        'data/etat_civil_sequence.xml',
        
        # Vues
        'views/etat_civil_menus.xml',
        'views/etat_civil_dashboard.xml',
        'views/etat_civil_acte_views.xml',
        'views/etat_civil_registre_views.xml',
        'views/etat_civil_delivrance_views.xml',
        'views/etat_civil_naissance_views.xml',
        'views/etat_civil_mariage_views.xml',
        'views/etat_civil_deces_views.xml',
        'views/etat_civil_mention_views.xml',
        'views/etat_civil_publication_views.xml',
        'views/etat_civil_recherche_views.xml',
        
        # Wizards
        'views/wizard_views.xml',
        
        # Rapports
        'report/rapport_acte_naissance.xml',
        'report/rapport_statistiques.xml',
    ],
    'demo': [],
    
    'assets': {
        'web.assets_backend': [
            # 'mairie_etat_civil/static/src/css/etat_civil.css',
        ],
    },
    
    'images': ['static/description/banner.png'],
    'installable': True,
    'auto_install': False,
    'application': True,
    'sequence': 30,
    
    'external_dependencies': {
        'python': [],
    },
    
    # 'post_init_hook': '_post_init_hook',
    # 'uninstall_hook': '_uninstall_hook',
}