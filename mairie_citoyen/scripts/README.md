# Scripts du Module Mairie Citoyen

Ce répertoire contient tous les scripts nécessaires pour déployer et gérer le module `mairie_citoyen`.

## 🚀 Déploiement Rapide

```bash
# Aller dans le répertoire des scripts
cd mairie_citoyen/scripts

# Déployer le module complet
./deploy_module.sh
```

## 📋 Scripts Disponibles

### `deploy_module.sh` - Déploiement Complet
**Usage**: `./deploy_module.sh`  
**Description**: Installe et démarre le module avec le serveur Odoo sur le port 8088.

### `start_background.sh` - Démarrage Serveur
**Usage**: `./start_background.sh`  
**Description**: Démarre le serveur Odoo en arrière-plan.

### `stop_server.sh` - Arrêt Serveur
**Usage**: `./stop_server.sh`  
**Description**: Arrête proprement le serveur Odoo.

### `check_status.sh` - Vérification Statut
**Usage**: `./check_status.sh`  
**Description**: Vérifie le statut du serveur et du module.

### `setup_database.sh` - Configuration BDD
**Usage**: `./setup_database.sh`  
**Description**: Configure PostgreSQL avec l'utilisateur odoo/odoo.

### `validate_odoo18_ce.sh` - Validation CE
**Usage**: `./validate_odoo18_ce.sh`  
**Description**: Valide la conformité Odoo 18 Community Edition.

### `install_dependencies.sh` - Dépendances Python
**Usage**: `./install_dependencies.sh`  
**Description**: Installe les dépendances Python requises (qrcode, Pillow).

## 🔧 Configuration

### Base de Données
- **Nom**: `mairie_production`
- **Utilisateur**: `odoo`
- **Mot de passe**: `odoo`
- **Port**: `5432`

### Serveur Odoo
- **Port**: `8088`
- **URL**: http://localhost:8088
- **Login**: admin / admin

## 📁 Structure des Logs

```
scripts/
├── logs/
│   ├── deploy_YYYYMMDD_HHMMSS.log
│   ├── server_YYYYMMDD_HHMMSS.log
│   └── ...
├── odoo.pid
└── ...
```

## 🛠️ Utilisation Typique

### Premier Déploiement
```bash
cd mairie_citoyen/scripts
./setup_database.sh      # Configuration PostgreSQL
./install_dependencies.sh # Installation dépendances Python
./deploy_module.sh        # Déploiement complet
```

### Gestion Quotidienne
```bash
./check_status.sh         # Vérifier le statut
./stop_server.sh          # Arrêter le serveur
./start_background.sh     # Redémarrer le serveur
```

### Validation et Tests
```bash
./validate_odoo18_ce.sh   # Valider la conformité CE
```

## 🚨 Dépannage

### Problème: Port 8088 occupé
```bash
./stop_server.sh
# Ou forcer l'arrêt
fuser -k 8088/tcp
```

### Problème: Base de données
```bash
./setup_database.sh      # Reconfigurer PostgreSQL
```

### Problème: Dépendances Python
```bash
./install_dependencies.sh # Réinstaller les dépendances
```

## 📊 Monitoring

### Vérifier les Processus
```bash
ps aux | grep odoo | grep 8088
```

### Suivre les Logs
```bash
tail -f logs/server_*.log
```

### Vérifier la Connectivité
```bash
curl -I http://localhost:8088
```

## 🔒 Sécurité

⚠️ **ATTENTION**: Ces scripts sont conçus pour le développement.  
Pour la production, utilisez des configurations sécurisées :
- Mots de passe forts
- SSL/HTTPS
- Firewall configuré
- Utilisateurs dédiés

## 📞 Support

En cas de problème, vérifiez dans l'ordre :
1. Les logs dans `logs/`
2. Le statut avec `./check_status.sh`
3. La connectivité PostgreSQL
4. Les permissions des fichiers