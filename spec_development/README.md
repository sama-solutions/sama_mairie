# SAMA MAIRIE - Développement avec Spec Kit

## Vue d'ensemble

Ce répertoire contient l'environnement de développement Spec-Driven pour les 17 micro-modules de gestion municipale SAMA MAIRIE, utilisant GitHub Spec Kit et optimisé pour Odoo 18 Community Edition.

## Structure du Projet

```
spec_development/
├── .claude/                    # Configuration Claude Code
│   └── commands/              # Commandes Spec Kit disponibles
├── .specify/                  # Configuration Spec Kit
│   ├── memory/               # Constitution et mémoire projet
│   ├── scripts/              # Scripts d'automatisation
│   └── templates/            # Templates de développement
├── module_test_manager.sh     # Script de gestion des tests
├── SAMA_MAIRIE_MODULES_PLAN.md # Plan général du projet
├── SPECIFICATION_MAIRIE_URBANISME.md # Spec du module urbanisme
└── README.md                 # Ce fichier
```

## Commandes Spec Kit Disponibles

### 1. `/constitution`
Établir ou modifier les principes directeurs du projet
```
/constitution Créer les principes de développement pour les modules municipaux sénégalais
```

### 2. `/specify`
Créer les spécifications fonctionnelles d'un module
```
/specify Développer le module mairie_urbanisme pour la gestion de l'urbanisme municipal au Sénégal
```

### 3. `/clarify`
Clarifier les zones d'ambiguïté avant la planification
```
/clarify
```

### 4. `/plan`
Créer le plan technique d'implémentation
```
/plan Utiliser Odoo 18 CE avec Python 3.11+, PostgreSQL 13+, framework Owl.js, vues Kanban/Dashboard/Charts
```

### 5. `/tasks`
Générer la liste des tâches d'implémentation
```
/tasks
```

### 6. `/implement`
Exécuter l'implémentation selon le plan
```
/implement
```

## Gestion des Tests

### Script de Test Automatisé

Le script `module_test_manager.sh` permet de tester les modules de manière autonome:

```bash
# Lister les modules disponibles
./module_test_manager.sh list

# Tester un module spécifique
./module_test_manager.sh test mairie_urbanisme

# Arrêter le test d'un module
./module_test_manager.sh stop mairie_urbanisme

# Nettoyer les ressources de test
./module_test_manager.sh cleanup
```

### Cycle de Test

1. **Arrêt automatique** des processus sur le port 8084
2. **Création** d'une base de données de test dédiée
3. **Installation** et activation du module
4. **Démarrage** d'Odoo en mode test
5. **Tests manuels** via l'interface web
6. **Logs** automatiques pour le débogage

### Configuration de Test

- **Port dédié**: 8084 (isolé des autres instances)
- **Base de données**: `sama_test_[module_name]`
- **Logs**: `/tmp/sama_mairie_logs/`
- **URL de test**: `http://localhost:8084`

## Modules à Développer

### ✅ Modules Existants
- `mairie_citoyen` - Socle de base (gestion des citoyens)
- `mairie_etat_civil` - État civil municipal

### 🔄 Modules à Développer (15)

#### Compétences Transférées (9)
1. `mairie_urbanisme` - Urbanisme et aménagement
2. `mairie_environnement` - Gestion environnementale
3. `mairie_sante_social` - Santé et action sociale
4. `mairie_education_culture` - Éducation et culture
5. `mairie_dev_eco` - Développement économique
6. `mairie_domaine_forets` - Domaines et forêts
7. `mairie_protection_civile` - Protection civile
8. `mairie_assainissement` - Assainissement
9. `mairie_equipements` - Équipements collectifs

#### Fonctions Administratives (6)
10. `mairie_fiscalite` - Fiscalité locale
11. `mairie_police` - Police municipale
12. `mairie_police_plainte` - Gestion des plaintes
13. `mairie_services_citoyens` - Guichet unique
14. `mairie_gestion_interne` - Gestion interne
15. `mairie_contrats` - Contrats et marchés

## Workflow de Développement

### Phase 1: Préparation
1. Lire la constitution du projet
2. Étudier la spécification du module
3. Effectuer la recherche réglementaire sénégalaise

### Phase 2: Spécification avec Spec Kit
1. Utiliser `/constitution` pour valider les principes
2. Utiliser `/specify` pour détailler les exigences
3. Utiliser `/clarify` pour résoudre les ambiguïtés
4. Utiliser `/plan` pour la conception technique
5. Utiliser `/tasks` pour la décomposition
6. Utiliser `/implement` pour le développement

### Phase 3: Test et Validation
1. Utiliser `module_test_manager.sh test [module]`
2. Effectuer les tests fonctionnels
3. Corriger les erreurs identifiées
4. Itérer jusqu'à validation complète

### Phase 4: Documentation
1. Documenter les spécificités du module
2. Créer les guides utilisateur
3. Préparer la formation

## Contraintes Techniques

### Odoo 18 CE - Dépendances Autorisées
- ✅ `base`, `mail`, `contacts`, `portal`
- ✅ `website`, `sale_management`, `purchase`, `stock`

### Modules Interdits
- ❌ `account` (comptabilité Enterprise)
- ❌ `social_media` (obsolète)
- ❌ `website_mail`, `website_sms`
- ❌ `website_payment` (configuration utilisateur)

### Standards Obligatoires
- **Python**: 3.11+
- **PostgreSQL**: 13+
- **Framework**: Owl.js
- **Vues**: Kanban, Dashboard, Charts activés
- **API**: REST pour intégrations

## Bonnes Pratiques

### Code
- Noms explicites et auto-documentés
- Respect des conventions Odoo
- Optimisation des performances
- Sécurité et validation des données

### Interface
- Vues Kanban pour le workflow
- Dashboards avec métriques
- Charts pour l'analyse
- Édition en masse (`multi_edit="1"`)

### Documentation
- Spécifications détaillées
- Code commenté
- Guides utilisateur
- Procédures de test

## Support et Maintenance

### Logs et Débogage
- Logs centralisés dans `/tmp/sama_mairie_logs/`
- Niveaux de log configurables
- Rotation automatique des logs

### Monitoring
- Surveillance des performances
- Alertes sur les erreurs
- Métriques d'utilisation

### Évolution
- Architecture modulaire évolutive
- Compatibilité ascendante
- Migration facilitée

## Ressources

### Documentation Technique
- [Odoo 18 CE Documentation](https://www.odoo.com/documentation/18.0/)
- [GitHub Spec Kit](https://github.com/github/spec-kit)
- [Constitution du Projet](/.specify/memory/constitution.md)

### Réglementation Sénégalaise
- Code de l'urbanisme du Sénégal
- Code général des collectivités locales
- Textes d'application spécifiques

### Formation
- Tutoriels Spec Kit
- Guides Odoo 18
- Bonnes pratiques municipales

---

*Environnement de développement optimisé pour l'excellence et la conformité réglementaire*