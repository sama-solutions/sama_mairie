# 🔧 Guide Technique SAMA MAIRIE Services Techniques

## 📋 Vue d'ensemble Technique

Ce guide technique détaille l'architecture, l'implémentation et les aspects techniques avancés du module SAMA MAIRIE Services Techniques.

### 🏗️ Architecture Système

```
┌─────────────────────────────────────────────────────────────┐
│                    SAMA MAIRIE ARCHITECTURE                 │
├─────────────────────────────────────────────────────────────┤
│  Frontend Layer                                             │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│  │   Web UI    │ │  Mobile App │ │  Dashboard  │          │
│  │  (Odoo)     │ │  (Native)   │ │ (Analytics) │          │
│  └─────────────┘ └─────────────┘ └─────────────┘          │
├─────────────────────────────────────────────────────────────┤
│  API Layer                                                  │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│  │  REST APIs  │ │ Mobile APIs │ │  Webhooks   │          │
│  │ (15+ endp.) │ │ (Sync/Off.) │ │ (Real-time) │          │
│  └─────────────┘ └─────────────┘ └─────────────┘          │
├─────────────────────────────────────────────────────────────┤
│  Business Logic Layer                                       │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│  │ Interventions│ │ Performance │ │ Analytics   │          │
│  │   Models    │ │   Engine    │ │  AI/ML      │          │
│  └─────────────┘ └─────────────┘ └─────────────┘          │
├─────────────────────────────────────────────────────────────┤
│  Integration Layer                                          │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│  │ SIG Connect │ │ External    │ │ IoT Sensors │          │
│  │ (8 types)   │ │ Systems     │ │ (Real-time) │          │
│  └─────────────┘ └─────────────┘ └─────────────┘          │
├─────────────────────────────────────────────────────────────┤
│  Data Layer                                                 │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│  │ PostgreSQL  │ │   PostGIS   │ │   Redis     │          │
│  │ (Primary)   │ │ (Geo Data)  │ │  (Cache)    │          │
│  └─────────────┘ └─────────────┘ └─────────────┘          │
└─────────────────────────────────────────────────────────────┘
```

## 🗂️ Structure Modèles de Données

### 📊 Modèles Principaux

#### 1. **st.intervention** - Cœur du Système
```python
# Champs principaux
- reference: Char (auto-généré)
- name: Char (calculé automatiquement)
- commune_id: Many2one('mairie.commune')
- description_probleme: Text
- domaine_technique: Selection (voirie, eclairage, etc.)
- type_intervention: Selection (curative, preventive, urgence)
- priorite_municipale: Selection (faible → critique)
- state: Selection (draft → terminee)

# Géolocalisation
- adresse_intervention: Char
- coordonnees_gps: Char (format: "lat,lng")
- zone_geographique: Char

# Planification et Exécution
- date_creation: Datetime (auto)
- date_planifiee: Datetime
- date_debut_reelle: Datetime
- date_fin_reelle: Datetime
- duree_prevue_heures: Float
- duree_reelle_heures: Float (calculé)

# Ressources
- agents_ids: Many2many('hr.employee')
- vehicules_ids: Many2many('fleet.vehicle')
- equipements_ids: Many2many('maintenance.equipment')

# Financier
- cout_estime: Monetary
- cout_total: Monetary
- budget_alloue: Monetary

# Qualité et Satisfaction
- satisfaction_citoyen: Selection (1-5)
- note_qualite_execution: Float (0-10)
- photos_avant_ids: One2many('ir.attachment')
- photos_apres_ids: One2many('ir.attachment')
```

#### 2. **st.performance** - Analytics et KPI
```python
# Identification
- commune_id: Many2one('mairie.commune')
- date_mesure: Date
- periode_type: Selection (jour, semaine, mois, trimestre, annee)

# KPI Principaux (50+ indicateurs)
- nb_interventions_total: Integer
- nb_interventions_terminees: Integer
- taux_completion: Float (calculé)
- duree_moyenne_intervention: Float
- satisfaction_moyenne: Float
- cout_total_interventions: Monetary
- cout_moyen_intervention: Monetary (calculé)

# Performance par Domaine
- performance_voirie: Float (0-10)
- performance_eclairage: Float (0-10)
- performance_dechets: Float (0-10)
- performance_espaces_verts: Float (0-10)
- performance_signalisation: Float (0-10)

# Scores Globaux
- score_performance_global: Float (0-100, calculé)
- niveau_performance: Selection (faible → excellent)
- evolution_vs_periode_precedente: Float (%)

# Intelligence Artificielle
- predictions_json: Text (prédictions ML)
- recommandations_ia: Text (recommandations auto)
- anomalies_detectees: Integer
- score_maturite_digitale: Float
```

