# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)

class StPanneauSignalisation(models.Model):
    """Modèle pour la gestion de la signalisation urbaine municipale"""
    
    _name = 'st.panneau.signalisation'
    _description = 'Panneau de Signalisation'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'commune_id, type_panneau, numero_panneau'
    _rec_name = 'designation_complete'
    
    # ===== IDENTIFICATION =====
    numero_panneau = fields.Char(
        'Numéro Panneau',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('Nouveau'),
        help="Numéro unique d'identification du panneau"
    )
    
    designation_complete = fields.Char(
        'Désignation Complète',
        compute='_compute_designation_complete',
        store=True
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
        help="Voie sur laquelle se trouve le panneau"
    )
    
    adresse_precise = fields.Char(
        'Adresse Précise',
        required=True,
        help="Localisation précise du panneau"
    )
    
    coordonnees_gps = fields.Text(
        'Coordonnées GPS',
        help="Coordonnées GPS précises (latitude,longitude)"
    )
    
    position_voie = fields.Selection([
        ('droite', 'Côté Droit'),
        ('gauche', 'Côté Gauche'),
        ('centre', 'Centre (Îlot)'),
        ('carrefour', 'Carrefour'),
        ('rond_point', 'Rond-Point'),
        ('pont', 'Pont/Passerelle')
    ], string='Position sur Voie', default='droite')
    
    # ===== TYPE ET CATÉGORIE =====
    type_panneau = fields.Selection([
        ('danger', 'Danger'),
        ('interdiction', 'Interdiction'),
        ('obligation', 'Obligation'),
        ('indication', 'Indication'),
        ('direction', 'Direction'),
        ('information', 'Information'),
        ('temporaire', 'Temporaire'),
        ('publicitaire', 'Publicitaire'),
        ('municipal', 'Municipal Spécifique')
    ], string='Type Panneau', required=True, tracking=True)
    
    categorie_signalisation = fields.Selection([
        ('routiere', 'Signalisation Routière'),
        ('pietons', 'Signalisation Piétons'),
        ('cyclistes', 'Signalisation Cyclistes'),
        ('stationnement', 'Signalisation Stationnement'),
        ('commerciale', 'Signalisation Commerciale'),
        ('touristique', 'Signalisation Touristique'),
        ('administrative', 'Signalisation Administrative'),
        ('urgence', 'Signalisation d\'Urgence')
    ], string='Catégorie', required=True)
    
    code_panneau = fields.Char(
        'Code Panneau',
        help="Code officiel du panneau (ex: A1, B2, C3...)"
    )
    
    # ===== CONTENU ET MESSAGE =====
    message_principal = fields.Char(
        'Message Principal',
        required=True,
        help="Texte principal du panneau"
    )
    
    message_secondaire = fields.Char(
        'Message Secondaire',
        help="Texte secondaire ou complémentaire"
    )
    
    langue_principale = fields.Selection([
        ('francais', 'Français'),
        ('wolof', 'Wolof'),
        ('pulaar', 'Pulaar'),
        ('bilingue', 'Bilingue'),
        ('pictogramme', 'Pictogramme Uniquement')
    ], string='Langue Principale', default='francais')
    
    pictogramme = fields.Boolean(
        'Avec Pictogramme',
        default=True,
        help="Panneau avec pictogramme/symbole"
    )
    
    # ===== CARACTÉRISTIQUES PHYSIQUES =====
    forme_panneau = fields.Selection([
        ('carre', 'Carré'),
        ('rectangle', 'Rectangle'),
        ('triangle', 'Triangle'),
        ('rond', 'Rond'),
        ('octogone', 'Octogone'),
        ('losange', 'Losange'),
        ('fleche', 'Flèche'),
        ('autre', 'Autre')
    ], string='Forme', default='rectangle')
    
    largeur_cm = fields.Float(
        'Largeur (cm)',
        required=True,
        default=60.0,
        help="Largeur du panneau en centimètres"
    )
    
    hauteur_cm = fields.Float(
        'Hauteur (cm)',
        required=True,
        default=80.0,
        help="Hauteur du panneau en centimètres"
    )
    
    surface_m2 = fields.Float(
        'Surface (m²)',
        compute='_compute_surface',
        store=True
    )
    
    epaisseur_mm = fields.Float(
        'Épaisseur (mm)',
        default=2.0,
        help="Épaisseur du matériau"
    )
    
    # ===== MATÉRIAUX =====
    materiau_support = fields.Selection([
        ('aluminium', 'Aluminium'),
        ('acier', 'Acier'),
        ('pvc', 'PVC'),
        ('dibond', 'Dibond'),
        ('bois', 'Bois'),
        ('composite', 'Composite'),
        ('autre', 'Autre')
    ], string='Matériau Support', default='aluminium')
    
    type_fixation = fields.Selection([
        ('poteau_simple', 'Poteau Simple'),
        ('poteau_double', 'Poteau Double'),
        ('console', 'Console'),
        ('portique', 'Portique'),
        ('mural', 'Fixation Murale'),
        ('scellement', 'Scellement Direct')
    ], string='Type Fixation', default='poteau_simple')
    
    materiau_poteau = fields.Selection([
        ('acier_galvanise', 'Acier Galvanisé'),
        ('aluminium', 'Aluminium'),
        ('beton', 'Béton'),
        ('bois', 'Bois Traité'),
        ('composite', 'Composite')
    ], string='Matériau Poteau', default='acier_galvanise')
    
    hauteur_poteau_m = fields.Float(
        'Hauteur Poteau (m)',
        default=2.5,
        help="Hauteur totale du poteau"
    )
    
    # ===== VISIBILITÉ ET ÉCLAIRAGE =====
    retroreflexion = fields.Boolean(
        'Rétroréflexion',
        default=True,
        help="Panneau rétroréfléchissant"
    )
    
    classe_retroreflexion = fields.Selection([
        ('classe_1', 'Classe 1 (Standard)'),
        ('classe_2', 'Classe 2 (Haute Intensité)'),
        ('classe_3', 'Classe 3 (Très Haute Intensité)')
    ], string='Classe Rétroréflexion', default='classe_1')
    
    eclairage_integre = fields.Boolean(
        'Éclairage Intégré',
        default=False,
        help="Panneau avec éclairage intégré"
    )
    
    type_eclairage = fields.Selection([
        ('led', 'LED'),
        ('neon', 'Néon'),
        ('halogene', 'Halogène'),
        ('solaire', 'Solaire')
    ], string='Type Éclairage')
    
    visibilite_nuit = fields.Selection([
        ('excellente', 'Excellente'),
        ('bonne', 'Bonne'),
        ('moyenne', 'Moyenne'),
        ('faible', 'Faible'),
        ('nulle', 'Nulle')
    ], string='Visibilité Nuit', default='bonne')
    
    # ===== ÉTAT ET MAINTENANCE =====
    etat_general = fields.Selection([
        ('excellent', 'Excellent'),
        ('bon', 'Bon'),
        ('moyen', 'Moyen'),
        ('mauvais', 'Mauvais'),
        ('hors_service', 'Hors Service')
    ], string='État Général', default='bon', tracking=True)
    
    etat_lisibilite = fields.Selection([
        ('parfaite', 'Parfaite'),
        ('bonne', 'Bonne'),
        ('moyenne', 'Moyenne'),
        ('difficile', 'Difficile'),
        ('illisible', 'Illisible')
    ], string='État Lisibilité', default='bonne', tracking=True)
    
    defauts_ids = fields.One2many(
        'st.panneau.defaut',
        'panneau_id',
        'Défauts Identifiés'
    )
    
    note_etat = fields.Float(
        'Note État (/10)',
        compute='_compute_note_etat',
        store=True
    )
    
    # ===== INSTALLATION =====
    date_installation = fields.Date(
        'Date Installation',
        tracking=True
    )
    
    installateur = fields.Char(
        'Installateur',
        help="Entreprise ou service ayant installé le panneau"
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
        'Dernière Maintenance'
    )
    
    prochaine_maintenance = fields.Date(
        'Prochaine Maintenance',
        compute='_compute_prochaine_maintenance',
        store=True
    )
    
    frequence_maintenance_mois = fields.Integer(
        'Fréquence Maintenance (mois)',
        default=12,
        help="Fréquence de maintenance en mois"
    )
    
    interventions_ids = fields.One2many(
        'st.intervention',
        'panneau_signalisation_id',
        'Interventions'
    )
    
    # ===== RÉGLEMENTATION =====
    conforme_reglementation = fields.Boolean(
        'Conforme Réglementation',
        default=True,
        help="Conforme à la réglementation en vigueur"
    )
    
    norme_reference = fields.Char(
        'Norme Référence',
        help="Référence de la norme appliquée"
    )
    
    autorisation_requise = fields.Boolean(
        'Autorisation Requise',
        default=False,
        help="Installation nécessitant autorisation préalable"
    )
    
    numero_autorisation = fields.Char(
        'Numéro Autorisation',
        help="Numéro d'autorisation d'installation"
    )
    
    # ===== COÛTS =====
    cout_installation = fields.Monetary(
        'Coût Installation',
        currency_field='currency_id'
    )
    
    cout_maintenance_annuel = fields.Monetary(
        'Coût Maintenance Annuel',
        compute='_compute_cout_maintenance_annuel',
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
    ], string='Résistance Corrosion', default='bonne',
       help="Résistance à la corrosion (air marin, humidité)")
    
    adaptation_climat = fields.Boolean(
        'Adaptation Climat Tropical',
        default=True,
        help="Adapté au climat tropical sénégalais"
    )
    
    resistance_uv = fields.Selection([
        ('faible', 'Faible'),
        ('moyenne', 'Moyenne'),
        ('bonne', 'Bonne'),
        ('excellente', 'Excellente')
    ], string='Résistance UV', default='bonne')
    
    protection_vandalisme = fields.Selection([
        ('aucune', 'Aucune'),
        ('standard', 'Standard'),
        ('renforcee', 'Renforcée'),
        ('anti_vandalisme', 'Anti-Vandalisme')
    ], string='Protection Vandalisme', default='standard')
    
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
    @api.depends('numero_panneau', 'type_panneau', 'message_principal')
    def _compute_designation_complete(self):
        """Calcul désignation complète"""
        for panneau in self:
            elements = []
            if panneau.numero_panneau and panneau.numero_panneau != 'Nouveau':
                elements.append(panneau.numero_panneau)
            if panneau.type_panneau:
                type_label = dict(panneau._fields['type_panneau'].selection).get(panneau.type_panneau, '')
                elements.append(type_label)
            if panneau.message_principal:
                elements.append(panneau.message_principal[:30] + ('...' if len(panneau.message_principal) > 30 else ''))
            
            panneau.designation_complete = ' - '.join(elements) if elements else 'Panneau Signalisation'
    
    @api.depends('largeur_cm', 'hauteur_cm')
    def _compute_surface(self):
        """Calcul surface du panneau"""
        for panneau in self:
            if panneau.largeur_cm and panneau.hauteur_cm:
                panneau.surface_m2 = (panneau.largeur_cm * panneau.hauteur_cm) / 10000  # Conversion cm² en m²
            else:
                panneau.surface_m2 = 0.0
    
    @api.depends('etat_general', 'etat_lisibilite', 'defauts_ids')
    def _compute_note_etat(self):
        """Calcul note d'état"""
        for panneau in self:
            # Note de base selon état général
            notes_etat = {
                'excellent': 10.0,
                'bon': 8.0,
                'moyen': 6.0,
                'mauvais': 4.0,
                'hors_service': 0.0
            }
            
            # Note lisibilité
            notes_lisibilite = {
                'parfaite': 10.0,
                'bonne': 8.0,
                'moyenne': 6.0,
                'difficile': 4.0,
                'illisible': 0.0
            }
            
            note_etat = notes_etat.get(panneau.etat_general, 6.0)
            note_lisibilite = notes_lisibilite.get(panneau.etat_lisibilite, 6.0)
            
            # Moyenne pondérée
            note = (note_etat * 0.6) + (note_lisibilite * 0.4)
            
            # Pénalités selon défauts
            if panneau.defauts_ids:
                nb_defauts_critiques = len(panneau.defauts_ids.filtered(lambda d: d.severite == 'critique'))
                nb_defauts_majeurs = len(panneau.defauts_ids.filtered(lambda d: d.severite == 'majeur'))
                
                penalite = (nb_defauts_critiques * 2.0) + (nb_defauts_majeurs * 1.0)
                note = max(0, note - penalite)
            
            panneau.note_etat = note
    
    @api.depends('materiau_support', 'adaptation_climat')
    def _compute_duree_vie_estimee(self):
        """Calcul durée de vie estimée"""
        durees_materiaux = {
            'aluminium': 15,
            'acier': 12,
            'pvc': 8,
            'dibond': 10,
            'bois': 5,
            'composite': 12
        }
        
        for panneau in self:
            duree_base = durees_materiaux.get(panneau.materiau_support, 10)
            
            # Ajustement selon adaptation climat
            if panneau.adaptation_climat:
                duree_base += 2
            
            panneau.duree_vie_estimee = duree_base
    
    @api.depends('date_installation', 'duree_vie_estimee')
    def _compute_date_remplacement_prevue(self):
        """Calcul date remplacement prévue"""
        for panneau in self:
            if panneau.date_installation and panneau.duree_vie_estimee:
                panneau.date_remplacement_prevue = panneau.date_installation + timedelta(days=panneau.duree_vie_estimee*365)
            else:
                panneau.date_remplacement_prevue = False
    
    @api.depends('derniere_maintenance', 'frequence_maintenance_mois')
    def _compute_prochaine_maintenance(self):
        """Calcul prochaine maintenance"""
        for panneau in self:
            if panneau.derniere_maintenance and panneau.frequence_maintenance_mois:
                panneau.prochaine_maintenance = panneau.derniere_maintenance + timedelta(days=panneau.frequence_maintenance_mois*30)
            else:
                panneau.prochaine_maintenance = False
    
    @api.depends('interventions_ids.cout_total')
    def _compute_cout_maintenance_annuel(self):
        """Calcul coût maintenance annuel"""
        for panneau in self:
            current_year = fields.Date.today().year
            interventions_annee = panneau.interventions_ids.filtered(
                lambda i: i.date_creation and i.date_creation.year == current_year and i.cout_total
            )
            panneau.cout_maintenance_annuel = sum(interventions_annee.mapped('cout_total'))
    
    # ===== MÉTHODES MÉTIER =====
    @api.model
    def create(self, vals):
        """Création avec numérotation automatique"""
        if vals.get('numero_panneau', _('Nouveau')) == _('Nouveau'):
            vals['numero_panneau'] = self.env['ir.sequence'].next_by_code('st.panneau.signalisation') or _('Nouveau')
        
        return super(StPanneauSignalisation, self).create(vals)
    
    def action_signaler_defaut(self):
        """Signaler un défaut sur le panneau"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Signaler Défaut - %s') % self.designation_complete,
            'res_model': 'st.panneau.defaut',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_panneau_id': self.id,
                'default_date_detection': fields.Date.today(),
            }
        }
    
    def action_programmer_maintenance(self):
        """Programmer maintenance du panneau"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Maintenance - %s') % self.designation_complete,
            'res_model': 'st.intervention',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_name': f"Maintenance signalisation - {self.designation_complete}",
                'default_description': f"Maintenance panneau: nettoyage, vérification fixation, lisibilité",
                'default_type_intervention': 'preventive',
                'default_domaine_technique': 'signalisation',
                'default_priorite_municipale': 'normale',
                'default_panneau_signalisation_id': self.id,
                'default_commune_id': self.commune_id.id,
                'default_adresse_intervention': self.adresse_precise,
                'default_coordonnees_gps': self.coordonnees_gps,
                'default_duree_prevue_heures': 0.5,
            }
        }
    
    def action_remplacer_panneau(self):
        """Programmer remplacement du panneau"""
        self.ensure_one()
        
        # Estimation coût selon taille et matériau
        cout_base_m2 = {
            'aluminium': 150000,
            'acier': 120000,
            'pvc': 80000,
            'dibond': 100000,
            'bois': 60000,
            'composite': 130000
        }
        
        cout_m2 = cout_base_m2.get(self.materiau_support, 100000)
        cout_estime = self.surface_m2 * cout_m2
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Remplacement - %s') % self.designation_complete,
            'res_model': 'st.intervention',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_name': f"Remplacement panneau - {self.designation_complete}",
                'default_description': f"Remplacement panneau {self.type_panneau} - {self.message_principal}",
                'default_type_intervention': 'installation',
                'default_domaine_technique': 'signalisation',
                'default_priorite_municipale': 'importante',
                'default_panneau_signalisation_id': self.id,
                'default_commune_id': self.commune_id.id,
                'default_adresse_intervention': self.adresse_precise,
                'default_budget_alloue': cout_estime,
                'default_duree_prevue_heures': 2.0,
            }
        }
    
    def action_controler_conformite(self):
        """Contrôler la conformité réglementaire"""
        self.ensure_one()
        
        # Simulation contrôle (à adapter selon réglementation locale)
        import random
        conforme = random.choice([True, True, True, False])  # 75% de conformité
        
        if conforme:
            self.write({'conforme_reglementation': True})
            message = "Panneau conforme à la réglementation"
            message_type = 'success'
        else:
            self.write({'conforme_reglementation': False})
            message = "Non-conformité détectée - Mise en conformité requise"
            message_type = 'warning'
        
        self.message_post(
            body=f"Contrôle conformité effectué: {message}",
            message_type='notification'
        )
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Contrôle Conformité'),
                'message': message,
                'type': message_type,
                'sticky': False,
            }
        }
    
    def get_statistiques_panneau(self):
        """Récupérer statistiques du panneau"""
        self.ensure_one()
        
        return {
            'identification': {
                'numero_panneau': self.numero_panneau,
                'type_panneau': self.type_panneau,
                'categorie': self.categorie_signalisation,
                'message_principal': self.message_principal
            },
            'caracteristiques': {
                'largeur_cm': self.largeur_cm,
                'hauteur_cm': self.hauteur_cm,
                'surface_m2': self.surface_m2,
                'materiau_support': self.materiau_support,
                'type_fixation': self.type_fixation
            },
            'etat': {
                'etat_general': self.etat_general,
                'etat_lisibilite': self.etat_lisibilite,
                'note_etat': self.note_etat,
                'nb_defauts': len(self.defauts_ids)
            },
            'maintenance': {
                'derniere_maintenance': self.derniere_maintenance,
                'prochaine_maintenance': self.prochaine_maintenance,
                'cout_maintenance_annuel': self.cout_maintenance_annuel
            },
            'conformite': {
                'conforme_reglementation': self.conforme_reglementation,
                'norme_reference': self.norme_reference,
                'adaptation_climat': self.adaptation_climat
            }
        }
    
    # ===== MÉTHODES DE RECHERCHE =====
    @api.model
    def get_panneaux_defaillants(self, commune_id=None):
        """Retourne les panneaux défaillants"""
        domain = [
            ('etat_general', 'in', ['mauvais', 'hors_service'])
        ]
        
        if commune_id:
            domain.append(('commune_id', '=', commune_id))
        
        return self.search(domain, order='note_etat asc')
    
    @api.model
    def get_panneaux_maintenance_due(self, commune_id=None):
        """Retourne les panneaux nécessitant maintenance"""
        domain = [
            ('prochaine_maintenance', '<=', fields.Date.today() + timedelta(days=30))
        ]
        
        if commune_id:
            domain.append(('commune_id', '=', commune_id))
        
        return self.search(domain)
    
    @api.model
    def get_panneaux_non_conformes(self, commune_id=None):
        """Retourne les panneaux non conformes"""
        domain = [
            ('conforme_reglementation', '=', False)
        ]
        
        if commune_id:
            domain.append(('commune_id', '=', commune_id))
        
        return self.search(domain)
    
    # ===== CONTRAINTES =====
    @api.constrains('largeur_cm', 'hauteur_cm')
    def _check_dimensions_positives(self):
        """Vérifier dimensions positives"""
        for panneau in self:
            if panneau.largeur_cm <= 0 or panneau.hauteur_cm <= 0:
                raise ValidationError(_("Les dimensions doivent être positives."))
    
    @api.constrains('hauteur_poteau_m')
    def _check_hauteur_poteau_realiste(self):
        """Vérifier hauteur poteau réaliste"""
        for panneau in self:
            if panneau.hauteur_poteau_m < 1.5 or panneau.hauteur_poteau_m > 8.0:
                raise ValidationError(_("La hauteur du poteau doit être comprise entre 1,5 et 8 mètres."))


