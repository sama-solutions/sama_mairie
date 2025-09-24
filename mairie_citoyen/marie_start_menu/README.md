# INASANI Dashboard - Landing Page Visuelle

## Description

Ce module transforme la page d'accueil d'INASANI en un tableau de bord visuel moderne avec des cartes composites pour chaque fonction principale du système.

## Fonctionnalités

### Tableau de Bord Principal
- **Cartes composites** : Chaque fonction a sa propre carte avec deux zones cliquables
- **Zone principale** : Accès direct à la fonction ou son sous-menu
- **Zone configuration** : Icône d'engrenage pour accéder aux paramètres
- **Design responsive** : S'adapte à tous les écrans (desktop, tablette, mobile)

### Modules Supportés
1. **AMM (Autorisations de Mise sur le Marché)**
   - Toutes les demandes
   - Mes demandes
   - Demandes en attente
   - Mes assignations
   - Demandes en retard

2. **Pharmacovigilance**
   - Tous les rapports ADR
   - Mes rapports
   - En attente d'investigation
   - ADR graves
   - Rapports récents

3. **Médicaments**
   - DCI (Principes actifs)
   - Formes pharmaceutiques
   - Catalogue des médicaments
   - Médicaments autorisés/suspendus

4. **Configuration Générale**
   - Paramètres système
   - Utilisateurs et permissions
   - Types de documents

## Installation

1. **Copier le module** dans le répertoire des addons Odoo
2. **Mettre à jour la liste des modules** dans Odoo
3. **Installer le module** `inasani_dashboard`
4. **Redémarrer Odoo** pour charger les assets CSS/JS

## Configuration

### Activation du Dashboard
Le module modifie automatiquement le menu principal INASANI pour pointer vers le tableau de bord.

### Personnalisation
- **Couleurs des cartes** : Modifiables dans `static/src/css/dashboard.css`
- **Actions des cartes** : Configurables dans `views/dashboard_menus.xml`
- **Contenu des sous-menus** : Modifiable dans `views/dashboard_templates.xml`

## Architecture Technique

### Structure des Fichiers
```
inasani_dashboard/
├── __manifest__.py              # Configuration du module
├── __init__.py                  # Initialisation
├── controllers/
│   ├── __init__.py
│   └── dashboard.py             # Contrôleur HTTP pour les routes
├── views/
│   ├── dashboard_templates.xml  # Templates QWeb
│   └── dashboard_menus.xml      # Configuration des menus
├── static/
│   ├── src/
│   │   ├── css/
│   │   │   └── dashboard.css    # Styles CSS
│   │   └── js/
│   │       └── dashboard_action.js  # Action JavaScript
│   └── description/
│       └── icon.png             # Icône du module
└── README.md                    # Documentation
```

### Routes HTTP
- `/inasani/dashboard` - Tableau de bord principal
- `/inasani/dashboard/amm` - Sous-menu AMM
- `/inasani/dashboard/pv` - Sous-menu Pharmacovigilance
- `/inasani/dashboard/medicaments` - Sous-menu Médicaments
- `/inasani/dashboard/config` - Sous-menu Configuration

### Dépendances
- `inasani_base` - Module de base INASANI
- `inasani_amm_core` - Module AMM
- `inasani_pv_core` - Module Pharmacovigilance
- `web` - Framework web Odoo

## Utilisation

### Navigation
1. **Accès principal** : Cliquer sur le menu "INASANI" dans la barre de navigation
2. **Cartes principales** : Cliquer sur la zone principale d'une carte pour accéder à la fonction
3. **Configuration** : Cliquer sur l'icône d'engrenage pour accéder aux paramètres
4. **Retour** : Utiliser le bouton "Retour" dans les sous-menus

### Responsive Design
- **Desktop** : Grille 3x3 avec cartes de 250px minimum
- **Tablette** : Grille adaptative avec cartes de 200px minimum
- **Mobile** : Grille simple colonne avec cartes de 150px minimum

## Personnalisation

### Ajouter une Nouvelle Carte
1. **Modifier le template** `main_dashboard_template` dans `dashboard_templates.xml`
2. **Ajouter les styles CSS** correspondants dans `dashboard.css`
3. **Créer les actions** nécessaires dans `dashboard_menus.xml`

### Modifier les Couleurs
Les couleurs des cartes sont définies dans `dashboard.css` :
```css
.dashboard-card.ma_fonction {
    background: linear-gradient(135deg, #COULEUR1, #COULEUR2);
}
```

### Ajouter un Sous-menu
1. **Créer une nouvelle route** dans `controllers/dashboard.py`
2. **Ajouter le template** correspondant dans `dashboard_templates.xml`
3. **Mettre à jour les liens** dans le template principal

## Sécurité

- **Authentification** : Toutes les routes nécessitent une authentification (`auth='user'`)
- **Permissions** : Les actions respectent les groupes de sécurité existants
- **Isolation** : Le module n'interfère pas avec les fonctionnalités existantes

## Maintenance

### Mise à Jour
Pour mettre à jour le dashboard :
1. Modifier les fichiers nécessaires
2. Redémarrer Odoo pour recharger les assets
3. Vider le cache navigateur si nécessaire

### Désinstallation
La désinstallation du module restaure automatiquement le menu INASANI original.

## Support

Pour toute question ou problème :
- Vérifier les logs Odoo
- S'assurer que tous les modules dépendants sont installés
- Vérifier les permissions utilisateur

## Licence

LGPL-3 - Conforme à la licence Odoo Community Edition

---

**Développé par l'Équipe INASANI - Ministère de la Santé du Sénégal**