#### 3. **st.analytics** - Intelligence Artificielle
```python
# Configuration Analyse
- type_analyse: Selection (predictive, anomaly, comparative, optimization)
- algorithme_utilise: Selection (regression, clustering, neural_network, etc.)
- commune_id: Many2one('mairie.commune')
- periode_analysee_debut: Date
- periode_analysee_fin: Date

# Résultats IA
- statut_analyse: Selection (en_cours, terminee, erreur)
- predictions_json: Text (résultats prédictions)
- precision_predictions: Float (%)
- r_squared: Float (qualité modèle)
- anomalies_json: Text (anomalies détectées)
- clusters_json: Text (clustering résultats)

# Qualité Données
- qualite_donnees: Float (0-100)
- completude_donnees: Float (%)
- coherence_donnees: Float (%)
```

### 🏗️ Modèles Infrastructure

#### 4. **st.voie** - Voirie Municipale
```python
# Identification
- name: Char (nom voie)
- type_voie: Selection (route, rue, avenue, boulevard, etc.)
- commune_id: Many2one('mairie.commune')

# Caractéristiques Techniques
- longueur_metres: Float
- largeur_metres: Float
- surface_m2: Float (calculé)
- type_revetement: Selection (bitume, laterite, pave, beton)
- etat_general: Selection (excellent → tres_mauvais)
- date_derniere_renovation: Date

# Géolocalisation
- coordonnees_debut: Char
- coordonnees_fin: Char
- trace_gps: Text (polyline GPS)

# Maintenance
- frequence_entretien_mois: Integer
- cout_entretien_annuel: Monetary
- prochaine_maintenance: Date (calculé)
```

#### 5. **st.point_lumineux** - Éclairage Public
```python
# Identification
- reference: Char (auto-généré)
- type_luminaire: Selection (led, sodium, halogene, solaire)
- puissance_watts: Integer
- commune_id: Many2one('mairie.commune')

# Localisation
- voie_id: Many2one('st.voie')
- coordonnees_gps: Char
- adresse: Char

# État et Maintenance
- etat_fonctionnel: Selection (fonctionnel, defaillant, hors_service)
- date_installation: Date
- date_derniere_maintenance: Date
- consommation_kwh_mois: Float
- cout_energie_annuel: Monetary (calculé)

# Optimisation Énergétique
- horaire_allumage: Time
- horaire_extinction: Time
- capteur_presence: Boolean
- economie_energie_pourcentage: Float
```

### 📱 Modèles Mobile et Synchronisation

#### 6. **st.mobile.device** - Appareils Mobiles
```python
# Identification Appareil
- device_id: Char (unique)
- user_id: Many2one('res.users')
- device_name: Char
- platform: Selection (android, ios, web)
- app_version: Char

# Synchronisation
- sync_enabled: Boolean
- last_sync: Datetime
- auto_sync_interval: Integer (minutes)
- offline_mode_enabled: Boolean

# Géolocalisation
- location_enabled: Boolean
- last_known_location: Char
- location_accuracy: Float (mètres)

# Notifications
- push_notifications_enabled: Boolean
- push_token: Char
- notification_preferences: Text (JSON)

# Statistiques
- total_interventions: Integer (calculé)
- total_sync_sessions: Integer (calculé)
- is_online: Boolean (calculé)
```

### 🗺️ Modèles SIG et Géolocalisation

#### 7. **st.sig.connector** - Connecteurs SIG
```python
# Configuration Connecteur
- name: Char
- sig_type: Selection (arcgis, qgis, geoserver, wms, wfs, etc.)
- server_url: Char
- authentication_type: Selection (none, basic, bearer, api_key, oauth2)

# Connexion
- connection_status: Selection (unknown, connected, error, timeout)
- last_connection_test: Datetime
- timeout_seconds: Integer
- max_retries: Integer

# Statistiques
- total_requests: Integer
- successful_requests: Integer
- success_rate: Float (calculé)
```

