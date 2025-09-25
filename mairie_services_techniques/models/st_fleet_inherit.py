# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)

class FleetVehicleInheritMunicipal(models.Model):
    """Extension du modèle fleet.vehicle pour les véhicules municipaux"""
    
    _inherit = 'fleet.vehicle'
    _description = 'Extension Véhicule pour Flotte Municipale'
    
    # ===== CLASSIFICATION MUNICIPALE =====
    fleet_is_municipal = fields.Boolean(
        'Véhicule Municipal',
        default=False,
        help="Indique si ce véhicule appartient à la municipalité"
    )
    
    fleet_service_affectation = fields.Selection([
        ('voirie', 'Services Voirie'),
        ('dechets', 'Collecte Déchets'),
        ('espaces_verts', 'Espaces Verts'),
        ('maintenance', 'Maintenance'),
        ('urgence', 'Interventions Urgence'),
        ('transport', 'Transport Municipal'),
        ('direction', 'Direction/Administration'),
        ('police_municipale', 'Police Municipale'),
        ('pompiers', 'Sapeurs-Pompiers'),
        ('social', 'Services Sociaux')
    ], string='Service d\'Affectation', tracking=True)
    
    fleet_type_municipal = fields.Selection([
        ('utilitaire_leger', 'Utilitaire Léger'),
        ('camion_benne', 'Camion Benne'),
        ('camion_plateau', 'Camion Plateau'),
        ('tracteur', 'Tracteur'),
        ('tondeuse_autoportee', 'Tondeuse Autoportée'),
        ('balayeuse', 'Balayeuse'),
        ('camion_citerne', 'Camion Citerne'),
        ('vehicule_intervention', 'Véhicule Intervention'),
        ('ambulance', 'Ambulance'),
        ('voiture_service', 'Voiture de Service'),
        ('moto', 'Moto/Scooter'),
        ('engin_chantier', 'Engin de Chantier')
    ], string='Type Véhicule Municipal')
    
    fleet_usage_principal = fields.Selection([
        ('collecte_dechets', 'Collecte Déchets'),
        ('transport_materiel', 'Transport Matériel'),
        ('intervention_urgence', 'Intervention Urgence'),
        ('entretien_voirie', 'Entretien Voirie'),
        ('entretien_espaces_verts', 'Entretien Espaces Verts'),
        ('transport_personnel', 'Transport Personnel'),
        ('patrouille', 'Patrouille/Surveillance'),
        ('livraison', 'Livraison'),
        ('ceremonie', 'Cérémonies Officielles')
    ], string='Usage Principal')
    
    # ===== SPÉCIFICITÉS TECHNIQUES =====
    fleet_equipements_speciaux = fields.Text(
        'Équipements Spéciaux',
        help="Liste des équipements spéciaux installés (benne, grue, etc.)"
    )
    
    fleet_capacite_charge_kg = fields.Float(
        'Capacité Charge (kg)',
        help="Capacité de charge maximale en kilogrammes"
    )
    
    fleet_capacite_volume_m3 = fields.Float(
        'Capacité Volume (m³)',
        help="Capacité volumétrique en mètres cubes"
    )
    
    fleet_capacite_passagers = fields.Integer(
        'Capacité Passagers',
        default=2,
        help="Nombre maximum de passagers"
    )
    
    fleet_traction = fields.Selection([
        ('2wd', '2 Roues Motrices'),
        ('4wd', '4 Roues Motrices'),
        ('awd', 'Transmission Intégrale')
    ], string='Type Traction', default='2wd')
    
    fleet_boite_vitesse = fields.Selection([
        ('manuelle', 'Manuelle'),
        ('automatique', 'Automatique'),
        ('semi_automatique', 'Semi-Automatique')
    ], string='Boîte de Vitesse', default='manuelle')
    
    # ===== ADAPTATION CLIMATIQUE SÉNÉGALAISE =====
    fleet_climatisation = fields.Boolean(
        'Climatisation',
        default=False,
        help="Véhicule équipé de climatisation"
    )
    
    fleet_protection_poussiere = fields.Boolean(
        'Protection Poussière',
        default=False,
        help="Protection renforcée contre la poussière (harmattan)"
    )
    
    fleet_filtre_air_renforce = fields.Boolean(
        'Filtre Air Renforcé',
        default=False,
        help="Filtre à air renforcé pour conditions poussiéreuses"
    )
    
    fleet_protection_solaire = fields.Boolean(
        'Protection Solaire',
        default=False,
        help="Vitres teintées et protection UV"
    )
    
    fleet_adaptation_locale = fields.Boolean(
        'Adaptation Locale',
        default=False,
        help="Véhicule adapté aux conditions locales sénégalaises"
    )
    
    fleet_resistance_corrosion = fields.Boolean(
        'Résistance Corrosion',
        default=False,
        help="Protection contre la corrosion (air marin, humidité)"
    )
    
    # ===== UTILISATION MUNICIPALE =====
    fleet_zone_utilisation = fields.Char(
        'Zone d\'Utilisation',
        help="Zone géographique principale d'utilisation"
    )
    
    fleet_commune_affectation_id = fields.Many2one(
        'mairie.commune',
        'Commune d\'Affectation',
        help="Commune à laquelle le véhicule est affecté"
    )
    
    fleet_base_stationnement = fields.Char(
        'Base de Stationnement',
        help="Lieu habituel de stationnement du véhicule"
    )
    
    fleet_km_municipal_annuel = fields.Float(
        'Km Municipal Annuel',
        help="Kilométrage annuel estimé pour usage municipal"
    )
    
    fleet_km_reel_annuel = fields.Float(
        'Km Réel Annuel',
        compute='_compute_km_reel_annuel',
        store=True,
        help="Kilométrage réel sur l'année en cours"
    )
    
    fleet_heures_utilisation_jour = fields.Float(
        'Heures Utilisation/Jour',
        default=8.0,
        help="Nombre d'heures d'utilisation par jour"
    )
    
    # ===== COÛTS MUNICIPAUX =====
    fleet_cout_acquisition = fields.Monetary(
        'Coût Acquisition',
        currency_field='currency_id',
        help="Coût d'acquisition du véhicule"
    )
    
    fleet_cout_entretien_mensuel = fields.Monetary(
        'Coût Entretien Mensuel Estimé',
        currency_field='currency_id',
        help="Coût mensuel estimé d'entretien"
    )
    
    fleet_cout_carburant_mensuel = fields.Monetary(
        'Coût Carburant Mensuel',
        compute='_compute_cout_carburant_mensuel',
        store=True,
        currency_field='currency_id',
        help="Coût mensuel de carburant calculé"
    )
    
    fleet_cout_total_mensuel = fields.Monetary(
        'Coût Total Mensuel',
        compute='_compute_cout_total_mensuel',
        store=True,
        currency_field='currency_id',
        help="Coût total mensuel (entretien + carburant + assurance)"
    )
    
    fleet_budget_annuel_alloue = fields.Monetary(
        'Budget Annuel Alloué',
        currency_field='currency_id',
        help="Budget annuel alloué pour ce véhicule"
    )
    
    fleet_cout_reel_annuel = fields.Monetary(
        'Coût Réel Annuel',
        compute='_compute_cout_reel_annuel',
        store=True,
        currency_field='currency_id',
        help="Coût réel sur l'année en cours"
    )
    
    # ===== DISPONIBILITÉ ET PLANIFICATION =====
    fleet_disponibilite = fields.Selection([
        ('disponible', 'Disponible'),
        ('en_mission', 'En Mission'),
        ('maintenance', 'En Maintenance'),
        ('panne', 'En Panne'),
        ('reserve', 'Réservé'),
        ('hors_service', 'Hors Service')
    ], string='Disponibilité', default='disponible', tracking=True)
    
    fleet_mission_actuelle = fields.Char(
        'Mission Actuelle',
        help="Description de la mission en cours"
    )
    
    fleet_conducteur_actuel_id = fields.Many2one(
        'hr.employee',
        'Conducteur Actuel',
        domain=[('department_id.name', 'ilike', 'technique')],
        help="Conducteur actuellement assigné"
    )
    
    fleet_prochaine_maintenance = fields.Date(
        'Prochaine Maintenance',
        help="Date de la prochaine maintenance programmée"
    )
    
    fleet_alerte_maintenance = fields.Boolean(
        'Alerte Maintenance',
        compute='_compute_alerte_maintenance',
        help="Alerte si maintenance due dans moins de 7 jours"
    )
    
    # ===== PERFORMANCE ET STATISTIQUES =====
    fleet_consommation_moyenne = fields.Float(
        'Consommation Moyenne (L/100km)',
        help="Consommation moyenne de carburant"
    )
    
    fleet_consommation_reelle = fields.Float(
        'Consommation Réelle (L/100km)',
        compute='_compute_consommation_reelle',
        store=True,
        help="Consommation réelle calculée"
    )
    
    fleet_taux_disponibilite = fields.Float(
        'Taux Disponibilité (%)',
        compute='_compute_taux_disponibilite',
        store=True,
        help="Pourcentage de disponibilité du véhicule"
    )
    
    fleet_nb_pannes_annee = fields.Integer(
        'Nombre Pannes Année',
        compute='_compute_nb_pannes_annee',
        store=True,
        help="Nombre de pannes sur l'année en cours"
    )
    
    fleet_note_fiabilite = fields.Selection([
        ('1', 'Très Faible'),
        ('2', 'Faible'),
        ('3', 'Moyenne'),
        ('4', 'Bonne'),
        ('5', 'Excellente')
    ], string='Note Fiabilité', compute='_compute_note_fiabilite', store=True)
    
    # ===== ÉQUIPE ET CONDUCTEURS =====
    fleet_conducteurs_autorises_ids = fields.Many2many(
        'hr.employee',
        'fleet_vehicle_driver_rel',
        'vehicle_id',
        'driver_id',
        'Conducteurs Autorisés',
        domain=[('department_id.name', 'ilike', 'technique')]
    )
    
    fleet_responsable_vehicule_id = fields.Many2one(
        'hr.employee',
        'Responsable Véhicule',
        domain=[('department_id.name', 'ilike', 'technique')],
        help="Agent responsable de ce véhicule"
    )
    
    # ===== RÉSERVATIONS =====
    fleet_reservation_ids = fields.One2many(
        'fleet.vehicle.reservation',
        'vehicle_id',
        'Réservations'
    )
    
    fleet_prochaine_reservation = fields.Datetime(
        'Prochaine Réservation',
        compute='_compute_prochaine_reservation',
        help="Date de la prochaine réservation"
    )
    
    # ===== MÉTHODES CALCULÉES =====
    @api.depends('odometer_ids')
    def _compute_km_reel_annuel(self):
        """Calcul kilométrage réel annuel"""
        for vehicle in self:
            if vehicle.fleet_is_municipal:
                current_year = fields.Date.today().year
                start_year = fields.Date(current_year, 1, 1)
                end_year = fields.Date(current_year, 12, 31)
                
                odometers = vehicle.odometer_ids.filtered(
                    lambda o: start_year <= o.date <= end_year
                ).sorted('date')
                
                if len(odometers) >= 2:
                    km_debut = odometers[0].value
                    km_fin = odometers[-1].value
                    vehicle.fleet_km_reel_annuel = km_fin - km_debut
                else:
                    vehicle.fleet_km_reel_annuel = 0.0
            else:
                vehicle.fleet_km_reel_annuel = 0.0
    
    @api.depends('fleet_km_reel_annuel', 'fleet_consommation_moyenne')
    def _compute_cout_carburant_mensuel(self):
        """Calcul coût carburant mensuel"""
        # Prix moyen carburant au Sénégal (FCFA/litre)
        prix_carburant = 750  # À configurer selon type carburant
        
        for vehicle in self:
            if vehicle.fleet_km_reel_annuel and vehicle.fleet_consommation_moyenne:
                km_mensuel = vehicle.fleet_km_reel_annuel / 12
                litres_mensuel = (km_mensuel * vehicle.fleet_consommation_moyenne) / 100
                vehicle.fleet_cout_carburant_mensuel = litres_mensuel * prix_carburant
            else:
                vehicle.fleet_cout_carburant_mensuel = 0.0
    
    @api.depends('fleet_cout_entretien_mensuel', 'fleet_cout_carburant_mensuel')
    def _compute_cout_total_mensuel(self):
        """Calcul coût total mensuel"""
        for vehicle in self:
            # Estimation assurance mensuelle
            assurance_mensuelle = (vehicle.fleet_cout_acquisition or 0) * 0.05 / 12  # 5% annuel
            
            vehicle.fleet_cout_total_mensuel = (
                (vehicle.fleet_cout_entretien_mensuel or 0) +
                (vehicle.fleet_cout_carburant_mensuel or 0) +
                assurance_mensuelle
            )
    
    @api.depends('fleet_cout_total_mensuel')
    def _compute_cout_reel_annuel(self):
        """Calcul coût réel annuel"""
        for vehicle in self:
            vehicle.fleet_cout_reel_annuel = (vehicle.fleet_cout_total_mensuel or 0) * 12
    
    @api.depends('fuel_log_ids')
    def _compute_consommation_reelle(self):
        """Calcul consommation réelle"""
        for vehicle in self:
            if vehicle.fuel_log_ids:
                # Calcul sur les 6 derniers mois
                six_months_ago = fields.Date.today() - timedelta(days=180)
                recent_logs = vehicle.fuel_log_ids.filtered(
                    lambda l: l.date >= six_months_ago
                ).sorted('date')
                
                if len(recent_logs) >= 2:
                    total_fuel = sum(recent_logs.mapped('liter'))
                    km_debut = recent_logs[0].odometer
                    km_fin = recent_logs[-1].odometer
                    km_parcourus = km_fin - km_debut
                    
                    if km_parcourus > 0:
                        vehicle.fleet_consommation_reelle = (total_fuel / km_parcourus) * 100
                    else:
                        vehicle.fleet_consommation_reelle = 0.0
                else:
                    vehicle.fleet_consommation_reelle = vehicle.fleet_consommation_moyenne or 0.0
            else:
                vehicle.fleet_consommation_reelle = vehicle.fleet_consommation_moyenne or 0.0
    
    @api.depends('fleet_prochaine_maintenance')
    def _compute_alerte_maintenance(self):
        """Calcul alerte maintenance"""
        today = fields.Date.today()
        for vehicle in self:
            if vehicle.fleet_prochaine_maintenance:
                delta = vehicle.fleet_prochaine_maintenance - today
                vehicle.fleet_alerte_maintenance = delta.days <= 7
            else:
                vehicle.fleet_alerte_maintenance = False
    
    @api.depends('fleet_disponibilite')
    def _compute_taux_disponibilite(self):
        """Calcul taux de disponibilité"""
        for vehicle in self:
            if vehicle.fleet_is_municipal:
                # Calcul sur les 30 derniers jours
                # Simplification: disponible si pas en panne ou maintenance
                if vehicle.fleet_disponibilite in ['disponible', 'en_mission', 'reserve']:
                    vehicle.fleet_taux_disponibilite = 95.0  # Estimation
                elif vehicle.fleet_disponibilite in ['maintenance']:
                    vehicle.fleet_taux_disponibilite = 80.0
                elif vehicle.fleet_disponibilite in ['panne', 'hors_service']:
                    vehicle.fleet_taux_disponibilite = 50.0
                else:
                    vehicle.fleet_taux_disponibilite = 90.0
            else:
                vehicle.fleet_taux_disponibilite = 100.0
    
    @api.depends('fleet_disponibilite')
    def _compute_nb_pannes_annee(self):
        """Calcul nombre de pannes sur l'année"""
        for vehicle in self:
            # Intégration avec historique maintenance si disponible
            current_year = fields.Date.today().year
            if hasattr(vehicle, 'maintenance_request_ids'):
                pannes = vehicle.maintenance_request_ids.filtered(
                    lambda r: r.request_date and r.request_date.year == current_year and r.maintenance_type == 'corrective'
                )
                vehicle.fleet_nb_pannes_annee = len(pannes)
            else:
                # Estimation basée sur disponibilité
                vehicle.fleet_nb_pannes_annee = 2 if vehicle.fleet_disponibilite == 'panne' else 1
    
    @api.depends('fleet_taux_disponibilite', 'fleet_nb_pannes_annee')
    def _compute_note_fiabilite(self):
        """Calcul note de fiabilité"""
        for vehicle in self:
            if vehicle.fleet_taux_disponibilite >= 95 and vehicle.fleet_nb_pannes_annee <= 1:
                vehicle.fleet_note_fiabilite = '5'
            elif vehicle.fleet_taux_disponibilite >= 90 and vehicle.fleet_nb_pannes_annee <= 2:
                vehicle.fleet_note_fiabilite = '4'
            elif vehicle.fleet_taux_disponibilite >= 80 and vehicle.fleet_nb_pannes_annee <= 4:
                vehicle.fleet_note_fiabilite = '3'
            elif vehicle.fleet_taux_disponibilite >= 70:
                vehicle.fleet_note_fiabilite = '2'
            else:
                vehicle.fleet_note_fiabilite = '1'
    
    @api.depends('fleet_reservation_ids.date_debut')
    def _compute_prochaine_reservation(self):
        """Calcul prochaine réservation"""
        now = fields.Datetime.now()
        for vehicle in self:
            prochaines = vehicle.fleet_reservation_ids.filtered(
                lambda r: r.date_debut > now and r.state in ['confirmee', 'en_cours']
            ).sorted('date_debut')
            
            vehicle.fleet_prochaine_reservation = prochaines[0].date_debut if prochaines else False
    
    # ===== MÉTHODES MÉTIER =====
    def action_reserver_vehicule(self, date_debut, date_fin, mission, conducteur_id):
        """Réserver le véhicule pour une mission"""
        self.ensure_one()
        
        # Vérifier disponibilité
        if not self.check_disponibilite(date_debut, date_fin):
            raise UserError(_("Le véhicule n'est pas disponible sur cette période."))
        
        # Vérifier conducteur autorisé
        if conducteur_id not in self.fleet_conducteurs_autorises_ids.ids:
            raise UserError(_("Ce conducteur n'est pas autorisé à conduire ce véhicule."))
        
        # Créer réservation
        reservation = self.env['fleet.vehicle.reservation'].create({
            'vehicle_id': self.id,
            'date_debut': date_debut,
            'date_fin': date_fin,
            'mission': mission,
            'conducteur_id': conducteur_id,
            'state': 'confirmee'
        })
        
        # Mettre à jour statut si réservation immédiate
        if date_debut <= fields.Datetime.now():
            self.fleet_disponibilite = 'en_mission'
            self.fleet_mission_actuelle = mission
            self.fleet_conducteur_actuel_id = conducteur_id
        
        return reservation
    
    def check_disponibilite(self, date_debut, date_fin):
        """Vérifier disponibilité du véhicule sur une période"""
        self.ensure_one()
        
        # Vérifier état général
        if self.fleet_disponibilite in ['panne', 'hors_service']:
            return False
        
        # Vérifier conflits réservations
        conflits = self.fleet_reservation_ids.filtered(
            lambda r: r.state in ['confirmee', 'en_cours'] and
                     not (r.date_fin <= date_debut or r.date_debut >= date_fin)
        )
        
        return len(conflits) == 0
    
    def action_commencer_mission(self):
        """Commencer une mission"""
        self.ensure_one()
        
        if not self.fleet_conducteur_actuel_id:
            raise UserError(_("Veuillez assigner un conducteur avant de commencer la mission."))
        
        self.write({
            'fleet_disponibilite': 'en_mission',
            'last_odometer': self.odometer  # Enregistrer kilométrage début
        })
        
        self.message_post(
            body=_("Mission commencée par %s") % self.fleet_conducteur_actuel_id.name,
            message_type='notification'
        )
    
    def action_terminer_mission(self, km_fin=None, observations=None):
        """Terminer une mission"""
        self.ensure_one()
        
        # Enregistrer kilométrage fin
        if km_fin:
            self.env['fleet.vehicle.odometer'].create({
                'vehicle_id': self.id,
                'value': km_fin,
                'date': fields.Date.today(),
                'driver_id': self.fleet_conducteur_actuel_id.id
            })
        
        # Mettre à jour statut
        self.write({
            'fleet_disponibilite': 'disponible',
            'fleet_mission_actuelle': False,
            'fleet_conducteur_actuel_id': False
        })
        
        # Enregistrer observations
        if observations:
            self.message_post(
                body=_("Mission terminée. Observations: %s") % observations,
                message_type='comment'
            )
        else:
            self.message_post(
                body=_("Mission terminée avec succès"),
                message_type='notification'
            )
    
    def action_declarer_panne(self, description_panne):
        """Déclarer une panne"""
        self.ensure_one()
        
        # Mettre à jour statut
        self.write({
            'fleet_disponibilite': 'panne',
            'fleet_mission_actuelle': False
        })
        
        # Créer demande de maintenance
        maintenance_request = self.env['maintenance.request'].create({
            'name': f"Panne - {self.name}",
            'equipment_id': self.id,  # Si véhicule lié à équipement
            'maintenance_type': 'corrective',
            'priority': '1',  # Haute priorité
            'description': description_panne,
            'request_date': fields.Datetime.now(),
            'maint_source_demande': 'urgence',
            'maint_niveau_urgence': 'urgent'
        })
        
        self.message_post(
            body=_("Panne déclarée: %s. Demande maintenance créée: %s") % (description_panne, maintenance_request.name),
            message_type='notification'
        )
        
        return maintenance_request
    
    def action_programmer_maintenance(self):
        """Programmer maintenance préventive"""
        self.ensure_one()
        
        # Calculer prochaine maintenance selon kilométrage
        if self.odometer:
            prochaine_maintenance_km = self.odometer + 5000  # Tous les 5000 km
            
            # Estimer date selon kilométrage moyen
            if self.fleet_km_reel_annuel > 0:
                km_par_jour = self.fleet_km_reel_annuel / 365
                jours_avant_maintenance = (prochaine_maintenance_km - self.odometer) / km_par_jour
                date_maintenance = fields.Date.today() + timedelta(days=int(jours_avant_maintenance))
            else:
                date_maintenance = fields.Date.today() + timedelta(days=90)  # 3 mois par défaut
            
            self.fleet_prochaine_maintenance = date_maintenance
        
        # Créer demande maintenance préventive
        maintenance_request = self.env['maintenance.request'].create({
            'name': f"Maintenance préventive - {self.name}",
            'equipment_id': self.id,
            'maintenance_type': 'preventive',
            'priority': '2',
            'schedule_date': self.fleet_prochaine_maintenance,
            'description': f"Maintenance préventive programmée à {prochaine_maintenance_km} km",
            'maint_source_demande': 'preventif',
            'maint_niveau_urgence': 'normal'
        })
        
        return maintenance_request
    
    @api.model
    def get_vehicules_disponibles(self, date_debut=None, date_fin=None, service=None):
        """Retourner les véhicules disponibles"""
        domain = [
            ('fleet_is_municipal', '=', True),
            ('fleet_disponibilite', 'in', ['disponible', 'reserve'])
        ]
        
        if service:
            domain.append(('fleet_service_affectation', '=', service))
        
        vehicules = self.search(domain)
        
        # Filtrer selon disponibilité temporelle
        if date_debut and date_fin:
            vehicules_disponibles = []
            for vehicule in vehicules:
                if vehicule.check_disponibilite(date_debut, date_fin):
                    vehicules_disponibles.append(vehicule.id)
            
            vehicules = self.browse(vehicules_disponibles)
        
        return vehicules
    
    def get_statistiques_vehicule(self):
        """Récupérer statistiques du véhicule"""
        self.ensure_one()
        
        return {
            'km_total': self.odometer,
            'km_annuel': self.fleet_km_reel_annuel,
            'consommation_reelle': self.fleet_consommation_reelle,
            'cout_mensuel': self.fleet_cout_total_mensuel,
            'taux_disponibilite': self.fleet_taux_disponibilite,
            'nb_pannes': self.fleet_nb_pannes_annee,
            'note_fiabilite': self.fleet_note_fiabilite,
            'prochaine_maintenance': self.fleet_prochaine_maintenance,
            'jours_avant_maintenance': (self.fleet_prochaine_maintenance - fields.Date.today()).days if self.fleet_prochaine_maintenance else None
        }
    
    # ===== CONTRAINTES =====
    @api.constrains('fleet_capacite_charge_kg', 'fleet_capacite_volume_m3')
    def _check_capacites_positives(self):
        """Vérifier que les capacités sont positives"""
        for vehicle in self:
            if vehicle.fleet_capacite_charge_kg and vehicle.fleet_capacite_charge_kg < 0:
                raise ValidationError(_("La capacité de charge doit être positive."))
            if vehicle.fleet_capacite_volume_m3 and vehicle.fleet_capacite_volume_m3 < 0:
                raise ValidationError(_("La capacité volumétrique doit être positive."))
    
    @api.constrains('fleet_consommation_moyenne')
    def _check_consommation_realiste(self):
        """Vérifier que la consommation est réaliste"""
        for vehicle in self:
            if vehicle.fleet_consommation_moyenne and (vehicle.fleet_consommation_moyenne < 3 or vehicle.fleet_consommation_moyenne > 50):
                raise ValidationError(_("La consommation doit être comprise entre 3 et 50 L/100km."))


