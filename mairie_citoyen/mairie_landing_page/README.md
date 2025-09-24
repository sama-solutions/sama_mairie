# Mairie Citoyen - Menu Interne (Navigation 3 niveaux)

## Description

Ce module fournit un menu interne moderne à 3 niveaux (navigation) par lequel les utilisateurs accèdent aux fonctionnalités des modules Mairie Citoyen. La landing page (page d'accueil) est gérée par le module principal `mairie_citoyen`.

## Structure à 3 Niveaux

### Niveau 1 - Vue principale du menu
- **Compétences Municipales** (4 domaines)
- **Compétences Transférées** (9 domaines)

### Niveau 2 - Catégories par compétence

#### Compétences Municipales
1. **État Civil & Population**
   - Gestion des actes d'état civil
   - Registres de population
   
2. **Police & Sécurité**
   - Police municipale
   - Sécurité publique
   
3. **Services aux Citoyens**
   - Accueil et orientation
   - Traitement des demandes
   
4. **Gestion Interne**
   - Administration municipale
   - Ressources humaines

#### Compétences Transférées (9 domaines)
1. **Urbanisme**
   - Permis de construire
   - Aménagement du territoire
   
2. **Environnement**
   - Protection environnementale
   - Gestion des déchets
   
3. **Santé & Social**
   - Centres de santé
   - Action sociale
   
4. **Éducation & Culture**
   - Écoles primaires
   - Activités culturelles
   
5. **Développement Économique**
   - Promotion économique
   - Soutien aux entreprises
   
6. **Domaines & Forêts**
   - Gestion forestière
   - Protection des domaines
   
7. **Protection Civile**
   - Pompiers
   - Secours d'urgence
   
8. **Assainissement**
   - Réseaux d'assainissement
   - Traitement des eaux
   
9. **Équipements**
   - Infrastructures publiques
   - Maintenance

### Niveau 3 - Actions spécifiques
Chaque domaine du niveau 2 contient des actions spécifiques comme :
- Gestion des dossiers
- Nouvelle demande
- Suivi et contrôle
- Rapports et statistiques
- Configuration

## Fonctionnalités

### Design Moderne
- Interface responsive adaptée mobile/desktop
- Cartes interactives avec animations
- Gradients et effets visuels modernes
- Navigation intuitive avec breadcrumb

### Navigation
- Navigation à 3 niveaux fluide
- Boutons de retour contextuels
- Transitions animées
- Indicateurs visuels de progression

### Intégration
- Compatible avec tous les modules mairie_*
- Actions configurables par module
- Fallback pour modules en développement
- Notifications utilisateur

## Installation

1. Placer le module dans le dossier addons
2. Mettre à jour la liste des modules
3. Installer le module `mairie_dashboard`
4. Le dashboard sera accessible via le menu principal

## Configuration

### Dépendances
Le module dépend des modules suivants :
- `base`, `web` (modules Odoo de base)
- Modules de compétences municipales : `mairie_etat_civil`, `mairie_police`, etc.
- Modules de compétences transférées : `mairie_urbanisme`, `mairie_environnement`, etc.

### Personnalisation
- Couleurs et styles dans `/static/src/css/dashboard.css`
- Actions et menus dans `/views/dashboard_menus.xml`
- Templates dans `/views/dashboard_templates.xml`
- Logique JavaScript dans `/static/src/js/dashboard_action.js`

## Structure des Fichiers

```
mairie_dashboard/
├── __init__.py
├── __manifest__.py
├── README.md
├── controllers/
│   ├── __init__.py
│   └── dashboard.py
├── views/
│   ├── dashboard_menus.xml
│   └── dashboard_templates.xml
└── static/
    ├── description/
    └── src/
        ├── css/
        │   └── dashboard.css
        └── js/
            └── dashboard_action.js
```

## Routes Disponibles

### Niveau 1
- `/mairie/menu` - Menu interne (entrée principale)

### Niveau 2
- `/mairie/menu/competences-municipales`
- `/mairie/menu/competences-transferees`

### Niveau 3 - Compétences Municipales
- `/mairie/menu/etat-civil`
- `/mairie/menu/police-securite`
- `/mairie/menu/services-citoyens`
- `/mairie/menu/gestion-interne`

### Niveau 3 - Compétences Transférées
- `/mairie/menu/urbanisme`
- `/mairie/menu/environnement`
- `/mairie/menu/sante-social`
- `/mairie/menu/education-culture`
- `/mairie/menu/dev-economique`
- `/mairie/menu/domaines-forets`
- `/mairie/menu/protection-civile`
- `/mairie/menu/assainissement`
- `/mairie/menu/equipements`

## Développement

### Ajouter un Nouveau Domaine
1. Ajouter la route dans `controllers/dashboard.py`
2. Créer le template dans `views/dashboard_templates.xml`
3. Ajouter les styles CSS appropriés
4. Mettre à jour la logique JavaScript si nécessaire

### Personnaliser les Actions
1. Définir les actions dans `views/dashboard_menus.xml`
2. Référencer les actions dans les templates
3. Tester la navigation et les fallbacks

## Support

Pour toute question ou problème, consulter la documentation des modules individuels ou contacter l'équipe de développement Mairie Citoyen.