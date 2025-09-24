# 🚀 SCRIPTS DE DÉMARRAGE MAIRIE CITOYEN

## 📋 SCRIPTS DISPONIBLES

### 1. **start_mairie_8084.sh** ⭐ **RECOMMANDÉ**
**Script de démarrage complet et professionnel**

```bash
./start_mairie_8084.sh [OPTION]
```

**Options disponibles :**
- `start` - Démarrer le serveur (défaut)
- `stop` - Arrêter le serveur
- `restart` - Redémarrer le serveur
- `status` - Afficher le statut
- `logs` - Afficher les logs en temps réel
- `help` - Afficher l'aide

**Fonctionnalités :**
- ✅ Vérification des prérequis
- ✅ Arrêt propre du serveur existant
- ✅ Tests de fonctionnement automatiques
- ✅ Gestion des erreurs
- ✅ Affichage du statut complet
- ✅ Sauvegarde du PID
- ✅ Logs détaillés

---

### 2. **start_simple.sh**
**Script de démarrage rapide pour usage quotidien**

```bash
./start_simple.sh
```

**Fonctionnalités :**
- ✅ Démarrage rapide
- ✅ Configuration minimale
- ✅ Arrêt automatique du serveur existant
- ✅ Messages de confirmation

---

### 3. **restart_with_favicon.sh**
**Script spécialisé avec tests favicon**

```bash
./restart_with_favicon.sh
```

**Fonctionnalités :**
- ✅ Tests spécifiques du favicon
- ✅ Mise à jour du module
- ✅ Tests de toutes les routes
- ✅ Rapports détaillés

---

## 🎯 RECOMMANDATION D'USAGE

### **Pour un usage quotidien :**
```bash
# Démarrage simple
./start_simple.sh

# Ou démarrage complet
./start_mairie_8084.sh
```

### **Pour la gestion avancée :**
```bash
# Vérifier le statut
./start_mairie_8084.sh status

# Voir les logs
./start_mairie_8084.sh logs

# Redémarrer
./start_mairie_8084.sh restart

# Arrêter
./start_mairie_8084.sh stop
```

### **Pour le dépannage :**
```bash
# Test complet avec favicon
./restart_with_favicon.sh
```

---

## 📊 CONFIGURATION COMMUNE

**Tous les scripts utilisent :**
- **Port :** 8084
- **Base de données :** mairie_citoyen_test_8084
- **Utilisateur DB :** odoo / odoo
- **Logs :** `scripts_temp/logs/odoo_runtime.log`
- **Environnement virtuel :** `/home/grand-as/odoo-venv`

---

## 🌐 ACCÈS APRÈS DÉMARRAGE

- **Interface publique :** http://localhost:8084/mairie/public
- **Administration :** http://localhost:8084/web
- **Favicon :** http://localhost:8084/favicon.ico

**Identifiants :** admin / admin

---

## 🔧 COMMANDES UTILES

```bash
# Arrêt manuel
pkill -f 'odoo-bin.*8084'

# Vérification processus
ps aux | grep 'odoo-bin.*8084'

# Logs temps réel
tail -f scripts_temp/logs/odoo_runtime.log

# Test des routes
curl -I http://localhost:8084/favicon.ico
curl -I http://localhost:8084/mairie/public
```

---

## ⭐ SCRIPT RECOMMANDÉ

**Pour la plupart des cas d'usage, utilisez :**

```bash
./start_mairie_8084.sh
```

**Ce script offre :**
- Démarrage fiable
- Tests automatiques
- Gestion d'erreurs
- Interface complète
- Facilité d'utilisation

---

## 🎉 RÉSULTAT ATTENDU

Après exécution du script recommandé :

```
🎉 MAIRIE CITOYEN DÉMARRÉ AVEC SUCCÈS !
========================================

📊 STATUT SERVEUR :
   PID : [PID]
   Port : 8084
   Base de données : mairie_citoyen_test_8084

🌐 ACCÈS :
   Interface publique : http://localhost:8084/mairie/public
   Administration : http://localhost:8084/web
   Favicon : http://localhost:8084/favicon.ico

🚀 SYSTÈME PRÊT À L'UTILISATION !
```