# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging
import math

_logger = logging.getLogger(__name__)

class StIntervention(models.Model):
    """Modèle principal pour la gestion des interventions techniques municipales"""
    
    _name = 'st.intervention'
    _description = 'Intervention Technique Municipale'
    _inherit = ['mail.thread', 'mail.activity.mixin', 'portal.mixin']
    _order = 'date_creation desc, priorite_municipale desc, numero_intervention desc'
    _rec_name = 'numero_intervention'
    
    # ===== IDENTIFICATION ET RÉFÉRENCE =====
    numero_intervention = fields.Char(
        'Numéro Intervention',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('Nouveau'),
        help="Numéro unique d'identification de l'intervention"
    )
    
    name = fields.Char(
        'Titre Intervention',
        required=True,
        tracking=True,
        help="Titre descriptif de l'intervention"
    )
    
    description = fields.Text(
        'Description Détaillée',
        required=True,
        tracking=True,
        help="Description complète du problème ou de l'intervention à réaliser"
    )
    
    reference_externe = fields.Char(
        'Référence Externe',
        help="Référence externe (bon de commande, ticket, etc.)"
    )
    
    # ===== CLASSIFICATION TECHNIQUE =====
    type_intervention = fields.Selection([
        ('preventive', 'Maintenance Préventive'),
        ('curative', 'Maintenance Curative'),
        ('urgence', 'Intervention d\'Urgence'),
        ('amenagement', 'Aménagement'),
        ('controle', 'Contrôle/Inspection'),
        ('nettoyage', 'Nettoyage'),
        ('reparation', 'Réparation'),
        ('installation', 'Installation'),
        ('renovation', 'Rénovation'),
        ('demolition', 'Démolition')
    ], string='Type d\'Intervention', required=True, tracking=True, default='curative')
    
    domaine_technique = fields.Selection([
        ('voirie', 'Voirie et Éclairage Public'),
        ('maintenance', 'Maintenance Infrastructures'),
        ('dechets', 'Gestion des Déchets'),
        ('espaces_verts', 'Espaces Verts et Jardins'),
        ('signalisation', 'Signalisation Urbaine'),
        ('urgence', 'Interventions d\'Urgence'),
        ('assainissement', 'Assainissement'),
        ('batiment', 'Bâtiments Municipaux'),
        ('reseaux', 'Réseaux (Eau, Électricité)'),
        ('transport', 'Transport Municipal')
    ], string='Domaine Technique', required=True, tracking=True)
    
    sous_domaine = fields.Selection([
        # Voirie
        ('chaussee', 'Chaussée'),
        ('trottoir', 'Trottoirs'),
        ('eclairage_public', 'Éclairage Public'),
        ('drainage', 'Drainage'),
        # Déchets
        ('collecte_menagere', 'Collecte Ménagère'),
        ('collecte_selective', 'Collecte Sélective'),
        ('nettoyage_voirie', 'Nettoyage Voirie'),
        ('points_collecte', 'Points de Collecte'),
        # Espaces verts
        ('parcs_jardins', 'Parcs et Jardins'),
        ('alignement_arbres', 'Alignement d\'Arbres'),
        ('espaces_sportifs', 'Espaces Sportifs'),
        ('aires_jeux', 'Aires de Jeux'),
        # Signalisation
        ('panneaux', 'Panneaux'),
        ('marquage_sol', 'Marquage au Sol'),
        ('feux_circulation', 'Feux de Circulation'),
        # Bâtiment
        ('mairie', 'Hôtel de Ville'),
        ('ecoles', 'Écoles'),
        ('centres_sante', 'Centres de Santé'),
        ('marches', 'Marchés')
    ], string='Sous-Domaine')
    
    priorite_municipale = fields.Selection([
        ('routine', 'Routine'),
        ('normale', 'Normale'),
        ('importante', 'Importante'),
        ('urgente', 'Urgente'),
        ('critique', 'Critique')
    ], string='Priorité Municipale', required=True, default='normale', tracking=True)
    
    niveau_complexite = fields.Selection([
        ('simple', 'Simple'),
        ('moyen', 'Moyen'),
        ('complexe', 'Complexe'),
        ('tres_complexe', 'Très Complexe')
    ], string='Niveau Complexité', default='moyen')
    
    # ===== LOCALISATION GÉOGRAPHIQUE =====
    commune_id = fields.Many2one(
        'mairie.commune',
        'Commune',
        required=True,
        default=lambda self: self._get_default_commune(),
        tracking=True
    )
    
    quartier_id = fields.Many2one(
        'mairie.quartier',
        'Quartier',
        domain="[('commune_id', '=', commune_id)]"
    )
    
    adresse_intervention = fields.Char(
        'Adresse Intervention',
        required=True,
        help="Adresse précise de l'intervention"
    )
    
    coordonnees_gps = fields.Text(
        'Coordonnées GPS',
        help="Coordonnées GPS au format latitude,longitude"
    )
    
    distance_base_km = fields.Float(
        'Distance Base (km)',
        compute='_compute_distance_base',
        store=True,
        help="Distance depuis la base des services techniques"
    )
    
    zone_intervention = fields.Char(
        'Zone d\'Intervention',
        help="Zone ou secteur d'intervention"
    )
    
    acces_site = fields.Selection([
        ('facile', 'Accès Facile'),
        ('moyen', 'Accès Moyen'),
        ('difficile', 'Accès Difficile'),
        ('special', 'Accès Spécialisé Requis')
    ], string='Accessibilité Site', default='facile')
    
    # ===== PLANIFICATION TEMPORELLE =====
    date_creation = fields.Datetime(
        'Date Création',
        default=fields.Datetime.now,
        readonly=True,
        tracking=True
    )
    
    date_planifiee = fields.Datetime(
        'Date Planifiée',
        required=True,
        tracking=True,
        help="Date et heure planifiées pour l'intervention"
    )
    
    date_debut_reelle = fields.Datetime(
        'Début Réel',
        tracking=True,
        help="Date et heure réelles de début d'intervention"
    )
    
    date_fin_reelle = fields.Datetime(
        'Fin Réelle',
        tracking=True,
        help="Date et heure réelles de fin d'intervention"
    )
    
    duree_prevue_heures = fields.Float(
        'Durée Prévue (heures)',
        default=2.0,
        required=True,
        help="Durée estimée de l'intervention en heures"
    )
    
    duree_reelle_heures = fields.Float(
        'Durée Réelle (heures)',
        compute='_compute_duree_reelle',
        store=True,
        help="Durée réelle de l'intervention calculée automatiquement"
    )
    
    ecart_duree_heures = fields.Float(
        'Écart Durée (heures)',
        compute='_compute_ecart_duree',
        store=True,
        help="Écart entre durée prévue et réelle"
    )
    
    delai_planification_heures = fields.Float(
        'Délai Planification (heures)',
        compute='_compute_delai_planification',
        store=True,
        help="Délai entre création et planification"
    )
    
    # ===== ÉQUIPE ET RESSOURCES HUMAINES =====
    equipe_chef_id = fields.Many2one(
        'hr.employee',
        'Chef d\'Équipe',
        required=True,
        domain=[('department_id.name', 'ilike', 'technique')],
        tracking=True,
        help="Responsable de l'équipe d'intervention"
    )
    
    agents_ids = fields.Many2many(
        'hr.employee',
        'intervention_agent_rel',
        'intervention_id',
        'agent_id',
        'Agents Assignés',
        domain=[('department_id.name', 'ilike', 'technique')],
        help="Agents assignés à cette intervention"
    )
    
    nb_agents_requis = fields.Integer(
        'Nombre Agents Requis',
        default=2,
        help="Nombre d'agents nécessaires pour l'intervention"
    )
    
    nb_agents_assignes = fields.Integer(
        'Nombre Agents Assignés',
        compute='_compute_nb_agents_assignes',
        store=True
    )
    
    competences_requises = fields.Text(
        'Compétences Requises',
        help="Compétences techniques nécessaires"
    )
    
    # ===== MATÉRIEL ET ÉQUIPEMENTS =====
    vehicule_id = fields.Many2one(
        'fleet.vehicle',
        'Véhicule Assigné',
        domain=[('fleet_is_municipal', '=', True)],
        tracking=True
    )
    
    materiel_requis = fields.Text(
        'Matériel Requis',
        help="Liste du matériel nécessaire pour l'intervention"
    )
    
    equipements_ids = fields.Many2many(
        'maintenance.equipment',
        'intervention_equipment_rel',
        'intervention_id',
        'equipment_id',
        'Équipements Utilisés',
        domain=[('maint_is_municipal', '=', True)]
    )
    
    outils_speciaux = fields.Text(
        'Outils Spéciaux',
        help="Outils spécialisés nécessaires"
    )
    
    # ===== COÛTS ET BUDGET =====
    cout_main_oeuvre = fields.Monetary(
        'Coût Main d\'Œuvre',
        currency_field='currency_id',
        help="Coût de la main d'œuvre calculé automatiquement"
    )
    
    cout_materiel = fields.Monetary(
        'Coût Matériel',
        currency_field='currency_id',
        help="Coût des matériaux et fournitures utilisés"
    )
    
    cout_transport = fields.Monetary(
        'Coût Transport',
        currency_field='currency_id',
        help="Coût du transport (carburant, usure véhicule)"
    )
    
    cout_equipement = fields.Monetary(
        'Coût Équipement',
        currency_field='currency_id',
        help="Coût d'utilisation des équipements"
    )
    
    cout_sous_traitance = fields.Monetary(
        'Coût Sous-Traitance',
        currency_field='currency_id',
        help="Coût de sous-traitance externe"
    )
    
    cout_total = fields.Monetary(
        'Coût Total',
        compute='_compute_cout_total',
        store=True,
        currency_field='currency_id',
        help="Coût total de l'intervention"
    )
    
    budget_alloue = fields.Monetary(
        'Budget Alloué',
        currency_field='currency_id',
        help="Budget alloué pour cette intervention"
    )
    
    ecart_budgetaire = fields.Monetary(
        'Écart Budgétaire',
        compute='_compute_ecart_budgetaire',
        store=True,
        currency_field='currency_id',
        help="Différence entre budget alloué et coût réel"
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )
    
    # ===== ÉTAT ET WORKFLOW =====
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('planifie', 'Planifiée'),
        ('en_cours', 'En Cours'),
        ('suspendue', 'Suspendue'),
        ('terminee', 'Terminée'),
        ('validee', 'Validée'),
        ('annulee', 'Annulée'),
        ('reportee', 'Reportée')
    ], string='État', default='draft', tracking=True, required=True)
    
    motif_suspension = fields.Text(
        'Motif Suspension',
        help="Raison de la suspension de l'intervention"
    )
    
    motif_annulation = fields.Text(
        'Motif Annulation',
        help="Raison de l'annulation de l'intervention"
    )
    
    date_report = fields.Datetime(
        'Date Report',
        help="Nouvelle date en cas de report"
    )
    
    # ===== RÉSULTATS ET QUALITÉ =====
    intervention_reussie = fields.Boolean(
        'Intervention Réussie',
        help="Indique si l'intervention a été menée à bien"
    )
    
    qualite_execution = fields.Selection([
        ('excellente', 'Excellente'),
        ('bonne', 'Bonne'),
        ('moyenne', 'Moyenne'),
        ('insuffisante', 'Insuffisante')
    ], string='Qualité Exécution')
    
    taux_completion = fields.Float(
        'Taux Completion (%)',
        default=100.0,
        help="Pourcentage de completion de l'intervention"
    )
    
    satisfaction_citoyen = fields.Selection([
        ('1', 'Très Insatisfait'),
        ('2', 'Insatisfait'),
        ('3', 'Neutre'),
        ('4', 'Satisfait'),
        ('5', 'Très Satisfait')
    ], string='Satisfaction Citoyen')
    
    note_globale = fields.Float(
        'Note Globale (/10)',
        compute='_compute_note_globale',
        store=True,
        help="Note globale calculée automatiquement"
    )
    
    # ===== DOCUMENTATION =====
    compte_rendu = fields.Text(
        'Compte-Rendu Technique',
        help="Compte-rendu détaillé de l'intervention réalisée"
    )
    
    photos_avant = fields.Binary('Photos Avant Intervention')
    photos_apres = fields.Binary('Photos Après Intervention')
    
    documents_joints = fields.Many2many(
        'ir.attachment',
        'intervention_attachment_rel',
        'intervention_id',
        'attachment_id',
        'Documents Joints'
    )
    
    problemes_rencontres = fields.Text(
        'Problèmes Rencontrés',
        help="Description des difficultés rencontrées pendant l'intervention"
    )
    
    recommandations = fields.Text(
        'Recommandations',
        help="Recommandations pour éviter la récurrence du problème"
    )
    
    actions_correctives = fields.Text(
        'Actions Correctives',
        help="Actions correctives à mettre en place"
    )
    
    # ===== RELATIONS SAMA MAIRIE =====
    signalement_id = fields.Many2one(
        'mairie.signalement',
        'Signalement Origine',
        help="Signalement citoyen à l'origine de cette intervention"
    )
    
    citoyen_demandeur_id = fields.Many2one(
        'mairie.citoyen',
        'Citoyen Demandeur',
        related='signalement_id.citoyen_id',
        store=True,
        help="Citoyen à l'origine du signalement"
    )
    
    equipement_concerne_id = fields.Many2one(
        'maintenance.equipment',
        'Équipement Concerné',
        help="Équipement municipal concerné par l'intervention"
    )
    
    voie_concernee_id = fields.Many2one(
        'st.voie',
        'Voie Concernée',
        help="Voie municipale concernée"
    )
    
    projet_id = fields.Many2one(
        'project.project',
        'Projet Associé',
        help="Projet municipal associé"
    )
    
    # ===== SUIVI ET CONTRÔLE =====
    date_validation = fields.Datetime(
        'Date Validation',
        readonly=True,
        help="Date de validation de l'intervention"
    )
    
    validateur_id = fields.Many2one(
        'hr.employee',
        'Validateur',
        readonly=True,
        help="Agent ayant validé l'intervention"
    )
    
    controle_qualite = fields.Boolean(
        'Contrôle Qualité Effectué',
        help="Indique si un contrôle qualité a été effectué"
    )
    
    date_controle_qualite = fields.Date(
        'Date Contrôle Qualité',
        help="Date du contrôle qualité"
    )
    
    controleur_qualite_id = fields.Many2one(
        'hr.employee',
        'Contrôleur Qualité',
        help="Agent ayant effectué le contrôle qualité"
    )
    
    # ===== SPÉCIFICITÉS CLIMATIQUES SÉNÉGALAISES =====
    contraintes_climatiques = fields.Text(
        'Contraintes Climatiques',
        help="Contraintes liées au climat (pluie, harmattan, chaleur)"
    )
    
    periode_optimale = fields.Selection([
        ('matin', 'Matin (6h-12h)'),
        ('apres_midi', 'Après-midi (14h-18h)'),
        ('nuit', 'Nuit (18h-6h)'),
        ('saison_seche', 'Saison Sèche Uniquement'),
        ('eviter_hivernage', 'Éviter Hivernage')
    ], string='Période Optimale')
    
    impact_meteo = fields.Boolean(
        'Impact Météorologique',
        help="Intervention sensible aux conditions météo"
    )
    
    # ===== MÉTHODES CALCULÉES =====
    @api.depends('coordonnees_gps', 'commune_id')
    def _compute_distance_base(self):
        """Calcul de la distance depuis la base des services techniques"""
        for intervention in self:
            if intervention.coordonnees_gps and intervention.commune_id:
                try:
                    coords = intervention.coordonnees_gps.split(',')
                    if len(coords) == 2:
                        lat = float(coords[0].strip())
                        lon = float(coords[1].strip())
                        
                        # Coordonnées base (à récupérer depuis configuration commune)
                        base_lat, base_lon = intervention._get_base_coordinates()
                        
                        # Calcul distance haversine
                        distance = intervention._calculate_haversine_distance(
                            base_lat, base_lon, lat, lon
                        )
                        intervention.distance_base_km = round(distance, 2)
                    else:
                        intervention.distance_base_km = 0.0
                except:
                    intervention.distance_base_km = 0.0
            else:
                intervention.distance_base_km = 0.0
    
    @api.depends('date_debut_reelle', 'date_fin_reelle')
    def _compute_duree_reelle(self):
        """Calcul de la durée réelle d'intervention"""
        for intervention in self:
            if intervention.date_debut_reelle and intervention.date_fin_reelle:
                delta = intervention.date_fin_reelle - intervention.date_debut_reelle
                intervention.duree_reelle_heures = delta.total_seconds() / 3600
            else:
                intervention.duree_reelle_heures = 0.0
    
    @api.depends('duree_prevue_heures', 'duree_reelle_heures')
    def _compute_ecart_duree(self):
        """Calcul de l'écart de durée"""
        for intervention in self:
            intervention.ecart_duree_heures = (intervention.duree_reelle_heures or 0.0) - (intervention.duree_prevue_heures or 0.0)
    
    @api.depends('date_creation', 'date_planifiee')
    def _compute_delai_planification(self):
        """Calcul du délai de planification"""
        for intervention in self:
            if intervention.date_creation and intervention.date_planifiee:
                delta = intervention.date_planifiee - intervention.date_creation
                intervention.delai_planification_heures = delta.total_seconds() / 3600
            else:
                intervention.delai_planification_heures = 0.0
    
    @api.depends('agents_ids')
    def _compute_nb_agents_assignes(self):
        """Calcul du nombre d'agents assignés"""
        for intervention in self:
            intervention.nb_agents_assignes = len(intervention.agents_ids)
    
    @api.depends('cout_main_oeuvre', 'cout_materiel', 'cout_transport', 'cout_equipement', 'cout_sous_traitance')
    def _compute_cout_total(self):
        """Calcul du coût total d'intervention"""
        for intervention in self:
            intervention.cout_total = (
                (intervention.cout_main_oeuvre or 0.0) +
                (intervention.cout_materiel or 0.0) +
                (intervention.cout_transport or 0.0) +
                (intervention.cout_equipement or 0.0) +
                (intervention.cout_sous_traitance or 0.0)
            )
    
    @api.depends('budget_alloue', 'cout_total')
    def _compute_ecart_budgetaire(self):
        """Calcul de l'écart budgétaire"""
        for intervention in self:
            intervention.ecart_budgetaire = (intervention.budget_alloue or 0.0) - (intervention.cout_total or 0.0)
    
    @api.depends('qualite_execution', 'satisfaction_citoyen', 'taux_completion', 'ecart_duree_heures')
    def _compute_note_globale(self):
        """Calcul de la note globale de l'intervention"""
        for intervention in self:
            note = 0.0
            
            # Note qualité (40%)
            if intervention.qualite_execution:
                qualite_notes = {'excellente': 10, 'bonne': 8, 'moyenne': 6, 'insuffisante': 3}
                note += qualite_notes.get(intervention.qualite_execution, 5) * 0.4
            
            # Note satisfaction citoyen (30%)
            if intervention.satisfaction_citoyen:
                note += int(intervention.satisfaction_citoyen) * 2 * 0.3
            
            # Note completion (20%)
            note += (intervention.taux_completion / 10) * 0.2
            
            # Pénalité retard (10%)
            if intervention.ecart_duree_heures > 0:
                penalite = min(intervention.ecart_duree_heures / intervention.duree_prevue_heures * 2, 2)
                note -= penalite * 0.1
            
            intervention.note_globale = max(0, min(10, note))
    
    # ===== MÉTHODES MÉTIER =====
    @api.model
    def create(self, vals):
        """Création avec numérotation automatique"""
        if vals.get('numero_intervention', _('Nouveau')) == _('Nouveau'):
            vals['numero_intervention'] = self.env['ir.sequence'].next_by_code('st.intervention') or _('Nouveau')
        
        # Calcul automatique coût main d'œuvre si agents assignés
        if 'agents_ids' in vals and not vals.get('cout_main_oeuvre'):
            vals['cout_main_oeuvre'] = self._calculate_cout_main_oeuvre(vals)
        
        intervention = super(StIntervention, self).create(vals)
        
        # Notification création si urgente
        if intervention.priorite_municipale in ['urgente', 'critique']:
            intervention._notify_urgence()
        
        return intervention
    
    def write(self, vals):
        """Mise à jour avec logique métier"""
        # Recalcul coût main d'œuvre si modification équipe
        if 'agents_ids' in vals or 'duree_reelle_heures' in vals:
            for intervention in self:
                if not vals.get('cout_main_oeuvre'):
                    vals['cout_main_oeuvre'] = intervention._calculate_cout_main_oeuvre(vals)
        
        # Notification changement priorité
        if 'priorite_municipale' in vals:
            for intervention in self:
                if vals['priorite_municipale'] in ['urgente', 'critique'] and intervention.priorite_municipale not in ['urgente', 'critique']:
                    intervention._notify_urgence()
        
        return super(StIntervention, self).write(vals)
    
    def action_planifier(self):
        """Planifier l'intervention"""
        self.ensure_one()
        
        # Vérifications prérequis
        if not self.equipe_chef_id:
            raise UserError(_("Veuillez assigner un chef d'équipe avant la planification."))
        
        if not self.agents_ids:
            raise UserError(_("Veuillez assigner au moins un agent."))
        
        if self.nb_agents_assignes < self.nb_agents_requis:
            raise UserError(_("Nombre d'agents insuffisant (%d requis, %d assignés).") % (self.nb_agents_requis, self.nb_agents_assignes))
        
        # Vérifier disponibilité véhicule
        if self.vehicule_id and not self._check_vehicule_disponible():
            raise UserError(_("Le véhicule assigné n'est pas disponible à la date planifiée."))
        
        # Mise à jour état
        self.write({
            'state': 'planifie'
        })
        
        # Réserver véhicule si assigné
        if self.vehicule_id:
            self._reserver_vehicule()
        
        # Notification équipe
        self._notify_equipe_planification()
        
        self.message_post(
            body=_("Intervention planifiée pour le %s avec l'équipe de %s") % (
                self.date_planifiee, self.equipe_chef_id.name
            ),
            message_type='notification'
        )
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Intervention Planifiée'),
                'message': _('L\'intervention a été planifiée avec succès.'),
                'type': 'success',
                'sticky': False,
            }
        }
    
    def action_commencer(self):
        """Commencer l'intervention"""
        self.ensure_one()
        
        if self.state != 'planifie':
            raise UserError(_("Seules les interventions planifiées peuvent être commencées."))
        
        # Vérifications terrain
        if not self.agents_ids:
            raise UserError(_("Aucun agent assigné pour cette intervention."))
        
        # Mise à jour état et dates
        self.write({
            'state': 'en_cours',
            'date_debut_reelle': fields.Datetime.now()
        })
        
        # Mise à jour statut véhicule
        if self.vehicule_id:
            self.vehicule_id.write({
                'fleet_disponibilite': 'en_mission',
                'fleet_mission_actuelle': self.name,
                'fleet_conducteur_actuel_id': self.equipe_chef_id.id
            })
        
        # Notification
        self.message_post(
            body=_("Intervention commencée par l'équipe de %s") % self.equipe_chef_id.name,
            message_type='notification'
        )
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Intervention Commencée'),
                'message': _('L\'intervention a été commencée avec succès.'),
                'type': 'success',
                'sticky': False,
            }
        }
    
    def action_terminer(self):
        """Terminer l'intervention"""
        self.ensure_one()
        
        if self.state != 'en_cours':
            raise UserError(_("Seules les interventions en cours peuvent être terminées."))
        
        if not self.compte_rendu:
            raise UserError(_("Veuillez saisir un compte-rendu avant de terminer l'intervention."))
        
        # Mise à jour état et dates
        self.write({
            'state': 'terminee',
            'date_fin_reelle': fields.Datetime.now(),
            'intervention_reussie': True
        })
        
        # Libération véhicule
        if self.vehicule_id:
            self.vehicule_id.write({
                'fleet_disponibilite': 'disponible',
                'fleet_mission_actuelle': False,
                'fleet_conducteur_actuel_id': False
            })
        
        # Notification citoyen si applicable
        if self.citoyen_demandeur_id:
            self._notify_citoyen_completion()
        
        # Mise à jour statistiques performance
        self._update_performance_stats()
        
        self.message_post(
            body=_("Intervention terminée avec succès. Durée: %s heures") % self.duree_reelle_heures,
            message_type='notification'
        )
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Intervention Terminée'),
                'message': _('L\'intervention a été terminée avec succès.'),
                'type': 'success',
                'sticky': False,
            }
        }
    
    def action_valider(self):
        """Valider l'intervention"""
        self.ensure_one()
        
        if self.state != 'terminee':
            raise UserError(_("Seules les interventions terminées peuvent être validées."))
        
        # Vérifications validation
        if not self.controle_qualite:
            raise UserError(_("Un contrôle qualité doit être effectué avant validation."))
        
        # Mise à jour état
        self.write({
            'state': 'validee',
            'date_validation': fields.Datetime.now(),
            'validateur_id': self.env.user.employee_id.id
        })
        
        self.message_post(
            body=_("Intervention validée par %s") % self.env.user.name,
            message_type='notification'
        )
    
    def action_suspendre(self, motif):
        """Suspendre l'intervention"""
        self.ensure_one()
        
        if self.state not in ['planifie', 'en_cours']:
            raise UserError(_("Seules les interventions planifiées ou en cours peuvent être suspendues."))
        
        self.write({
            'state': 'suspendue',
            'motif_suspension': motif
        })
        
        # Libération ressources
        if self.vehicule_id and self.vehicule_id.fleet_disponibilite == 'en_mission':
            self.vehicule_id.fleet_disponibilite = 'disponible'
        
        self.message_post(
            body=_("Intervention suspendue. Motif: %s") % motif,
            message_type='notification'
        )
    
    def action_annuler(self, motif):
        """Annuler l'intervention"""
        self.ensure_one()
        
        if self.state in ['terminee', 'validee']:
            raise UserError(_("Une intervention terminée ou validée ne peut pas être annulée."))
        
        self.write({
            'state': 'annulee',
            'motif_annulation': motif
        })
        
        # Libération ressources
        if self.vehicule_id:
            self.vehicule_id.fleet_disponibilite = 'disponible'
        
        self.message_post(
            body=_("Intervention annulée. Motif: %s") % motif,
            message_type='notification'
        )
    
    def action_reporter(self, nouvelle_date, motif):
        """Reporter l'intervention"""
        self.ensure_one()
        
        if self.state not in ['draft', 'planifie']:
            raise UserError(_("Seules les interventions en brouillon ou planifiées peuvent être reportées."))
        
        self.write({
            'state': 'reportee',
            'date_report': nouvelle_date,
            'motif_suspension': motif  # Réutilisation du champ
        })
        
        self.message_post(
            body=_("Intervention reportée au %s. Motif: %s") % (nouvelle_date, motif),
            message_type='notification'
        )
    
    # ===== MÉTHODES UTILITAIRES =====
    def _get_default_commune(self):
        """Récupérer commune par défaut de l'utilisateur"""
        if self.env.user.employee_id and self.env.user.employee_id.department_id:
            return self.env.user.employee_id.department_id.commune_id.id
        return False
    
    def _get_base_coordinates(self):
        """Récupérer coordonnées base services techniques"""
        if self.commune_id and hasattr(self.commune_id, 'coordonnees_services_techniques'):
            coords = self.commune_id.coordonnees_services_techniques.split(',')
            if len(coords) == 2:
                return float(coords[0]), float(coords[1])
        
        # Coordonnées par défaut (Dakar)
        return 14.6928, -17.4467
    
    def _calculate_haversine_distance(self, lat1, lon1, lat2, lon2):
        """Calcul distance haversine entre deux points GPS"""
        R = 6371  # Rayon terre en km
        
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = (math.sin(dlat/2) * math.sin(dlat/2) +
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
             math.sin(dlon/2) * math.sin(dlon/2))
        
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        distance = R * c
        
        return distance
    
    def _calculate_cout_main_oeuvre(self, vals=None):
        """Calcul automatique coût main d'œuvre"""
        if vals is None:
            vals = {}
        
        # Récupération données
        agents = vals.get('agents_ids', self.agents_ids)
        duree = vals.get('duree_reelle_heures', self.duree_reelle_heures) or vals.get('duree_prevue_heures', self.duree_prevue_heures)
        
        if not agents or not duree:
            return 0.0
        
        # Calcul basé sur taux horaires moyens par catégorie
        taux_horaires = {
            'chef_equipe': 2500,  # FCFA/heure
            'agent_qualifie': 2000,
            'agent_standard': 1500,
            'apprenti': 1000
        }
        
        cout_total = 0.0
        if isinstance(agents, list) and len(agents) > 0:
            # Estimation basée sur nombre d'agents
            nb_agents = len(agents[0][2]) if agents[0][0] == 6 else len(agents)
            cout_total = nb_agents * taux_horaires['agent_standard'] * duree
        
        return cout_total
    
    def _check_vehicule_disponible(self):
        """Vérifier disponibilité du véhicule"""
        if not self.vehicule_id or not self.date_planifiee:
            return True
        
        # Vérifier réservations conflictuelles
        date_fin_estimee = self.date_planifiee + timedelta(hours=self.duree_prevue_heures)
        
        conflits = self.env['fleet.vehicle.reservation'].search([
            ('vehicle_id', '=', self.vehicule_id.id),
            ('state', 'in', ['confirmee', 'en_cours']),
            '|',
            '&', ('date_debut', '<=', self.date_planifiee), ('date_fin', '>', self.date_planifiee),
            '&', ('date_debut', '<', date_fin_estimee), ('date_fin', '>=', date_fin_estimee)
        ])
        
        return len(conflits) == 0
    
    def _reserver_vehicule(self):
        """Réserver le véhicule pour l'intervention"""
        if self.vehicule_id and self.date_planifiee:
            date_fin_estimee = self.date_planifiee + timedelta(hours=self.duree_prevue_heures)
            
            self.env['fleet.vehicle.reservation'].create({
                'vehicle_id': self.vehicule_id.id,
                'date_debut': self.date_planifiee,
                'date_fin': date_fin_estimee,
                'mission': self.name,
                'conducteur_id': self.equipe_chef_id.id,
                'service_demandeur': 'Services Techniques',
                'state': 'confirmee'
            })
    
    def _notify_urgence(self):
        """Notification en cas d'intervention urgente"""
        template = self.env.ref('mairie_services_techniques.email_template_intervention_urgente', raise_if_not_found=False)
        if template:
            template.send_mail(self.id, force_send=True)
    
    def _notify_equipe_planification(self):
        """Notifier l'équipe de la planification"""
        template = self.env.ref('mairie_services_techniques.email_template_intervention_planifiee', raise_if_not_found=False)
        if template:
            template.send_mail(self.id, force_send=True)
    
    def _notify_citoyen_completion(self):
        """Notifier le citoyen de la fin d'intervention"""
        if self.citoyen_demandeur_id:
            template = self.env.ref('mairie_services_techniques.email_template_intervention_terminee_citoyen', raise_if_not_found=False)
            if template:
                template.send_mail(self.id, force_send=True)
    
    def _update_performance_stats(self):
        """Mise à jour des statistiques de performance"""
        # Intégration avec module performance si disponible
        if 'st.performance' in self.env:
            self.env['st.performance'].create({
                'intervention_id': self.id,
                'date_intervention': self.date_fin_reelle,
                'duree_prevue': self.duree_prevue_heures,
                'duree_reelle': self.duree_reelle_heures,
                'cout_total': self.cout_total,
                'satisfaction_citoyen': int(self.satisfaction_citoyen) if self.satisfaction_citoyen else 0,
                'qualite_execution': self.qualite_execution,
                'domaine_technique': self.domaine_technique,
                'commune_id': self.commune_id.id,
                'note_globale': self.note_globale
            })
    
    # ===== MÉTHODES DE RECHERCHE =====
    @api.model
    def get_interventions_urgentes(self):
        """Retourne les interventions urgentes en cours"""
        return self.search([
            ('priorite_municipale', 'in', ['urgente', 'critique']),
            ('state', 'in', ['draft', 'planifie', 'en_cours'])
        ])
    
    @api.model
    def get_interventions_retard(self):
        """Retourne les interventions en retard"""
        return self.search([
            ('date_planifiee', '<', fields.Datetime.now()),
            ('state', 'in', ['planifie', 'en_cours'])
        ])
    
    @api.model
    def get_interventions_par_domaine(self, domaine):
        """Retourne les interventions d'un domaine"""
        return self.search([('domaine_technique', '=', domaine)])
    
    @api.model
    def search_by_location(self, latitude, longitude, radius_km=5):
        """Recherche interventions par localisation"""
        interventions = self.search([('coordonnees_gps', '!=', False)])
        
        interventions_proches = []
        for intervention in interventions:
            try:
                coords = intervention.coordonnees_gps.split(',')
                if len(coords) == 2:
                    lat = float(coords[0].strip())
                    lon = float(coords[1].strip())
                    
                    distance = intervention._calculate_haversine_distance(
                        latitude, longitude, lat, lon
                    )
                    
                    if distance <= radius_km:
                        interventions_proches.append(intervention.id)
            except:
                continue
        
        return self.browse(interventions_proches)
    
    # ===== CONTRAINTES =====
    @api.constrains('date_planifiee', 'date_debut_reelle', 'date_fin_reelle')
    def _check_dates_coherence(self):
        """Vérification cohérence des dates"""
        for intervention in self:
            if intervention.date_debut_reelle and intervention.date_fin_reelle:
                if intervention.date_fin_reelle <= intervention.date_debut_reelle:
                    raise ValidationError(_("La date de fin doit être postérieure à la date de début."))
            
            if intervention.date_planifiee and intervention.date_planifiee < fields.Datetime.now() - timedelta(hours=1):
                if intervention.state == 'draft':
                    raise ValidationError(_("La date planifiée ne peut pas être dans le passé."))
    
    @api.constrains('cout_main_oeuvre', 'cout_materiel', 'cout_transport', 'cout_equipement', 'cout_sous_traitance')
    def _check_couts_positifs(self):
        """Vérification que les coûts sont positifs"""
        for intervention in self:
            couts = [
                intervention.cout_main_oeuvre or 0,
                intervention.cout_materiel or 0,
                intervention.cout_transport or 0,
                intervention.cout_equipement or 0,
                intervention.cout_sous_traitance or 0
            ]
            if any(cout < 0 for cout in couts):
                raise ValidationError(_("Les coûts doivent être positifs."))
    
    @api.constrains('duree_prevue_heures')
    def _check_duree_realiste(self):
        """Vérification durée réaliste"""
        for intervention in self:
            if intervention.duree_prevue_heures <= 0 or intervention.duree_prevue_heures > 168:  # 1 semaine max
                raise ValidationError(_("La durée prévue doit être comprise entre 0 et 168 heures."))
    
    @api.constrains('taux_completion')
    def _check_taux_completion(self):
        """Vérification taux de completion"""
        for intervention in self:
            if intervention.taux_completion < 0 or intervention.taux_completion > 100:
                raise ValidationError(_("Le taux de completion doit être compris entre 0 et 100%."))
    
    @api.constrains('nb_agents_requis', 'nb_agents_assignes')
    def _check_agents_coherence(self):
        """Vérification cohérence agents"""
        for intervention in self:
            if intervention.nb_agents_requis < 0:
                raise ValidationError(_("Le nombre d'agents requis doit être positif."))
            
            if intervention.state == 'planifie' and intervention.nb_agents_assignes < intervention.nb_agents_requis:
                raise ValidationError(_("Nombre d'agents insuffisant pour planifier l'intervention."))