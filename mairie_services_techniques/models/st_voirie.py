# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import math
import logging

_logger = logging.getLogger(__name__)

class StVoie(models.Model):
    """Modèle pour la gestion des voies municipales"""
    
    _name = 'st.voie'
    _description = 'Voie Municipale'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'commune_id, quartier_id, nom_voie'
    _rec_name = 'nom_complet'
    
    # ===== IDENTIFICATION =====
    numero_voie = fields.Char(
        'Numéro Voie',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('Nouveau'),
        help="Numéro unique d'identification de la voie"
    )
    
    nom_voie = fields.Char(
        'Nom de la Voie',
        required=True,
        tracking=True,
        help="Nom officiel de la voie"
    )
    
    nom_complet = fields.Char(
        'Nom Complet',
        compute='_compute_nom_complet',
        store=True,
        help="Nom complet avec type et commune"
    )
    
    type_voie = fields.Selection([
        ('rue', 'Rue'),
        ('avenue', 'Avenue'),
        ('boulevard', 'Boulevard'),
        ('place', 'Place'),
        ('rond_point', 'Rond-Point'),
        ('impasse', 'Impasse'),
        ('chemin', 'Chemin'),
        ('route', 'Route'),
        ('autoroute', 'Autoroute'),
        ('piste', 'Piste')
    ], string='Type de Voie', required=True, default='rue', tracking=True)
    
    ancien_nom = fields.Char(
        'Ancien Nom',
        help="Ancien nom de la voie si renommée"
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
        'Quartier Principal',
        domain="[('commune_id', '=', commune_id)]",
        help="Quartier principal traversé par la voie"
    )
    
    quartiers_traverses_ids = fields.Many2many(
        'mairie.quartier',
        'voie_quartier_rel',
        'voie_id',
        'quartier_id',
        'Quartiers Traversés',
        domain="[('commune_id', '=', commune_id)]"
    )
    
    coordonnees_debut = fields.Text(
        'Coordonnées Début',
        help="Coordonnées GPS du début de voie (latitude,longitude)"
    )
    
    coordonnees_fin = fields.Text(
        'Coordonnées Fin',
        help="Coordonnées GPS de fin de voie (latitude,longitude)"
    )
    
    trace_gps = fields.Text(
        'Tracé GPS Complet',
        help="Tracé GPS complet de la voie (format GeoJSON)"
    )
    
    # ===== CARACTÉRISTIQUES PHYSIQUES =====
    longueur_metres = fields.Float(
        'Longueur (mètres)',
        help="Longueur totale de la voie en mètres"
    )
    
    largeur_moyenne = fields.Float(
        'Largeur Moyenne (mètres)',
        default=6.0,
        help="Largeur moyenne de la chaussée"
    )
    
    surface_m2 = fields.Float(
        'Surface (m²)',
        compute='_compute_surface',
        store=True,
        help="Surface totale de la voie"
    )
    
    nb_voies_circulation = fields.Integer(
        'Nombre Voies Circulation',
        default=2,
        help="Nombre de voies de circulation"
    )
    
    sens_circulation = fields.Selection([
        ('double', 'Double Sens'),
        ('unique', 'Sens Unique'),
        ('alterne', 'Circulation Alternée')
    ], string='Sens Circulation', default='double')
    
    # ===== REVÊTEMENT ET ÉTAT =====
    type_revetement = fields.Selection([
        ('asphalte', 'Asphalte'),
        ('beton', 'Béton'),
        ('pave', 'Pavé'),
        ('laterite', 'Latérite'),
        ('terre', 'Terre Battue'),
        ('gravier', 'Gravier'),
        ('mixte', 'Mixte')
    ], string='Type Revêtement', default='asphalte', tracking=True)
    
    etat_general = fields.Selection([
        ('excellent', 'Excellent'),
        ('bon', 'Bon'),
        ('moyen', 'Moyen'),
        ('mauvais', 'Mauvais'),
        ('tres_mauvais', 'Très Mauvais')
    ], string='État Général', default='bon', tracking=True)
    
    note_etat = fields.Float(
        'Note État (/10)',
        compute='_compute_note_etat',
        store=True,
        help="Note automatique basée sur l'état et les défauts"
    )
    
    date_derniere_renovation = fields.Date(
        'Dernière Rénovation',
        tracking=True
    )
    
    date_prochaine_renovation = fields.Date(
        'Prochaine Rénovation Prévue',
        compute='_compute_prochaine_renovation',
        store=True
    )
    
    # ===== DÉFAUTS ET PROBLÈMES =====
    defauts_ids = fields.One2many(
        'st.voie.defaut',
        'voie_id',
        'Défauts Identifiés'
    )
    
    nb_nids_poule = fields.Integer(
        'Nombre Nids de Poule',
        compute='_compute_defauts_stats',
        store=True
    )
    
    nb_fissures = fields.Integer(
        'Nombre Fissures',
        compute='_compute_defauts_stats',
        store=True
    )
    
    nb_affaissements = fields.Integer(
        'Nombre Affaissements',
        compute='_compute_defauts_stats',
        store=True
    )
    
    urgence_reparation = fields.Boolean(
        'Réparation Urgente',
        compute='_compute_urgence_reparation',
        store=True,
        help="Indique si des réparations urgentes sont nécessaires"
    )
    
    # ===== ÉQUIPEMENTS =====
    eclairage_public = fields.Boolean(
        'Éclairage Public',
        default=True,
        help="Voie équipée d'éclairage public"
    )
    
    points_lumineux_ids = fields.One2many(
        'st.point.lumineux',
        'voie_id',
        'Points Lumineux'
    )
    
    nb_points_lumineux = fields.Integer(
        'Nombre Points Lumineux',
        compute='_compute_nb_points_lumineux',
        store=True
    )
    
    taux_eclairage = fields.Float(
        'Taux Éclairage (%)',
        compute='_compute_taux_eclairage',
        store=True,
        help="Pourcentage de points lumineux fonctionnels"
    )
    
    signalisation_ids = fields.One2many(
        'st.panneau.signalisation',
        'voie_id',
        'Signalisation'
    )
    
    drainage = fields.Boolean(
        'Système Drainage',
        default=False,
        help="Voie équipée d'un système de drainage"
    )
    
    caniveaux = fields.Boolean(
        'Caniveaux',
        default=False,
        help="Présence de caniveaux"
    )
    
    # ===== TRAFIC ET USAGE =====
    categorie_trafic = fields.Selection([
        ('faible', 'Trafic Faible'),
        ('moyen', 'Trafic Moyen'),
        ('dense', 'Trafic Dense'),
        ('tres_dense', 'Trafic Très Dense')
    ], string='Catégorie Trafic', default='moyen')
    
    trafic_vehicules_jour = fields.Integer(
        'Véhicules/Jour Estimé',
        help="Estimation du nombre de véhicules par jour"
    )
    
    acces_transport_public = fields.Boolean(
        'Accès Transport Public',
        default=False,
        help="Voie desservie par transport public"
    )
    
    zone_commerciale = fields.Boolean(
        'Zone Commerciale',
        default=False,
        help="Voie en zone commerciale"
    )
    
    zone_residentielle = fields.Boolean(
        'Zone Résidentielle',
        default=True,
        help="Voie en zone résidentielle"
    )
    
    # ===== MAINTENANCE =====
    frequence_nettoyage = fields.Selection([
        ('quotidien', 'Quotidien'),
        ('hebdomadaire', 'Hebdomadaire'),
        ('bimensuel', 'Bimensuel'),
        ('mensuel', 'Mensuel')
    ], string='Fréquence Nettoyage', default='hebdomadaire')
    
    derniere_intervention_id = fields.Many2one(
        'st.intervention',
        'Dernière Intervention',
        help="Dernière intervention sur cette voie"
    )
    
    interventions_ids = fields.One2many(
        'st.intervention',
        'voie_concernee_id',
        'Interventions'
    )
    
    nb_interventions_annee = fields.Integer(
        'Interventions Année',
        compute='_compute_nb_interventions_annee',
        store=True
    )
    
    cout_maintenance_annuel = fields.Monetary(
        'Coût Maintenance Annuel',
        compute='_compute_cout_maintenance_annuel',
        store=True,
        currency_field='currency_id'
    )
    
    # ===== BUDGET ET COÛTS =====
    cout_construction_m2 = fields.Monetary(
        'Coût Construction/m²',
        currency_field='currency_id',
        help="Coût de construction par mètre carré"
    )
    
    valeur_estimee = fields.Monetary(
        'Valeur Estimée',
        compute='_compute_valeur_estimee',
        store=True,
        currency_field='currency_id'
    )
    
    budget_maintenance_annuel = fields.Monetary(
        'Budget Maintenance Annuel',
        currency_field='currency_id'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )
    
    # ===== SPÉCIFICITÉS SÉNÉGALAISES =====
    resistance_hivernage = fields.Selection([
        ('faible', 'Faible'),
        ('moyenne', 'Moyenne'),
        ('bonne', 'Bonne'),
        ('excellente', 'Excellente')
    ], string='Résistance Hivernage', default='moyenne')
    
    problemes_inondation = fields.Boolean(
        'Problèmes Inondation',
        default=False,
        help="Voie sujette aux inondations pendant l'hivernage"
    )
    
    adaptation_harmattan = fields.Boolean(
        'Adaptation Harmattan',
        default=False,
        help="Voie adaptée aux vents de poussière"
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
    @api.depends('type_voie', 'nom_voie', 'commune_id')
    def _compute_nom_complet(self):
        """Calcul nom complet de la voie"""
        for voie in self:
            if voie.type_voie and voie.nom_voie:
                type_label = dict(voie._fields['type_voie'].selection).get(voie.type_voie, '')
                commune_name = voie.commune_id.name if voie.commune_id else ''
                voie.nom_complet = f"{type_label} {voie.nom_voie} - {commune_name}"
            else:
                voie.nom_complet = voie.nom_voie or ''
    
    @api.depends('longueur_metres', 'largeur_moyenne')
    def _compute_surface(self):
        """Calcul surface de la voie"""
        for voie in self:
            if voie.longueur_metres and voie.largeur_moyenne:
                voie.surface_m2 = voie.longueur_metres * voie.largeur_moyenne
            else:
                voie.surface_m2 = 0.0
    
    @api.depends('etat_general', 'defauts_ids')
    def _compute_note_etat(self):
        """Calcul note d'état automatique"""
        for voie in self:
            # Note de base selon état général
            notes_base = {
                'excellent': 10.0,
                'bon': 8.0,
                'moyen': 6.0,
                'mauvais': 4.0,
                'tres_mauvais': 2.0
            }
            
            note = notes_base.get(voie.etat_general, 6.0)
            
            # Pénalités selon défauts
            if voie.defauts_ids:
                nb_defauts_critiques = len(voie.defauts_ids.filtered(lambda d: d.severite == 'critique'))
                nb_defauts_majeurs = len(voie.defauts_ids.filtered(lambda d: d.severite == 'majeur'))
                
                penalite = (nb_defauts_critiques * 1.5) + (nb_defauts_majeurs * 1.0)
                note = max(0, note - penalite)
            
            voie.note_etat = note
    
    @api.depends('date_derniere_renovation', 'type_revetement')
    def _compute_prochaine_renovation(self):
        """Calcul date prochaine rénovation"""
        for voie in self:
            if voie.date_derniere_renovation:
                # Durée de vie selon type revêtement
                durees_vie = {
                    'asphalte': 15,
                    'beton': 25,
                    'pave': 20,
                    'laterite': 5,
                    'terre': 2,
                    'gravier': 3,
                    'mixte': 10
                }
                
                duree = durees_vie.get(voie.type_revetement, 10)
                voie.date_prochaine_renovation = voie.date_derniere_renovation + timedelta(days=duree*365)
            else:
                voie.date_prochaine_renovation = False
    
    @api.depends('defauts_ids.type_defaut')
    def _compute_defauts_stats(self):
        """Calcul statistiques défauts"""
        for voie in self:
            voie.nb_nids_poule = len(voie.defauts_ids.filtered(lambda d: d.type_defaut == 'nid_poule'))
            voie.nb_fissures = len(voie.defauts_ids.filtered(lambda d: d.type_defaut == 'fissure'))
            voie.nb_affaissements = len(voie.defauts_ids.filtered(lambda d: d.type_defaut == 'affaissement'))
    
    @api.depends('defauts_ids.severite', 'etat_general')
    def _compute_urgence_reparation(self):
        """Calcul urgence réparation"""
        for voie in self:
            defauts_critiques = voie.defauts_ids.filtered(lambda d: d.severite == 'critique')
            voie.urgence_reparation = len(defauts_critiques) > 0 or voie.etat_general == 'tres_mauvais'
    
    @api.depends('points_lumineux_ids')
    def _compute_nb_points_lumineux(self):
        """Calcul nombre points lumineux"""
        for voie in self:
            voie.nb_points_lumineux = len(voie.points_lumineux_ids)
    
    @api.depends('points_lumineux_ids.etat_fonctionnel')
    def _compute_taux_eclairage(self):
        """Calcul taux d'éclairage fonctionnel"""
        for voie in self:
            if voie.points_lumineux_ids:
                points_fonctionnels = len(voie.points_lumineux_ids.filtered(lambda p: p.etat_fonctionnel == 'fonctionnel'))
                voie.taux_eclairage = (points_fonctionnels / len(voie.points_lumineux_ids)) * 100
            else:
                voie.taux_eclairage = 0.0
    
    @api.depends('interventions_ids.date_creation')
    def _compute_nb_interventions_annee(self):
        """Calcul nombre interventions année courante"""
        for voie in self:
            current_year = fields.Date.today().year
            interventions_annee = voie.interventions_ids.filtered(
                lambda i: i.date_creation and i.date_creation.year == current_year
            )
            voie.nb_interventions_annee = len(interventions_annee)
    
    @api.depends('interventions_ids.cout_total')
    def _compute_cout_maintenance_annuel(self):
        """Calcul coût maintenance annuel"""
        for voie in self:
            current_year = fields.Date.today().year
            interventions_annee = voie.interventions_ids.filtered(
                lambda i: i.date_creation and i.date_creation.year == current_year and i.cout_total
            )
            voie.cout_maintenance_annuel = sum(interventions_annee.mapped('cout_total'))
    
    @api.depends('surface_m2', 'cout_construction_m2')
    def _compute_valeur_estimee(self):
        """Calcul valeur estimée de la voie"""
        for voie in self:
            if voie.surface_m2 and voie.cout_construction_m2:
                # Dépréciation selon âge et état
                valeur_base = voie.surface_m2 * voie.cout_construction_m2
                
                # Facteur dépréciation selon état
                facteurs_depreciation = {
                    'excellent': 1.0,
                    'bon': 0.8,
                    'moyen': 0.6,
                    'mauvais': 0.4,
                    'tres_mauvais': 0.2
                }
                
                facteur = facteurs_depreciation.get(voie.etat_general, 0.6)
                voie.valeur_estimee = valeur_base * facteur
            else:
                voie.valeur_estimee = 0.0
    
    # ===== MÉTHODES MÉTIER =====
    @api.model
    def create(self, vals):
        """Création avec numérotation automatique"""
        if vals.get('numero_voie', _('Nouveau')) == _('Nouveau'):
            vals['numero_voie'] = self.env['ir.sequence'].next_by_code('st.voie') or _('Nouveau')
        
        voie = super(StVoie, self).create(vals)
        
        # Calcul automatique longueur si coordonnées fournies
        if voie.coordonnees_debut and voie.coordonnees_fin and not voie.longueur_metres:
            voie._calculer_longueur_gps()
        
        return voie
    
    def _calculer_longueur_gps(self):
        """Calcul longueur basé sur coordonnées GPS"""
        self.ensure_one()
        
        if not (self.coordonnees_debut and self.coordonnees_fin):
            return
        
        try:
            # Parsing coordonnées début
            coords_debut = self.coordonnees_debut.split(',')
            lat1, lon1 = float(coords_debut[0].strip()), float(coords_debut[1].strip())
            
            # Parsing coordonnées fin
            coords_fin = self.coordonnees_fin.split(',')
            lat2, lon2 = float(coords_fin[0].strip()), float(coords_fin[1].strip())
            
            # Calcul distance haversine
            calculs = self.env['st.calculs.avances']
            distance_km = calculs.calculate_distance_haversine(lat1, lon1, lat2, lon2)
            
            self.longueur_metres = distance_km * 1000  # Conversion en mètres
            
        except (ValueError, IndexError):
            _logger.warning(f"Erreur calcul longueur GPS pour voie {self.numero_voie}")
    
    def action_creer_intervention_maintenance(self):
        """Créer intervention de maintenance pour cette voie"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Nouvelle Intervention - %s') % self.nom_complet,
            'res_model': 'st.intervention',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_name': f"Maintenance {self.nom_complet}",
                'default_type_intervention': 'preventive',
                'default_domaine_technique': 'voirie',
                'default_voie_concernee_id': self.id,
                'default_commune_id': self.commune_id.id,
                'default_adresse_intervention': self.nom_complet,
                'default_coordonnees_gps': self.coordonnees_debut,
            }
        }
    
    def action_signaler_defaut(self):
        """Signaler un défaut sur cette voie"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Signaler Défaut - %s') % self.nom_complet,
            'res_model': 'st.voie.defaut',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_voie_id': self.id,
                'default_date_detection': fields.Date.today(),
            }
        }
    
    def action_planifier_renovation(self):
        """Planifier rénovation de la voie"""
        self.ensure_one()
        
        # Estimation coût rénovation
        cout_renovation_m2 = 15000  # FCFA par m²
        cout_estime = self.surface_m2 * cout_renovation_m2
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Planifier Rénovation - %s') % self.nom_complet,
            'res_model': 'st.intervention',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_name': f"Rénovation {self.nom_complet}",
                'default_type_intervention': 'renovation',
                'default_domaine_technique': 'voirie',
                'default_voie_concernee_id': self.id,
                'default_commune_id': self.commune_id.id,
                'default_adresse_intervention': self.nom_complet,
                'default_budget_alloue': cout_estime,
                'default_duree_prevue_heures': self.surface_m2 / 100,  # 1h pour 100m²
            }
        }
    
    def get_statistiques_voie(self):
        """Récupérer statistiques complètes de la voie"""
        self.ensure_one()
        
        return {
            'caracteristiques': {
                'longueur_metres': self.longueur_metres,
                'surface_m2': self.surface_m2,
                'largeur_moyenne': self.largeur_moyenne,
                'type_revetement': self.type_revetement,
                'etat_general': self.etat_general,
                'note_etat': self.note_etat
            },
            'defauts': {
                'total_defauts': len(self.defauts_ids),
                'nids_poule': self.nb_nids_poule,
                'fissures': self.nb_fissures,
                'affaissements': self.nb_affaissements,
                'urgence_reparation': self.urgence_reparation
            },
            'eclairage': {
                'points_lumineux': self.nb_points_lumineux,
                'taux_eclairage': self.taux_eclairage,
                'eclairage_public': self.eclairage_public
            },
            'maintenance': {
                'interventions_annee': self.nb_interventions_annee,
                'cout_maintenance_annuel': self.cout_maintenance_annuel,
                'derniere_renovation': self.date_derniere_renovation,
                'prochaine_renovation': self.date_prochaine_renovation
            },
            'financier': {
                'valeur_estimee': self.valeur_estimee,
                'budget_maintenance': self.budget_maintenance_annuel,
                'cout_construction_m2': self.cout_construction_m2
            }
        }
    
    # ===== MÉTHODES DE RECHERCHE =====
    @api.model
    def get_voies_prioritaires_maintenance(self, commune_id=None):
        """Retourne les voies prioritaires pour maintenance"""
        domain = [
            ('urgence_reparation', '=', True)
        ]
        
        if commune_id:
            domain.append(('commune_id', '=', commune_id))
        
        return self.search(domain, order='note_etat asc, nb_interventions_annee desc')
    
    @api.model
    def get_voies_par_etat(self, etat, commune_id=None):
        """Retourne les voies selon leur état"""
        domain = [('etat_general', '=', etat)]
        
        if commune_id:
            domain.append(('commune_id', '=', commune_id))
        
        return self.search(domain)
    
    @api.model
    def search_voies_zone(self, latitude, longitude, rayon_km=2):
        """Recherche voies dans une zone géographique"""
        voies = self.search([
            ('coordonnees_debut', '!=', False),
            ('coordonnees_fin', '!=', False)
        ])
        
        voies_zone = []
        calculs = self.env['st.calculs.avances']
        
        for voie in voies:
            try:
                # Vérifier si début ou fin dans la zone
                coords_debut = voie.coordonnees_debut.split(',')
                lat1, lon1 = float(coords_debut[0].strip()), float(coords_debut[1].strip())
                
                distance_debut = calculs.calculate_distance_haversine(latitude, longitude, lat1, lon1)
                
                if distance_debut <= rayon_km:
                    voies_zone.append(voie.id)
                    continue
                
                coords_fin = voie.coordonnees_fin.split(',')
                lat2, lon2 = float(coords_fin[0].strip()), float(coords_fin[1].strip())
                
                distance_fin = calculs.calculate_distance_haversine(latitude, longitude, lat2, lon2)
                
                if distance_fin <= rayon_km:
                    voies_zone.append(voie.id)
                    
            except:
                continue
        
        return self.browse(voies_zone)
    
    # ===== CONTRAINTES =====
    @api.constrains('longueur_metres', 'largeur_moyenne')
    def _check_dimensions_positives(self):
        """Vérifier que les dimensions sont positives"""
        for voie in self:
            if voie.longueur_metres and voie.longueur_metres <= 0:
                raise ValidationError(_("La longueur doit être positive."))
            if voie.largeur_moyenne and voie.largeur_moyenne <= 0:
                raise ValidationError(_("La largeur doit être positive."))
    
    @api.constrains('nb_voies_circulation')
    def _check_nb_voies_circulation(self):
        """Vérifier nombre de voies de circulation"""
        for voie in self:
            if voie.nb_voies_circulation < 1 or voie.nb_voies_circulation > 8:
                raise ValidationError(_("Le nombre de voies de circulation doit être entre 1 et 8."))
    
    @api.constrains('trafic_vehicules_jour')
    def _check_trafic_coherent(self):
        """Vérifier cohérence trafic"""
        for voie in self:
            if voie.trafic_vehicules_jour and voie.trafic_vehicules_jour < 0:
                raise ValidationError(_("Le trafic ne peut pas être négatif."))