## 🔌 Architecture APIs

### 📡 APIs REST Principales

#### 1. **Interventions API** (`/api/st/interventions`)
```http
GET    /api/st/interventions              # Liste avec filtres
POST   /api/st/interventions              # Création
GET    /api/st/interventions/{id}         # Détail
PUT    /api/st/interventions/{id}         # Mise à jour
DELETE /api/st/interventions/{id}         # Suppression
PUT    /api/st/interventions/{id}/state   # Changement état
POST   /api/st/interventions/{id}/photos  # Upload photos
```

**Exemple Réponse GET:**
```json
{
  "status": "success",
  "data": {
    "interventions": [
      {
        "id": 123,
        "reference": "INT-2024-001",
        "name": "Réparation nid-de-poule Avenue Bourguiba",
        "state": "en_cours",
        "priority": "haute",
        "domain": "voirie",
        "location": {
          "address": "Avenue Bourguiba, Dakar",
          "coordinates": "14.6928,-17.4467",
          "commune": "Dakar"
        },
        "dates": {
          "created": "2024-01-15T08:30:00Z",
          "planned": "2024-01-16T09:00:00Z",
          "started": "2024-01-16T09:15:00Z",
          "deadline": "2024-01-16T17:00:00Z"
        },
        "costs": {
          "estimated": 150000,
          "actual": 165000,
          "currency": "XOF"
        },
        "team": {
          "agents": [
            {"id": 45, "name": "Mamadou Diop"},
            {"id": 67, "name": "Fatou Sall"}
          ],
          "vehicles": [
            {"id": 12, "name": "Camion Benne CB-001"}
          ]
        },
        "quality": {
          "citizen_satisfaction": 4,
          "execution_rating": 8.5,
          "completion_percentage": 75
        }
      }
    ],
    "pagination": {
      "total": 156,
      "page": 1,
      "per_page": 20,
      "pages": 8,
      "has_next": true,
      "has_prev": false
    }
  },
  "meta": {
    "timestamp": "2024-01-16T10:30:00Z",
    "version": "1.0.0",
    "request_id": "req_abc123"
  }
}
```

#### 2. **Analytics API** (`/api/st/analytics`)
```http
GET    /api/st/analytics/dashboard        # KPI dashboard
POST   /api/st/analytics/predict          # Lancement prédiction
GET    /api/st/analytics/anomalies        # Détection anomalies
GET    /api/st/analytics/performance      # Données performance
POST   /api/st/analytics/optimize         # Optimisation IA
```

#### 3. **Géolocalisation API** (`/api/st/geo`)
```http
GET    /api/st/geo/interventions          # Interventions GeoJSON
GET    /api/st/geo/nearby                 # Proximité
POST   /api/st/geo/optimize               # Optimisation itinéraires
GET    /api/st/geo/heatmap               # Carte chaleur
```

### 📱 APIs Mobile Spécialisées

#### 1. **Authentification Mobile** (`/api/mobile/auth`)
```http
POST   /api/mobile/auth/login             # Connexion
POST   /api/mobile/auth/refresh           # Refresh token
POST   /api/mobile/auth/logout            # Déconnexion
GET    /api/mobile/auth/profile           # Profil utilisateur
```

#### 2. **Synchronisation** (`/api/mobile/sync`)
```http
GET    /api/mobile/sync/download          # Téléchargement données
POST   /api/mobile/sync/upload            # Upload données offline
GET    /api/mobile/sync/status            # État synchronisation
POST   /api/mobile/sync/conflict          # Résolution conflits
```

