# 📚 GUIDE MULTI-COMMUNE - SAMA MAIRIE

## 🎯 Vue d'ensemble

Le système Multi-Commune de SAMA MAIRIE permet aux citoyens de bénéficier des services municipaux dans plusieurs communes, facilitant ainsi la mobilité inter-municipale et l'accès aux services publics.

### 🌟 Fonctionnalités Principales

- **Gestion des présences communales** : Suivi des citoyens dans différentes municipalités
- **API Multi-Commune** : Consultation sécurisée des données inter-municipales
- **Contrôle d'accès granulaire** : Permissions basées sur le type de présence
- **Interface d'administration** : Gestion centralisée des présences
- **Audit et traçabilité** : Suivi complet des accès et modifications

---

## 🏗️ ARCHITECTURE DU SYSTÈME

### Composants Principaux

```mermaid
graph TB
    A[Citoyen] --> B[Présence Communale]
    B --> C[Municipalité A]
    B --> D[Municipalité B]
    B --> E[Municipalité C]
    
    F[API Multi-Commune] --> G[Contrôle d'Accès]
    G --> H[Validation Permissions]
    H --> I[Audit Trail]
    
    J[Interface Admin] --> K[Gestion Présences]
    K --> L[Activation/Suspension]
    L --> M[Statistiques]
```

### Types de Présence

| Type | Description | Droits d'Accès | Durée |
|------|-------------|-----------------|-------|
| **Résident** | Domicile principal | Complets | Permanent |
| **Travailleur** | Lieu de travail | Services professionnels | Contrat |
| **Étudiant** | Lieu d'études | Services éducatifs | Année scolaire |
| **Visiteur** | Séjour temporaire | Services de base | Limitée |

---

## 🚀 GUIDE D'UTILISATION

### Pour les Citoyens

#### 1. Consultation de ses Présences

```python
# Exemple d'utilisation de l'API
import requests

# Récupérer ses présences
response = requests.get('/api/v1/multi-commune/citizen/SN123456789', {
    'include_presences': True,
    'include_services': False
})

if response.json()['success']:
    citizen_data = response.json()['data']['citizen']
    presences = citizen_data['presences_communales']
    
    for presence in presences:
        print(f"Commune: {presence['municipality_name']}")
        print(f"Type: {presence['type_presence']}")
        print(f"Statut: {presence['statut']}")
        print(f"Droits: {presence['droits_acces']}")
```

#### 2. Demande de Services Multi-Commune

```python
# Rechercher des services disponibles
response = requests.get('/api/v1/multi-commune/services', {
    'municipality_codes': ['DAKAR001', 'THIES002'],
    'citizen_identifiant': 'SN123456789',
    'status': 'submitted'
})

services = response.json()['data']['services']
```

### Pour les Administrateurs

#### 1. Gestion des Présences

**Interface Web :**
- Accéder à `Services Citoyens > Administration Présences > Gestion des Présences`
- Utiliser les filtres pour trouver les présences à gérer
- Actions disponibles : Activer, Suspendre, Expirer, Renouveler

**Actions en Masse :**
- Sélectionner plusieurs présences
- Utiliser les actions serveur pour traitement en lot
- Validation rapide via l'interface dédiée

#### 2. Validation des Droits d'Accès

```python
# Valider l'accès d'un utilisateur
response = requests.post('/api/v1/multi-commune/access/validate', {
    'operation_type': 'read',
    'resource_type': 'citizen',
    'resource_id': 123,
    'municipality_code': 'DAKAR001',
    'context': {}
})

access_result = response.json()['data']
if access_result['access_granted']:
    print("Accès autorisé")
    print(f"Permissions: {access_result['permissions']}")
else:
    print("Accès refusé")
    print(f"Restrictions: {access_result['restrictions']}")
```

---

## 🔐 SÉCURITÉ ET PERMISSIONS

### Niveaux d'Accès

#### Super Administrateur
- **Permissions** : Accès complet à toutes les municipalités
- **Restrictions** : Aucune
- **Audit** : Tous les accès sont tracés

#### Gestionnaire Multi-Commune
- **Permissions** : Gestion des données inter-municipales
- **Restrictions** : Selon configuration
- **Audit** : Accès aux logs d'audit

#### Utilisateur Multi-Commune
- **Permissions** : Consultation des données autorisées
- **Restrictions** : Lecture seule, municipalités limitées
- **Audit** : Accès tracé

