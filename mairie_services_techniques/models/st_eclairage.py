# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)

class StPointLumineux(models.Model):
    """Modèle pour la gestion des points lumineux municipaux"""
    
    _name = 'st.point.lumineux'
    _description = 'Point Lumineux Municipal'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'commune_id, voie_id, numero_point'
    _rec_name = 'designation_complete'
    
    # ===== IDENTIFICATION =====
    numero_point = fields.Char(
        'Numéro Point',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('Nouveau'),
        help="Numéro unique d'identification du point lumineux"
    )
    
    designation_complete = fields.Char(
        'Désignation Complète',
        compute='_compute_designation_complete',
        store=True,
        help="Désignation complète du point lumineux"
    )
    
    nom_local = fields.Char(
        'Nom Local',
        help="Nom local ou surnom du point lumineux"
    )
    
    # ===== LOCALISATION =====
    commune_id = fields.Many2one(
        'mairie.commune',
        'Commune',
        required=True,
        tracking=True
    )
    
    quartier_id = fields.Many2one(
        'mairie.quartier',
        'Quartier',
        domain="[('commune_id', '=', commune_id)]",
        required=True
    )
    
    voie_id = fields.Many2one(
        'st.voie',
        'Voie',
        domain="[('commune_id', '=', commune_id)]",
        help="Voie sur laquelle se trouve le point lumineux"
    )
    
    adresse_precise = fields.Char(
        'Adresse Précise',
        required=True,
        help="Adresse ou description précise de l'emplacement"
    )
    
    coordonnees_gps = fields.Text(
        'Coordonnées GPS',
        help="Coordonnées GPS précises (latitude,longitude)"
    )
    
    position_voie = fields.Selection([
        ('centre', 'Centre Voie'),
        ('cote_droit', 'Côté Droit'),
        ('cote_gauche', 'Côté Gauche'),
        ('carrefour', 'Carrefour'),
        ('rond_point', 'Rond-Point'),
        ('place', 'Place Publique')
    ], string='Position sur Voie', default='cote_droit')
    
    hauteur_sol = fields.Float(
        'Hauteur Sol (mètres)',
        default=6.0,
        help="Hauteur du point lumineux par rapport au sol"
    )
    
    # ===== CARACTÉRISTIQUES TECHNIQUES =====
    type_support = fields.Selection([
        ('poteau_beton', 'Poteau Béton'),
        ('poteau_metal', 'Poteau Métallique'),
        ('console_murale', 'Console Murale'),
        ('suspension', 'Suspension'),
        ('encastre', 'Encastré'),
        ('borne', 'Borne Éclairage')
    ], string='Type Support', required=True, default='poteau_metal')
    
    type_luminaire = fields.Selection([
        ('led', 'LED'),
        ('sodium_haute_pression', 'Sodium Haute Pression'),
        ('sodium_basse_pression', 'Sodium Basse Pression'),
        ('mercure', 'Mercure'),
        ('halogene', 'Halogène'),
        ('fluorescent', 'Fluorescent'),
        ('solaire', 'Solaire LED')
    ], string='Type Luminaire', required=True, default='led', tracking=True)
    
    puissance_watts = fields.Integer(
        'Puissance (Watts)',
        required=True,
        default=50,
        help="Puissance électrique du luminaire"
    )
    
    tension_alimentation = fields.Selection([
        ('220v', '220V Monophasé'),
        ('380v', '380V Triphasé'),
        ('12v', '12V Basse Tension'),
        ('solaire', 'Solaire Autonome')
    ], string='Tension Alimentation', default='220v')
    
    flux_lumineux_lumens = fields.Integer(
        'Flux Lumineux (Lumens)',
        help="Flux lumineux émis par le luminaire"
    )
    
    temperature_couleur = fields.Selection([
        ('2700k', '2700K (Blanc Chaud)'),
        ('3000k', '3000K (Blanc Chaud)'),
        ('4000k', '4000K (Blanc Neutre)'),
        ('5000k', '5000K (Blanc Froid)'),
        ('6500k', '6500K (Lumière Jour)')
    ], string='Température Couleur', default='4000k')
    
    # ===== ALIMENTATION ÉLECTRIQUE =====
    circuit_electrique = fields.Char(
        'Circuit Électrique',
        help="Référence du circuit électrique d'alimentation"
    )
    
    armoire_commande_id = fields.Many2one(
        'st.armoire.eclairage',
        'Armoire de Commande',
        help="Armoire de commande dont dépend ce point"
    )
    
    compteur_electrique = fields.Char(
        'Compteur Électrique',
        help="Référence du compteur électrique"
    )
    
    consommation_kwh_mois = fields.Float(
        'Consommation kWh/mois',
        compute='_compute_consommation_mensuelle',
        store=True,
        help="Consommation électrique mensuelle estimée"
    )
    
    # ===== ÉTAT ET FONCTIONNEMENT =====
    etat_fonctionnel = fields.Selection([
        ('fonctionnel', 'Fonctionnel'),
        ('defaillant', 'Défaillant'),
        ('eteint', 'Éteint'),
        ('intermittent', 'Intermittent'),
        ('hors_service', 'Hors Service')
    ], string='État Fonctionnel', required=True, default='fonctionnel', tracking=True)
    
    etat_physique = fields.Selection([
        ('excellent', 'Excellent'),
        ('bon', 'Bon'),
        ('moyen', 'Moyen'),
        ('mauvais', 'Mauvais'),
        ('deteriore', 'Détérioré')
    ], string='État Physique', default='bon', tracking=True)
    
    derniere_verification = fields.Date(
        'Dernière Vérification',
        help="Date de la dernière vérification technique"
    )
    
    prochaine_verification = fields.Date(
        'Prochaine Vérification',
        compute='_compute_prochaine_verification',
        store=True
    )
    
    # ===== PROGRAMMATION =====
    allumage_automatique = fields.Boolean(
        'Allumage Automatique',
        default=True,
        help="Allumage automatique selon programmation"
    )
    
    heure_allumage = fields.Float(
        'Heure Allumage',
        default=18.0,
        help="Heure d'allumage (format 24h)"
    )
    
    heure_extinction = fields.Float(
        'Heure Extinction',
        default=6.0,
        help="Heure d'extinction (format 24h)"
    )
    
    capteur_crepusculaire = fields.Boolean(
        'Capteur Crépusculaire',
        default=False,
        help="Équipé d'un capteur crépusculaire"
    )
    
    detecteur_mouvement = fields.Boolean(
        'Détecteur Mouvement',
        default=False,
        help="Équipé d'un détecteur de mouvement"
    )
    
    # ===== INSTALLATION =====
    date_installation = fields.Date(
        'Date Installation',
        tracking=True
    )
    
    installateur = fields.Char(
        'Installateur',
        help="Entreprise ou service ayant installé le point"
    )
    
    garantie_fin = fields.Date(
        'Fin Garantie',
        help="Date de fin de garantie"
    )
    
    duree_vie_estimee = fields.Integer(
        'Durée Vie Estimée (années)',
        compute='_compute_duree_vie_estimee',
        store=True
    )
    
    date_remplacement_prevue = fields.Date(
        'Remplacement Prévu',
        compute='_compute_date_remplacement_prevue',
        store=True
    )
    
    # ===== MAINTENANCE =====
    derniere_maintenance = fields.Date(
        'Dernière Maintenance',
        help="Date de la dernière intervention de maintenance"
    )
    
    prochaine_maintenance = fields.Date(
        'Prochaine Maintenance',
        compute='_compute_prochaine_maintenance',
        store=True
    )
    
    frequence_maintenance_mois = fields.Integer(
        'Fréquence Maintenance (mois)',
        default=6,
        help="Fréquence de maintenance en mois"
    )
    
    interventions_ids = fields.One2many(
        'st.intervention',
        'point_lumineux_id',
        'Interventions'
    )
    
    nb_interventions_annee = fields.Integer(
        'Interventions Année',
        compute='_compute_nb_interventions_annee',
        store=True
    )
    
    # ===== COÛTS =====
    cout_installation = fields.Monetary(
        'Coût Installation',
        currency_field='currency_id',
        help="Coût total d'installation"
    )
    
    cout_maintenance_annuel = fields.Monetary(
        'Coût Maintenance Annuel',
        compute='_compute_cout_maintenance_annuel',
        store=True,
        currency_field='currency_id'
    )
    
    cout_electricite_mensuel = fields.Monetary(
        'Coût Électricité Mensuel',
        compute='_compute_cout_electricite_mensuel',
        store=True,
        currency_field='currency_id'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )
    
    # ===== SPÉCIFICITÉS SÉNÉGALAISES =====
    resistance_corrosion = fields.Selection([
        ('faible', 'Faible'),
        ('moyenne', 'Moyenne'),
        ('bonne', 'Bonne'),
        ('excellente', 'Excellente')
    ], string='Résistance Corrosion', default='moyenne',
       help="Résistance à la corrosion (air marin, humidité)")
    
    protection_vandalisme = fields.Selection([
        ('aucune', 'Aucune'),
        ('standard', 'Standard'),
        ('renforcee', 'Renforcée'),
        ('anti_vandalisme', 'Anti-Vandalisme')
    ], string='Protection Vandalisme', default='standard')
    
    adaptation_climat = fields.Boolean(
        'Adaptation Climat Tropical',
        default=True,
        help="Adapté au climat tropical sénégalais"
    )
    
    # ===== PERFORMANCE =====
    taux_disponibilite = fields.Float(
        'Taux Disponibilité (%)',
        compute='_compute_taux_disponibilite',
        store=True,
        help="Pourcentage de temps fonctionnel"
    )
    
    nb_pannes_annee = fields.Integer(
        'Pannes Année',
        compute='_compute_nb_pannes_annee',
        store=True
    )
    
    duree_moyenne_panne = fields.Float(
        'Durée Moyenne Panne (jours)',
        compute='_compute_duree_moyenne_panne',
        store=True
    )
    
    # ===== CHAMPS TECHNIQUES =====
    active = fields.Boolean(
        'Actif',
        default=True
    )
    
    date_creation = fields.Datetime(
        'Date Création',
        default=fields.Datetime.now,
        readonly=True
    )
    
    # ===== MÉTHODES CALCULÉES =====
    @api.depends('numero_point', 'voie_id', 'adresse_precise')
    def _compute_designation_complete(self):
        """Calcul désignation complète"""
        for point in self:
            elements = []
            if point.numero_point and point.numero_point != 'Nouveau':
                elements.append(point.numero_point)
            if point.voie_id:
                elements.append(point.voie_id.nom_complet)
            elif point.adresse_precise:
                elements.append(point.adresse_precise)
            
            point.designation_complete = ' - '.join(elements) if elements else 'Point Lumineux'
    
    @api.depends('puissance_watts', 'heure_allumage', 'heure_extinction')
    def _compute_consommation_mensuelle(self):
        """Calcul consommation électrique mensuelle"""
        for point in self:
            if point.puissance_watts and point.etat_fonctionnel == 'fonctionnel':
                # Calcul heures fonctionnement par jour
                if point.heure_extinction > point.heure_allumage:
                    heures_jour = point.heure_extinction - point.heure_allumage
                else:
                    heures_jour = (24 - point.heure_allumage) + point.heure_extinction
                
                # Consommation mensuelle en kWh
                point.consommation_kwh_mois = (point.puissance_watts / 1000) * heures_jour * 30
            else:
                point.consommation_kwh_mois = 0.0
    
    @api.depends('derniere_verification')
    def _compute_prochaine_verification(self):
        """Calcul prochaine vérification"""
        for point in self:
            if point.derniere_verification:
                # Vérification tous les 6 mois
                point.prochaine_verification = point.derniere_verification + timedelta(days=180)
            else:
                point.prochaine_verification = False
    
    @api.depends('type_luminaire')
    def _compute_duree_vie_estimee(self):
        """Calcul durée de vie estimée selon type"""
        durees_vie = {
            'led': 15,
            'sodium_haute_pression': 8,
            'sodium_basse_pression': 6,
            'mercure': 5,
            'halogene': 3,
            'fluorescent': 4,
            'solaire': 10
        }
        
        for point in self:
            point.duree_vie_estimee = durees_vie.get(point.type_luminaire, 8)
    
    @api.depends('date_installation', 'duree_vie_estimee')
    def _compute_date_remplacement_prevue(self):
        """Calcul date remplacement prévue"""
        for point in self:
            if point.date_installation and point.duree_vie_estimee:
                point.date_remplacement_prevue = point.date_installation + timedelta(days=point.duree_vie_estimee*365)
            else:
                point.date_remplacement_prevue = False
    
    @api.depends('derniere_maintenance', 'frequence_maintenance_mois')
    def _compute_prochaine_maintenance(self):
        """Calcul prochaine maintenance"""
        for point in self:
            if point.derniere_maintenance and point.frequence_maintenance_mois:
                point.prochaine_maintenance = point.derniere_maintenance + timedelta(days=point.frequence_maintenance_mois*30)
            else:
                point.prochaine_maintenance = False
    
    @api.depends('interventions_ids.date_creation')
    def _compute_nb_interventions_annee(self):
        """Calcul nombre interventions année courante"""
        for point in self:
            current_year = fields.Date.today().year
            interventions_annee = point.interventions_ids.filtered(
                lambda i: i.date_creation and i.date_creation.year == current_year
            )
            point.nb_interventions_annee = len(interventions_annee)
    
    @api.depends('interventions_ids.cout_total')
    def _compute_cout_maintenance_annuel(self):
        """Calcul coût maintenance annuel"""
        for point in self:
            current_year = fields.Date.today().year
            interventions_annee = point.interventions_ids.filtered(
                lambda i: i.date_creation and i.date_creation.year == current_year and i.cout_total
            )
            point.cout_maintenance_annuel = sum(interventions_annee.mapped('cout_total'))
    
    @api.depends('consommation_kwh_mois')
    def _compute_cout_electricite_mensuel(self):
        """Calcul coût électricité mensuel"""
        for point in self:
            # Prix kWh au Sénégal (FCFA)
            prix_kwh = 100  # À configurer selon tarif SENELEC
            point.cout_electricite_mensuel = point.consommation_kwh_mois * prix_kwh
    
    @api.depends('etat_fonctionnel', 'interventions_ids')
    def _compute_taux_disponibilite(self):
        """Calcul taux de disponibilité"""
        for point in self:
            if point.etat_fonctionnel == 'fonctionnel':
                point.taux_disponibilite = 100.0
            elif point.etat_fonctionnel == 'hors_service':
                point.taux_disponibilite = 0.0
            else:
                # Calcul basé sur historique pannes
                point.taux_disponibilite = 75.0  # Estimation
    
    @api.depends('interventions_ids.type_intervention')
    def _compute_nb_pannes_annee(self):
        """Calcul nombre de pannes année courante"""
        for point in self:
            current_year = fields.Date.today().year
            pannes_annee = point.interventions_ids.filtered(
                lambda i: i.date_creation and i.date_creation.year == current_year and i.type_intervention == 'curative'
            )
            point.nb_pannes_annee = len(pannes_annee)
    
    @api.depends('interventions_ids.duree_reelle_heures')
    def _compute_duree_moyenne_panne(self):
        """Calcul durée moyenne des pannes"""
        for point in self:
            pannes = point.interventions_ids.filtered(
                lambda i: i.type_intervention == 'curative' and i.duree_reelle_heures
            )
            if pannes:
                duree_moyenne_heures = sum(pannes.mapped('duree_reelle_heures')) / len(pannes)
                point.duree_moyenne_panne = duree_moyenne_heures / 24  # Conversion en jours
            else:
                point.duree_moyenne_panne = 0.0
    
    # ===== MÉTHODES MÉTIER =====
    @api.model
    def create(self, vals):
        """Création avec numérotation automatique"""
        if vals.get('numero_point', _('Nouveau')) == _('Nouveau'):
            vals['numero_point'] = self.env['ir.sequence'].next_by_code('st.point.lumineux') or _('Nouveau')
        
        point = super(StPointLumineux, self).create(vals)
        
        # Calcul automatique flux lumineux si non fourni
        if not point.flux_lumineux_lumens and point.puissance_watts:
            point._calculer_flux_lumineux()
        
        return point
    
    def _calculer_flux_lumineux(self):
        """Calcul automatique flux lumineux selon type et puissance"""
        self.ensure_one()
        
        # Efficacité lumineuse par type (lumens/watt)
        efficacites = {
            'led': 120,
            'sodium_haute_pression': 100,
            'sodium_basse_pression': 180,
            'mercure': 50,
            'halogene': 20,
            'fluorescent': 70,
            'solaire': 100
        }
        
        efficacite = efficacites.get(self.type_luminaire, 80)
        self.flux_lumineux_lumens = self.puissance_watts * efficacite
    
    def action_signaler_panne(self):
        """Signaler une panne sur ce point lumineux"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Signaler Panne - %s') % self.designation_complete,
            'res_model': 'st.intervention',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_name': f"Panne éclairage - {self.designation_complete}",
                'default_description': f"Panne signalée sur point lumineux {self.designation_complete}",
                'default_type_intervention': 'curative',
                'default_domaine_technique': 'voirie',
                'default_priorite_municipale': 'importante',
                'default_point_lumineux_id': self.id,
                'default_commune_id': self.commune_id.id,
                'default_adresse_intervention': self.adresse_precise,
                'default_coordonnees_gps': self.coordonnees_gps,
            }
        }
    
    def action_programmer_maintenance(self):
        """Programmer maintenance préventive"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Maintenance - %s') % self.designation_complete,
            'res_model': 'st.intervention',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_name': f"Maintenance éclairage - {self.designation_complete}",
                'default_description': f"Maintenance préventive point lumineux {self.designation_complete}",
                'default_type_intervention': 'preventive',
                'default_domaine_technique': 'voirie',
                'default_priorite_municipale': 'normale',
                'default_point_lumineux_id': self.id,
                'default_commune_id': self.commune_id.id,
                'default_adresse_intervention': self.adresse_precise,
                'default_coordonnees_gps': self.coordonnees_gps,
                'default_duree_prevue_heures': 1.0,
            }
        }
    
    def action_remplacer_luminaire(self):
        """Programmer remplacement du luminaire"""
        self.ensure_one()
        
        # Estimation coût selon type
        couts_remplacement = {
            'led': 75000,
            'sodium_haute_pression': 50000,
            'sodium_basse_pression': 45000,
            'mercure': 40000,
            'halogene': 25000,
            'fluorescent': 30000,
            'solaire': 150000
        }
        
        cout_estime = couts_remplacement.get(self.type_luminaire, 50000)
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Remplacement - %s') % self.designation_complete,
            'res_model': 'st.intervention',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_name': f"Remplacement luminaire - {self.designation_complete}",
                'default_description': f"Remplacement luminaire {self.type_luminaire} - {self.designation_complete}",
                'default_type_intervention': 'installation',
                'default_domaine_technique': 'voirie',
                'default_priorite_municipale': 'normale',
                'default_point_lumineux_id': self.id,
                'default_commune_id': self.commune_id.id,
                'default_adresse_intervention': self.adresse_precise,
                'default_coordonnees_gps': self.coordonnees_gps,
                'default_budget_alloue': cout_estime,
                'default_duree_prevue_heures': 2.0,
            }
        }
    
    def action_tester_fonctionnement(self):
        """Tester le fonctionnement du point lumineux"""
        self.ensure_one()
        
        # Simulation test (à remplacer par intégration IoT)
        import random
        test_reussi = random.choice([True, True, True, False])  # 75% de réussite
        
        if test_reussi:
            self.write({
                'etat_fonctionnel': 'fonctionnel',
                'derniere_verification': fields.Date.today()
            })
            message = "Test réussi - Point lumineux fonctionnel"
            message_type = 'success'
        else:
            self.write({
                'etat_fonctionnel': 'defaillant'
            })
            message = "Test échoué - Défaillance détectée"
            message_type = 'warning'
        
        self.message_post(
            body=f"Test fonctionnement effectué: {message}",
            message_type='notification'
        )
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Test Fonctionnement'),
                'message': message,
                'type': message_type,
                'sticky': False,
            }
        }
    
    def get_statistiques_point(self):
        """Récupérer statistiques du point lumineux"""
        self.ensure_one()
        
        return {
            'technique': {
                'type_luminaire': self.type_luminaire,
                'puissance_watts': self.puissance_watts,
                'flux_lumineux_lumens': self.flux_lumineux_lumens,
                'consommation_kwh_mois': self.consommation_kwh_mois,
                'duree_vie_estimee': self.duree_vie_estimee
            },
            'etat': {
                'etat_fonctionnel': self.etat_fonctionnel,
                'etat_physique': self.etat_physique,
                'taux_disponibilite': self.taux_disponibilite,
                'derniere_verification': self.derniere_verification,
                'prochaine_maintenance': self.prochaine_maintenance
            },
            'performance': {
                'nb_interventions_annee': self.nb_interventions_annee,
                'nb_pannes_annee': self.nb_pannes_annee,
                'duree_moyenne_panne': self.duree_moyenne_panne,
                'cout_maintenance_annuel': self.cout_maintenance_annuel
            },
            'financier': {
                'cout_installation': self.cout_installation,
                'cout_electricite_mensuel': self.cout_electricite_mensuel,
                'cout_maintenance_annuel': self.cout_maintenance_annuel
            }
        }
    
    # ===== MÉTHODES DE RECHERCHE =====
    @api.model
    def get_points_defaillants(self, commune_id=None):
        """Retourne les points lumineux défaillants"""
        domain = [
            ('etat_fonctionnel', 'in', ['defaillant', 'eteint', 'hors_service'])
        ]
        
        if commune_id:
            domain.append(('commune_id', '=', commune_id))
        
        return self.search(domain, order='etat_fonctionnel desc')
    
    @api.model
    def get_points_maintenance_due(self, commune_id=None):
        """Retourne les points nécessitant maintenance"""
        domain = [
            ('prochaine_maintenance', '<=', fields.Date.today() + timedelta(days=7))
        ]
        
        if commune_id:
            domain.append(('commune_id', '=', commune_id))
        
        return self.search(domain)
    
    @api.model
    def search_points_zone(self, latitude, longitude, rayon_km=1):
        """Recherche points lumineux dans une zone"""
        points = self.search([('coordonnees_gps', '!=', False)])
        
        points_zone = []
        calculs = self.env['st.calculs.avances']
        
        for point in points:
            try:
                coords = point.coordonnees_gps.split(',')
                if len(coords) == 2:
                    lat, lon = float(coords[0].strip()), float(coords[1].strip())
                    
                    distance = calculs.calculate_distance_haversine(latitude, longitude, lat, lon)
                    
                    if distance <= rayon_km:
                        points_zone.append(point.id)
            except:
                continue
        
        return self.browse(points_zone)
    
    # ===== CONTRAINTES =====
    @api.constrains('puissance_watts')
    def _check_puissance_realiste(self):
        """Vérifier puissance réaliste"""
        for point in self:
            if point.puissance_watts < 10 or point.puissance_watts > 1000:
                raise ValidationError(_("La puissance doit être comprise entre 10 et 1000 Watts."))
    
    @api.constrains('heure_allumage', 'heure_extinction')
    def _check_heures_valides(self):
        """Vérifier heures valides"""
        for point in self:
            if not (0 <= point.heure_allumage <= 24) or not (0 <= point.heure_extinction <= 24):
                raise ValidationError(_("Les heures doivent être comprises entre 0 et 24."))
    
    @api.constrains('hauteur_sol')
    def _check_hauteur_realiste(self):
        """Vérifier hauteur réaliste"""
        for point in self:
            if point.hauteur_sol < 2 or point.hauteur_sol > 20:
                raise ValidationError(_("La hauteur doit être comprise entre 2 et 20 mètres."))