**Exemple Sync Download:**
```json
{
  "status": "success",
  "data": {
    "user_profile": {
      "id": 45,
      "name": "Mamadou Diop",
      "role": "agent_terrain",
      "permissions": ["intervention_update", "photo_upload"]
    },
    "communes": [
      {
        "id": 1,
        "name": "Dakar",
        "coordinates": "14.6928,-17.4467"
      }
    ],
    "reference_data": {
      "priorities": ["faible", "normale", "haute", "urgente", "critique"],
      "domains": ["voirie", "eclairage", "dechets", "espaces_verts"],
      "states": ["draft", "planifie", "en_cours", "terminee", "annulee"]
    },
    "interventions": [
      {
        "id": 123,
        "reference": "INT-2024-001",
        "title": "Réparation nid-de-poule",
        "state": "planifie",
        "priority": "haute",
        "location": {
          "address": "Avenue Bourguiba",
          "coordinates": "14.6928,-17.4467"
        },
        "timing": {
          "planned": "2024-01-16T09:00:00Z",
          "deadline": "2024-01-16T17:00:00Z"
        },
        "offline_data": {
          "materials": ["Bitume", "Sable", "Gravier"],
          "tools": ["Pelle", "Compacteur"],
          "checklist": [
            "Sécuriser zone",
            "Nettoyer surface",
            "Appliquer matériau",
            "Compacter",
            "Vérifier qualité"
          ]
        }
      }
    ],
    "sync_metadata": {
      "timestamp": "2024-01-16T10:30:00Z",
      "version": "1.0.0",
      "next_sync": "2024-01-16T11:00:00Z"
    }
  }
}
```

## 🧠 Intelligence Artificielle et Analytics

### 🔮 Algorithmes Prédictifs

#### 1. **Prédiction Charge Travail**
```python
def predict_workload(commune_id, horizon_days=30):
    """
    Prédiction charge de travail basée sur:
    - Historique interventions
    - Saisonnalité (hivernage, harmattan)
    - Événements planifiés
    - Tendances démographiques
    """
    
    # Récupération données historiques
    historical_data = get_historical_interventions(commune_id, days=365)
    
    # Features engineering
    features = extract_features(historical_data)
    # - Jour semaine, mois, saison
    # - Météo (pluviométrie, température)
    # - Événements (fêtes, élections)
    # - Tendance population
    
    # Modèle ML (Random Forest + LSTM)
    model = load_prediction_model('workload_v2.pkl')
    predictions = model.predict(features, horizon=horizon_days)
    
    return {
        'predictions': predictions,
        'confidence': calculate_confidence(predictions),
        'recommendations': generate_recommendations(predictions)
    }
```

#### 2. **Détection Anomalies Temps Réel**
```python
def detect_anomalies_realtime(commune_id):
    """
    Détection anomalies basée sur:
    - Isolation Forest
    - Statistical Process Control
    - Pattern Recognition
    """
    
    # Métriques temps réel
    current_metrics = get_current_metrics(commune_id)
    
    # Modèles détection
    isolation_forest = load_model('anomaly_isolation.pkl')
    spc_model = load_model('anomaly_spc.pkl')
    
    # Détection multi-algorithmes
    anomalies = []
    
    # Isolation Forest
    if isolation_forest.predict([current_metrics])[0] == -1:
        anomalies.append({
            'type': 'statistical_outlier',
            'severity': 'medium',
            'algorithm': 'isolation_forest'
        })
    
    # SPC Control Charts
    spc_result = spc_model.check_control_limits(current_metrics)
    if not spc_result['in_control']:
        anomalies.append({
            'type': 'process_deviation',
            'severity': 'high',
            'algorithm': 'spc'
        })
    
    return {
        'anomalies': anomalies,
        'risk_level': calculate_risk_level(anomalies),
        'actions': suggest_actions(anomalies)
    }
```

#### 3. **Optimisation Itinéraires**
```python
def optimize_routes(interventions, vehicles, constraints):
    """
    Optimisation itinéraires avec:
    - Vehicle Routing Problem (VRP)
    - Genetic Algorithm
    - Real-time traffic data
    """
    
    # Matrice distances
    distance_matrix = calculate_distance_matrix(interventions)
    
    # Contraintes
    # - Capacité véhicules
    # - Horaires interventions
    # - Compétences équipes
    # - Priorités urgences
    
    # Algorithme génétique
    ga_optimizer = GeneticAlgorithm(
        population_size=100,
        generations=500,
        mutation_rate=0.1
    )
    
    optimal_routes = ga_optimizer.solve(
        distance_matrix=distance_matrix,
        vehicles=vehicles,
        constraints=constraints
    )
    
    return {
        'routes': optimal_routes,
        'total_distance': calculate_total_distance(optimal_routes),
        'estimated_time': calculate_total_time(optimal_routes),
        'cost_savings': calculate_savings(optimal_routes)
    }
```

