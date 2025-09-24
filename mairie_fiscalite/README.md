# SAMA MAIRIE - Module Fiscalité

## 🏛️ Vue d'ensemble

Le module **mairie_fiscalite** est un système complet de gestion fiscale municipale développé spécifiquement pour les collectivités locales sénégalaises. Il fait partie intégrante du système SAMA MAIRIE et respecte intégralement la réglementation fiscale du Sénégal.

## ✨ Fonctionnalités Principales

### 📊 Gestion des Contribuables
- Fichier complet des contribuables avec intégration au module `mairie_citoyen`
- Gestion des propriétés foncières et activités professionnelles
- Calculs automatiques des totaux fiscaux et soldes
- Historique fiscal détaillé avec traçabilité complète
- Catégorisation avancée (particuliers, professionnels, collectivités, exonérés)

### 💰 Types de Taxes Municipales
- **Taxes d'Urbanisme** : CUI (15 000 FCFA), CUO (25 000 FCFA), Permis de Construire, Autorisation de Lotir
- **Taxes Foncières** : Propriétés bâties/non bâties, Taxe d'habitation
- **Taxes Professionnelles** : Patente, Licences, Enseignes et publicités
- **Taxes de Services** : TEOM, Assainissement, Éclairage public
- Barèmes configurables par zone géographique avec coefficients multiplicateurs

### 📋 Avis d'Imposition
- Émission automatique ou manuelle avec workflow complet
- Calculs conformes à la réglementation sénégalaise
- Majorations automatiques selon les délais (10% après 30 jours, 25% après 90 jours)
- Intégration avec le module `mairie_urbanisme` pour calcul automatique
- Notifications par email/SMS avec templates personnalisables

### 💳 Gestion des Paiements
- Modes multiples : Espèces, Chèque, Virement, Mobile Money, Carte bancaire
- Génération automatique des quittances avec envoi par email
- Rapprochement bancaire et validation par niveaux
- Suivi en temps réel des encaissements par caissier
- Gestion des paiements partiels et échelonnés

### 📢 Relances Automatiques
- Système de relances programmées (amiables, mises en demeure, contentieux)
- Multi-canaux : Email, SMS, Courrier postal, Huissier
- Escalade automatique selon les délais configurés
- Suivi des réponses et accusés de réception
- Procédures de contentieux intégrées

### 📈 Tableaux de Bord et Reporting
- **Dashboard Principal** avec 6 KPI en temps réel
- **Graphiques d'Analyse** : Évolution du recouvrement, Répartition par type, Performance
- **Vues Pivot** pour analyses multidimensionnelles
- **Exports** Excel/PDF pour tous les rapports
- **Filtres Avancés** par période, zone, type de taxe

## 🔧 Spécifications Techniques

### Compatibilité
- **Odoo** : 18.0 Community Edition uniquement
- **Python** : 3.11+
- **PostgreSQL** : 13+
- **Frontend** : Owl.js, XML, CSS

### Dépendances
- **Modules Odoo CE** : `base`, `mail`, `contacts`, `portal`, `website`
- **Modules SAMA** : `mairie_citoyen`, `mairie_urbanisme`
- **Aucune dépendance Enterprise** (compatible CE uniquement)

### Architecture
- **12 modèles de données** avec relations complètes
- **Vues obligatoires** : Kanban, Dashboard, Charts
- **Sécurité** : 4 groupes utilisateurs avec droits granulaires
- **Performance** : Champs calculés avec cache, requêtes optimisées

## 🔐 Sécurité et Droits d'Accès

### Groupes Utilisateurs
1. **Fiscal / Utilisateur** : Consultation des données fiscales
2. **Fiscal / Agent** : Gestion des contribuables et émission des avis
3. **Fiscal / Caissier** : Enregistrement des paiements et quittances
4. **Fiscal / Responsable** : Tous les droits + configuration avancée

### Règles d'Accès
- Accès par zone géographique pour les contribuables
- Restriction des paiements par caissier
- Validation obligatoire pour les montants importants
- Audit trail complet sur toutes les opérations

## ⚖️ Conformité Réglementaire

### Réglementation Sénégalaise
- **Code Général des Impôts** : Taux et barèmes officiels intégrés
- **Code des Collectivités Locales** : Procédures municipales respectées
- **Loi de Finances** : Barèmes annuels configurables
- **Décrets d'Application** : Modalités pratiques implémentées

### Taxes Conformes
- Certificats d'urbanisme : 15 000 FCFA (CUI), 25 000 FCFA (CUO)
- Permis de construire : 500-1000 FCFA/m² selon le type
- Autorisation de lotir : 100 FCFA/m² (min 500 000 FCFA)
- Certificat de conformité : 50 000 FCFA
- Taxes foncières : 3-5% de la valeur locative

## 🔗 Intégrations

### Module Urbanisme
- Calcul automatique des taxes lors des demandes
- Blocage des délivrances si taxes non payées
- Workflow intégré avec suivi bidirectionnel
- Liaison automatique avis ↔ dossiers

### Module Citoyen
- Récupération automatique des données contribuables
- Résumé fiscal dans la fiche citoyen
- Navigation fluide entre les modules
- Synchronisation des informations de contact