class StVoieDefaut(models.Model):
    """Modèle pour les défauts identifiés sur les voies"""
    
    _name = 'st.voie.defaut'
    _description = 'Défaut Voie Municipale'
    _order = 'date_detection desc, severite desc'
    
    voie_id = fields.Many2one(
        'st.voie',
        'Voie',
        required=True,
        ondelete='cascade'
    )
    
    type_defaut = fields.Selection([
        ('nid_poule', 'Nid de Poule'),
        ('fissure', 'Fissure'),
        ('affaissement', 'Affaissement'),
        ('deformation', 'Déformation'),
        ('usure', 'Usure Excessive'),
        ('arrachement', 'Arrachement Revêtement'),
        ('orniere', 'Ornière'),
        ('joint_defaillant', 'Joint Défaillant'),
        ('evacuation_eau', 'Problème Évacuation Eau'),
        ('autre', 'Autre')
    ], string='Type Défaut', required=True)
    
    severite = fields.Selection([
        ('mineur', 'Mineur'),
        ('moyen', 'Moyen'),
        ('majeur', 'Majeur'),
        ('critique', 'Critique')
    ], string='Sévérité', required=True, default='moyen')
    
    description = fields.Text(
        'Description',
        required=True
    )
    
    localisation_precise = fields.Char(
        'Localisation Précise',
        help="Description précise de la localisation du défaut"
    )
    
    coordonnees_gps = fields.Text(
        'Coordonnées GPS',
        help="Coordonnées GPS précises du défaut"
    )
    
    dimensions = fields.Char(
        'Dimensions',
        help="Dimensions approximatives du défaut (ex: 2m x 1m)"
    )
    
    date_detection = fields.Date(
        'Date Détection',
        required=True,
        default=fields.Date.today
    )
    
    detecte_par = fields.Many2one(
        'hr.employee',
        'Détecté Par',
        help="Agent ayant détecté le défaut"
    )
    
    photo_defaut = fields.Binary(
        'Photo Défaut'
    )
    
    etat_reparation = fields.Selection([
        ('non_traite', 'Non Traité'),
        ('en_cours', 'En Cours'),
        ('repare', 'Réparé'),
        ('reporte', 'Reporté')
    ], string='État Réparation', default='non_traite', tracking=True)
    
    intervention_id = fields.Many2one(
        'st.intervention',
        'Intervention Réparation',
        help="Intervention créée pour réparer ce défaut"
    )
    
    date_reparation = fields.Date(
        'Date Réparation'
    )
    
    cout_reparation = fields.Monetary(
        'Coût Réparation',
        currency_field='currency_id'
    )
    
    notes = fields.Text(
        'Notes'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )
    
    def action_creer_intervention_reparation(self):
        """Créer intervention pour réparer ce défaut"""
        self.ensure_one()
        
        # Estimation coût selon type et sévérité
        couts_base = {
            'nid_poule': {'mineur': 25000, 'moyen': 50000, 'majeur': 100000, 'critique': 200000},
            'fissure': {'mineur': 15000, 'moyen': 30000, 'majeur': 75000, 'critique': 150000},
            'affaissement': {'mineur': 100000, 'moyen': 250000, 'majeur': 500000, 'critique': 1000000},
        }
        
        cout_estime = couts_base.get(self.type_defaut, {}).get(self.severite, 50000)
        
        intervention = self.env['st.intervention'].create({
            'name': f"Réparation {dict(self._fields['type_defaut'].selection)[self.type_defaut]} - {self.voie_id.nom_complet}",
            'description': f"Réparation défaut: {self.description}",
            'type_intervention': 'curative',
            'domaine_technique': 'voirie',
            'priorite_municipale': 'critique' if self.severite == 'critique' else 'importante' if self.severite == 'majeur' else 'normale',
            'voie_concernee_id': self.voie_id.id,
            'commune_id': self.voie_id.commune_id.id,
            'adresse_intervention': f"{self.voie_id.nom_complet} - {self.localisation_precise}",
            'coordonnees_gps': self.coordonnees_gps,
            'budget_alloue': cout_estime,
            'date_planifiee': fields.Datetime.now() + timedelta(days=1 if self.severite == 'critique' else 7)
        })
        
        self.write({
            'intervention_id': intervention.id,
            'etat_reparation': 'en_cours'
        })
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Intervention Créée'),
            'res_model': 'st.intervention',
            'res_id': intervention.id,
            'view_mode': 'form',
            'target': 'current'
        }