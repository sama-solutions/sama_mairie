# -*- coding: utf-8 -*-
{
    'name': 'SAMA Mairie - Environnement',
    'version': '18.0.1.0.0',
    'category': 'Public Administration/Environment',
    'summary': 'Gestion environnementale municipale intelligente avec IoT et IA',
    'description': """
SAMA MAIRIE - MODULE ENVIRONNEMENT
==================================

Module de gestion environnementale municipale avancée intégrant:

🌱 **GESTION DÉCHETS INTELLIGENTE**
• Monitoring IoT temps réel des conteneurs
• Optimisation IA des tournées de collecte
• Suivi valorisation et recyclage
• Alertes automatiques collecte urgente

🌍 **MONITORING POLLUTION**
• Surveillance qualité air, eau, sol, bruit
• Capteurs IoT multi-paramètres
• Alertes citoyens et autorités
• Conformité normes OMS/UE/Sénégal

🌳 **BIODIVERSITÉ URBAINE**
• Inventaire espèces végétales locales
• Calcul services écosystémiques
• Plans gestion écologique
• Suivi santé espaces verts

⚡ **TRANSITION ÉNERGÉTIQUE**
• Installations énergies renouvelables
• Calculs ROI et impact CO2
• Monitoring production temps réel
• Optimisation consommation

📊 **ANALYTICS ET IA**
• Prédictions pollution et tendances
• Optimisation opérationnelle
• Indicateurs ODD développement durable
• Dashboard temps réel

👥 **PARTICIPATION CITOYENNE**
• Portail signalements environnementaux
• Carte pollution publique
• Conseils éco-citoyens
• Suivi interventions

🔗 **INTÉGRATION SERVICES TECHNIQUES**
• Synchronisation bidirectionnelle
• Workflows coordonnés
• Maintenance unifiée
• Optimisation ressources

**Conformité Réglementaire:**
• Code Environnement Sénégal
• Normes OMS qualité air/eau
• Accords Paris climat
• Objectifs Développement Durable (ODD)

**Technologies Avancées:**
• IoT environnemental (MQTT, LoRaWAN)
• Intelligence Artificielle prédictive
• Cartographie SIG temps réel
• APIs RESTful sécurisées

**Impact Attendu:**
• 20% réduction déchets
• 15% amélioration qualité air
• 30% économies énergie
• 150% ROI en 18 mois
    """,
    'author': 'SAMA Solutions',
    'website': 'https://sama-solutions.com',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'mail',
        'website',
        'fleet',
        'hr',
        'mairie_services_techniques',
    ],
    'external_dependencies': {
        'python': [
            'geopy',
            'shapely',
            'requests',
            'paho-mqtt',
            'scikit-learn',
            'pandas',
            'numpy'
        ]
    },
    'data': [
        # Sécurité
        'security/env_security_groups.xml',
        'security/env_security_rules.xml',
        'security/ir.model.access.csv',
        
        # Données
        'data/env_sequences.xml',
        'data/env_demo_data.xml',
        
        # Vues
        'views/env_dechets_views.xml',
        'views/env_pollution_views.xml',
        'views/env_dashboard_views.xml',
        
        # Menus (à créer)
        'views/env_menus.xml',
    ],
    'demo': [
        'data/env_demo_data.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'mairie_environnement/static/src/css/env_dashboard.css',
            'mairie_environnement/static/src/js/env_dashboard.js',
        ],
        'web.assets_frontend': [
            'mairie_environnement/static/src/css/env_portail.css',
            'mairie_environnement/static/src/js/env_portail.js',
        ],
    },
    'installable': True,
    'auto_install': False,
    'application': True,
    'sequence': 15,
    'pre_init_hook': None,
    'post_init_hook': None,
    'uninstall_hook': None,
    'images': [
        'static/description/icon.png',
        'static/description/banner.png',
    ],
    'maintainers': ['SAMA Solutions'],
    'contributors': [
        'SAMA Solutions Team',
    ],
    'support': 'support@sama-solutions.com',
}