#### Utilisateur Simple
- **Permissions** : Accès limité selon les groupes
- **Restrictions** : Municipalité d'origine uniquement
- **Audit** : Accès minimal tracé

### Contrôles de Sécurité

#### Authentification
- **Certificats X.509** : Pour les échanges inter-municipaux
- **Clés API** : Avec expiration et rate limiting
- **Sessions sécurisées** : Timeout automatique

#### Autorisation
- **RBAC** : Contrôle d'accès basé sur les rôles
- **Permissions granulaires** : Par type de ressource et opération
- **Contraintes contextuelles** : Heures, géolocalisation, quotas

#### Audit
- **Traçabilité complète** : Tous les accès sont enregistrés
- **Métadonnées** : IP, User-Agent, timestamp
- **Alertes** : Détection d'anomalies

---

## 📊 API MULTI-COMMUNE

### Endpoints Principaux

#### Consultation des Citoyens

```http
GET /api/v1/multi-commune/citizens
Content-Type: application/json

{
    "municipality_codes": ["DAKAR001", "THIES002"],
    "presence_type": "resident",
    "active_only": true,
    "limit": 100,
    "offset": 0
}
```

**Réponse :**
```json
{
    "success": true,
    "data": {
        "citizens": [
            {
                "id": 1,
                "identifiant_unique": "SN123456789",
                "nom": "Diop",
                "prenom": "Amadou",
                "presences_communales": [
                    {
                        "municipality_code": "DAKAR001",
                        "municipality_name": "Dakar Centre",
                        "type_presence": "resident",
                        "statut": "active",
                        "droits_acces": ["read", "write"]
                    }
                ]
            }
        ],
        "pagination": {
            "total": 150,
            "limit": 100,
            "offset": 0,
            "has_next": true,
            "has_prev": false
        }
    }
}
```

#### Consultation d'un Citoyen Spécifique

```http
GET /api/v1/multi-commune/citizen/SN123456789
Content-Type: application/json

{
    "include_presences": true,
    "include_services": true
}
```

#### Consultation des Services

```http
GET /api/v1/multi-commune/services
Content-Type: application/json

{
    "municipality_codes": ["DAKAR001"],
    "citizen_identifiant": "SN123456789",
    "service_types": ["ETAT_CIVIL", "URBANISME"],
    "status": "submitted",
    "date_from": "2024-01-01",
    "date_to": "2024-12-31"
}
```

#### Statistiques Multi-Commune

```http
GET /api/v1/multi-commune/statistics
Content-Type: application/json

{
    "municipality_codes": ["DAKAR001", "THIES002"],
    "period": "month",
    "metrics": ["citizens", "services", "presences"]
}
```

#### Recherche Avancée

```http
POST /api/v1/multi-commune/search
Content-Type: application/json

{
    "search_type": "citizen",
    "criteria": {
        "name": "Diop",
        "email": "@gmail.com"
    },
    "municipality_codes": ["DAKAR001"],
    "sort_by": "name",
    "limit": 50
}
```

### Gestion des Droits d'Accès

#### Validation des Permissions

```http
POST /api/v1/multi-commune/access/validate
Content-Type: application/json

{
    "operation_type": "read",
    "resource_type": "citizen",
    "resource_id": 123,
    "municipality_code": "DAKAR001",
    "context": {
        "enforce_business_hours": false,
        "check_quotas": true
    }
}
```

#### Récupération des Permissions Utilisateur

```http
GET /api/v1/multi-commune/access/permissions
Content-Type: application/json

{
    "municipality_codes": ["DAKAR001", "THIES002"],
    "detailed": true
}
```

#### Logs d'Audit

```http
GET /api/v1/multi-commune/access/audit
Content-Type: application/json

{
    "municipality_codes": ["DAKAR001"],
    "user_ids": [1, 2, 3],
    "operation_types": ["read", "write"],
    "date_from": "2024-01-01",
    "date_to": "2024-01-31",
    "limit": 100,
    "offset": 0
}
```

---

## 🛠️ CONFIGURATION ET INSTALLATION

### Prérequis

- **Odoo 18 CE** : Version Community Edition
- **Python 3.11+** : Environnement d'exécution
- **PostgreSQL 13+** : Base de données
- **Modules SAMA MAIRIE** : mairie_citoyen, mairie_etat_civil, etc.

### Installation

1. **Copier le module**
   ```bash
   cp -r mairie_services_citoyens /path/to/odoo/addons/
   ```

2. **Installer les dépendances**
   ```bash
   pip install -r requirements.txt
   ```