### 📊 KPI et Métriques Avancées

#### 1. **Score Performance Global**
```python
def calculate_global_performance_score(commune_id, period):
    """
    Calcul score performance global (0-100) basé sur:
    - Efficacité opérationnelle (30%)
    - Satisfaction citoyenne (25%)
    - Optimisation coûts (20%)
    - Innovation digitale (15%)
    - Impact environnemental (10%)
    """
    
    metrics = get_period_metrics(commune_id, period)
    
    # Efficacité opérationnelle
    efficiency_score = calculate_efficiency_score(metrics)
    # - Taux completion interventions
    # - Respect délais
    # - Productivité équipes
    
    # Satisfaction citoyenne
    satisfaction_score = calculate_satisfaction_score(metrics)
    # - Notes satisfaction
    # - Temps réponse signalements
    # - Qualité exécution
    
    # Optimisation coûts
    cost_score = calculate_cost_optimization_score(metrics)
    # - Respect budgets
    # - Coût par intervention
    # - ROI investissements
    
    # Innovation digitale
    digital_score = calculate_digital_maturity_score(metrics)
    # - Utilisation mobile
    # - Automatisation processus
    # - Analytics utilisation
    
    # Impact environnemental
    environmental_score = calculate_environmental_score(metrics)
    # - Émissions CO2
    # - Économies énergie
    # - Recyclage matériaux
    
    global_score = (
        efficiency_score * 0.30 +
        satisfaction_score * 0.25 +
        cost_score * 0.20 +
        digital_score * 0.15 +
        environmental_score * 0.10
    )
    
    return {
        'global_score': global_score,
        'level': get_performance_level(global_score),
        'breakdown': {
            'efficiency': efficiency_score,
            'satisfaction': satisfaction_score,
            'cost': cost_score,
            'digital': digital_score,
            'environmental': environmental_score
        },
        'recommendations': generate_improvement_recommendations(global_score)
    }
```

## 🔒 Sécurité et Conformité

### 🛡️ Architecture Sécurité

#### 1. **Authentification Multi-Niveaux**
```python
# Groupes sécurité hiérarchiques
SECURITY_GROUPS = {
    'st_admin': {
        'level': 5,
        'permissions': ['all'],
        'description': 'Administrateur système complet'
    },
    'st_manager': {
        'level': 4,
        'permissions': ['read', 'write', 'analytics', 'reports'],
        'description': 'Manager services techniques'
    },
    'st_chef_equipe': {
        'level': 3,
        'permissions': ['read', 'write_assigned', 'team_management'],
        'description': 'Chef équipe terrain'
    },
    'st_agent_terrain': {
        'level': 2,
        'permissions': ['read_assigned', 'update_progress', 'mobile'],
        'description': 'Agent terrain mobile'
    },
    'st_consultant': {
        'level': 1,
        'permissions': ['read', 'reports'],
        'description': 'Consultant lecture seule'
    }
}
```

#### 2. **Règles d'Accès Dynamiques**
```xml
<!-- Règle accès interventions par commune -->
<record id="rule_intervention_commune" model="ir.rule">
    <field name="name">Interventions par Commune</field>
    <field name="model_id" ref="model_st_intervention"/>
    <field name="domain_force">
        [('commune_id', 'in', user.commune_ids.ids)]
    </field>
    <field name="groups" eval="[(4, ref('group_st_manager'))]"/>
</record>

<!-- Règle accès interventions assignées -->
<record id="rule_intervention_assigned" model="ir.rule">
    <field name="name">Interventions Assignées</field>
    <field name="model_id" ref="model_st_intervention"/>
    <field name="domain_force">
        [('agents_ids', 'in', [user.employee_id.id])]
    </field>
    <field name="groups" eval="[(4, ref('group_st_agent_terrain'))]"/>
</record>
```

