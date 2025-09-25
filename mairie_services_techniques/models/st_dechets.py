# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)

class StZoneCollecte(models.Model):
    """Modèle pour la gestion des zones de collecte des déchets"""
    
    _name = 'st.zone.collecte'
    _description = 'Zone de Collecte Déchets'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'commune_id, numero_zone'
    _rec_name = 'nom_complet'
    
    # ===== IDENTIFICATION =====
    numero_zone = fields.Char(
        'Numéro Zone',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('Nouveau'),
        help="Numéro unique d'identification de la zone"
    )
    
    nom_zone = fields.Char(
        'Nom Zone',
        required=True,
        tracking=True,
        help="Nom de la zone de collecte"
    )
    
    nom_complet = fields.Char(
        'Nom Complet',
        compute='_compute_nom_complet',
        store=True
    )
    
    # ===== LOCALISATION =====
    commune_id = fields.Many2one(
        'mairie.commune',
        'Commune',
        required=True,
        tracking=True
    )
    
    quartiers_ids = fields.Many2many(
        'mairie.quartier',
        'zone_collecte_quartier_rel',
        'zone_id',
        'quartier_id',
        'Quartiers Couverts',
        domain="[('commune_id', '=', commune_id)]"
    )
    
    perimetre_gps = fields.Text(
        'Périmètre GPS',
        help="Coordonnées GPS délimitant la zone (format GeoJSON)"
    )
    
    surface_km2 = fields.Float(
        'Surface (km²)',
        help="Surface de la zone en kilomètres carrés"
    )
    
    # ===== CARACTÉRISTIQUES DÉMOGRAPHIQUES =====
    population_estimee = fields.Integer(
        'Population Estimée',
        help="Nombre d'habitants dans la zone"
    )
    
    nb_menages = fields.Integer(
        'Nombre Ménages',
        help="Nombre de ménages dans la zone"
    )
    
    nb_commerces = fields.Integer(
        'Nombre Commerces',
        help="Nombre de commerces dans la zone"
    )
    
    nb_institutions = fields.Integer(
        'Nombre Institutions',
        help="Nombre d'institutions (écoles, hôpitaux, etc.)"
    )
    
    densite_population = fields.Float(
        'Densité Population (hab/km²)',
        compute='_compute_densite_population',
        store=True
    )
    
    # ===== TYPES DE DÉCHETS =====
    collecte_menagere = fields.Boolean(
        'Collecte Ménagère',
        default=True,
        help="Collecte des déchets ménagers"
    )
    
    collecte_selective = fields.Boolean(
        'Collecte Sélective',
        default=False,
        help="Collecte sélective (tri des déchets)"
    )
    
    collecte_verts = fields.Boolean(
        'Collecte Déchets Verts',
        default=False,
        help="Collecte des déchets verts"
    )
    
    collecte_encombrants = fields.Boolean(
        'Collecte Encombrants',
        default=False,
        help="Collecte des encombrants"
    )
    
    # ===== PRODUCTION DE DÉCHETS =====
    production_kg_jour = fields.Float(
        'Production (kg/jour)',
        compute='_compute_production_dechets',
        store=True,
        help="Production quotidienne estimée de déchets"
    )
    
    production_kg_habitant_jour = fields.Float(
        'Production/Habitant (kg/jour)',
        default=0.8,
        help="Production de déchets par habitant par jour"
    )
    
    production_mensuelle = fields.Float(
        'Production Mensuelle (tonnes)',
        compute='_compute_production_mensuelle',
        store=True
    )
    
    # ===== PLANIFICATION COLLECTE =====
    frequence_collecte = fields.Selection([
        ('quotidienne', 'Quotidienne'),
        ('tous_2_jours', 'Tous les 2 jours'),
        ('3_fois_semaine', '3 fois par semaine'),
        ('2_fois_semaine', '2 fois par semaine'),
        ('hebdomadaire', 'Hebdomadaire')
    ], string='Fréquence Collecte', required=True, default='tous_2_jours', tracking=True)
    
    jours_collecte = fields.Char(
        'Jours de Collecte',
        help="Jours de la semaine pour la collecte (ex: Lundi, Mercredi, Vendredi)"
    )
    
    heure_debut_collecte = fields.Float(
        'Heure Début Collecte',
        default=6.0,
        help="Heure de début de collecte (format 24h)"
    )
    
    heure_fin_collecte = fields.Float(
        'Heure Fin Collecte',
        default=14.0,
        help="Heure de fin de collecte (format 24h)"
    )
    
    duree_collecte_heures = fields.Float(
        'Durée Collecte (heures)',
        compute='_compute_duree_collecte',
        store=True
    )
    
    # ===== POINTS DE COLLECTE =====
    points_collecte_ids = fields.One2many(
        'st.point.collecte',
        'zone_id',
        'Points de Collecte'
    )
    
    nb_points_collecte = fields.Integer(
        'Nombre Points Collecte',
        compute='_compute_nb_points_collecte',
        store=True
    )
    
    capacite_totale_m3 = fields.Float(
        'Capacité Totale (m³)',
        compute='_compute_capacite_totale',
        store=True,
        help="Capacité totale des contenants"
    )
    
    taux_remplissage_moyen = fields.Float(
        'Taux Remplissage Moyen (%)',
        compute='_compute_taux_remplissage_moyen',
        store=True
    )
    
    # ===== ÉQUIPE ET VÉHICULES =====
    equipe_collecte_ids = fields.Many2many(
        'hr.employee',
        'zone_collecte_equipe_rel',
        'zone_id',
        'employee_id',
        'Équipe de Collecte',
        domain=[('department_id.name', 'ilike', 'technique')]
    )
    
    chef_equipe_id = fields.Many2one(
        'hr.employee',
        'Chef Équipe Collecte',
        domain=[('department_id.name', 'ilike', 'technique')]
    )
    
    vehicules_assignes_ids = fields.Many2many(
        'fleet.vehicle',
        'zone_collecte_vehicule_rel',
        'zone_id',
        'vehicle_id',
        'Véhicules Assignés',
        domain=[('fleet_is_municipal', '=', True), ('fleet_usage_principal', '=', 'collecte_dechets')]
    )
    
    # ===== TOURNÉES =====
    tournees_ids = fields.One2many(
        'st.tournee.collecte',
        'zone_id',
        'Tournées'
    )
    
    derniere_tournee_id = fields.Many2one(
        'st.tournee.collecte',
        'Dernière Tournée',
        help="Dernière tournée effectuée"
    )
    
    prochaine_tournee = fields.Datetime(
        'Prochaine Tournée',
        compute='_compute_prochaine_tournee',
        store=True
    )
    
    nb_tournees_mois = fields.Integer(
        'Tournées/Mois',
        compute='_compute_nb_tournees_mois',
        store=True
    )
    
    # ===== PERFORMANCE =====
    taux_couverture = fields.Float(
        'Taux Couverture (%)',
        default=100.0,
        help="Pourcentage de la zone effectivement couverte"
    )
    
    regularite_collecte = fields.Float(
        'Régularité Collecte (%)',
        compute='_compute_regularite_collecte',
        store=True,
        help="Pourcentage de respect de la planification"
    )
    
    satisfaction_usagers = fields.Float(
        'Satisfaction Usagers (/5)',
        help="Note de satisfaction des usagers"
    )
    
    # ===== COÛTS =====
    cout_collecte_mensuel = fields.Monetary(
        'Coût Collecte Mensuel',
        compute='_compute_cout_collecte_mensuel',
        store=True,
        currency_field='currency_id'
    )
    
    cout_par_tonne = fields.Monetary(
        'Coût/Tonne',
        compute='_compute_cout_par_tonne',
        store=True,
        currency_field='currency_id'
    )
    
    cout_par_habitant = fields.Monetary(
        'Coût/Habitant/Mois',
        compute='_compute_cout_par_habitant',
        store=True,
        currency_field='currency_id'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )
    
    # ===== SPÉCIFICITÉS SÉNÉGALAISES =====
    acces_difficile = fields.Boolean(
        'Accès Difficile',
        default=False,
        help="Zone d'accès difficile pour les véhicules"
    )
    
    zone_inondable = fields.Boolean(
        'Zone Inondable',
        default=False,
        help="Zone sujette aux inondations pendant l'hivernage"
    )
    
    contraintes_hivernage = fields.Text(
        'Contraintes Hivernage',
        help="Contraintes spécifiques pendant la saison des pluies"
    )
    
    adaptation_locale = fields.Text(
        'Adaptations Locales',
        help="Adaptations spécifiques au contexte local"
    )
    
    # ===== CHAMPS TECHNIQUES =====
    active = fields.Boolean(
        'Active',
        default=True
    )
    
    date_creation = fields.Datetime(
        'Date Création',
        default=fields.Datetime.now,
        readonly=True
    )
    
    # ===== MÉTHODES CALCULÉES =====
    @api.depends('nom_zone', 'commune_id')
    def _compute_nom_complet(self):
        """Calcul nom complet"""
        for zone in self:
            if zone.nom_zone and zone.commune_id:
                zone.nom_complet = f"{zone.nom_zone} - {zone.commune_id.name}"
            else:
                zone.nom_complet = zone.nom_zone or ''
    
    @api.depends('population_estimee', 'surface_km2')
    def _compute_densite_population(self):
        """Calcul densité population"""
        for zone in self:
            if zone.population_estimee and zone.surface_km2:
                zone.densite_population = zone.population_estimee / zone.surface_km2
            else:
                zone.densite_population = 0.0
    
    @api.depends('population_estimee', 'production_kg_habitant_jour')
    def _compute_production_dechets(self):
        """Calcul production quotidienne de déchets"""
        for zone in self:
            if zone.population_estimee and zone.production_kg_habitant_jour:
                zone.production_kg_jour = zone.population_estimee * zone.production_kg_habitant_jour
            else:
                zone.production_kg_jour = 0.0
    
    @api.depends('production_kg_jour')
    def _compute_production_mensuelle(self):
        """Calcul production mensuelle"""
        for zone in self:
            zone.production_mensuelle = (zone.production_kg_jour * 30) / 1000  # Conversion en tonnes
    
    @api.depends('heure_debut_collecte', 'heure_fin_collecte')
    def _compute_duree_collecte(self):
        """Calcul durée de collecte"""
        for zone in self:
            if zone.heure_fin_collecte > zone.heure_debut_collecte:
                zone.duree_collecte_heures = zone.heure_fin_collecte - zone.heure_debut_collecte
            else:
                zone.duree_collecte_heures = 0.0
    
    @api.depends('points_collecte_ids')
    def _compute_nb_points_collecte(self):
        """Calcul nombre de points de collecte"""
        for zone in self:
            zone.nb_points_collecte = len(zone.points_collecte_ids)
    
    @api.depends('points_collecte_ids.capacite_m3')
    def _compute_capacite_totale(self):
        """Calcul capacité totale"""
        for zone in self:
            zone.capacite_totale_m3 = sum(zone.points_collecte_ids.mapped('capacite_m3'))
    
    @api.depends('points_collecte_ids.taux_remplissage')
    def _compute_taux_remplissage_moyen(self):
        """Calcul taux de remplissage moyen"""
        for zone in self:
            if zone.points_collecte_ids:
                taux_remplissages = zone.points_collecte_ids.mapped('taux_remplissage')
                zone.taux_remplissage_moyen = sum(taux_remplissages) / len(taux_remplissages)
            else:
                zone.taux_remplissage_moyen = 0.0
    
    @api.depends('frequence_collecte')
    def _compute_prochaine_tournee(self):
        """Calcul prochaine tournée"""
        for zone in self:
            if zone.derniere_tournee_id and zone.derniere_tournee_id.date_tournee:
                # Calcul selon fréquence
                frequences_jours = {
                    'quotidienne': 1,
                    'tous_2_jours': 2,
                    '3_fois_semaine': 2,  # Approximation
                    '2_fois_semaine': 3,  # Approximation
                    'hebdomadaire': 7
                }
                
                jours_interval = frequences_jours.get(zone.frequence_collecte, 2)
                zone.prochaine_tournee = zone.derniere_tournee_id.date_tournee + timedelta(days=jours_interval)
            else:
                zone.prochaine_tournee = False
    
    @api.depends('tournees_ids.date_tournee')
    def _compute_nb_tournees_mois(self):
        """Calcul nombre de tournées du mois"""
        for zone in self:
            current_month = fields.Date.today().replace(day=1)
            next_month = (current_month + timedelta(days=32)).replace(day=1)
            
            tournees_mois = zone.tournees_ids.filtered(
                lambda t: current_month <= t.date_tournee < next_month
            )
            zone.nb_tournees_mois = len(tournees_mois)
    
    @api.depends('tournees_ids.statut')
    def _compute_regularite_collecte(self):
        """Calcul régularité de collecte"""
        for zone in self:
            if zone.tournees_ids:
                tournees_realisees = len(zone.tournees_ids.filtered(lambda t: t.statut == 'terminee'))
                zone.regularite_collecte = (tournees_realisees / len(zone.tournees_ids)) * 100
            else:
                zone.regularite_collecte = 0.0
    
    @api.depends('tournees_ids.cout_total')
    def _compute_cout_collecte_mensuel(self):
        """Calcul coût collecte mensuel"""
        for zone in self:
            current_month = fields.Date.today().replace(day=1)
            next_month = (current_month + timedelta(days=32)).replace(day=1)
            
            tournees_mois = zone.tournees_ids.filtered(
                lambda t: current_month <= t.date_tournee < next_month and t.cout_total
            )
            zone.cout_collecte_mensuel = sum(tournees_mois.mapped('cout_total'))
    
    @api.depends('cout_collecte_mensuel', 'production_mensuelle')
    def _compute_cout_par_tonne(self):
        """Calcul coût par tonne"""
        for zone in self:
            if zone.production_mensuelle and zone.production_mensuelle > 0:
                zone.cout_par_tonne = zone.cout_collecte_mensuel / zone.production_mensuelle
            else:
                zone.cout_par_tonne = 0.0
    
    @api.depends('cout_collecte_mensuel', 'population_estimee')
    def _compute_cout_par_habitant(self):
        """Calcul coût par habitant"""
        for zone in self:
            if zone.population_estimee and zone.population_estimee > 0:
                zone.cout_par_habitant = zone.cout_collecte_mensuel / zone.population_estimee
            else:
                zone.cout_par_habitant = 0.0
    
    # ===== MÉTHODES MÉTIER =====
    @api.model
    def create(self, vals):
        """Création avec numérotation automatique"""
        if vals.get('numero_zone', _('Nouveau')) == _('Nouveau'):
            vals['numero_zone'] = self.env['ir.sequence'].next_by_code('st.zone.collecte') or _('Nouveau')
        
        return super(StZoneCollecte, self).create(vals)
    
    def action_programmer_tournee(self):
        """Programmer une nouvelle tournée"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Programmer Tournée - %s') % self.nom_complet,
            'res_model': 'st.tournee.collecte',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_zone_id': self.id,
                'default_date_tournee': fields.Date.today(),
                'default_heure_debut': self.heure_debut_collecte,
                'default_heure_fin': self.heure_fin_collecte,
                'default_equipe_ids': [(6, 0, self.equipe_collecte_ids.ids)],
                'default_vehicule_id': self.vehicules_assignes_ids[0].id if self.vehicules_assignes_ids else False,
            }
        }
    
    def action_optimiser_tournee(self):
        """Optimiser l'itinéraire de collecte"""
        self.ensure_one()
        
        if not self.points_collecte_ids:
            raise UserError(_("Aucun point de collecte défini pour cette zone."))
        
        # Récupération coordonnées points
        points_gps = []
        for point in self.points_collecte_ids:
            if point.coordonnees_gps:
                points_gps.append(point.coordonnees_gps)
        
        if len(points_gps) < 2:
            raise UserError(_("Au moins 2 points avec coordonnées GPS sont nécessaires pour l'optimisation."))
        
        # Optimisation itinéraire
        calculs = self.env['st.calculs.avances']
        itineraire_optimise = calculs.optimize_route(points_gps)
        
        # Création tournée optimisée
        tournee = self.env['st.tournee.collecte'].create({
            'zone_id': self.id,
            'date_tournee': fields.Date.today(),
            'heure_debut': self.heure_debut_collecte,
            'heure_fin': self.heure_fin_collecte,
            'itineraire_optimise': '\n'.join(itineraire_optimise),
            'statut': 'planifiee'
        })
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Tournée Optimisée'),
            'res_model': 'st.tournee.collecte',
            'res_id': tournee.id,
            'view_mode': 'form',
            'target': 'current'
        }
    
    def action_analyser_performance(self):
        """Analyser les performances de la zone"""
        self.ensure_one()
        
        stats = {
            'production': {
                'kg_jour': self.production_kg_jour,
                'tonnes_mois': self.production_mensuelle,
                'kg_habitant_jour': self.production_kg_habitant_jour
            },
            'collecte': {
                'frequence': self.frequence_collecte,
                'regularite': self.regularite_collecte,
                'taux_couverture': self.taux_couverture,
                'nb_tournees_mois': self.nb_tournees_mois
            },
            'infrastructure': {
                'nb_points_collecte': self.nb_points_collecte,
                'capacite_totale_m3': self.capacite_totale_m3,
                'taux_remplissage_moyen': self.taux_remplissage_moyen
            },
            'financier': {
                'cout_mensuel': self.cout_collecte_mensuel,
                'cout_par_tonne': self.cout_par_tonne,
                'cout_par_habitant': self.cout_par_habitant
            },
            'satisfaction': {
                'note_usagers': self.satisfaction_usagers,
                'population_couverte': self.population_estimee
            }
        }
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Analyse Performance - %s') % self.nom_complet,
            'res_model': 'st.zone.collecte.analyse',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_zone_id': self.id,
                'default_statistiques': str(stats)
            }
        }
    
    # ===== CONTRAINTES =====
    @api.constrains('population_estimee', 'surface_km2')
    def _check_donnees_positives(self):
        """Vérifier données positives"""
        for zone in self:
            if zone.population_estimee and zone.population_estimee < 0:
                raise ValidationError(_("La population doit être positive."))
            if zone.surface_km2 and zone.surface_km2 <= 0:
                raise ValidationError(_("La surface doit être positive."))
    
    @api.constrains('heure_debut_collecte', 'heure_fin_collecte')
    def _check_heures_collecte(self):
        """Vérifier heures de collecte"""
        for zone in self:
            if not (0 <= zone.heure_debut_collecte <= 24) or not (0 <= zone.heure_fin_collecte <= 24):
                raise ValidationError(_("Les heures doivent être comprises entre 0 et 24."))
            if zone.heure_fin_collecte <= zone.heure_debut_collecte:
                raise ValidationError(_("L'heure de fin doit être postérieure à l'heure de début."))


