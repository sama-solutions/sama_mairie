# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)

class StEspaceVert(models.Model):
    """Modèle pour la gestion des espaces verts municipaux"""
    
    _name = 'st.espace.vert'
    _description = 'Espace Vert Municipal'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'commune_id, type_espace, nom_espace'
    _rec_name = 'nom_complet'
    
    # ===== IDENTIFICATION =====
    numero_espace = fields.Char(
        'Numéro Espace',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('Nouveau'),
        help="Numéro unique d'identification de l'espace vert"
    )
    
    nom_espace = fields.Char(
        'Nom Espace Vert',
        required=True,
        tracking=True,
        help="Nom de l'espace vert"
    )
    
    nom_complet = fields.Char(
        'Nom Complet',
        compute='_compute_nom_complet',
        store=True
    )
    
    type_espace = fields.Selection([
        ('parc', 'Parc Public'),
        ('jardin', 'Jardin Municipal'),
        ('square', 'Square'),
        ('rond_point', 'Rond-Point Paysager'),
        ('alignement', 'Alignement d\'Arbres'),
        ('terrain_sport', 'Terrain de Sport'),
        ('aire_jeux', 'Aire de Jeux'),
        ('espace_detente', 'Espace Détente'),
        ('jardin_botanique', 'Jardin Botanique'),
        ('pepiniere', 'Pépinière Municipale'),
        ('cimetiere', 'Cimetière Paysager'),
        ('autre', 'Autre')
    ], string='Type d\'Espace', required=True, default='parc', tracking=True)
    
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
    
    adresse = fields.Char(
        'Adresse',
        required=True,
        help="Adresse ou localisation de l'espace vert"
    )
    
    coordonnees_gps = fields.Text(
        'Coordonnées GPS',
        help="Coordonnées GPS du centre de l'espace vert"
    )
    
    perimetre_gps = fields.Text(
        'Périmètre GPS',
        help="Coordonnées GPS délimitant l'espace (format GeoJSON)"
    )
    
    # ===== CARACTÉRISTIQUES PHYSIQUES =====
    surface_m2 = fields.Float(
        'Surface (m²)',
        required=True,
        help="Surface totale de l'espace vert"
    )
    
    surface_plantee_m2 = fields.Float(
        'Surface Plantée (m²)',
        help="Surface effectivement plantée"
    )
    
    pourcentage_plante = fields.Float(
        'Pourcentage Planté (%)',
        compute='_compute_pourcentage_plante',
        store=True
    )
    
    altitude_moyenne = fields.Float(
        'Altitude Moyenne (m)',
        help="Altitude moyenne de l'espace vert"
    )
    
    pente_moyenne = fields.Float(
        'Pente Moyenne (%)',
        help="Pente moyenne du terrain"
    )
    
    exposition = fields.Selection([
        ('nord', 'Nord'),
        ('sud', 'Sud'),
        ('est', 'Est'),
        ('ouest', 'Ouest'),
        ('nord_est', 'Nord-Est'),
        ('nord_ouest', 'Nord-Ouest'),
        ('sud_est', 'Sud-Est'),
        ('sud_ouest', 'Sud-Ouest'),
        ('variable', 'Variable')
    ], string='Exposition Principale', default='variable')
    
    # ===== VÉGÉTATION =====
    nb_arbres = fields.Integer(
        'Nombre d\'Arbres',
        help="Nombre total d'arbres"
    )
    
    nb_arbustes = fields.Integer(
        'Nombre d\'Arbustes',
        help="Nombre total d'arbustes"
    )
    
    surface_gazon_m2 = fields.Float(
        'Surface Gazon (m²)',
        help="Surface de gazon"
    )
    
    surface_massifs_m2 = fields.Float(
        'Surface Massifs (m²)',
        help="Surface des massifs de fleurs"
    )
    
    surface_allees_m2 = fields.Float(
        'Surface Allées (m²)',
        help="Surface des allées et chemins"
    )
    
    # ===== ESPÈCES VÉGÉTALES =====
    especes_ids = fields.One2many(
        'st.espace.vert.espece',
        'espace_vert_id',
        'Espèces Végétales'
    )
    
    nb_especes_differentes = fields.Integer(
        'Nombre Espèces Différentes',
        compute='_compute_nb_especes',
        store=True
    )
    
    especes_locales = fields.Boolean(
        'Espèces Locales Privilégiées',
        default=True,
        help="Privilégie les espèces locales sénégalaises"
    )
    
    especes_resistantes_secheresse = fields.Boolean(
        'Espèces Résistantes Sécheresse',
        default=True,
        help="Espèces adaptées au climat sec"
    )
    
    # ===== ÉQUIPEMENTS =====
    systeme_arrosage = fields.Boolean(
        'Système d\'Arrosage',
        default=False,
        help="Équipé d'un système d'arrosage"
    )
    
    type_arrosage = fields.Selection([
        ('manuel', 'Arrosage Manuel'),
        ('aspersion', 'Aspersion'),
        ('goutte_goutte', 'Goutte à Goutte'),
        ('micro_aspersion', 'Micro-Aspersion'),
        ('mixte', 'Mixte')
    ], string='Type Arrosage')
    
    source_eau = fields.Selection([
        ('reseau', 'Réseau Public'),
        ('forage', 'Forage'),
        ('puits', 'Puits'),
        ('recuperation', 'Récupération Eau Pluie'),
        ('mixte', 'Mixte')
    ], string='Source d\'Eau')
    
    eclairage = fields.Boolean(
        'Éclairage',
        default=False,
        help="Espace éclairé"
    )
    
    mobilier_urbain = fields.Boolean(
        'Mobilier Urbain',
        default=False,
        help="Équipé de mobilier urbain (bancs, tables, etc.)"
    )
    
    aires_jeux = fields.Boolean(
        'Aires de Jeux',
        default=False,
        help="Équipé d'aires de jeux pour enfants"
    )
    
    equipements_sport = fields.Boolean(
        'Équipements Sportifs',
        default=False,
        help="Équipé d'installations sportives"
    )
    
    cloture = fields.Boolean(
        'Clôturé',
        default=False,
        help="Espace clôturé"
    )
    
    # ===== ACCÈS ET USAGE =====
    acces_public = fields.Boolean(
        'Accès Public',
        default=True,
        help="Accessible au public"
    )
    
    horaires_ouverture = fields.Char(
        'Horaires Ouverture',
        help="Horaires d'ouverture au public"
    )
    
    frequentation_estimee = fields.Selection([
        ('faible', 'Faible (< 50 personnes/jour)'),
        ('moyenne', 'Moyenne (50-200 personnes/jour)'),
        ('forte', 'Forte (200-500 personnes/jour)'),
        ('tres_forte', 'Très Forte (> 500 personnes/jour)')
    ], string='Fréquentation Estimée', default='moyenne')
    
    usage_principal = fields.Selection([
        ('detente', 'Détente/Promenade'),
        ('sport', 'Activités Sportives'),
        ('jeux_enfants', 'Jeux d\'Enfants'),
        ('evenements', 'Événements'),
        ('education', 'Éducation Environnementale'),
        ('conservation', 'Conservation'),
        ('mixte', 'Usage Mixte')
    ], string='Usage Principal', default='detente')
    
    # ===== ÉTAT ET MAINTENANCE =====
    etat_general = fields.Selection([
        ('excellent', 'Excellent'),
        ('bon', 'Bon'),
        ('moyen', 'Moyen'),
        ('mauvais', 'Mauvais'),
        ('degrade', 'Dégradé')
    ], string='État Général', default='bon', tracking=True)
    
    note_etat = fields.Float(
        'Note État (/10)',
        compute='_compute_note_etat',
        store=True
    )
    
    derniere_renovation = fields.Date(
        'Dernière Rénovation',
        tracking=True
    )
    
    prochaine_renovation = fields.Date(
        'Prochaine Rénovation Prévue',
        compute='_compute_prochaine_renovation',
        store=True
    )
    
    # ===== PLANIFICATION ENTRETIEN =====
    frequence_tonte = fields.Selection([
        ('hebdomadaire', 'Hebdomadaire'),
        ('bimensuelle', 'Bimensuelle'),
        ('mensuelle', 'Mensuelle'),
        ('trimestrielle', 'Trimestrielle'),
        ('selon_saison', 'Selon Saison')
    ], string='Fréquence Tonte', default='bimensuelle')
    
    frequence_arrosage = fields.Selection([
        ('quotidien', 'Quotidien'),
        ('tous_2_jours', 'Tous les 2 jours'),
        ('hebdomadaire', 'Hebdomadaire'),
        ('selon_besoin', 'Selon Besoin'),
        ('saison_seche', 'Saison Sèche Uniquement')
    ], string='Fréquence Arrosage', default='selon_besoin')
    
    periode_plantation = fields.Selection([
        ('debut_hivernage', 'Début Hivernage (Mai-Juin)'),
        ('hivernage', 'Hivernage (Juillet-Septembre)'),
        ('fin_hivernage', 'Fin Hivernage (Octobre)'),
        ('saison_seche', 'Saison Sèche (Novembre-Avril)'),
        ('toute_annee', 'Toute l\'Année')
    ], string='Période Plantation Optimale', default='debut_hivernage')
    
    # ===== ÉQUIPE ET RESPONSABILITÉS =====
    responsable_id = fields.Many2one(
        'hr.employee',
        'Responsable Espace Vert',
        domain=[('department_id.name', 'ilike', 'technique')],
        help="Agent responsable de cet espace vert"
    )
    
    equipe_entretien_ids = fields.Many2many(
        'hr.employee',
        'espace_vert_equipe_rel',
        'espace_id',
        'employee_id',
        'Équipe d\'Entretien',
        domain=[('department_id.name', 'ilike', 'technique')]
    )
    
    # ===== INTERVENTIONS =====
    interventions_ids = fields.One2many(
        'st.intervention',
        'espace_vert_id',
        'Interventions'
    )
    
    derniere_intervention_id = fields.Many2one(
        'st.intervention',
        'Dernière Intervention'
    )
    
    nb_interventions_annee = fields.Integer(
        'Interventions Année',
        compute='_compute_nb_interventions_annee',
        store=True
    )
    
    prochaine_intervention = fields.Date(
        'Prochaine Intervention Prévue',
        compute='_compute_prochaine_intervention',
        store=True
    )
    
    # ===== COÛTS ET BUDGET =====
    cout_creation = fields.Monetary(
        'Coût Création',
        currency_field='currency_id',
        help="Coût de création de l'espace vert"
    )
    
    cout_entretien_annuel = fields.Monetary(
        'Coût Entretien Annuel',
        compute='_compute_cout_entretien_annuel',
        store=True,
        currency_field='currency_id'
    )
    
    cout_entretien_m2 = fields.Monetary(
        'Coût Entretien/m²',
        compute='_compute_cout_entretien_m2',
        store=True,
        currency_field='currency_id'
    )
    
    budget_entretien_annuel = fields.Monetary(
        'Budget Entretien Annuel',
        currency_field='currency_id'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )
    
    # ===== SPÉCIFICITÉS CLIMATIQUES SÉNÉGAL =====
    adaptation_hivernage = fields.Boolean(
        'Adaptation Hivernage',
        default=True,
        help="Espace adapté à la saison des pluies"
    )
    
    resistance_harmattan = fields.Boolean(
        'Résistance Harmattan',
        default=True,
        help="Végétation résistante aux vents de poussière"
    )
    
    gestion_eau_pluie = fields.Boolean(
        'Gestion Eau de Pluie',
        default=False,
        help="Système de gestion des eaux pluviales"
    )
    
    protection_erosion = fields.Boolean(
        'Protection Érosion',
        default=False,
        help="Mesures de protection contre l'érosion"
    )
    
    # ===== IMPACT ENVIRONNEMENTAL =====
    biodiversite_score = fields.Float(
        'Score Biodiversité (/10)',
        compute='_compute_biodiversite_score',
        store=True,
        help="Score de biodiversité basé sur les espèces"
    )
    
    captation_co2_tonnes_an = fields.Float(
        'Captation CO2 (tonnes/an)',
        compute='_compute_captation_co2',
        store=True,
        help="Estimation captation CO2 annuelle"
    )
    
    production_oxygene_kg_an = fields.Float(
        'Production O2 (kg/an)',
        compute='_compute_production_oxygene',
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
    @api.depends('nom_espace', 'type_espace', 'commune_id')
    def _compute_nom_complet(self):
        """Calcul nom complet"""
        for espace in self:
            elements = []
            if espace.type_espace:
                type_label = dict(espace._fields['type_espace'].selection).get(espace.type_espace, '')
                elements.append(type_label)
            if espace.nom_espace:
                elements.append(espace.nom_espace)
            if espace.commune_id:
                elements.append(espace.commune_id.name)
            
            espace.nom_complet = ' - '.join(elements) if elements else ''
    
    @api.depends('surface_m2', 'surface_plantee_m2')
    def _compute_pourcentage_plante(self):
        """Calcul pourcentage planté"""
        for espace in self:
            if espace.surface_m2 and espace.surface_m2 > 0:
                espace.pourcentage_plante = (espace.surface_plantee_m2 / espace.surface_m2) * 100
            else:
                espace.pourcentage_plante = 0.0
    
    @api.depends('especes_ids')
    def _compute_nb_especes(self):
        """Calcul nombre d'espèces différentes"""
        for espace in self:
            espace.nb_especes_differentes = len(espace.especes_ids)
    
    @api.depends('etat_general', 'pourcentage_plante', 'nb_especes_differentes')
    def _compute_note_etat(self):
        """Calcul note d'état"""
        for espace in self:
            # Note de base selon état général
            notes_base = {
                'excellent': 10.0,
                'bon': 8.0,
                'moyen': 6.0,
                'mauvais': 4.0,
                'degrade': 2.0
            }
            
            note = notes_base.get(espace.etat_general, 6.0)
            
            # Bonus pour pourcentage planté
            if espace.pourcentage_plante >= 80:
                note += 0.5
            elif espace.pourcentage_plante >= 60:
                note += 0.3
            
            # Bonus pour biodiversité
            if espace.nb_especes_differentes >= 10:
                note += 0.5
            elif espace.nb_especes_differentes >= 5:
                note += 0.3
            
            espace.note_etat = min(10.0, note)
    
    @api.depends('derniere_renovation', 'type_espace')
    def _compute_prochaine_renovation(self):
        """Calcul prochaine rénovation"""
        for espace in self:
            if espace.derniere_renovation:
                # Cycle de rénovation selon type
                cycles = {
                    'parc': 10,
                    'jardin': 8,
                    'square': 6,
                    'rond_point': 5,
                    'alignement': 15,
                    'terrain_sport': 7,
                    'aire_jeux': 5
                }
                
                cycle_annees = cycles.get(espace.type_espace, 8)
                espace.prochaine_renovation = espace.derniere_renovation + timedelta(days=cycle_annees*365)
            else:
                espace.prochaine_renovation = False
    
    @api.depends('interventions_ids.date_creation')
    def _compute_nb_interventions_annee(self):
        """Calcul nombre interventions année"""
        for espace in self:
            current_year = fields.Date.today().year
            interventions_annee = espace.interventions_ids.filtered(
                lambda i: i.date_creation and i.date_creation.year == current_year
            )
            espace.nb_interventions_annee = len(interventions_annee)
    
    @api.depends('frequence_tonte', 'derniere_intervention_id')
    def _compute_prochaine_intervention(self):
        """Calcul prochaine intervention"""
        for espace in self:
            if espace.derniere_intervention_id and espace.derniere_intervention_id.date_fin_reelle:
                # Calcul selon fréquence tonte
                frequences_jours = {
                    'hebdomadaire': 7,
                    'bimensuelle': 15,
                    'mensuelle': 30,
                    'trimestrielle': 90,
                    'selon_saison': 30
                }
                
                jours = frequences_jours.get(espace.frequence_tonte, 15)
                espace.prochaine_intervention = espace.derniere_intervention_id.date_fin_reelle.date() + timedelta(days=jours)
            else:
                espace.prochaine_intervention = False
    
    @api.depends('interventions_ids.cout_total')
    def _compute_cout_entretien_annuel(self):
        """Calcul coût entretien annuel"""
        for espace in self:
            current_year = fields.Date.today().year
            interventions_annee = espace.interventions_ids.filtered(
                lambda i: i.date_creation and i.date_creation.year == current_year and i.cout_total
            )
            espace.cout_entretien_annuel = sum(interventions_annee.mapped('cout_total'))
    
    @api.depends('cout_entretien_annuel', 'surface_m2')
    def _compute_cout_entretien_m2(self):
        """Calcul coût entretien par m²"""
        for espace in self:
            if espace.surface_m2 and espace.surface_m2 > 0:
                espace.cout_entretien_m2 = espace.cout_entretien_annuel / espace.surface_m2
            else:
                espace.cout_entretien_m2 = 0.0
    
    @api.depends('nb_especes_differentes', 'especes_locales', 'surface_plantee_m2')
    def _compute_biodiversite_score(self):
        """Calcul score biodiversité"""
        for espace in self:
            score = 0.0
            
            # Base selon nombre d'espèces
            if espace.nb_especes_differentes >= 20:
                score += 4.0
            elif espace.nb_especes_differentes >= 10:
                score += 3.0
            elif espace.nb_especes_differentes >= 5:
                score += 2.0
            else:
                score += 1.0
            
            # Bonus espèces locales
            if espace.especes_locales:
                score += 2.0
            
            # Bonus surface plantée
            if espace.pourcentage_plante >= 80:
                score += 2.0
            elif espace.pourcentage_plante >= 60:
                score += 1.5
            elif espace.pourcentage_plante >= 40:
                score += 1.0
            
            # Bonus taille
            if espace.surface_m2 >= 10000:  # > 1 hectare
                score += 2.0
            elif espace.surface_m2 >= 5000:
                score += 1.0
            
            espace.biodiversite_score = min(10.0, score)
    
    @api.depends('nb_arbres', 'surface_plantee_m2')
    def _compute_captation_co2(self):
        """Calcul captation CO2"""
        for espace in self:
            # Estimation: 1 arbre = 22 kg CO2/an, 1 m² gazon = 1.5 kg CO2/an
            captation_arbres = espace.nb_arbres * 22
            captation_gazon = espace.surface_gazon_m2 * 1.5
            espace.captation_co2_tonnes_an = (captation_arbres + captation_gazon) / 1000
    
    @api.depends('nb_arbres', 'surface_gazon_m2')
    def _compute_production_oxygene(self):
        """Calcul production oxygène"""
        for espace in self:
            # Estimation: 1 arbre = 118 kg O2/an, 1 m² gazon = 1.5 kg O2/an
            production_arbres = espace.nb_arbres * 118
            production_gazon = espace.surface_gazon_m2 * 1.5
            espace.production_oxygene_kg_an = production_arbres + production_gazon
    
    # ===== MÉTHODES MÉTIER =====
    @api.model
    def create(self, vals):
        """Création avec numérotation automatique"""
        if vals.get('numero_espace', _('Nouveau')) == _('Nouveau'):
            vals['numero_espace'] = self.env['ir.sequence'].next_by_code('st.espace.vert') or _('Nouveau')
        
        return super(StEspaceVert, self).create(vals)
    
    def action_programmer_entretien(self):
        """Programmer entretien de l'espace vert"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Programmer Entretien - %s') % self.nom_complet,
            'res_model': 'st.intervention',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_name': f"Entretien {self.nom_complet}",
                'default_description': f"Entretien espace vert: tonte, arrosage, nettoyage",
                'default_type_intervention': 'preventive',
                'default_domaine_technique': 'espaces_verts',
                'default_priorite_municipale': 'normale',
                'default_espace_vert_id': self.id,
                'default_commune_id': self.commune_id.id,
                'default_adresse_intervention': self.adresse,
                'default_coordonnees_gps': self.coordonnees_gps,
                'default_duree_prevue_heures': self.surface_m2 / 1000,  # 1h pour 1000m²
            }
        }
    
    def action_planifier_plantation(self):
        """Planifier plantation/replantation"""
        self.ensure_one()
        
        # Estimation coût selon surface
        cout_plantation_m2 = 5000  # FCFA par m²
        surface_a_planter = self.surface_m2 - self.surface_plantee_m2
        cout_estime = surface_a_planter * cout_plantation_m2
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Planifier Plantation - %s') % self.nom_complet,
            'res_model': 'st.intervention',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_name': f"Plantation {self.nom_complet}",
                'default_description': f"Plantation/replantation espace vert - Surface: {surface_a_planter:.0f} m²",
                'default_type_intervention': 'amenagement',
                'default_domaine_technique': 'espaces_verts',
                'default_priorite_municipale': 'importante',
                'default_espace_vert_id': self.id,
                'default_commune_id': self.commune_id.id,
                'default_adresse_intervention': self.adresse,
                'default_budget_alloue': cout_estime,
                'default_duree_prevue_heures': surface_a_planter / 100,  # 1h pour 100m²
            }
        }
    
    def action_gerer_especes(self):
        """Gérer les espèces végétales"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Espèces Végétales - %s') % self.nom_complet,
            'res_model': 'st.espace.vert.espece',
            'view_mode': 'tree,form',
            'domain': [('espace_vert_id', '=', self.id)],
            'context': {
                'default_espace_vert_id': self.id,
            }
        }
    
    def action_analyser_impact_environnemental(self):
        """Analyser l'impact environnemental"""
        self.ensure_one()
        
        impact = {
            'biodiversite': {
                'score': self.biodiversite_score,
                'nb_especes': self.nb_especes_differentes,
                'especes_locales': self.especes_locales,
                'surface_plantee': self.surface_plantee_m2
            },
            'climat': {
                'captation_co2_tonnes': self.captation_co2_tonnes_an,
                'production_oxygene_kg': self.production_oxygene_kg_an,
                'nb_arbres': self.nb_arbres,
                'surface_gazon': self.surface_gazon_m2
            },
            'adaptation': {
                'resistance_secheresse': self.especes_resistantes_secheresse,
                'adaptation_hivernage': self.adaptation_hivernage,
                'gestion_eau_pluie': self.gestion_eau_pluie,
                'protection_erosion': self.protection_erosion
            }
        }
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Impact Environnemental'),
                'message': f'Captation CO2: {self.captation_co2_tonnes_an:.1f} tonnes/an - Score biodiversité: {self.biodiversite_score:.1f}/10',
                'type': 'info',
                'sticky': True,
            }
        }
    
    def get_statistiques_espace(self):
        """Récupérer statistiques complètes"""
        self.ensure_one()
        
        return {
            'caracteristiques': {
                'surface_m2': self.surface_m2,
                'surface_plantee_m2': self.surface_plantee_m2,
                'pourcentage_plante': self.pourcentage_plante,
                'nb_arbres': self.nb_arbres,
                'nb_especes': self.nb_especes_differentes
            },
            'etat': {
                'etat_general': self.etat_general,
                'note_etat': self.note_etat,
                'derniere_renovation': self.derniere_renovation,
                'prochaine_renovation': self.prochaine_renovation
            },
            'entretien': {
                'frequence_tonte': self.frequence_tonte,
                'nb_interventions_annee': self.nb_interventions_annee,
                'cout_entretien_annuel': self.cout_entretien_annuel,
                'cout_entretien_m2': self.cout_entretien_m2
            },
            'environnement': {
                'biodiversite_score': self.biodiversite_score,
                'captation_co2_tonnes': self.captation_co2_tonnes_an,
                'production_oxygene_kg': self.production_oxygene_kg_an
            },
            'usage': {
                'acces_public': self.acces_public,
                'frequentation_estimee': self.frequentation_estimee,
                'usage_principal': self.usage_principal
            }
        }
    
    # ===== CONTRAINTES =====
    @api.constrains('surface_m2', 'surface_plantee_m2')
    def _check_surfaces_coherentes(self):
        """Vérifier cohérence des surfaces"""
        for espace in self:
            if espace.surface_plantee_m2 > espace.surface_m2:
                raise ValidationError(_("La surface plantée ne peut pas être supérieure à la surface totale."))
    
    @api.constrains('nb_arbres', 'nb_arbustes')
    def _check_nombres_positifs(self):
        """Vérifier nombres positifs"""
        for espace in self:
            if espace.nb_arbres < 0 or espace.nb_arbustes < 0:
                raise ValidationError(_("Le nombre d'arbres et d'arbustes doit être positif."))