#### 3. **Chiffrement Données Sensibles**
```python
from cryptography.fernet import Fernet

class EncryptedField(fields.Text):
    """Champ texte chiffré automatiquement"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.encryption_key = self._get_encryption_key()
    
    def _get_encryption_key(self):
        """Récupération clé chiffrement depuis config"""
        return os.environ.get('SAMA_ENCRYPTION_KEY', Fernet.generate_key())
    
    def convert_to_column(self, value, record, values=None, validate=True):
        """Chiffrement avant stockage"""
        if value:
            fernet = Fernet(self.encryption_key)
            encrypted_value = fernet.encrypt(value.encode())
            return encrypted_value.decode()
        return value
    
    def convert_to_cache(self, value, record, validate=True):
        """Déchiffrement après lecture"""
        if value:
            fernet = Fernet(self.encryption_key)
            decrypted_value = fernet.decrypt(value.encode())
            return decrypted_value.decode()
        return value
```

### 🔐 Conformité RGPD

#### 1. **Gestion Consentements**
```python
class StGdprConsent(models.Model):
    """Gestion consentements RGPD"""
    
    _name = 'st.gdpr.consent'
    _description = 'Consentement RGPD'
    
    user_id = fields.Many2one('res.users', required=True)
    consent_type = fields.Selection([
        ('data_processing', 'Traitement Données'),
        ('geolocation', 'Géolocalisation'),
        ('analytics', 'Analytics'),
        ('marketing', 'Marketing')
    ])
    consent_given = fields.Boolean('Consentement Donné')
    consent_date = fields.Datetime('Date Consentement')
    withdrawal_date = fields.Datetime('Date Retrait')
    legal_basis = fields.Text('Base Légale')
```

#### 2. **Export Données Personnelles**
```python
def export_personal_data(self, user_id):
    """Export données personnelles RGPD"""
    
    user = self.env['res.users'].browse(user_id)
    
    personal_data = {
        'user_info': {
            'name': user.name,
            'email': user.email,
            'phone': user.phone,
            'creation_date': user.create_date
        },
        'interventions': [],
        'activities': [],
        'locations': []
    }
    
    # Interventions liées
    interventions = self.env['st.intervention'].search([
        ('agents_ids.user_id', '=', user_id)
    ])
    
    for intervention in interventions:
        personal_data['interventions'].append({
            'reference': intervention.reference,
            'date': intervention.date_creation,
            'location': intervention.adresse_intervention,
            'role': 'agent_assigned'
        })
    
    # Activités mobiles
    activities = self.env['st.mobile.activity'].search([
        ('user_id', '=', user_id)
    ])
    
    for activity in activities:
        personal_data['activities'].append({
            'type': activity.activity_type,
            'timestamp': activity.timestamp,
            'location': activity.location_gps
        })
    
    return personal_data
```

## 🚀 Performance et Optimisation

### ⚡ Optimisations Base de Données

#### 1. **Index Optimisés**
```sql
-- Index géospatial pour coordonnées GPS
CREATE INDEX idx_intervention_coordinates_gist 
ON st_intervention USING GIST (
    ST_Point(
        CAST(split_part(coordonnees_gps, ',', 2) AS FLOAT),
        CAST(split_part(coordonnees_gps, ',', 1) AS FLOAT)
    )
);

-- Index composite pour recherches fréquentes
CREATE INDEX idx_intervention_commune_state_priority 
ON st_intervention (commune_id, state, priorite_municipale);

-- Index partiel pour interventions actives
CREATE INDEX idx_intervention_active 
ON st_intervention (date_creation, state) 
WHERE state IN ('planifie', 'en_cours');

-- Index pour recherche textuelle
CREATE INDEX idx_intervention_description_gin 
ON st_intervention USING GIN (
    to_tsvector('french', description_probleme)
);
```

#### 2. **Requêtes Optimisées**
```python
def get_interventions_optimized(commune_id, filters=None):
    """Requête optimisée avec préchargement relations"""
    
    domain = [('commune_id', '=', commune_id)]
    
    if filters:
        if filters.get('state'):
            domain.append(('state', 'in', filters['state']))
        if filters.get('priority'):
            domain.append(('priorite_municipale', 'in', filters['priority']))
        if filters.get('date_from'):
            domain.append(('date_creation', '>=', filters['date_from']))
    
    # Préchargement relations pour éviter N+1 queries
    interventions = self.env['st.intervention'].search(domain).with_prefetch([
        'commune_id',
        'agents_ids',
        'vehicules_ids',
        'equipements_ids'
    ])
    
    return interventions
```

