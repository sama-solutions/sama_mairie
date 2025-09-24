# Module SAMA MAIRIE - Urbanisme

## Vue d'ensemble

Le module `mairie_urbanisme` est un module complet de gestion de l'urbanisme municipal pour les collectivités locales sénégalaises. Il implémente toutes les fonctionnalités nécessaires pour traiter les autorisations d'urbanisme conformément à la réglementation sénégalaise.

## Fonctionnalités principales

### 🏗️ Gestion des dossiers d'urbanisme
- Certificats d'urbanisme (CUI/CUO)
- Permis de construire (individuel/collectif/commercial)
- Autorisations de lotir
- Déclarations préalables
- Certificats de conformité

### 🔄 Workflow automatisé
- Processus de validation hiérarchique
- Respect des délais réglementaires sénégalais
- Notifications automatiques par email
- Traçabilité complète des actions

### 🔍 Inspections et contrôles
- Planification des inspections
- Rapports d'inspection standardisés
- Suivi des non-conformités
- Gestion des infractions

### 📊 Tableaux de bord et analyses
- **Vue Kanban** : Suivi visuel des dossiers par statut
- **Dashboard** : Métriques en temps réel
- **Graphiques** : Évolution, répartition, délais
- **Analyses** : Indicateurs de performance

## Conformité réglementaire

### Textes de référence
- Code de l'urbanisme du Sénégal (Loi n° 2008-43)
- Décret n° 2009-1450 d'application
- Code général des collectivités locales (Loi n° 2013-10)
- Décret n° 96-1134 sur le domaine national

### Délais réglementaires
- Certificat d'urbanisme : 15 jours
- Permis de construire : 60 jours (résidentiel), 90 jours (commercial)
- Autorisation de lotir : 90 jours
- Déclaration préalable : 30 jours

## Installation et configuration

### Prérequis
- Odoo 18 Community Edition
- Module `mairie_citoyen` (socle SAMA MAIRIE)
- Python 3.11+
- PostgreSQL 13+

### Installation
1. Copier le module dans le répertoire addons
2. Mettre à jour la liste des modules
3. Installer le module `mairie_urbanisme`
4. Configurer les paramètres dans Configuration > Paramètres

### Test du module
```bash
# Utiliser le script de test intégré
./start_test.sh

# Ou utiliser le gestionnaire centralisé
../spec_development/module_test_manager.sh test mairie_urbanisme
```

## Structure du module

```
mairie_urbanisme/
├── models/                     # Modèles de données
│   ├── urbanisme_dossier.py   # Dossiers d'urbanisme
│   ├── urbanisme_autorisation.py # Autorisations
│   ├── urbanisme_inspection.py   # Inspections
│   └── ...
├── views/                      # Vues et interfaces
│   ├── urbanisme_dossier_views.xml
│   ├── urbanisme_dashboard.xml
│   └── ...
├── security/                   # Sécurité et droits
├── data/                      # Données de base
└── static/                    # Ressources statiques
```

## Modèles de données

### UrbanismeDossier
Modèle principal pour les dossiers d'urbanisme avec workflow complet.

### UrbanismeAutorisation
Autorisations délivrées avec gestion des dates d'expiration.

### UrbanismeInspection
Inspections planifiées et réalisées avec rapports.

### Modèles complémentaires
- UrbanismeDocument : Documents d'urbanisme (PDU, PUD)
- UrbanismeLotissement : Projets de lotissement
- UrbanismeInfraction : Infractions constatées

## Interface utilisateur

### Vues Kanban (obligatoires)
- Dossiers groupés par statut avec drag & drop
- Autorisations par état
- Inspections par priorité

### Dashboard avec métriques
- Nombre total de dossiers
- Dossiers en cours et en retard
- Délais moyens de traitement
- Taux de respect des délais

### Graphiques d'analyse
- Évolution mensuelle des dossiers
- Répartition par type d'autorisation
- Délais de traitement par type
- Analyses pivot avancées

## Sécurité et droits d'accès

### Groupes utilisateurs
- **Utilisateur Urbanisme** : Consultation et saisie
- **Instructeur** : Traitement et validation des dossiers
- **Inspecteur** : Réalisation des inspections
- **Responsable** : Gestion complète du module

### Workflow de validation
- Validation hiérarchique obligatoire
- Traçabilité complète des actions
- Archivage sécurisé des documents

## Intégrations

### Modules SAMA MAIRIE
- **mairie_citoyen** : Données des demandeurs
- **mairie_fiscalite** : Calcul des taxes (à venir)
- **mairie_services_citoyens** : Guichet unique (à venir)

### Systèmes externes
- Cadastre national (API)
- Services techniques (consultations)
- Préfecture (transmission des actes)

## Configuration

### Paramètres configurables
- Délais réglementaires par type de dossier
- Notifications automatiques
- Templates d'emails
- Séquences de numérotation

### Données de démonstration
Le module inclut des données de démonstration pour faciliter les tests et la formation.

## Support et maintenance

### Logs et débogage
- Logs centralisés dans `/tmp/sama_mairie_logs/`
- Niveaux de log configurables
- Monitoring des performances

### Tests automatisés
- Tests unitaires pour tous les modèles
- Tests d'intégration avec mairie_citoyen
- Script de test autonome sur port 8084

## Évolutions futures

### Fonctionnalités prévues
- Interface publique pour les demandeurs
- Signature électronique des autorisations
- Intégration SIG (cartographie)
- API REST pour applications mobiles

### Modules complémentaires
- mairie_fiscalite : Calcul automatique des taxes
- mairie_gis : Cartographie et géolocalisation
- mairie_mobile : Application mobile citoyens

## Licence et support

- **Licence** : LGPL-3
- **Auteur** : SAMA Solutions
- **Support** : support@sama-solutions.com
- **Documentation** : https://docs.sama-solutions.com

---

*Module développé selon la méthodologie Spec-Driven Development avec GitHub Spec Kit*