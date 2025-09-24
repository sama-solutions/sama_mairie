Feuille de route de finalisation – Suite Mairie Citoyen (Odoo 18 CE)

Objectifs
- Stabiliser le noyau mairie_citoyen et le portail
- Finaliser mairie_services_citoyens (UX portail, pièces jointes, notifications, documents)
- Compléter le menu interne (module mairie_dashboard) avec indicateurs éventuels si requis
- Amener chaque micromodule à un MVP installable (modèles, vues, sécurité, menus)
- Mettre en place une stratégie de tests automatisés et de déploiement
- Documenter et préparer la mise en production

Planning indicatif (6 semaines)
S1 – Stabilisation du noyau et audit
- Audit installation: __manifest__.py, data/, security/, views/ (tous les fichiers existent et se chargent sans erreur)
- Vérifier/compléter: séquences, données de base, menus, rapports QWeb
- Portail de base: contrôleurs controllers/portal.py, templates views/portal_templates.xml (accès, redirections, sécurité)
- Correctifs rapides issus des logs (scripts start_* et test_*)
- Livrables: module mairie_citoyen installable sans erreurs, CRUD citoyen/carte complet, rapport carte OK, menus et portail accessibles

S2 – Services aux Citoyens (Phase 1: Portail)
- Création et soumission de demande côté portail (route /my/requests/new)
- Upload de pièces justificatives (ir.attachment lié à la demande)
- Validation front (JS) + back (constraints Python)
- Notifications internes (mail.thread) et statut (draft → submitted → in_progress → done)
- Livrables: portail utilisable, pièces jointes stockées, séquences opérationnelles, couverture de tests de base

S3 – Services aux Citoyens (Phase 2: Intégration/Reporting)
- Génération de documents (attestations, certificats) via QWeb
- Emails automatiques sur changement d’état (mail.template)
- Tableaux de bord simples (read_group) et filtres/chercheurs avancés en back-office
- Tests unitaires (models, controllers, portal) et fixtures de données
- Livrables: documents QWeb, modèles d’emails, tests verts (CI locale), stats visibles

S4 – Menu interne (navigation 3 niveaux)
- CSS/JS des assets (mairie_dashboard/static/src) et contrôleur (controllers/dashboard.py) – composant Menu interne
- Cartes/tuiles interactives et navigation 3 niveaux (templates + menus)
- (Optionnel) KPIs depuis modèles: citoyens, cartes, demandes de services (read_group, sudo avec prudence) – affichables dans certaines tuiles du menu
- Sécurité d’accès au menu interne selon groupes
- Livrables: tableau de bord opérationnel, métriques réelles, performances correctes

S5 – Micromodules MVP (9 transférés + municipaux restants)
- Pour chaque module: manifest, modèles minimaux, vues (liste/form), menus, security/ir.model.access.csv, data/demo
- Lien standard avec res.partner (citoyen/acteur) quand pertinent
- Portail si nécessaire: endpoint /my/... avec règles d’accès
- Livrables: tous les modules s’installent, écrans basiques fonctionnels, cohérence UI/UX

S6 – QA, sécurité, i18n, déploiement
- Record rules et règles portail (domaines sur partner_id), revue d’accès (groupes)
- Internationalisation: extraction et traduction fr (et alternatives si besoin)
- Performance: index, store=True sur champs calculés critiques, limitation n+1
- Packaging: scripts, odoo.conf, doc d’installation et d’exploitation, sauvegardes
- Livrables: check-list qualité validée, paquet prêt pour pré‑prod, plan de rollback