#### 3. **Cache Redis**
```python
import redis
import json
from functools import wraps

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def cache_result(expiration=3600):
    """Décorateur cache Redis"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Génération clé cache
            cache_key = f"sama_mairie:{func.__name__}:{hash(str(args) + str(kwargs))}"
            
            # Vérification cache
            cached_result = redis_client.get(cache_key)
            if cached_result:
                return json.loads(cached_result)
            
            # Exécution fonction
            result = func(*args, **kwargs)
            
            # Stockage cache
            redis_client.setex(
                cache_key, 
                expiration, 
                json.dumps(result, default=str)
            )
            
            return result
        return wrapper
    return decorator

@cache_result(expiration=1800)  # 30 minutes
def get_dashboard_stats(commune_id):
    """Stats dashboard avec cache"""
    return calculate_dashboard_metrics(commune_id)
```

### 📊 Monitoring et Observabilité

#### 1. **Métriques Système**
```python
import psutil
import time
from prometheus_client import Counter, Histogram, Gauge

# Métriques Prometheus
REQUEST_COUNT = Counter('sama_mairie_requests_total', 'Total requests', ['method', 'endpoint'])
REQUEST_DURATION = Histogram('sama_mairie_request_duration_seconds', 'Request duration')
ACTIVE_INTERVENTIONS = Gauge('sama_mairie_active_interventions', 'Active interventions')

def monitor_system_metrics():
    """Collecte métriques système"""
    
    # CPU et mémoire
    cpu_percent = psutil.cpu_percent()
    memory_percent = psutil.virtual_memory().percent
    
    # Base de données
    db_connections = get_db_connection_count()
    db_size = get_database_size()
    
    # Application
    active_users = get_active_users_count()
    pending_interventions = get_pending_interventions_count()
    
    # Export métriques
    metrics = {
        'system': {
            'cpu_percent': cpu_percent,
            'memory_percent': memory_percent,
            'timestamp': time.time()
        },
        'database': {
            'connections': db_connections,
            'size_mb': db_size,
            'query_time_avg': get_avg_query_time()
        },
        'application': {
            'active_users': active_users,
            'pending_interventions': pending_interventions,
            'api_requests_per_minute': get_api_requests_rate()
        }
    }
    
    return metrics
```

#### 2. **Alertes Automatiques**
```python
def check_system_health():
    """Vérification santé système avec alertes"""
    
    alerts = []
    metrics = monitor_system_metrics()
    
    # Alertes CPU
    if metrics['system']['cpu_percent'] > 80:
        alerts.append({
            'level': 'warning',
            'type': 'high_cpu',
            'message': f"CPU usage: {metrics['system']['cpu_percent']}%"
        })
    
    # Alertes mémoire
    if metrics['system']['memory_percent'] > 85:
        alerts.append({
            'level': 'critical',
            'type': 'high_memory',
            'message': f"Memory usage: {metrics['system']['memory_percent']}%"
        })
    
    # Alertes base de données
    if metrics['database']['connections'] > 80:
        alerts.append({
            'level': 'warning',
            'type': 'high_db_connections',
            'message': f"DB connections: {metrics['database']['connections']}"
        })
    
    # Envoi alertes
    for alert in alerts:
        send_alert_notification(alert)
    
    return alerts
```

## 🔧 Maintenance et Déploiement

### 🚀 Déploiement Continu

#### 1. **Pipeline CI/CD**
```yaml
# .gitlab-ci.yml
stages:
  - test
  - security
  - build
  - deploy

variables:
  POSTGRES_DB: sama_mairie_test
  POSTGRES_USER: odoo
  POSTGRES_PASSWORD: test

test_unit:
  stage: test
  script:
    - python -m pytest mairie_services_techniques/tests/test_*.py
    - coverage report --fail-under=80
  coverage: '/TOTAL.*\s+(\d+%)$/'

security_scan:
  stage: security
  script:
    - bandit -r mairie_services_techniques/
    - safety check
    - semgrep --config=auto mairie_services_techniques/

build_image:
  stage: build
  script:
    - docker build -t sama-mairie:$CI_COMMIT_SHA .
    - docker push $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA

deploy_production:
  stage: deploy
  script:
    - kubectl set image deployment/sama-mairie app=$CI_REGISTRY_IMAGE:$CI_COMMIT_SHA
    - kubectl rollout status deployment/sama-mairie
  only:
    - main
```

