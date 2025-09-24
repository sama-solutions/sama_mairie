# Plan de Développement des Micro-Modules SAMA MAIRIE

## Vue d'ensemble du Projet

Ce document présente la stratégie de développement des 17 micro-modules pour la solution de gestion municipale SAMA MAIRIE, utilisant la méthodologie Spec-Driven Development avec Spec Kit.

## Architecture des Micro-Modules

### 1. Socle de Base (1 Micro-Module)
- **mairie_citoyen** ✅ (Déjà développé)
  - Gestion des citoyens, fiche membre, carte de citoyen
  - Sert de dépendance pour tous les autres modules

### 2. Compétences Transférées (9 Micro-Modules)
- **mairie_urbanisme** 🔄 (À développer)
- **mairie_environnement** 🔄 (À développer)
- **mairie_sante_social** 🔄 (À développer)
- **mairie_education_culture** 🔄 (À développer)
- **mairie_dev_eco** 🔄 (À développer)
- **mairie_domaine_forets** 🔄 (À développer)
- **mairie_protection_civile** 🔄 (À développer)
- **mairie_assainissement** 🔄 (À développer)
- **mairie_equipements** 🔄 (À développer)

### 3. Fonctions Administratives et Spécifiques (7 Micro-Modules)
- **mairie_etat_civil** ✅ (Déjà développé)
- **mairie_fiscalite** 🔄 (À développer)
- **mairie_police** 🔄 (À développer)
- **mairie_police_plainte** 🔄 (À développer)
- **mairie_services_citoyens** 🔄 (À développer)
- **mairie_gestion_interne** 🔄 (À développer)
- **mairie_contrats** 🔄 (À développer)

## Contraintes Techniques Odoo 18 CE

### Dépendances Autorisées
- **Socle sûr**: `base`, `mail`, `contacts`, `portal`
- **Modules fonctionnels CE**: `website`, `sale_management`, `purchase`, `stock`

### Modules Exclus
- ❌ `account` (comptabilité avancée)
- ❌ `social_media` (obsolète)
- ❌ `website_mail`, `website_sms`
- ❌ `website_payment` (configuration utilisateur)
- ❌ `account_consolidation`

### Standards Techniques
- **Python**: 3.11+
- **PostgreSQL**: 13+
- **Framework Frontend**: Owl.js (standard Odoo)
- **API**: REST pour intégrations externes
- **Vues**: Tag `<list>` avec `multi_edit="1"`
- **Port de développement**: 8084

## Fonctionnalités Transversales

### Interface Utilisateur
- ✅ **KANBAN** activé sur toutes les vues
- ✅ **DASHBOARD** avec métriques
- ✅ **CHARTS** pour l'analyse de données
- ✅ Vues liste avec en-têtes fixes
- ✅ Édition en masse

### Conformité Réglementaire Sénégal
- Recherche réglementaire pour chaque module
- Intégration des bonnes pratiques locales
- Respect des procédures administratives sénégalaises

## Stratégie de Développement

### Phase 1: Préparation (En cours)
1. ✅ Installation Spec Kit
2. ✅ Initialisation projet
3. 🔄 Constitution du projet
4. 🔄 Spécifications globales

### Phase 2: Développement Modulaire
- Développement standalone de chaque module
- Un module à la fois avec cycle complet:
  - Constitution → Spécification → Clarification → Plan → Tâches → Implémentation
- Tests autonomes sur port 8084

### Phase 3: Intégration
- Intégration progressive des modules
- Tests d'interopérabilité
- Validation globale

## Scripts de Test et Déploiement

### Structure des Scripts
```
sama_mairie/
├── spec_development/          # Spec Kit workspace
├── [module_name]/            # Module Odoo
│   ├── start_test.sh         # Script de démarrage test
│   ├── temp_scripts/         # Scripts temporaires
│   └── [structure Odoo]
```

### Cycle de Test
1. **Arrêt processus port 8084**
2. **Création base de données dédiée**
3. **Installation module**
4. **Tests fonctionnels**
5. **Revue logs**
6. **Corrections itératives**
7. **Redémarrage jusqu'à résolution**

## Prochaines Étapes

1. **Finaliser la constitution** avec les principes spécifiques Odoo 18 CE
2. **Créer les spécifications détaillées** pour le premier module
3. **Développer le premier module pilote** (mairie_urbanisme)
4. **Valider la méthodologie** avant passage à l'échelle
5. **Itérer sur les 15 modules restants**

## Ressources et Documentation

- **Spec Kit**: `/home/grand-as/psagsn/spec-kit/`
- **Modules existants**: `/home/grand-as/psagsn/custom_addons/sama_mairie/`
- **Workspace Spec**: `/home/grand-as/psagsn/custom_addons/sama_mairie/spec_development/`

---

*Document créé le $(date) pour le projet SAMA MAIRIE*