class StPointCollecte(models.Model):
    """Modèle pour les points de collecte des déchets"""
    
    _name = 'st.point.collecte'
    _description = 'Point de Collecte Déchets'
    _order = 'zone_id, numero_point'
    
    numero_point = fields.Char(
        'Numéro Point',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('Nouveau')
    )
    
    zone_id = fields.Many2one(
        'st.zone.collecte',
        'Zone de Collecte',
        required=True,
        ondelete='cascade'
    )
    
    nom_point = fields.Char(
        'Nom Point',
        required=True
    )
    
    adresse = fields.Char(
        'Adresse',
        required=True
    )
    
    coordonnees_gps = fields.Text(
        'Coordonnées GPS'
    )
    
    type_contenant = fields.Selection([
        ('bac_plastique', 'Bac Plastique'),
        ('conteneur_metal', 'Conteneur Métallique'),
        ('benne', 'Benne'),
        ('point_apport', 'Point d\'Apport Volontaire'),
        ('composteur', 'Composteur'),
        ('autre', 'Autre')
    ], string='Type Contenant', required=True, default='bac_plastique')
    
    capacite_m3 = fields.Float(
        'Capacité (m³)',
        required=True,
        default=1.0
    )
    
    taux_remplissage = fields.Float(
        'Taux Remplissage (%)',
        default=0.0,
        help="Taux de remplissage actuel"
    )
    
    etat_contenant = fields.Selection([
        ('excellent', 'Excellent'),
        ('bon', 'Bon'),
        ('moyen', 'Moyen'),
        ('mauvais', 'Mauvais'),
        ('hors_service', 'Hors Service')
    ], string='État Contenant', default='bon', tracking=True)
    
    derniere_collecte = fields.Date(
        'Dernière Collecte'
    )
    
    frequence_vidage = fields.Selection([
        ('quotidien', 'Quotidien'),
        ('tous_2_jours', 'Tous les 2 jours'),
        ('hebdomadaire', 'Hebdomadaire')
    ], string='Fréquence Vidage', default='tous_2_jours')
    
    @api.model
    def create(self, vals):
        """Création avec numérotation automatique"""
        if vals.get('numero_point', _('Nouveau')) == _('Nouveau'):
            vals['numero_point'] = self.env['ir.sequence'].next_by_code('st.point.collecte') or _('Nouveau')
        
        return super(StPointCollecte, self).create(vals)