#### 2. **Configuration Kubernetes**
```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: sama-mairie
spec:
  replicas: 3
  selector:
    matchLabels:
      app: sama-mairie
  template:
    metadata:
      labels:
        app: sama-mairie
    spec:
      containers:
      - name: app
        image: sama-mairie:latest
        ports:
        - containerPort: 8069
        env:
        - name: DB_HOST
          value: "postgresql-service"
        - name: DB_NAME
          value: "sama_mairie"
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /web/health
            port: 8069
          initialDelaySeconds: 60
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: /web/health
            port: 8069
          initialDelaySeconds: 30
          periodSeconds: 10
```

### 🔄 Sauvegardes et Récupération

#### 1. **Script Sauvegarde Automatique**
```bash
#!/bin/bash
# backup_sama_mairie.sh

BACKUP_DIR="/var/backups/sama_mairie"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
RETENTION_DAYS=30

# Sauvegarde base de données
pg_dump sama_mairie | gzip > "$BACKUP_DIR/db_$TIMESTAMP.sql.gz"

# Sauvegarde fichiers
tar -czf "$BACKUP_DIR/files_$TIMESTAMP.tar.gz" /var/lib/odoo

# Sauvegarde configuration
tar -czf "$BACKUP_DIR/config_$TIMESTAMP.tar.gz" /etc/odoo

# Nettoyage anciennes sauvegardes
find "$BACKUP_DIR" -name "*.gz" -mtime +$RETENTION_DAYS -delete

# Vérification intégrité
gzip -t "$BACKUP_DIR/db_$TIMESTAMP.sql.gz"
if [ $? -eq 0 ]; then
    echo "Sauvegarde réussie: $TIMESTAMP"
else
    echo "ERREUR: Sauvegarde corrompue: $TIMESTAMP"
    exit 1
fi
```

#### 2. **Plan Récupération Désastre**
```bash
#!/bin/bash
# disaster_recovery.sh

BACKUP_FILE="$1"
RECOVERY_MODE="$2"  # full|partial|config

case $RECOVERY_MODE in
    "full")
        # Arrêt services
        systemctl stop sama-mairie nginx
        
        # Restauration base de données
        dropdb sama_mairie
        createdb sama_mairie
        gunzip -c "$BACKUP_FILE" | psql sama_mairie
        
        # Restauration fichiers
        tar -xzf "files_backup.tar.gz" -C /
        
        # Redémarrage services
        systemctl start postgresql sama-mairie nginx
        ;;
    "partial")
        # Restauration données uniquement
        psql sama_mairie < "$BACKUP_FILE"
        ;;
    "config")
        # Restauration configuration
        tar -xzf "$BACKUP_FILE" -C /etc/
        systemctl restart sama-mairie
        ;;
esac
```

---

## 📞 Support Technique

### 🆘 Contacts Support
- **Email**: support@sama-solutions.sn
- **Téléphone**: +221 33 XXX XX XX
- **Documentation**: https://docs.sama-solutions.sn
- **Forum**: https://community.sama-solutions.sn

### 🔧 Dépannage Courant

#### 1. **Problèmes Performance**
```bash
# Vérification ressources
htop
df -h
free -h

# Analyse requêtes lentes
sudo -u postgres psql sama_mairie -c "
SELECT query, mean_time, calls 
FROM pg_stat_statements 
ORDER BY mean_time DESC LIMIT 10;"

# Redémarrage optimisé
systemctl restart sama-mairie
```

#### 2. **Problèmes Synchronisation Mobile**
```python
# Diagnostic sync mobile
def diagnose_mobile_sync(device_id):
    device = env['st.mobile.device'].search([('device_id', '=', device_id)])
    
    diagnostics = {
        'device_status': device.active,
        'last_sync': device.last_sync,
        'sync_enabled': device.sync_enabled,
        'pending_uploads': env['st.mobile.sync.queue'].search_count([
            ('device_id', '=', device.id),
            ('status', '=', 'pending')
        ]),
        'recent_errors': env['st.mobile.activity'].search([
            ('device_id', '=', device_id),
            ('status', '=', 'error')
        ], limit=5)
    }
    
    return diagnostics
```

---

*Ce guide technique est maintenu par l'équipe SAMA Solutions. Pour contributions ou corrections, contactez notre équipe de développement.*