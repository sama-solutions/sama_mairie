# 📚 DOCUMENTATION API COMPLÈTE - SAMA MAIRIE

## 🎯 Vue d'ensemble

Cette documentation présente l'API complète de réplication inter-municipale de SAMA MAIRIE, développée dans le cadre de la **Task 35 : Tests d'intégration API**.

### 🏆 Caractéristiques Principales

- **API RESTful** avec authentification sécurisée
- **Réplication inter-municipale** automatique
- **Versioning sémantique** avec migration automatique
- **Découverte de services** intelligente
- **Validation multi-niveaux** des données
- **Audit complet** et traçabilité

---

## 🔐 Authentification

### Méthodes d'Authentification

#### 1. Authentification par Certificat SSL
```http
GET /api/v1/auth/certificate
X-Municipality-Code: DAKAR001
X-Certificate-Fingerprint: sha256:abc123...
```

#### 2. Authentification par API Key
```http
GET /api/v1/auth/apikey
Authorization: Bearer your_api_key_here
X-Municipality-Code: DAKAR001
```

#### 3. Authentification Mutuelle (Recommandée)
```http
POST /api/v1/auth/mutual
Content-Type: application/json
X-Municipality-Code: DAKAR001
X-Certificate-Fingerprint: sha256:abc123...
Authorization: Bearer your_api_key_here

{
  "challenge": "random_challenge_string",
  "timestamp": "2024-12-19T10:00:00Z"
}
```

**Réponse d'authentification :**
```json
{
  "success": true,
  "auth_token": "jwt_token_here",
  "expires_at": "2024-12-19T18:00:00Z",
  "municipality_code": "DAKAR001",
  "permissions": ["read", "write", "replicate", "admin"],
  "auth_level": "full"
}
```

---

## 🔄 API de Réplication

### Base URL
```
https://api.sama-mairie.sn/api/v1/replication
```

### 1. Synchronisation des Données

#### Endpoint
```http
POST /api/v1/replication/sync
```

#### Headers Requis
```http
Content-Type: application/json
Authorization: Bearer your_jwt_token
X-Municipality-Code: SOURCE_MUNICIPALITY
X-API-Version: 1.2.0
```

#### Corps de la Requête
```json
{
  "api_version": "1.2.0",
  "municipality_code": "DAKAR001",
  "target_municipality": "THIES002",
  "data_type": "citoyen",
  "sync_mode": "incremental",
  "timestamp": "2024-12-19T10:00:00Z",
  "records": [
    {
      "id": 1,
      "nom": "DIOP",
      "prenom": "Amadou",
      "identifiant_unique": "SN123ABC2024",
      "qr_code": "{\"identifiant\": \"SN123ABC2024\", \"commune\": \"DAKAR001\"}",
      "date_naissance": "1990-01-15",
      "last_modified": "2024-12-19T09:30:00Z"
    }
  ],
  "metadata": {
    "total_records": 1,
    "checksum": "sha256:def456...",
    "compression": "gzip"
  }
}
```

#### Réponse de Succès
```json
{
  "success": true,
  "sync_id": "sync_dakar_thies_20241219_001",
  "records_processed": 1,
  "records_created": 0,
  "records_updated": 1,
  "conflicts_resolved": 0,
  "migration_applied": false,
  "api_version": "1.2.0",
  "validation_status": "success",
  "compatibility_status": "compatible",
  "coherence_status": "coherent",
  "processing_time_ms": 1250,
  "timestamp": "2024-12-19T10:01:15Z"
}
```

#### Codes d'Erreur
- `400` - Données invalides
- `401` - Authentification échouée
- `403` - Permissions insuffisantes
- `409` - Conflit de données
- `422` - Validation échouée
- `500` - Erreur serveur

### 2. Validation des Données

#### Endpoint
```http
POST /api/v1/replication/validate
```

#### Corps de la Requête
```json
{
  "api_version": "1.2.0",
  "municipality_code": "DAKAR001",
  "data_type": "citoyen",
  "records": [
    {
      "nom": "DIOP",
      "prenom": "Amadou",
      "identifiant_unique": "SN123ABC2024"
    }
  ]
}
```

#### Réponse
```json
{
  "success": true,
  "validation": {
    "valid": true,
    "errors": [],
    "warnings": ["Champ optionnel 'telephone' manquant"],
    "records_count": 1,
    "data_size_mb": 0.001
  },
  "compatibility": {
    "compatible": true,
    "current_version": "1.2.0",
    "migration_required": false
  },
  "coherence": {
    "coherent": true,
    "conflicts": [],
    "warnings": [],
    "records_checked": 1
  },
  "ready_for_sync": true
}
```

