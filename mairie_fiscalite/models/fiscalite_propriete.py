# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class FiscalitePropriete(models.Model):
    """Modèle pour la gestion des propriétés fiscales"""
    
    _name = 'fiscalite.propriete'
    _description = 'Propriété Fiscale'
    _order = 'numero_propriete, name'
    _rec_name = 'display_name'
    
    # Identification
    name = fields.Char(
        string='Nom de la Propriété',
        required=True,
        help="Nom ou description de la propriété"
    )
    
    numero_propriete = fields.Char(
        string='Numéro de Propriété',
        required=True,
        copy=False,
        help="Numéro unique de la propriété"
    )
    
    display_name = fields.Char(
        string='Nom Complet',
        compute='_compute_display_name',
        store=True
    )
    
    # Relations
    contribuable_id = fields.Many2one(
        'fiscalite.contribuable',
        string='Propriétaire',
        required=True,
        ondelete='cascade',
        help="Propriétaire de la propriété"
    )
    
    zone_id = fields.Many2one(
        'fiscalite.zone',
        string='Zone Fiscale',
        required=True,
        help="Zone fiscale où se situe la propriété"
    )
    
    # Localisation
    adresse = fields.Text(
        string='Adresse',
        required=True,
        help="Adresse complète de la propriété"
    )
    
    quartier = fields.Char(
        string='Quartier',
        help="Quartier où se situe la propriété"
    )
    
    # Caractéristiques physiques
    type_propriete = fields.Selection([
        ('terrain_nu', 'Terrain Nu'),
        ('maison_individuelle', 'Maison Individuelle'),
        ('appartement', 'Appartement'),
        ('immeuble', 'Immeuble'),
        ('local_commercial', 'Local Commercial'),
        ('local_industriel', 'Local Industriel'),
        ('entrepot', 'Entrepôt'),
        ('bureau', 'Bureau'),
        ('autre', 'Autre')
    ], string='Type de Propriété', required=True,
       help="Type de propriété")
    
    usage_principal = fields.Selection([
        ('habitation', 'Habitation'),
        ('commerce', 'Commerce'),
        ('industrie', 'Industrie'),
        ('bureau', 'Bureau'),
        ('stockage', 'Stockage'),
        ('agricole', 'Agricole'),
        ('mixte', 'Mixte'),
        ('vacant', 'Vacant')
    ], string='Usage Principal', required=True,
       help="Usage principal de la propriété")
    
    surface_totale = fields.Float(
        string='Surface Totale (m²)',
        required=True,
        help="Surface totale de la propriété en m²"
    )
    
    surface_batie = fields.Float(
        string='Surface Bâtie (m²)',
        help="Surface bâtie en m²"
    )
    
    surface_non_batie = fields.Float(
        string='Surface Non Bâtie (m²)',
        compute='_compute_surface_non_batie',
        store=True,
        help="Surface non bâtie calculée"
    )
    
    nombre_pieces = fields.Integer(
        string='Nombre de Pièces',
        help="Nombre de pièces principales"
    )
    
    nombre_etages = fields.Integer(
        string='Nombre d\'Étages',
        help="Nombre d'étages du bâtiment"
    )
    
    # Valeurs fiscales
    valeur_locative = fields.Float(
        string='Valeur Locative Annuelle (FCFA)',
        help="Valeur locative annuelle de la propriété"
    )
    
    valeur_venale = fields.Float(
        string='Valeur Vénale (FCFA)',
        help="Valeur vénale estimée de la propriété"
    )
    
    loyer_mensuel = fields.Float(
        string='Loyer Mensuel (FCFA)',
        help="Loyer mensuel si la propriété est louée"
    )
    
    # Dates importantes
    date_acquisition = fields.Date(
        string='Date d\'Acquisition',
        help="Date d'acquisition de la propriété"
    )
    
    date_construction = fields.Date(
        string='Date de Construction',
        help="Date de construction du bâtiment"
    )
    
    date_derniere_evaluation = fields.Date(
        string='Dernière Évaluation',
        help="Date de la dernière évaluation fiscale"
    )
    
    # Statut
    active = fields.Boolean(
        string='Active',
        default=True,
        help="Décocher pour archiver la propriété"
    )
    
    statut_occupation = fields.Selection([
        ('occupee_proprietaire', 'Occupée par le Propriétaire'),
        ('louee', 'Louée'),
        ('vacante', 'Vacante'),
        ('en_travaux', 'En Travaux'),
        ('abandonnee', 'Abandonnée')
    ], string='Statut d\'Occupation', default='occupee_proprietaire',
       help="Statut d'occupation de la propriété")
    
    # Documents et références
    titre_propriete = fields.Char(
        string='Titre de Propriété',
        help="Référence du titre de propriété"
    )
    
    numero_cadastral = fields.Char(
        string='Numéro Cadastral',
        help="Numéro de référence cadastrale"
    )
    
    permis_construire = fields.Char(
        string='Permis de Construire',
        help="Numéro du permis de construire"
    )
    
    # Équipements et commodités
    electricite = fields.Boolean(
        string='Électricité',
        default=True,
        help="Propriété raccordée à l'électricité"
    )
    
    eau_courante = fields.Boolean(
        string='Eau Courante',
        default=True,
        help="Propriété raccordée à l'eau courante"
    )
    
    assainissement = fields.Boolean(
        string='Assainissement',
        default=False,
        help="Propriété raccordée au réseau d'assainissement"
    )
    
    voie_acces = fields.Selection([
        ('bitumee', 'Route Bitumée'),
        ('laterite', 'Route en Latérite'),
        ('piste', 'Piste'),
        ('sentier', 'Sentier')
    ], string='Voie d\'Accès', default='laterite',
       help="Type de voie d'accès")
    
    # Champs calculés
    surface = fields.Float(
        string='Surface de Référence (m²)',
        compute='_compute_surface_reference',
        store=True,
        help="Surface utilisée pour les calculs fiscaux"
    )
    
    coefficient_zone = fields.Float(
        string='Coefficient de Zone',
        related='zone_id.coefficient_foncier',
        help="Coefficient multiplicateur de la zone"
    )
    
    # Contraintes
    _sql_constraints = [
        ('numero_propriete_unique', 'UNIQUE(numero_propriete)', 
         'Le numéro de propriété doit être unique !'),
        ('surface_positive', 'CHECK(surface_totale > 0)', 
         'La surface totale doit être positive !'),
        ('surface_batie_coherente', 'CHECK(surface_batie <= surface_totale)', 
         'La surface bâtie ne peut pas être supérieure à la surface totale !'),
        ('valeurs_positives', 'CHECK(valeur_locative >= 0 AND valeur_venale >= 0 AND loyer_mensuel >= 0)', 
         'Les valeurs fiscales doivent être positives !'),
    ]
    
    @api.model
    def create(self, vals):
        """Génère automatiquement le numéro de propriété à la création"""
        if not vals.get('numero_propriete'):
            vals['numero_propriete'] = self.env['ir.sequence'].next_by_code('fiscalite.propriete')
        return super().create(vals)
    
    @api.depends('name', 'numero_propriete', 'adresse')
    def _compute_display_name(self):
        """Calcule le nom d'affichage complet"""
        for record in self:
            parts = []
            if record.numero_propriete:
                parts.append(f"[{record.numero_propriete}]")
            if record.name:
                parts.append(record.name)
            if record.adresse:
                parts.append(f"({record.adresse[:50]}...)" if len(record.adresse) > 50 else f"({record.adresse})")
            
            record.display_name = ' '.join(parts) if parts else ''
    
    @api.depends('surface_totale', 'surface_batie')
    def _compute_surface_non_batie(self):
        """Calcule la surface non bâtie"""
        for record in self:
            record.surface_non_batie = record.surface_totale - (record.surface_batie or 0)
    
    @api.depends('type_propriete', 'surface_totale', 'surface_batie')
    def _compute_surface_reference(self):
        """Calcule la surface de référence pour les calculs fiscaux"""
        for record in self:
            if record.type_propriete == 'terrain_nu':
                record.surface = record.surface_totale
            else:
                record.surface = record.surface_batie or record.surface_totale
    
    @api.onchange('loyer_mensuel')
    def _onchange_loyer_mensuel(self):
        """Calcule automatiquement la valeur locative à partir du loyer"""
        if self.loyer_mensuel:
            self.valeur_locative = self.loyer_mensuel * 12
    
    @api.onchange('valeur_locative')
    def _onchange_valeur_locative(self):
        """Calcule automatiquement le loyer à partir de la valeur locative"""
        if self.valeur_locative and not self.loyer_mensuel:
            self.loyer_mensuel = self.valeur_locative / 12
    
    def types_taxes_applicables(self):
        """
        Retourne les types de taxes applicables à cette propriété
        
        Returns:
            recordset: Types de taxes applicables
        """
        self.ensure_one()
        
        domain = [('active', '=', True)]
        
        if self.type_propriete == 'terrain_nu':
            domain.append(('categorie', '=', 'fonciere'))
            # Ajouter d'autres critères spécifiques aux terrains nus
        else:
            domain.append(('categorie', '=', 'fonciere'))
            # Ajouter d'autres critères spécifiques aux propriétés bâties
        
        return self.env['fiscalite.type.taxe'].search(domain)
    
    def calculer_taxes_annuelles(self, annee=None):
        """
        Calcule les taxes annuelles pour cette propriété
        
        Args:
            annee (int): Année de calcul
            
        Returns:
            dict: Dictionnaire des taxes calculées
        """
        self.ensure_one()
        
        if not annee:
            annee = fields.Date.today().year
        
        taxes = {}
        types_taxes = self.types_taxes_applicables()
        
        for type_taxe in types_taxes:
            montant = type_taxe.calculer_montant(
                surface=self.surface,
                valeur_locative=self.valeur_locative,
                zone_id=self.zone_id.id
            )
            
            # Appliquer le coefficient de zone
            if self.coefficient_zone and self.coefficient_zone != 1.0:
                montant *= self.coefficient_zone
            
            taxes[type_taxe.id] = {
                'type_taxe': type_taxe,
                'montant': montant,
                'base_calcul': self.surface,
                'coefficient_zone': self.coefficient_zone
            }
        
        return taxes
    
    def action_evaluer_propriete(self):
        """Action pour évaluer la propriété"""
        self.ensure_one()
        return {
            'name': _('Évaluation de Propriété'),
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.evaluation.wizard',
            'view_mode': 'form',
            'context': {'default_propriete_id': self.id},
            'target': 'new',
        }
    
    def action_calculer_taxes(self):
        """Action pour calculer les taxes de la propriété"""
        self.ensure_one()
        taxes = self.calculer_taxes_annuelles()
        
        # Créer une vue temporaire pour afficher les résultats
        return {
            'name': _('Calcul des Taxes - %s') % self.display_name,
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.calcul.taxes.wizard',
            'view_mode': 'form',
            'context': {
                'default_propriete_id': self.id,
                'taxes_calculees': taxes
            },
            'target': 'new',
        }