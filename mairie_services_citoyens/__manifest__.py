# -*- coding: utf-8 -*-
{
    'name': 'SAMA MAIRIE - Services Citoyens',
    'version': '1.0.0',
    'category': 'Public Administration',
    'summary': 'Guichet unique municipal avec gestion multi-commune, versioning API et migration automatique',
    'description': """
    Module SAMA MAIRIE - Services Citoyens
    =====================================
    
    Guichet unique numérique pour les services municipaux sénégalais avec :
    
    Fonctionnalités Principales :
    * Identifiant unique national avec QR Code
    * Gestion multi-commune des citoyens
    * Portail citoyen avec demandes en ligne
    * Système de rendez-vous intelligent
    * Workflow configurable des demandes
    * Notifications multi-canal
    * Réplication inter-municipale
    * Versioning API et migration automatique
    * Validation et cohérence des données
    * Audit complet et traçabilité
    * Intégration complète SAMA MAIRIE
    
    Conformité :
    * Réglementation sénégalaise
    * Standards Odoo 18 CE
    * Méthodologie Spec-Driven Development
    * Constitution SAMA MAIRIE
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
        'mairie_citoyen',  # Socle obligatoire
    ],
    'external_dependencies': {
        'python': [
            'qrcode',
            'Pillow',
            'cryptography',
        ],
    },
    'data': [
        'security/ir.model.access.csv',
        'views/mairie_service_type_views.xml',
        'views/mairie_service_demande_views.xml',
        'views/mairie_presence_communale_views.xml',
        'views/mairie_service_demande_lien_views.xml',
        'views/presence_admin_views.xml',
        'templates/portal_templates.xml',
        'data/mairie_service_type_data.xml',
        'views/menu_views.xml',
    ],
    'demo': [
        'demo/demo_citoyens.xml',
        'demo/demo_services.xml',
        'demo/demo_demandes.xml',
    ],
    'qweb': [
        'static/src/xml/dashboard.xml',
        'static/src/xml/multi_commune.xml',
        'static/src/xml/qr_scanner.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    
    # Task 51-55: API Multi-Commune - Fonctionnalités ajoutées
    # - Endpoints de consultation multi-commune
    # - Gestion des droits d'accès API granulaire
    # - Interface d'administration des présences
    # - Tests de sécurité multi-commune complets
    # - Documentation utilisateur complète
    'sequence': 5,
    'post_init_hook': 'post_init_hook',
    'uninstall_hook': 'uninstall_hook',
}