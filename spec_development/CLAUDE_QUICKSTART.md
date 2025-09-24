# Guide de Démarrage Rapide - Claude Code

## 🚀 Démarrage Immédiat

Vous êtes dans l'environnement de développement Spec-Driven pour les modules SAMA MAIRIE. Voici comment commencer immédiatement:

## 📋 Commandes Disponibles

### `/constitution`
Établir ou réviser les principes du projet
```
/constitution Réviser les principes de développement pour les modules municipaux sénégalais avec Odoo 18 CE
```

### `/specify`
Créer les spécifications d'un module
```
/specify Développer le module mairie_urbanisme pour la gestion de l'urbanisme municipal au Sénégal, incluant les autorisations d'urbanisme, le contrôle des constructions, et la planification urbaine
```

### `/clarify`
Clarifier les spécifications avant planification
```
/clarify
```

### `/plan`
Créer le plan technique
```
/plan Utiliser Odoo 18 CE avec Python 3.11+, PostgreSQL 13+, framework Owl.js. Activer Kanban, Dashboard et Charts sur toutes les vues. Respecter les contraintes CE (pas de module account). Port de test: 8084
```

### `/tasks`
Générer les tâches d'implémentation
```
/tasks
```

### `/implement`
Exécuter l'implémentation
```
/implement
```

## 🎯 Objectif Immédiat

**Développer le module `mairie_urbanisme`** - Premier module pilote pour valider la méthodologie.

## 📊 Contexte Projet

### Modules à Développer (17 total)
- ✅ **mairie_citoyen** (socle - déjà fait)
- ✅ **mairie_etat_civil** (déjà fait)
- 🎯 **mairie_urbanisme** (en cours - priorité 1)
- 🔄 **15 autres modules** (à planifier)

### Contraintes Techniques
- **Odoo 18 CE uniquement**
- **Dépendances autorisées**: `base`, `mail`, `contacts`, `portal`
- **Modules interdits**: `account`, `social_media`, etc.
- **UI obligatoire**: Kanban + Dashboard + Charts
- **Port de test**: 8084

### Réglementation
- **Code de l'urbanisme sénégalais**
- **Code des collectivités locales**
- **Bonnes pratiques administratives**

## 🛠️ Outils Disponibles

### Script de Test
```bash
# Tester le module une fois développé
./module_test_manager.sh test mairie_urbanisme
```

### Documentation
- `SAMA_MAIRIE_MODULES_PLAN.md` - Plan général
- `SPECIFICATION_MAIRIE_URBANISME.md` - Spec détaillée
- `.specify/memory/constitution.md` - Principes du projet

## 🎬 Action Recommandée

**Commencez par:**
```
/constitution Réviser et valider les principes de développement pour les modules municipaux sénégalais
```

Puis enchaînez avec:
```
/specify Développer le module mairie_urbanisme selon la spécification fournie
```

## 📁 Structure Cible du Module

```
mairie_urbanisme/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── urbanisme_dossier.py
│   ├── urbanisme_autorisation.py
│   ├── urbanisme_document.py
│   └── urbanisme_inspection.py
├── views/
│   ├── urbanisme_dossier_views.xml
│   ├── urbanisme_autorisation_views.xml
│   ├── urbanisme_dashboard.xml
│   └── urbanisme_menus.xml
├── security/
│   ├── ir.model.access.csv
│   └── urbanisme_security.xml
├── data/
│   └── urbanisme_data.xml
├── static/
│   └── description/
│       ├── icon.png
│       └── index.html
└── start_test.sh
```

## 🎯 Résultat Attendu

Un module Odoo 18 CE fonctionnel avec:
- ✅ Gestion des dossiers d'urbanisme
- ✅ Workflow des autorisations
- ✅ Vues Kanban/Dashboard/Charts
- ✅ Conformité réglementaire sénégalaise
- ✅ Tests automatisés sur port 8084

---

**Prêt à commencer? Utilisez `/constitution` pour démarrer!**