3. **Mettre à jour la liste des modules**
   ```bash
   odoo-bin -d database_name -u all --stop-after-init
   ```

4. **Installer le module**
   - Interface web : Apps > Rechercher "Services Citoyens" > Installer
   - Ligne de commande : `odoo-bin -d database_name -i mairie_services_citoyens`

### Configuration Initiale

#### 1. Groupes de Sécurité

Créer les groupes suivants dans `Paramètres > Utilisateurs et Entreprises > Groupes` :

- **Gestionnaire Multi-Commune** : Gestion complète des données inter-municipales
- **Utilisateur Multi-Commune** : Consultation des données autorisées
- **Administrateur Présences** : Gestion des présences communales

#### 2. Configuration des Municipalités

```python
# Script de configuration des municipalités
municipalities = [
    {'code': 'DAKAR001', 'name': 'Dakar Centre'},
    {'code': 'THIES002', 'name': 'Thiès Nord'},
    {'code': 'RUFISQUE003', 'name': 'Rufisque Est'},
    {'code': 'PIKINE004', 'name': 'Pikine Ouest'},
    {'code': 'KAOLACK005', 'name': 'Kaolack Sud'}
]

for municipality in municipalities:
    # Configuration selon les besoins
    pass
```

#### 3. Types de Services

Configurer les types de services dans `Services Citoyens > Configuration > Types de Services` :

- **État Civil** : Extraits, certificats
- **Urbanisme** : Permis, autorisations
- **Fiscalité** : Taxes, impôts
- **Social** : Aides, allocations

---

## 📈 MONITORING ET MAINTENANCE

### Tableaux de Bord

#### Dashboard Administrateur

- **Présences par Statut** : Graphique en secteurs
- **Évolution Mensuelle** : Courbe de tendance
- **Top Municipalités** : Classement par nombre de présences
- **Alertes** : Présences expirées, en attente

#### Dashboard Gestionnaire

- **Services par Municipalité** : Répartition géographique
- **Temps de Traitement** : Moyennes et médianes
- **Satisfaction Citoyens** : Scores et commentaires
- **Performance API** : Temps de réponse, taux d'erreur

### Métriques de Performance

#### Indicateurs Clés

| Métrique | Objectif | Alerte |
|----------|----------|--------|
| Temps de réponse API | < 1.5s | > 3s |
| Taux de disponibilité | > 99% | < 95% |
| Taux d'erreur | < 1% | > 5% |
| Satisfaction utilisateur | > 4/5 | < 3/5 |

#### Surveillance Automatique

```python
# Script de monitoring
def check_system_health():
    metrics = {
        'api_response_time': measure_api_response(),
        'database_connections': count_db_connections(),
        'active_sessions': count_active_sessions(),
        'error_rate': calculate_error_rate()
    }
    
    for metric, value in metrics.items():
        if value > THRESHOLDS[metric]:
            send_alert(metric, value)
```

### Maintenance Préventive

#### Tâches Quotidiennes

- **Vérification des logs** : Erreurs et anomalies
- **Nettoyage des sessions** : Sessions expirées
- **Sauvegarde des données** : Backup automatique
- **Mise à jour des statistiques** : Recalcul des métriques

#### Tâches Hebdomadaires

- **Analyse des performances** : Tendances et optimisations
- **Révision des accès** : Permissions et droits
- **Tests de sécurité** : Vulnérabilités et failles
- **Formation utilisateurs** : Nouvelles fonctionnalités

#### Tâches Mensuelles

- **Audit complet** : Conformité et sécurité
- **Optimisation base de données** : Index et requêtes
- **Mise à jour documentation** : Procédures et guides
- **Planification évolutions** : Roadmap et développements

---

## 🔧 DÉPANNAGE

### Problèmes Courants

#### Erreur d'Authentification

**Symptôme :** `ACCESS_DENIED` lors des appels API

**Solutions :**
1. Vérifier les groupes de l'utilisateur
2. Contrôler les permissions sur les municipalités
3. Valider la session utilisateur
4. Vérifier les certificats (si applicable)

```python
# Diagnostic
user = env['res.users'].browse(user_id)
print(f"Groupes: {user.groups_id.mapped('name')}")
print(f"Municipalités accessibles: {get_user_municipalities(user)}")
```

#### Lenteur des API

**Symptôme :** Temps de réponse > 3 secondes