Backlog détaillé par composant
1) Noyau mairie_citoyen
- Modèles: models/mairie_citoyen.py, models/mairie_carte.py – valider contraintes, compute, onchanges
- Données: data/carte_types_data.xml – compléter types/durées; data/dashboard_data.xml – valider
- Vues: views/* (citoyen, carte, menus, portail, landing) – cohérence des actions, filtres, smart buttons
- Rapport: report/carte_citoyen_report.xml – mise en page, QR code, champs obligatoires
- Sécurité: security/ir.model.access.csv + éventuelles record rules (portail/partenaire)
- Cron/Automations: renouvellement, alertes expirations (mail, activité)

2) mairie_services_citoyens
- État actuel: contrôleurs portal, modèles item/request, templates portail – voir ENHANCEMENT_PLAN.md et ENHANCEMENT_SUMMARY.md
- À finaliser court terme (Phase 1):
  - Formulaire création (portal_request_create.xml) + pièces jointes (ir.attachment)
  - Améliorer validation serveur (constraints SQL/Python)
  - Notifications internes via mail.thread, suiveurs par service
- À finaliser moyen terme (Phase 2):
  - Documents QWeb (attestation/certificat), mail.template sur états
  - Filtres/chercheurs avancés, statistiques back-office
  - Tests unitaires et HttpCase pour routes portail

3) mairie_dashboard (Menu interne)
- Compléter controllers/dashboard.py pour agréger: mairie.citoyen, mairie.carte, mairie.services_citoyens.request
- Finaliser vues dashboard_templates.xml + menus; brancher assets (static/src/css, js) – intitulés conformes (Menu/Landing)
- (Optionnel) Tuiles d’indicateurs: citoyens actifs, cartes valides/expirant, demandes ouvertes/7j/30j, temps de traitement médian

4) Micromodules transférés et municipaux
- Pour chacun: créer squelette complet si manquant (controllers/, models/, views/, data/, security/)
- MVP recommandé: modèle principal + lien res.partner, états simples (draft/active/closed), vues liste/form
- Menus sous les catégories du menu interne; cohérence des labels et icônes
- Valider dépendances dans chaque __manifest__.py

5) Sécurité et conformité
- Revue complète d’ir.model.access.csv et record rules par module
- Portail: toutes les routes limitent aux enregistrements du partenaire connecté (domaines + sudo limité)
- Nettoyage des usages sudo, journalisation des changements (mail.thread)
- Politique pièces jointes: tailles/types autorisés, suppression sécurisée

6) Données et démos
- data/demo_data.xml cohérent pour démos (citoyens, cartes, demandes)
- Séquences (mairie_services_citoyens/data/sequence.xml) validées
- Scripts de peuplement pour environnements de test

7) Tests et qualité (voir TESTING_STRATEGY.md)
- Arborescence tests/ par module (unitaires, controllers, portal, intégration)
- Scénarios clés: création citoyen+carte, workflow demande de service, génération document, accès portail
- Commandes: odoo-bin --test-enable -i <module> -d <db_test> avec logs capturés
- Objectifs: couverture 80% globale, 90% modèles, 85% controllers

8) CI/CD et déploiement
- CI: lint (flake8/black), tests, vérif XML, packaging
- Artefacts: zip/tar des modules avec versioning
- Environnements: dev (scripts start_*), pré‑prod, prod; stratégie de backup/restauration
- Monitoring: logs, métriques de base (nombre erreurs, latence)

Risques et atténuations
- Divergence de schémas entre modules: standardiser conventions (états, noms champs)
- Sécurité portail: prioriser record rules et domaines, tests d’intrusion simples
- Performance sur listes volumineuses: index, champs stockés, vues optimisées
- Dette technique CSS/JS: factoriser assets, éviter duplication

Prochaines actions immédiates (7 à 10 jours)
- Exécuter un audit installation: test_simple.sh puis test_cycle.sh; collecter erreurs
- Valider périmètre fonctionnel attendu par la mairie (atelier d’1h, liste priorisée)
- Démarrer Phase S2: uploader pièces justificatives + notifications sur mairie_services_citoyens
- Compléter contrôleur et tuiles du menu interne avec 3 KPIs de base (si conservés)
- Mettre en place la structure tests/ pour mairie_services_citoyens et écrire 3 tests critiques

Critères d’acceptation fin de projet
- Tous les modules s’installent sans erreurs, menus cohérents
- Portail citoyen opérationnel (création et suivi de demande), documents générés
- Dashboard affiche KPIs réels et se charge < 2 s en moyenne
- 0 fail test sur la suite automatisée, couverture globale ≥ 80%
- Documentation d’installation/exploitation livrée et validée

Notes contextuelles
- Fichiers utiles déjà présents: README.md, TESTING_STRATEGY.md, MICROMODULES_ENHANCEMENT_PLAN.md, mairie_services_citoyens/ENHANCEMENT_PLAN.md
- Module legacy à valider: marie_start_menu (typo/usage)