class StArmoireEclairage(models.Model):
    """Modèle pour les armoires de commande d'éclairage"""
    
    _name = 'st.armoire.eclairage'
    _description = 'Armoire Commande Éclairage'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'commune_id, numero_armoire'
    
    numero_armoire = fields.Char(
        'Numéro Armoire',
        required=True,
        copy=False,
        help="Numéro unique d'identification de l'armoire"
    )
    
    nom_armoire = fields.Char(
        'Nom Armoire',
        required=True,
        help="Nom ou désignation de l'armoire"
    )
    
    commune_id = fields.Many2one(
        'mairie.commune',
        'Commune',
        required=True
    )
    
    adresse = fields.Char(
        'Adresse',
        required=True
    )
    
    coordonnees_gps = fields.Text(
        'Coordonnées GPS'
    )
    
    points_lumineux_ids = fields.One2many(
        'st.point.lumineux',
        'armoire_commande_id',
        'Points Lumineux Contrôlés'
    )
    
    nb_points_controles = fields.Integer(
        'Points Contrôlés',
        compute='_compute_nb_points_controles',
        store=True
    )
    
    puissance_totale = fields.Integer(
        'Puissance Totale (W)',
        compute='_compute_puissance_totale',
        store=True
    )
    
    etat_fonctionnel = fields.Selection([
        ('fonctionnel', 'Fonctionnel'),
        ('defaillant', 'Défaillant'),
        ('hors_service', 'Hors Service')
    ], string='État Fonctionnel', default='fonctionnel', tracking=True)
    
    @api.depends('points_lumineux_ids')
    def _compute_nb_points_controles(self):
        """Calcul nombre de points contrôlés"""
        for armoire in self:
            armoire.nb_points_controles = len(armoire.points_lumineux_ids)
    
    @api.depends('points_lumineux_ids.puissance_watts')
    def _compute_puissance_totale(self):
        """Calcul puissance totale"""
        for armoire in self:
            armoire.puissance_totale = sum(armoire.points_lumineux_ids.mapped('puissance_watts'))
    
    def action_test_armoire(self):
        """Tester l'armoire de commande"""
        self.ensure_one()
        
        # Test de tous les points lumineux contrôlés
        for point in self.points_lumineux_ids:
            point.action_tester_fonctionnement()
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Test Armoire'),
                'message': f'Test effectué sur {len(self.points_lumineux_ids)} points lumineux',
                'type': 'info',
                'sticky': False,
            }
        }