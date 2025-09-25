# 📚 DOCUMENTATION MODÈLES - SERVICES TECHNIQUES MUNICIPAUX

## 🎯 Vue d'Ensemble

Le module **mairie_services_techniques** implémente un système complet de gestion des services techniques municipaux pour les collectivités sénégalaises. Cette documentation détaille l'architecture des modèles, leurs relations et leurs fonctionnalités.

## 📋 Table des Matières

1. [Architecture Générale](#architecture-générale)
2. [Modèles Principaux](#modèles-principaux)
3. [Extensions Odoo](#extensions-odoo)
4. [Modèles de Configuration](#modèles-de-configuration)
5. [Modèles de Relations](#modèles-de-relations)
6. [Workflow et États](#workflow-et-états)
7. [Calculs et Utilitaires](#calculs-et-utilitaires)
8. [Notifications](#notifications)
9. [Sécurité et Permissions](#sécurité-et-permissions)
10. [API et Intégrations](#api-et-intégrations)

---

## 🏗️ Architecture Générale

### Principe de Conception

Le module suit une architecture modulaire basée sur :
- **Extension intelligente** des modules Odoo standard
- **Spécialisation municipale** avec adaptation au contexte sénégalais
- **Workflow métier** complet et configurable
- **Intégration native** avec l'écosystème SAMA MAIRIE

### Diagramme d'Architecture

```mermaid
graph TB
    A[st.intervention] --> B[project.project]
    A --> C[maintenance.equipment]
    A --> D[fleet.vehicle]
    A --> E[hr.employee]
    A --> F[mairie.commune]
    
    G[st.configuration] --> F
    H[st.notifications] --> A
    I[st.workflow.manager] --> A
    J[st.calculs.avances] --> A
    
    K[st.relations] --> A
    L[st.utilitaires] --> A
```

---

## 🏛️ Modèles Principaux

### 1. st.intervention (Cœur du Système)

**Fichier** : `models/st_intervention.py`

**Description** : Modèle central gérant toutes les interventions techniques municipales.

#### Caractéristiques Principales
- **100+ champs métier** couvrant tous les aspects d'une intervention
- **Workflow complet** avec 8 états et transitions contrôlées
- **Géolocalisation avancée** avec calculs de distance
- **Calculs automatiques** (coûts, durées, performances)
- **Intégration SAMA MAIRIE** complète

#### Champs Clés

| Groupe | Champs | Description |
|--------|--------|-------------|
| **Identification** | `numero_intervention`, `name`, `description` | Identification unique et descriptive |
| **Classification** | `type_intervention`, `domaine_technique`, `priorite_municipale` | Catégorisation métier |
| **Géolocalisation** | `coordonnees_gps`, `adresse_intervention`, `distance_base_km` | Localisation précise |
| **Planification** | `date_planifiee`, `duree_prevue_heures`, `date_debut_reelle` | Gestion temporelle |
| **Équipe** | `equipe_chef_id`, `agents_ids`, `vehicule_id` | Ressources humaines et matérielles |
| **Coûts** | `cout_main_oeuvre`, `cout_materiel`, `cout_total` | Gestion financière |
| **Qualité** | `qualite_execution`, `satisfaction_citoyen`, `note_globale` | Évaluation performance |

#### Méthodes Principales

```python
# Workflow
def action_planifier(self)
def action_commencer(self)
def action_terminer(self)
def action_valider(self)

# Calculs
def _compute_cout_total(self)
def _compute_duree_reelle(self)
def _compute_distance_base(self)

# Utilitaires
def get_interventions_urgentes(self)
def search_by_location(self, lat, lon, radius)
```

#### États du Workflow

1. **draft** : Brouillon (création)
2. **planifie** : Planifiée (équipe assignée)
3. **en_cours** : En cours d'exécution
4. **suspendue** : Temporairement suspendue
5. **terminee** : Terminée (en attente validation)
6. **validee** : Validée et clôturée
7. **annulee** : Annulée
8. **reportee** : Reportée à une date ultérieure

---

## 🔧 Extensions Odoo

### 1. project.project (Extension Services Techniques)

**Fichier** : `models/st_project_inherit.py`

**Description** : Extension du module Project d'Odoo pour les projets municipaux.

#### Nouveaux Champs
- **Spécificités municipales** : `st_type_service`, `st_domaine_principal`
- **Géolocalisation** : `st_zone_intervention`, `st_coordonnees_gps`
- **Budget municipal** : `st_budget_municipal`, `st_cout_realise`
- **Adaptation sénégalaise** : `st_saison_execution`, `st_contraintes_climatiques`

#### Méthodes Ajoutées
```python
def action_st_planifier_projet(self)
def action_st_generer_interventions(self)
def get_statistiques_projet(self)
```

### 2. maintenance.equipment (Extension Équipements Municipaux)

**Fichier** : `models/st_maintenance_inherit.py`

**Description** : Extension pour la gestion des équipements municipaux.

#### Nouveaux Champs
- **Classification municipale** : `maint_categorie_municipale`, `maint_sous_categorie`
- **Adaptation climatique** : `maint_resistance_climatique`, `maint_adaptation_locale`
- **Impact service public** : `maint_impact_service`, `maint_citoyens_impactes`
- **Coûts municipaux** : `maint_cout_acquisition`, `maint_budget_alloue`

#### Fonctionnalités Spéciales
- **Maintenance prédictive** basée sur l'historique
- **Alertes automatiques** selon criticité
- **Calculs de disponibilité** et fiabilité

### 3. fleet.vehicle (Extension Véhicules Municipaux)

**Fichier** : `models/st_fleet_inherit.py`

**Description** : Extension pour la gestion de la flotte municipale.

#### Nouveaux Champs
- **Classification municipale** : `fleet_service_affectation`, `fleet_type_municipal`
- **Adaptation climatique** : `fleet_climatisation`, `fleet_protection_poussiere`
- **Disponibilité** : `fleet_disponibilite`, `fleet_mission_actuelle`
- **Performance** : `fleet_consommation_reelle`, `fleet_taux_disponibilite`

#### Système de Réservation
```python
class FleetVehicleReservation(models.Model):
    _name = 'fleet.vehicle.reservation'
    # Gestion complète des réservations véhicules
```

---

## ⚙️ Modèles de Configuration

### 1. st.configuration (Configuration Globale)

**Fichier** : `models/st_configuration.py`

**Description** : Configuration centralisée par commune.

#### Sections de Configuration

| Section | Champs | Usage |
|---------|--------|-------|
| **Horaires** | `heure_debut_service`, `service_weekend` | Planification interventions |
| **Délais** | `delai_urgence_heures`, `delai_critique_heures` | SLA automatiques |
| **Coûts** | `taux_horaire_*`, `majoration_*` | Calculs financiers |
| **Climatique** | `periode_hivernage_*`, `adaptation_harmattan` | Spécificités sénégalaises |

#### Méthodes Utilitaires
```python
def get_taux_horaire(self, type_agent)
def get_delai_intervention(self, priorite)
def is_periode_hivernage(self, date=None)
def calculate_majoration(self, date_intervention, priorite)
```

### 2. Types de Référence

#### st.type.intervention
Définition des types d'interventions standards par domaine.

#### st.type.equipement
Catégorisation des équipements municipaux.

#### st.zone.climatique
Zones climatiques du Sénégal avec contraintes spécifiques.

---

## 🔗 Modèles de Relations

### 1. st.intervention.photo

**Description** : Gestion des photos d'interventions.

```python
type_photo = fields.Selection([
    ('avant', 'Avant Intervention'),
    ('pendant', 'Pendant Intervention'),
    ('apres', 'Après Intervention'),
    ('probleme', 'Problème Identifié'),
    ('solution', 'Solution Appliquée')
])
```

### 2. st.intervention.materiel

**Description** : Matériel utilisé dans les interventions.

### 3. st.intervention.cout.detail

**Description** : Détail des coûts par type et agent.

### 4. st.intervention.agent

**Description** : Relation agents-interventions avec rôles et évaluations.

---

## 🔄 Workflow et États

### 1. st.workflow.manager (Gestionnaire de Workflow)

**Fichier** : `models/st_workflow.py`

**Description** : Gestionnaire centralisé du workflow des interventions.

#### Fonctionnalités
- **Définition des états** et transitions autorisées
- **Validation des conditions** métier
- **Exécution automatique** des actions
- **Transitions programmées** (cron)

#### Conditions de Transition

```python
def validate_transition(self, intervention, new_state):
    # Vérification transition autorisée
    # Validation champs requis
    # Contrôle conditions métier
    # Vérification permissions
```

#### Actions Automatiques
- **Réservation véhicules** lors de la planification
- **Notifications équipes** selon priorité
- **Libération ressources** en fin d'intervention
- **Escalade automatique** des retards

### 2. Transitions Principales

| Transition | Conditions | Actions |
|------------|------------|---------|
| `draft → planifie` | Équipe + planning | Réservation véhicule |
| `planifie → en_cours` | Équipe disponible | Début mission |
| `en_cours → terminee` | Compte-rendu | Libération ressources |
| `terminee → validee` | Contrôle qualité | Clôture définitive |

---

## 🧮 Calculs et Utilitaires

### 1. st.calculs.avances (Calculs Avancés)

**Fichier** : `models/st_calculs.py`

**Description** : Méthodes de calculs complexes et algorithmes.

#### Calculs Géographiques
```python
def calculate_distance_haversine(self, lat1, lon1, lat2, lon2)
def calculate_zone_coverage(self, centre_lat, centre_lon, rayon_km, points_list)
def optimize_route(self, points_gps, depot_gps=None)
```

#### Calculs Temporels
```python
def calculate_working_hours(self, date_debut, date_fin, config=None)
def calculate_delay_penalty(self, date_prevue, date_reelle, priorite)
```

#### Calculs Financiers
```python
def calculate_cost_main_oeuvre(self, agents_data, duree_heures, date_intervention)
def calculate_cost_transport(self, distance_km, type_vehicule)
def calculate_roi_intervention(self, cout_intervention, benefices_estimes)
```

#### Calculs Statistiques
```python
def calculate_performance_stats(self, interventions)
def calculate_trend_analysis(self, data_points, periods)
```

#### Calculs Prédictifs
```python
def predict_maintenance_needs(self, equipement_id, horizon_jours=90)
def estimate_intervention_duration(self, type_intervention, domaine, complexite)
```

### 2. st.utilitaires (Utilitaires Système)

**Fichier** : `models/st_utilitaires.py`

**Description** : Fonctions utilitaires et outils système.

#### Recherche Avancée
```python
def search_interventions_advanced(self, criteria)
def get_interventions_by_location(self, latitude, longitude, radius_km)
def get_dashboard_data(self, commune_id=None, periode_jours=30)
```

#### Export/Import
```python
def export_interventions_excel(self, intervention_ids, format_export)
def import_equipements_csv(self, file_data, mapping_colonnes)
```

#### Rapports Automatisés
```python
def generate_rapport_mensuel(self, mois, annee, commune_id=None)
```

#### Maintenance Système
```python
def check_system_health(self)
def check_data_integrity(self)
def validate_configuration(self)
```

---

## 📢 Notifications

### 1. st.notifications (Gestionnaire de Notifications)

**Fichier** : `models/st_notifications.py`

**Description** : Système complet de notifications multi-canal.

#### Types de Notifications
- `intervention_urgente` : Interventions critiques
- `intervention_terminee` : Fin d'intervention
- `maintenance_due` : Maintenance préventive
- `retard_intervention` : Alertes retard
- `budget_depasse` : Dépassements budgétaires

#### Canaux de Diffusion
- **Email** : Templates personnalisables
- **SMS** : Messages courts (160 caractères)
- **Push** : Notifications mobiles
- **Interne** : Interface Odoo

#### Destinataires
- **Utilisateurs spécifiques**
- **Groupes d'utilisateurs**
- **Rôles métier** (chef équipe, superviseur, etc.)
- **Citoyens** (via mairie_citoyen)
- **Contacts externes**

#### Méthodes Principales
```python
def create_notification(self, type_notif, destinataire, message, **kwargs)
def action_envoyer(self)
def send_pending_notifications(self)  # Cron
```

#### Notifications Automatiques
```python
def notify_intervention_urgente(self, intervention)
def notify_intervention_terminee(self, intervention)
def notify_maintenance_due(self, equipement)
def notify_retard_intervention(self, intervention)
```

---

## 🔒 Sécurité et Permissions

### Groupes de Sécurité

| Groupe | Permissions | Description |
|--------|-------------|-------------|
| `st_employee` | Lecture | Employé services techniques |
| `st_agent_terrain` | Lecture/Écriture interventions | Agent terrain |
| `st_supervisor` | Validation/Planification | Superviseur équipe |
| `st_manager` | Gestion complète | Manager services |
| `st_admin` | Administration | Administrateur système |

### Règles d'Accès

#### Règles par Commune
```xml
<record id="st_intervention_commune_rule" model="ir.rule">
    <field name="name">Interventions par Commune</field>
    <field name="model_id" ref="model_st_intervention"/>
    <field name="domain_force">[('commune_id', 'in', user.employee_id.commune_ids.ids)]</field>
</record>
```

#### Règles par Équipe
```xml
<record id="st_intervention_equipe_rule" model="ir.rule">
    <field name="name">Interventions par Équipe</field>
    <field name="model_id" ref="model_st_intervention"/>
    <field name="domain_force">[('agents_ids', 'in', [user.employee_id.id])]</field>
</record>
```

### Permissions Spéciales

#### Validation Interventions
- Seuls les **superviseurs** peuvent valider
- Contrôle qualité **obligatoire** selon configuration

#### Gestion Budget
- **Managers** uniquement pour budgets > seuil
- Alertes automatiques dépassements

---

## 🔌 API et Intégrations

### Intégrations SAMA MAIRIE

#### mairie_citoyen
```python
# Lien signalements → interventions
signalement_id = fields.Many2one('mairie.signalement')
citoyen_demandeur_id = fields.Many2one('mairie.citoyen')

# Notifications citoyens
def _notify_citoyen_completion(self)
```

#### mairie_fiscalite
```python
# Intégration budgets communaux
def _get_budget_disponible_commune(self)
```

#### mairie_ressources_humaines_plus
```python
# Gestion équipes et compétences
equipe_chef_id = fields.Many2one('hr.employee')
agents_ids = fields.Many2many('hr.employee')
```

### API REST (Future)

#### Endpoints Prévus
- `GET /api/interventions` : Liste interventions
- `POST /api/interventions` : Création intervention
- `PUT /api/interventions/{id}/state` : Changement état
- `GET /api/dashboard/{commune_id}` : Données tableau de bord

### Webhooks

#### Événements Déclencheurs
- Création intervention urgente
- Fin d'intervention
- Dépassement délai
- Maintenance due

---

## 📊 Métriques et KPI

### KPI Principaux

| Métrique | Calcul | Objectif |
|----------|--------|----------|
| **Taux de completion** | Interventions terminées / Total | > 95% |
| **Délai moyen intervention** | Moyenne (date_fin - date_creation) | < 48h |
| **Satisfaction citoyenne** | Moyenne notes satisfaction | > 4/5 |
| **Respect budget** | Coût réel / Budget alloué | < 100% |
| **Disponibilité équipements** | Temps fonctionnel / Temps total | > 90% |

### Tableaux de Bord

#### Dashboard Opérationnel
- Interventions en cours
- Alertes urgentes
- Équipes disponibles
- Véhicules en mission

#### Dashboard Managérial
- KPI performance
- Tendances mensuelles
- Analyse coûts
- Satisfaction citoyenne

#### Dashboard Stratégique
- ROI interventions
- Prédictions maintenance
- Optimisation ressources
- Planification budgétaire

---

## 🧪 Tests et Qualité

### Tests Unitaires

**Fichier** : `tests/test_st_models_base.py`

#### Couverture Tests
- **Création modèles** : Validation données
- **Workflow complet** : Transitions états
- **Contraintes** : Validation règles métier
- **Calculs automatiques** : Précision algorithmes
- **Géolocalisation** : Calculs distances
- **Notifications** : Envoi multi-canal
- **Performance** : Statistiques
- **Utilitaires** : Fonctions système

#### Exécution Tests
```bash
# Tests complets
odoo-bin -d test_db -i mairie_services_techniques --test-enable

# Tests spécifiques
odoo-bin -d test_db --test-tags mairie_services_techniques
```

### Qualité Code

#### Standards Respectés
- **PEP 8** : Style Python
- **Odoo Guidelines** : Conventions Odoo
- **Documentation** : Docstrings complètes
- **Type Hints** : Annotations types
- **Logging** : Traces appropriées

#### Métriques Qualité
- **Complexité cyclomatique** : < 10
- **Couverture tests** : > 80%
- **Duplication code** : < 5%
- **Maintenabilité** : Index A

---

## 🚀 Déploiement et Maintenance

### Installation

```bash
# 1. Copier module
cp -r mairie_services_techniques /path/to/odoo/addons/

# 2. Mettre à jour liste modules
odoo-bin -d database --update-list

# 3. Installer module
odoo-bin -d database -i mairie_services_techniques
```

### Configuration Post-Installation

1. **Créer configurations** par commune
2. **Assigner permissions** aux utilisateurs
3. **Configurer séquences** si nécessaire
4. **Importer données** de référence
5. **Tester workflow** complet

### Maintenance

#### Tâches Cron Configurées
- **Transitions automatiques** : Toutes les 15 minutes
- **Notifications en attente** : Toutes les 5 minutes
- **Escalade retards** : Toutes les heures
- **Maintenance préventive** : Quotidien
- **Nettoyage données** : Hebdomadaire

#### Monitoring
- **Santé système** : `st.utilitaires.check_system_health()`
- **Intégrité données** : `st.constraints.check_data_integrity()`
- **Performance** : Logs et métriques

---

## 📈 Évolutions Futures

### Roadmap Technique

#### Version 2.0
- **Intelligence artificielle** : Prédiction pannes
- **IoT Integration** : Capteurs équipements
- **Mobile App** : Application terrain
- **API REST** : Intégrations tierces

#### Version 3.0
- **Machine Learning** : Optimisation routes
- **Blockchain** : Traçabilité interventions
- **Réalité augmentée** : Assistance terrain
- **Analytics avancés** : Big Data

### Améliorations Continues

#### Performance
- **Indexation** : Optimisation requêtes
- **Cache** : Mise en cache données
- **Parallélisation** : Traitements asynchrones

#### Fonctionnalités
- **Workflows personnalisables** : Configuration métier
- **Rapports avancés** : Business Intelligence
- **Intégrations étendues** : ERP, CRM, GIS

---

## 📞 Support et Contact

### Documentation Technique
- **Code source** : Commentaires inline
- **API Documentation** : Docstrings Python
- **Tests** : Exemples d'utilisation

### Support
- **Email** : support@sama-solutions.sn
- **Documentation** : docs.sama-solutions.sn
- **Formation** : formation@sama-solutions.sn

### Contribution
- **Guidelines** : CONTRIBUTING.md
- **Issues** : GitHub Issues
- **Pull Requests** : Processus de review

---

*Documentation générée automatiquement - Version 1.0*
*Dernière mise à jour : Décembre 2024*
*Module mairie_services_techniques - SAMA SOLUTIONS*