### 3. Migration des Données

#### Endpoint
```http
POST /api/v1/replication/migrate
```

#### Corps de la Requête
```json
{
  "source_version": "1.1.0",
  "target_version": "1.2.0",
  "data": {
    "api_version": "1.1.0",
    "records": [
      {
        "id": 1,
        "nom": "DIOP",
        "prenom": "Amadou",
        "identifiant_unique": "SN123ABC2024"
      }
    ]
  }
}
```

#### Réponse
```json
{
  "success": true,
  "migrated_data": {
    "api_version": "1.2.0",
    "records": [
      {
        "id": 1,
        "nom": "DIOP",
        "prenom": "Amadou",
        "identifiant_unique": "SN123ABC2024",
        "services_disponibles": []
      }
    ]
  },
  "migration_log": [
    "Added field 'services_disponibles' with default value []"
  ],
  "source_version": "1.1.0",
  "target_version": "1.2.0",
  "records_migrated": 1,
  "duration_seconds": 0.5
}
```

---

## 🔍 API de Découverte de Services

### Base URL
```
https://api.sama-mairie.sn/api/v1/discovery
```

### 1. Découverte de Services

#### Endpoint
```http
GET /api/v1/discovery/services
```

#### Paramètres de Requête
```http
GET /api/v1/discovery/services?service_type=etat_civil&municipality=DAKAR001&algorithm=geographic&max_distance=50
```

#### Réponse
```json
{
  "success": true,
  "services": [
    {
      "id": "service_etat_civil_dakar_001",
      "name": "Service État Civil Dakar Centre",
      "type": "etat_civil",
      "municipality_code": "DAKAR001",
      "endpoint": "https://api.dakar.sn/etat_civil",
      "status": "healthy",
      "capabilities": [
        "certificat_naissance",
        "certificat_deces",
        "acte_mariage"
      ],
      "location": {
        "lat": 14.6928,
        "lon": -17.4467,
        "address": "Place de l'Indépendance, Dakar"
      },
      "performance": {
        "response_time_ms": 85,
        "uptime_percent": 99.8,
        "load_percent": 45
      },
      "distance_km": 2.5
    }
  ],
  "algorithm_used": "geographic",
  "discovery_time_ms": 95,
  "cache_hit": true,
  "total_services_available": 15
}
```

### 2. Enregistrement de Service

#### Endpoint
```http
POST /api/v1/discovery/register
```

#### Corps de la Requête
```json
{
  "name": "service_urbanisme_thies",
  "type": "urbanisme",
  "municipality_code": "THIES002",
  "endpoint": "https://api.thies.sn/urbanisme",
  "capabilities": [
    "permis_construire",
    "certificat_urbanisme",
    "plan_cadastral"
  ],
  "location": {
    "lat": 14.7886,
    "lon": -16.9246,
    "address": "Avenue Léopold Sédar Senghor, Thiès"
  },
  "metadata": {
    "version": "1.2.0",
    "max_capacity": 1000,
    "operating_hours": "08:00-18:00"
  }
}
```

### 3. Health Check

#### Endpoint
```http
GET /api/v1/discovery/health/{service_id}
```

#### Réponse
```json
{
  "success": true,
  "service_id": "service_etat_civil_dakar_001",
  "status": "healthy",
  "health_check": {
    "response_time_ms": 85,
    "status_code": 200,
    "last_check": "2024-12-19T10:00:00Z",
    "uptime_24h": 99.8,
    "error_rate_24h": 0.1
  },
  "metrics": {
    "cpu_usage_percent": 35,
    "memory_usage_percent": 60,
    "disk_usage_percent": 25,
    "active_connections": 45
  }
}
```

---

## 📊 API de Versioning

### Base URL
```
https://api.sama-mairie.sn/api/v1/versions
```

### 1. Informations de Version

#### Endpoint
```http
GET /api/v1/versions/current
```

#### Réponse
```json
{
  "success": true,
  "current_version": {
    "version": "1.2.0",
    "api_version": "1.2.0",
    "status": "stable",
    "release_date": "2024-12-01T00:00:00Z",
    "supported_versions": ["1.0.0", "1.1.0", "1.2.0"],
    "deprecated_versions": [],
    "migration_paths": {
      "1.0.0": ["1.1.0", "1.2.0"],
      "1.1.0": ["1.2.0"]
    }
  }
}
```