class StTourneeCollecte(models.Model):
    """Modèle pour les tournées de collecte"""
    
    _name = 'st.tournee.collecte'
    _description = 'Tournée de Collecte'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_tournee desc, heure_debut'
    
    numero_tournee = fields.Char(
        'Numéro Tournée',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('Nouveau')
    )
    
    zone_id = fields.Many2one(
        'st.zone.collecte',
        'Zone de Collecte',
        required=True
    )
    
    date_tournee = fields.Date(
        'Date Tournée',
        required=True,
        default=fields.Date.today,
        tracking=True
    )
    
    heure_debut = fields.Float(
        'Heure Début',
        required=True,
        default=6.0
    )
    
    heure_fin = fields.Float(
        'Heure Fin',
        required=True,
        default=14.0
    )
    
    heure_debut_reelle = fields.Float(
        'Heure Début Réelle'
    )
    
    heure_fin_reelle = fields.Float(
        'Heure Fin Réelle'
    )
    
    duree_prevue = fields.Float(
        'Durée Prévue (heures)',
        compute='_compute_duree_prevue',
        store=True
    )
    
    duree_reelle = fields.Float(
        'Durée Réelle (heures)',
        compute='_compute_duree_reelle',
        store=True
    )
    
    equipe_ids = fields.Many2many(
        'hr.employee',
        'tournee_equipe_rel',
        'tournee_id',
        'employee_id',
        'Équipe'
    )
    
    vehicule_id = fields.Many2one(
        'fleet.vehicle',
        'Véhicule',
        domain=[('fleet_is_municipal', '=', True)]
    )
    
    itineraire_optimise = fields.Text(
        'Itinéraire Optimisé'
    )
    
    quantite_collectee_kg = fields.Float(
        'Quantité Collectée (kg)'
    )
    
    nb_points_visites = fields.Integer(
        'Points Visités'
    )
    
    statut = fields.Selection([
        ('planifiee', 'Planifiée'),
        ('en_cours', 'En Cours'),
        ('terminee', 'Terminée'),
        ('annulee', 'Annulée')
    ], string='Statut', default='planifiee', tracking=True)
    
    cout_carburant = fields.Monetary(
        'Coût Carburant',
        currency_field='currency_id'
    )
    
    cout_main_oeuvre = fields.Monetary(
        'Coût Main d\'Œuvre',
        currency_field='currency_id'
    )
    
    cout_total = fields.Monetary(
        'Coût Total',
        compute='_compute_cout_total',
        store=True,
        currency_field='currency_id'
    )
    
    observations = fields.Text(
        'Observations'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )
    
    @api.depends('heure_debut', 'heure_fin')
    def _compute_duree_prevue(self):
        """Calcul durée prévue"""
        for tournee in self:
            if tournee.heure_fin > tournee.heure_debut:
                tournee.duree_prevue = tournee.heure_fin - tournee.heure_debut
            else:
                tournee.duree_prevue = 0.0
    
    @api.depends('heure_debut_reelle', 'heure_fin_reelle')
    def _compute_duree_reelle(self):
        """Calcul durée réelle"""
        for tournee in self:
            if tournee.heure_debut_reelle and tournee.heure_fin_reelle and tournee.heure_fin_reelle > tournee.heure_debut_reelle:
                tournee.duree_reelle = tournee.heure_fin_reelle - tournee.heure_debut_reelle
            else:
                tournee.duree_reelle = 0.0
    
    @api.depends('cout_carburant', 'cout_main_oeuvre')
    def _compute_cout_total(self):
        """Calcul coût total"""
        for tournee in self:
            tournee.cout_total = (tournee.cout_carburant or 0.0) + (tournee.cout_main_oeuvre or 0.0)
    
    @api.model
    def create(self, vals):
        """Création avec numérotation automatique"""
        if vals.get('numero_tournee', _('Nouveau')) == _('Nouveau'):
            vals['numero_tournee'] = self.env['ir.sequence'].next_by_code('st.tournee.collecte') or _('Nouveau')
        
        return super(StTourneeCollecte, self).create(vals)
    
    def action_commencer_tournee(self):
        """Commencer la tournée"""
        self.ensure_one()
        
        self.write({
            'statut': 'en_cours',
            'heure_debut_reelle': fields.Datetime.now().hour + fields.Datetime.now().minute/60
        })
        
        # Mettre véhicule en mission
        if self.vehicule_id:
            self.vehicule_id.write({
                'fleet_disponibilite': 'en_mission',
                'fleet_mission_actuelle': f"Collecte {self.zone_id.nom_zone}"
            })
    
    def action_terminer_tournee(self):
        """Terminer la tournée"""
        self.ensure_one()
        
        self.write({
            'statut': 'terminee',
            'heure_fin_reelle': fields.Datetime.now().hour + fields.Datetime.now().minute/60
        })
        
        # Libérer véhicule
        if self.vehicule_id:
            self.vehicule_id.write({
                'fleet_disponibilite': 'disponible',
                'fleet_mission_actuelle': False
            })
        
        # Mettre à jour dernière tournée de la zone
        self.zone_id.write({'derniere_tournee_id': self.id})