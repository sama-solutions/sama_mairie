# Guide d'Installation - INASANI Dashboard

## Prérequis

- Odoo 18 Community Edition
- Module `inasani_base` installé
- Modules `inasani_amm_core` et `inasani_pv_core` installés (recommandés)

## Installation

### Étape 1 : Vérification des Modules
Assurez-vous que les modules suivants sont installés :
```bash
# Vérifier les modules installés
sudo -u odoo odoo-bin -d votre_base -c /etc/odoo/odoo.conf --list-db
```

### Étape 2 : Installation du Module Dashboard
1. **Via l'interface Odoo** (Recommandé)
   - Aller dans `Apps` > `Update Apps List`
   - Rechercher "INASANI Dashboard"
   - Cliquer sur `Install`

2. **Via la ligne de commande**
   ```bash
   sudo -u odoo odoo-bin -d votre_base -c /etc/odoo/odoo.conf -i inasani_dashboard
   ```

### Étape 3 : Redémarrage
Redémarrer le service Odoo pour charger les assets :
```bash
sudo systemctl restart odoo
```

### Étape 4 : Vérification
1. Se connecter à Odoo
2. Cliquer sur le menu "INASANI"
3. Vérifier que le tableau de bord s'affiche correctement

## Configuration Post-Installation

### Permissions Utilisateur
Vérifier que les utilisateurs ont les bonnes permissions :
- Groupe `base.group_user` minimum
- Groupes spécifiques INASANI selon les besoins

### Personnalisation (Optionnel)
- Modifier les couleurs dans `static/src/css/dashboard.css`
- Adapter les actions dans `views/dashboard_menus.xml`

## Dépannage

### Problème : Dashboard ne s'affiche pas
**Solution :**
1. Vider le cache navigateur
2. Redémarrer Odoo
3. Vérifier les logs : `tail -f /var/log/odoo/odoo.log`

### Problème : Erreur 404 sur les routes
**Solution :**
1. Vérifier que le module est bien installé
2. Redémarrer Odoo
3. Vérifier la configuration des routes

### Problème : CSS ne se charge pas
**Solution :**
1. Forcer la mise à jour des assets :
   ```bash
   sudo -u odoo odoo-bin -d votre_base -c /etc/odoo/odoo.conf -u inasani_dashboard
   ```
2. Vider le cache navigateur (Ctrl+F5)

## Désinstallation

Pour désinstaller le module :
1. Via l'interface : `Apps` > Rechercher "INASANI Dashboard" > `Uninstall`
2. Via la ligne de commande :
   ```bash
   sudo -u odoo odoo-bin -d votre_base -c /etc/odoo/odoo.conf -u inasani_dashboard
   ```

**Note :** La désinstallation restaure automatiquement le menu INASANI original.

## Support

En cas de problème, vérifier :
1. Les logs Odoo
2. Les permissions utilisateur
3. L'installation des modules dépendants
4. La configuration du serveur web (si applicable)