### 2. Vérification de Compatibilité

#### Endpoint
```http
POST /api/v1/versions/compatibility
```

#### Corps de la Requête
```json
{
  "source_version": "1.1.0",
  "target_version": "1.2.0",
  "municipality_code": "DAKAR001"
}
```

#### Réponse
```json
{
  "success": true,
  "compatible": true,
  "current_version": "1.1.0",
  "target_version": "1.2.0",
  "migration_required": true,
  "migration_path": [
    {
      "from_version": "1.1.0",
      "to_version": "1.2.0",
      "breaking_changes": [],
      "estimated_duration_s": 30
    }
  ],
  "deprecation_warnings": []
}
```

---

## 📈 API de Métriques et Audit

### Base URL
```
https://api.sama-mairie.sn/api/v1/metrics
```

### 1. Métriques d'Utilisation

#### Endpoint
```http
GET /api/v1/metrics/usage
```

#### Paramètres
```http
GET /api/v1/metrics/usage?municipality=DAKAR001&date_from=2024-12-01&date_to=2024-12-19&granularity=day
```

#### Réponse
```json
{
  "success": true,
  "metrics": {
    "total_api_calls": 15420,
    "successful_calls": 15180,
    "failed_calls": 240,
    "success_rate": 98.4,
    "avg_response_time_ms": 145,
    "data_transferred_mb": 1250.5,
    "unique_municipalities": 25,
    "top_endpoints": [
      {
        "endpoint": "/api/v1/replication/sync",
        "calls": 8500,
        "avg_response_time_ms": 180
      },
      {
        "endpoint": "/api/v1/discovery/services",
        "calls": 4200,
        "avg_response_time_ms": 95
      }
    ]
  },
  "time_series": [
    {
      "date": "2024-12-19",
      "api_calls": 1250,
      "success_rate": 98.8,
      "avg_response_time_ms": 140
    }
  ]
}
```

### 2. Audit Trail

#### Endpoint
```http
GET /api/v1/metrics/audit
```

#### Réponse
```json
{
  "success": true,
  "audit_entries": [
    {
      "id": "audit_001",
      "timestamp": "2024-12-19T10:00:00Z",
      "municipality_code": "DAKAR001",
      "action": "data_sync",
      "endpoint": "/api/v1/replication/sync",
      "user_id": "system",
      "ip_address": "192.168.1.100",
      "status": "success",
      "records_affected": 150,
      "details": {
        "sync_id": "sync_001",
        "target_municipality": "THIES002",
        "data_type": "citoyen"
      }
    }
  ],
  "total_entries": 1,
  "pagination": {
    "page": 1,
    "per_page": 50,
    "total_pages": 1
  }
}
```

---

## 🔧 Codes d'Erreur et Gestion

### Codes d'Erreur Standards

| Code | Description | Action Recommandée |
|------|-------------|-------------------|
| `AUTH_FAILED` | Authentification échouée | Vérifier les credentials |
| `VALIDATION_FAILED` | Validation des données échouée | Corriger les données |
| `VERSION_INCOMPATIBLE` | Version incompatible | Effectuer une migration |
| `COHERENCE_FAILED` | Contrôle de cohérence échoué | Résoudre les conflits |
| `MIGRATION_FAILED` | Migration échouée | Vérifier les scripts de migration |
| `SERVICE_UNAVAILABLE` | Service indisponible | Réessayer plus tard |
| `RATE_LIMIT_EXCEEDED` | Limite de taux dépassée | Réduire la fréquence |

### Format d'Erreur Standard

```json
{
  "success": false,
  "error": "VALIDATION_FAILED",
  "message": "Les données fournies ne respectent pas le schéma requis",
  "details": {
    "field": "identifiant_unique",
    "expected_format": "SN[0-9]{3}[A-Z]{3}[0-9]{4}",
    "provided_value": "INVALID123"
  },
  "code": "VALIDATION_FAILED",
  "timestamp": "2024-12-19T10:00:00Z",
  "request_id": "req_123456789"
}
```

---

## 📚 Exemples d'Utilisation

### Exemple 1: Synchronisation Complète