**Solutions :**
1. Optimiser les requêtes de base de données
2. Ajouter des index sur les champs fréquemment utilisés
3. Implémenter la mise en cache
4. Limiter le nombre de résultats

```sql
-- Index recommandés
CREATE INDEX idx_presence_municipality ON mairie_presence_communale(municipality_code);
CREATE INDEX idx_presence_citizen ON mairie_presence_communale(citoyen_id);
CREATE INDEX idx_presence_status ON mairie_presence_communale(statut);
```

#### Problèmes de Synchronisation

**Symptôme :** Données incohérentes entre municipalités

**Solutions :**
1. Vérifier les logs de réplication
2. Relancer la synchronisation manuelle
3. Contrôler l'intégrité des données
4. Résoudre les conflits manuellement

```python
# Script de vérification d'intégrité
def check_data_integrity():
    citizens = env['mairie.citoyen'].search([])
    for citizen in citizens:
        presences = citizen.presence_communale_ids
        if len(presences) == 0:
            print(f"Citoyen sans présence: {citizen.identifiant_unique}")
```

### Logs et Diagnostic

#### Activation des Logs Détaillés

```python
# Dans odoo.conf
[options]
log_level = debug
log_handler = :DEBUG,werkzeug:CRITICAL,odoo.addons.mairie_services_citoyens:DEBUG
```

#### Analyse des Logs

```bash
# Filtrer les logs du module
grep "mairie_services_citoyens" /var/log/odoo/odoo.log

# Erreurs d'API
grep "ERROR.*api_multi_commune" /var/log/odoo/odoo.log

# Tentatives d'accès refusées
grep "ACCESS_DENIED" /var/log/odoo/odoo.log
```

---

## 🚀 ÉVOLUTIONS FUTURES

### Roadmap v2.0

#### Fonctionnalités Prévues

- **Notifications Push** : Alertes temps réel
- **Application Mobile** : Interface native iOS/Android
- **IA Prédictive** : Analyse des tendances
- **Blockchain** : Traçabilité immuable
- **IoT Integration** : Capteurs et objets connectés

#### Améliorations Techniques

- **Performance** : Cache distribué, CDN
- **Sécurité** : Authentification biométrique
- **Scalabilité** : Architecture microservices
- **Monitoring** : Observabilité complète

### Contributions

#### Comment Contribuer

1. **Fork** le projet sur GitHub
2. **Créer** une branche pour votre fonctionnalité
3. **Développer** en suivant les standards
4. **Tester** avec la suite de tests
5. **Soumettre** une pull request

#### Standards de Développement

- **Code Style** : PEP 8 pour Python, ESLint pour JavaScript
- **Documentation** : Docstrings et commentaires
- **Tests** : Couverture > 90%
- **Sécurité** : Audit de sécurité obligatoire

---

## 📞 SUPPORT

### Contacts

- **Support Technique** : support@sama-mairie.sn
- **Documentation** : docs@sama-mairie.sn
- **Sécurité** : security@sama-mairie.sn
- **Commercial** : contact@sama-mairie.sn

### Ressources

- **Site Web** : https://sama-mairie.sn
- **Documentation** : https://docs.sama-mairie.sn
- **GitHub** : https://github.com/sama-mairie
- **Forum** : https://forum.sama-mairie.sn

### Heures de Support

- **Lundi - Vendredi** : 8h00 - 18h00 GMT
- **Urgences** : 24h/7j (niveau critique)
- **Temps de réponse** : < 4h (jours ouvrés)

---

## 📄 LICENCE ET MENTIONS LÉGALES

### Licence

Ce logiciel est distribué sous licence **LGPL v3** (GNU Lesser General Public License version 3).

### Mentions Légales

- **Éditeur** : SAMA MAIRIE SARL
- **Siège Social** : Dakar, Sénégal
- **NINEA** : 123456789
- **Contact** : legal@sama-mairie.sn

### Conformité

- **RGPD** : Conforme au Règlement Général sur la Protection des Données
- **Loi Sénégalaise** : Conforme à la loi 2008-12 sur la protection des données personnelles
- **ISO 27001** : Certification de sécurité de l'information
- **ANSSI** : Recommandations de l'Agence Nationale de la Sécurité des Systèmes d'Information

---

**📅 Dernière mise à jour :** 19 décembre 2024  
**📝 Version du document :** 1.0  
**👥 Équipe :** SAMA MAIRIE Development Team  
**🎯 Statut :** ✅ **DOCUMENTATION COMPLÈTE - TASKS 51-55 TERMINÉES**