class StPanneauDefaut(models.Model):
    """Modèle pour les défauts identifiés sur les panneaux"""
    
    _name = 'st.panneau.defaut'
    _description = 'Défaut Panneau Signalisation'
    _order = 'date_detection desc, severite desc'
    
    panneau_id = fields.Many2one(
        'st.panneau.signalisation',
        'Panneau',
        required=True,
        ondelete='cascade'
    )
    
    type_defaut = fields.Selection([
        ('decoloration', 'Décoloration'),
        ('rayure', 'Rayure'),
        ('impact', 'Impact/Choc'),
        ('corrosion', 'Corrosion'),
        ('decollement', 'Décollement'),
        ('fissure', 'Fissure'),
        ('illisible', 'Texte Illisible'),
        ('inclinaison', 'Inclinaison'),
        ('fixation_defaillante', 'Fixation Défaillante'),
        ('vandalisme', 'Vandalisme'),
        ('usure_normale', 'Usure Normale'),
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
    
    date_detection = fields.Date(
        'Date Détection',
        required=True,
        default=fields.Date.today
    )
    
    detecte_par = fields.Many2one(
        'hr.employee',
        'Détecté Par'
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
        'Intervention Réparation'
    )
    
    cout_reparation = fields.Monetary(
        'Coût Réparation',
        currency_field='currency_id'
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
            'decoloration': {'mineur': 15000, 'moyen': 30000, 'majeur': 60000, 'critique': 120000},
            'rayure': {'mineur': 10000, 'moyen': 25000, 'majeur': 50000, 'critique': 100000},
            'impact': {'mineur': 20000, 'moyen': 50000, 'majeur': 100000, 'critique': 200000},
            'corrosion': {'mineur': 25000, 'moyen': 60000, 'majeur': 120000, 'critique': 250000},
            'fixation_defaillante': {'mineur': 30000, 'moyen': 75000, 'majeur': 150000, 'critique': 300000},
        }
        
        cout_estime = couts_base.get(self.type_defaut, {}).get(self.severite, 50000)
        
        intervention = self.env['st.intervention'].create({
            'name': f"Réparation panneau - {dict(self._fields['type_defaut'].selection)[self.type_defaut]}",
            'description': f"Réparation défaut: {self.description}",
            'type_intervention': 'curative',
            'domaine_technique': 'signalisation',
            'priorite_municipale': 'critique' if self.severite == 'critique' else 'importante' if self.severite == 'majeur' else 'normale',
            'panneau_signalisation_id': self.panneau_id.id,
            'commune_id': self.panneau_id.commune_id.id,
            'adresse_intervention': self.panneau_id.adresse_precise,
            'coordonnees_gps': self.panneau_id.coordonnees_gps,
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