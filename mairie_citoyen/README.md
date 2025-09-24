# Module Mairie Citoyen

## Description

Module de gestion des citoyens pour Odoo 18 Community Edition, spécialement conçu pour les municipalités. Ce module permet la gestion complète des informations citoyens et la génération de cartes d'identité municipales avec QR codes.

## Fonctionnalités

### Gestion des Citoyens
- **Informations personnelles complètes** : nom, CIN, date/lieu de naissance, adresse, profession
- **Validation automatique** : format CIN, cohérence des dates
- **Calcul automatique de l'âge**
- **Recherche avancée** par nom, CIN, profession
- **Interface moderne** avec vues Kanban, Liste et Formulaire

### Système de Cartes
- **Types de cartes multiples** : Citoyen, Association, Entreprise
- **Durées de validité flexibles** : 1 an, 3 ans, 5 ans, illimitée
- **Génération automatique** de QR codes pour identification rapide
- **Calcul automatique des taxes** de renouvellement
- **Suivi des expirations** avec alertes automatiques

### Fonctionnalités Avancées
- **Génération de rapports PDF** pour impression des cartes
- **Système de notifications** pour les cartes expirantes
- **Renouvellement automatisé** des cartes
- **Intégration avec le module contacts** d'Odoo
- **API REST ready** pour intégrations futures

## Compatibilité

- **Odoo 18 Community Edition**
- **Python 3.11+**
- **PostgreSQL 13+**
- **Framework Owl.js** pour le frontend

## Dépendances

Le module utilise uniquement des dépendances CE stables :
- `base` - Fonctionnalités de base d'Odoo
- `mail` - Système de messagerie et suivi
- `contacts` - Gestion des partenaires
- `portal` - Accès portail utilisateur

## Installation

### Prérequis
1. Serveur Odoo 18 CE installé dans `/var/odoo/odoo18`
2. Environnement virtuel Python dans `/home/grand-as/odoo-venv`
3. PostgreSQL 13+ configuré et en fonctionnement

### Étapes d'installation

1. **Cloner le module** dans le répertoire des addons personnalisés
2. **Tester le module** :
   ```bash
   ./scripts_temp/test_module.sh
   ```
3. **Lancer le serveur de développement** :
   ```bash
   ./scripts_temp/run_dev.sh
   ```
4. **Accéder à l'interface** : http://localhost:8070
5. **Installer le module** via l'interface d'administration Odoo

## Configuration

### Base de données
- **Nom recommandé** : `mairie_test` (développement)
- **Port** : 8070 (développement)
- **Utilisateur admin** : créé lors de la première installation

### Paramètres du module
- **Séquences automatiques** pour les numéros de cartes
- **Tarifs de renouvellement** configurables par type et durée
- **Cron jobs** pour la gestion des expirations

## Utilisation

### Créer un nouveau citoyen
1. Aller dans **Mairie > Gestion des Citoyens > Citoyens**
2. Cliquer sur **Créer**
3. Remplir les informations obligatoires (nom, CIN, date de naissance, lieu, adresse)
4. **Sauvegarder** - Une carte sera automatiquement générée

### Générer une carte
1. Depuis la fiche citoyen, cliquer sur **Générer Nouvelle Carte**
2. Choisir le type de carte (Citoyen/Association/Entreprise)
3. Sélectionner la durée de validité
4. **Confirmer** - Le QR code sera généré automatiquement

### Imprimer une carte
1. Depuis la fiche citoyen ou carte, cliquer sur **Imprimer Carte**
2. Le rapport PDF sera généré avec toutes les informations et le QR code
3. Format optimisé pour impression A4 ou format poche

### Renouveler une carte
1. Depuis la liste des cartes expirantes ou la fiche citoyen
2. Cliquer sur **Renouveler Carte**
3. La taxe sera calculée automatiquement
4. Une nouvelle carte sera créée, l'ancienne désactivée

## Structure du Module

```
mairie_citoyen/
├── __init__.py
├── __manifest__.py
├── README.md
├── models/
│   ├── __init__.py
│   ├── mairie_citoyen.py      # Modèle principal des citoyens
│   └── mairie_carte.py        # Modèle des cartes
├── views/
│   ├── mairie_citoyen_views.xml  # Vues citoyens
│   ├── mairie_carte_views.xml    # Vues cartes
│   └── menu_views.xml            # Structure des menus
├── security/
│   └── ir.model.access.csv       # Permissions d'accès
├── data/
│   └── carte_types_data.xml      # Données de base
├── report/
│   └── carte_citoyen_report.xml  # Templates d'impression
└── static/
    └── description/
        ├── icon.png               # Icône du module
        └── icon.svg               # Version vectorielle
```

## Développement

### Scripts de développement
- `scripts_temp/run_dev.sh` - Lancement du serveur de développement
- `scripts_temp/test_module.sh` - Tests automatisés du module
- `scripts_temp/cleanup.sh` - Nettoyage des fichiers temporaires

### Bonnes pratiques
- **Code Python** : Respect des conventions PEP8
- **Vues XML** : Utilisation des tags `<list>` avec `multi_edit="1"` et `sticky_header="1"`
- **Sécurité** : Permissions granulaires par groupe d'utilisateurs
- **Performance** : Champs calculés avec `store=True` quand approprié

### Tests
Le module inclut des tests automatisés pour :
- Validation de la syntaxe Python
- Vérification des fichiers XML
- Test d'installation en base
- Vérification des dépendances

## Maintenance

### Surveillance des cartes expirantes
- **Cron automatique** : vérification quotidienne des cartes expirantes
- **Notifications** : alertes 30 jours avant expiration
- **Rapports** : liste des cartes à renouveler

### Sauvegarde
- **Base de données** : sauvegarde régulière recommandée
- **Fichiers** : les QR codes sont stockés en base64
- **Logs** : disponibles dans `scripts_temp/logs/`

## Support

### Logs et débogage
- **Logs Odoo** : `scripts_temp/logs/odoo_dev_*.log`
- **Mode développement** : `--dev=all` activé par défaut
- **Niveau de log** : configurable dans les scripts

### Problèmes courants
1. **Port 8070 occupé** : Le script arrête automatiquement les processus existants
2. **Dépendances manquantes** : Vérifier l'environnement virtuel
3. **Erreurs PostgreSQL** : Vérifier que le service est démarré

## Licence

LGPL-3 - Compatible avec Odoo Community Edition

## Auteur

Équipe Développement Mairie - Module développé selon les standards Odoo 18 CE