class StEspaceVertEspece(models.Model):
    """Modèle pour les espèces végétales dans les espaces verts"""
    
    _name = 'st.espace.vert.espece'
    _description = 'Espèce Végétale Espace Vert'
    _order = 'espace_vert_id, type_vegetal, nom_espece'
    
    espace_vert_id = fields.Many2one(
        'st.espace.vert',
        'Espace Vert',
        required=True,
        ondelete='cascade'
    )
    
    nom_espece = fields.Char(
        'Nom Espèce',
        required=True,
        help="Nom de l'espèce végétale"
    )
    
    nom_scientifique = fields.Char(
        'Nom Scientifique',
        help="Nom scientifique de l'espèce"
    )
    
    nom_local = fields.Char(
        'Nom Local (Wolof/Pulaar)',
        help="Nom local en langues sénégalaises"
    )
    
    type_vegetal = fields.Selection([
        ('arbre', 'Arbre'),
        ('arbuste', 'Arbuste'),
        ('fleur', 'Fleur'),
        ('gazon', 'Gazon'),
        ('plante_grasse', 'Plante Grasse'),
        ('palmier', 'Palmier'),
        ('bambou', 'Bambou'),
        ('autre', 'Autre')
    ], string='Type Végétal', required=True)
    
    quantite = fields.Integer(
        'Quantité',
        required=True,
        default=1,
        help="Nombre d'individus de cette espèce"
    )
    
    surface_couverte_m2 = fields.Float(
        'Surface Couverte (m²)',
        help="Surface couverte par cette espèce"
    )
    
    espece_locale = fields.Boolean(
        'Espèce Locale',
        default=False,
        help="Espèce native du Sénégal"
    )
    
    resistance_secheresse = fields.Selection([
        ('faible', 'Faible'),
        ('moyenne', 'Moyenne'),
        ('bonne', 'Bonne'),
        ('excellente', 'Excellente')
    ], string='Résistance Sécheresse', default='moyenne')
    
    besoin_eau = fields.Selection([
        ('faible', 'Faible'),
        ('moyen', 'Moyen'),
        ('fort', 'Fort'),
        ('tres_fort', 'Très Fort')
    ], string='Besoin en Eau', default='moyen')
    
    periode_floraison = fields.Char(
        'Période Floraison',
        help="Période de floraison (ex: Mars-Mai)"
    )
    
    hauteur_adulte_m = fields.Float(
        'Hauteur Adulte (m)',
        help="Hauteur à l'âge adulte"
    )
    
    date_plantation = fields.Date(
        'Date Plantation',
        help="Date de plantation"
    )
    
    etat_sante = fields.Selection([
        ('excellent', 'Excellent'),
        ('bon', 'Bon'),
        ('moyen', 'Moyen'),
        ('mauvais', 'Mauvais'),
        ('mort', 'Mort')
    ], string='État Santé', default='bon', tracking=True)
    
    notes = fields.Text(
        'Notes',
        help="Notes sur l'espèce, son entretien, etc."
    )
    
    @api.constrains('quantite')
    def _check_quantite_positive(self):
        """Vérifier quantité positive"""
        for espece in self:
            if espece.quantite <= 0:
                raise ValidationError(_("La quantité doit être positive."))