class FleetVehicleReservation(models.Model):
    """Modèle pour gérer les réservations de véhicules municipaux"""
    
    _name = 'fleet.vehicle.reservation'
    _description = 'Réservation Véhicule Municipal'
    _order = 'date_debut desc'
    
    name = fields.Char(
        'Référence',
        default=lambda self: self.env['ir.sequence'].next_by_code('fleet.vehicle.reservation') or 'New',
        readonly=True
    )
    
    vehicle_id = fields.Many2one(
        'fleet.vehicle',
        'Véhicule',
        required=True,
        domain=[('fleet_is_municipal', '=', True)]
    )
    
    date_debut = fields.Datetime(
        'Date Début',
        required=True,
        default=fields.Datetime.now
    )
    
    date_fin = fields.Datetime(
        'Date Fin',
        required=True
    )
    
    duree_heures = fields.Float(
        'Durée (heures)',
        compute='_compute_duree',
        store=True
    )
    
    mission = fields.Char(
        'Mission',
        required=True,
        help="Description de la mission"
    )
    
    conducteur_id = fields.Many2one(
        'hr.employee',
        'Conducteur',
        required=True,
        domain=[('department_id.name', 'ilike', 'technique')]
    )
    
    service_demandeur = fields.Char(
        'Service Demandeur',
        required=True
    )
    
    km_debut = fields.Float('Km Début')
    km_fin = fields.Float('Km Fin')
    km_parcourus = fields.Float(
        'Km Parcourus',
        compute='_compute_km_parcourus',
        store=True
    )
    
    observations = fields.Text('Observations')
    
    state = fields.Selection([
        ('demande', 'Demandée'),
        ('confirmee', 'Confirmée'),
        ('en_cours', 'En Cours'),
        ('terminee', 'Terminée'),
        ('annulee', 'Annulée')
    ], string='État', default='demande', tracking=True)
    
    @api.depends('date_debut', 'date_fin')
    def _compute_duree(self):
        """Calcul durée réservation"""
        for reservation in self:
            if reservation.date_debut and reservation.date_fin:
                delta = reservation.date_fin - reservation.date_debut
                reservation.duree_heures = delta.total_seconds() / 3600
            else:
                reservation.duree_heures = 0.0
    
    @api.depends('km_debut', 'km_fin')
    def _compute_km_parcourus(self):
        """Calcul kilomètres parcourus"""
        for reservation in self:
            if reservation.km_debut and reservation.km_fin:
                reservation.km_parcourus = reservation.km_fin - reservation.km_debut
            else:
                reservation.km_parcourus = 0.0
    
    def action_confirmer(self):
        """Confirmer la réservation"""
        self.ensure_one()
        
        # Vérifier disponibilité
        if not self.vehicle_id.check_disponibilite(self.date_debut, self.date_fin):
            raise UserError(_("Le véhicule n'est plus disponible sur cette période."))
        
        self.state = 'confirmee'
    
    def action_commencer(self):
        """Commencer la mission"""
        self.ensure_one()
        
        self.write({
            'state': 'en_cours',
            'km_debut': self.vehicle_id.odometer
        })
        
        self.vehicle_id.write({
            'fleet_disponibilite': 'en_mission',
            'fleet_mission_actuelle': self.mission,
            'fleet_conducteur_actuel_id': self.conducteur_id.id
        })
    
    def action_terminer(self):
        """Terminer la mission"""
        self.ensure_one()
        
        self.write({
            'state': 'terminee',
            'km_fin': self.vehicle_id.odometer
        })
        
        self.vehicle_id.write({
            'fleet_disponibilite': 'disponible',
            'fleet_mission_actuelle': False,
            'fleet_conducteur_actuel_id': False
        })
    
    @api.constrains('date_debut', 'date_fin')
    def _check_dates_coherence(self):
        """Vérifier cohérence des dates"""
        for reservation in self:
            if reservation.date_fin <= reservation.date_debut:
                raise ValidationError(_("La date de fin doit être postérieure à la date de début."))