### Services Externes
- **Banques** : Rapprochement automatique des virements
- **SMS/Email** : Notifications automatiques configurables
- **Mobile Money** : Intégration Orange Money, Free Money, Wave

## 🚀 Installation et Configuration

### Prérequis
```bash
# Vérifier les modules requis
- mairie_citoyen (installé)
- mairie_urbanisme (installé)
- Odoo 18 CE (pas d'Enterprise)
```

### Installation
```bash
# 1. Copier le module
cp -r mairie_fiscalite /path/to/odoo/addons/

# 2. Redémarrer Odoo
sudo systemctl restart odoo

# 3. Installer via l'interface
Apps > Rechercher "Fiscalité" > Installer
```

### Configuration Initiale
1. **Paramètres** : Configuration > Fiscalité > Paramètres
2. **Zones Fiscales** : Créer les zones géographiques
3. **Types de Taxes** : Vérifier les barèmes par défaut
4. **Groupes Utilisateurs** : Assigner les droits
5. **Notifications** : Configurer email/SMS

## 📊 Interface Utilisateur

### Vues Kanban (Obligatoires)
- **Contribuables** : Groupés par catégorie avec indicateurs visuels
- **Avis d'Imposition** : Groupés par état avec codes couleur
- **Paiements** : Groupés par statut avec actions rapides

### Dashboard (Obligatoire)
- **6 KPI Principaux** : Total émis, recouvré, taux de recouvrement, etc.
- **Graphiques Temps Réel** : Évolution mensuelle, répartition par type
- **Filtres Rapides** : Cette année, ce mois, en retard, urbanisme

### Charts (Obligatoires)
- **Évolution du Recouvrement** : Graphique linéaire par mois
- **Répartition par Type** : Graphique en secteurs
- **Performance par Zone** : Graphique en barres
- **Délais de Paiement** : Analyse des modes de paiement

## 🔄 Workflows

### Cycle de Vie d'un Avis
1. **Brouillon** → Création et calcul
2. **Émis** → Notification au contribuable
3. **Payé** → Après encaissement complet
4. **Impayé** → Après dépassement échéance
5. **Contentieux** → Procédures de recouvrement

### Cycle des Relances
1. **Relance Amiable 1** → 7 jours après échéance
2. **Relance Amiable 2** → 15 jours après échéance
3. **Mise en Demeure** → 30 jours après échéance
4. **Contentieux** → 60 jours après échéance

## 📈 Métriques et KPI

### Indicateurs Principaux
- **Taux de Recouvrement** : (Montant recouvré / Montant émis) × 100
- **Délai Moyen de Paiement** : Moyenne des jours entre émission et paiement
- **Nombre d'Impayés** : Avis en retard par ancienneté
- **Performance par Caissier** : Montants encaissés par période
- **Évolution Mensuelle** : Comparaison avec périodes précédentes

### Rapports Disponibles
- **Rôle d'Imposition** : Liste des contribuables et montants
- **État de Recouvrement** : Suivi des encaissements
- **Rapport d'Encaissements** : Détail par mode de paiement
- **Statistiques par Zone** : Performance géographique

## 🛠️ Maintenance et Support

### Tâches Automatiques (Cron)
- **Vérification des échéances** : Quotidienne
- **Génération des relances** : Quotidienne
- **Rapprochement bancaire** : Quotidienne
- **Vérification des exonérations** : Quotidienne

### Sauvegarde
- **Base de données** : Sauvegarde quotidienne recommandée
- **Documents** : Archivage des quittances et avis
- **Logs** : Conservation des traces d'audit

### Support
- **Documentation** : README, guides utilisateur
- **Formation** : Matériel de formation inclus
- **Maintenance** : Procédures de maintenance documentées

## 📝 Développement

### Méthodologie
- **Spec-Driven Development** : Spécifications → Plan → Tâches → Implémentation
- **Tests Automatisés** : Couverture > 80%
- **Code Quality** : Standards Odoo respectés
- **Git Workflow** : Branches par fonctionnalité

### Structure du Code
```
mairie_fiscalite/
├── models/          # 12 modèles de données
├── views/           # Vues Kanban, Dashboard, Charts
├── security/        # Groupes et droits d'accès
├── data/           # Données de base et barèmes
├── wizard/         # Assistants (Phase 5)
├── report/         # Rapports PDF (Phase 5)
└── static/         # CSS, JS, images
```

## 🎯 Roadmap

### Phase Actuelle (Phase 3 - Terminée)
- ✅ Modèles de données complets
- ✅ Vues Kanban, Dashboard, Charts
- ✅ Interface utilisateur moderne
- ✅ Intégrations fonctionnelles

### Prochaines Phases
- **Phase 4** : Tests et validation
- **Phase 5** : Wizards et rapports avancés
- **Phase 6** : Documentation et formation
- **Phase 7** : Déploiement production

## 📞 Contact et Support

### Équipe de Développement
- **Projet** : SAMA MAIRIE
- **Module** : mairie_fiscalite
- **Version** : 18.0.1.0.0
- **Licence** : LGPL-3

### Ressources
- **Documentation** : `/static/description/index.html`
- **Code Source** : Module intégré SAMA MAIRIE
- **Support** : Équipe SAMA MAIRIE Development Team

---

**© 2024 SAMA MAIRIE Development Team - Module développé selon la méthodologie Spec-Driven Development**