```bash
# 1. Authentification
curl -X POST https://api.sama-mairie.sn/api/v1/auth/mutual \
  -H "Content-Type: application/json" \
  -H "X-Municipality-Code: DAKAR001" \
  -H "Authorization: Bearer your_api_key" \
  -d '{
    "challenge": "random_challenge",
    "timestamp": "2024-12-19T10:00:00Z"
  }'

# 2. Validation des données
curl -X POST https://api.sama-mairie.sn/api/v1/replication/validate \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer jwt_token" \
  -d '{
    "api_version": "1.2.0",
    "municipality_code": "DAKAR001",
    "data_type": "citoyen",
    "records": [...]
  }'

# 3. Synchronisation
curl -X POST https://api.sama-mairie.sn/api/v1/replication/sync \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer jwt_token" \
  -d '{
    "api_version": "1.2.0",
    "municipality_code": "DAKAR001",
    "target_municipality": "THIES002",
    "data_type": "citoyen",
    "records": [...]
  }'
```

### Exemple 2: Découverte de Services

```python
import requests

# Configuration
base_url = "https://api.sama-mairie.sn/api/v1"
headers = {
    "Authorization": "Bearer your_jwt_token",
    "X-Municipality-Code": "DAKAR001"
}

# Découverte de services
response = requests.get(
    f"{base_url}/discovery/services",
    headers=headers,
    params={
        "service_type": "etat_civil",
        "algorithm": "geographic",
        "max_distance": 50
    }
)

services = response.json()["services"]
print(f"Services trouvés: {len(services)}")

# Sélection du meilleur service
best_service = min(services, key=lambda s: s["performance"]["response_time_ms"])
print(f"Meilleur service: {best_service['name']}")
```

### Exemple 3: Migration de Version

```javascript
// Configuration
const apiClient = new APIClient({
  baseURL: 'https://api.sama-mairie.sn/api/v1',
  token: 'your_jwt_token',
  municipalityCode: 'DAKAR001'
});

// Vérification de compatibilité
const compatibility = await apiClient.post('/versions/compatibility', {
  source_version: '1.1.0',
  target_version: '1.2.0',
  municipality_code: 'DAKAR001'
});

if (compatibility.migration_required) {
  // Migration des données
  const migration = await apiClient.post('/replication/migrate', {
    source_version: '1.1.0',
    target_version: '1.2.0',
    data: myData
  });
  
  console.log(`Migration réussie: ${migration.records_migrated} enregistrements`);
}
```

---

## 🔒 Sécurité et Bonnes Pratiques

### Authentification Sécurisée

1. **Utilisez toujours HTTPS** en production
2. **Implémentez l'authentification mutuelle** pour les communications inter-municipales
3. **Renouvelez régulièrement** les tokens JWT
4. **Validez les certificats SSL** côté client et serveur

### Gestion des Erreurs

1. **Implémentez un retry avec backoff exponentiel**
2. **Loggez toutes les erreurs** pour audit
3. **Gérez les timeouts** appropriés
4. **Implémentez un circuit breaker** pour les services externes

### Performance

1. **Utilisez la pagination** pour les grandes collections
2. **Implémentez un cache** côté client
3. **Compressez les données** pour les gros volumes
4. **Surveillez les métriques** de performance

---

## 📞 Support et Contact

### Équipe de Développement
- **Email**: dev@sama-mairie.sn
- **Documentation**: https://docs.sama-mairie.sn
- **Support**: https://support.sama-mairie.sn

### Environnements

| Environnement | URL | Description |
|---------------|-----|-------------|
| **Production** | https://api.sama-mairie.sn | Environnement de production |
| **Staging** | https://staging-api.sama-mairie.sn | Tests pré-production |
| **Development** | https://dev-api.sama-mairie.sn | Développement et tests |

---

## 📝 Changelog

### Version 1.2.0 (2024-12-19)
- ✅ Système de découverte de services
- ✅ 8 algorithmes de sélection intelligents
- ✅ Cache multi-niveaux avec circuit breaker
- ✅ Health monitoring automatique
- ✅ Géolocalisation avec distance Haversine

### Version 1.1.0 (2024-06-01)
- ✅ Authentification mutuelle renforcée
- ✅ Chiffrement AES-256 + RSA-4096
- ✅ Support des QR Codes ISO/IEC 18004
- ✅ Validation multi-niveaux

### Version 1.0.0 (2024-01-01)
- ✅ API REST de base
- ✅ Authentification par certificats SSL
- ✅ Réplication inter-municipale
- ✅ Validation basique des données

---

**📊 Documentation générée automatiquement - Task 35 Complète**  
**🎉 SAMA MAIRIE : API de réplication inter-municipale révolutionnaire !**  
**🌍 Première API municipale d'Afrique avec découverte de services intelligente !** 🇸🇳✨