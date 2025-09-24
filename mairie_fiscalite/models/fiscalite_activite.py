# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class FiscaliteActivite(models.Model):
    """Modèle pour la gestion des activités professionnelles"""
    
    _name = 'fiscalite.activite'
    _description = 'Activité Professionnelle'
    _order = 'numero_activite, name'
    _rec_name = 'display_name'
    
    # Identification
    name = fields.Char(
        string='Nom de l\'Activité',
        required=True,
        help="Nom ou description de l'activité"
    )
    
    numero_activite = fields.Char(
        string='Numéro d\'Activité',
        required=True,
        copy=False,
        help="Numéro unique de l'activité"
    )
    
    display_name = fields.Char(
        string='Nom Complet',
        compute='_compute_display_name',
        store=True
    )
    
    # Relations
    contribuable_id = fields.Many2one(
        'fiscalite.contribuable',
        string='Contribuable',
        required=True,
        ondelete='cascade',
        help="Contribuable exerçant cette activité"
    )
    
    # Classification de l'activité
    type_activite = fields.Selection([
        ('commerce', 'Commerce'),
        ('artisanat', 'Artisanat'),
        ('industrie', 'Industrie'),
        ('service', 'Service'),
        ('liberal', 'Profession Libérale'),
        ('agriculture', 'Agriculture'),
        ('transport', 'Transport'),
        ('restauration', 'Restauration'),
        ('autre', 'Autre')
    ], string='Type d\'Activité', required=True,
       help="Type d'activité professionnelle")
    
    secteur_activite = fields.Selection([
        ('primaire', 'Secteur Primaire'),
        ('secondaire', 'Secteur Secondaire'),
        ('tertiaire', 'Secteur Tertiaire')
    ], string='Secteur d\'Activité', required=True,
       help="Secteur économique de l'activité")
    
    code_activite = fields.Char(
        string='Code d\'Activité',
        help="Code officiel de l'activité (NAEMA, etc.)"
    )
    
    # Localisation
    adresse_activite = fields.Text(
        string='Adresse de l\'Activité',
        required=True,
        help="Adresse où s'exerce l'activité"
    )
    
    zone_id = fields.Many2one(
        'fiscalite.zone',
        string='Zone Fiscale',
        required=True,
        help="Zone fiscale où s'exerce l'activité"
    )
    
    # Caractéristiques de l'activité
    date_debut = fields.Date(
        string='Date de Début',
        required=True,
        help="Date de début de l'activité"
    )
    
    date_fin = fields.Date(
        string='Date de Fin',
        help="Date de fin de l'activité (si applicable)"
    )
    
    surface_locale = fields.Float(
        string='Surface du Local (m²)',
        help="Surface du local où s'exerce l'activité"
    )
    
    nombre_employes = fields.Integer(
        string='Nombre d\'Employés',
        default=1,
        help="Nombre d'employés de l'activité"
    )
    
    # Données financières
    chiffre_affaires = fields.Float(
        string='Chiffre d\'Affaires Annuel (FCFA)',
        help="Chiffre d'affaires annuel déclaré"
    )
    
    benefice_annuel = fields.Float(
        string='Bénéfice Annuel (FCFA)',
        help="Bénéfice annuel déclaré"
    )
    
    capital_social = fields.Float(
        string='Capital Social (FCFA)',
        help="Capital social de l'entreprise"
    )
    
    # Régime fiscal
    regime_fiscal = fields.Selection([
        ('reel', 'Régime Réel'),
        ('simplifie', 'Régime Simplifié'),
        ('forfaitaire', 'Régime Forfaitaire'),
        ('micro', 'Micro-Entreprise')
    ], string='Régime Fiscal', default='simplifie',
       help="Régime fiscal de l'activité")
    
    # Licences et autorisations
    numero_patente = fields.Char(
        string='Numéro de Patente',
        help="Numéro de patente"
    )
    
    numero_licence = fields.Char(
        string='Numéro de Licence',
        help="Numéro de licence d'exploitation"
    )
    
    numero_rccm = fields.Char(
        string='Numéro RCCM',
        help="Numéro du Registre du Commerce et du Crédit Mobilier"
    )
    
    numero_ninea = fields.Char(
        string='Numéro NINEA',
        help="Numéro d'Identification Nationale des Entreprises et Associations"
    )
    
    # Statut
    active = fields.Boolean(
        string='Active',
        default=True,
        help="Décocher pour archiver l'activité"
    )
    
    statut_activite = fields.Selection([
        ('en_cours', 'En Cours'),
        ('suspendue', 'Suspendue'),
        ('arretee', 'Arrêtée'),
        ('transferee', 'Transférée')
    ], string='Statut de l\'Activité', default='en_cours',
       help="Statut actuel de l'activité")
    
    # Champs calculés
    duree_activite = fields.Integer(
        string='Durée d\'Activité (jours)',
        compute='_compute_duree_activite',
        help="Durée de l'activité en jours"
    )
    
    coefficient_zone = fields.Float(
        string='Coefficient de Zone',
        related='zone_id.coefficient_commercial',
        help="Coefficient multiplicateur de la zone"
    )
    
    # Contraintes
    _sql_constraints = [
        ('numero_activite_unique', 'UNIQUE(numero_activite)', 
         'Le numéro d\'activité doit être unique !'),
        ('date_coherence', 'CHECK(date_fin IS NULL OR date_fin >= date_debut)', 
         'La date de fin doit être postérieure à la date de début !'),
        ('surface_positive', 'CHECK(surface_locale >= 0)', 
         'La surface du local doit être positive !'),
        ('employes_positif', 'CHECK(nombre_employes >= 0)', 
         'Le nombre d\'employés doit être positif !'),
        ('montants_positifs', 'CHECK(chiffre_affaires >= 0 AND benefice_annuel >= 0 AND capital_social >= 0)', 
         'Les montants financiers doivent être positifs !'),
    ]
    
    @api.model
    def create(self, vals):
        """Génère automatiquement le numéro d'activité à la création"""
        if not vals.get('numero_activite'):
            vals['numero_activite'] = self.env['ir.sequence'].next_by_code('fiscalite.activite')
        return super().create(vals)
    
    @api.depends('name', 'numero_activite', 'type_activite')
    def _compute_display_name(self):
        """Calcule le nom d'affichage complet"""
        for record in self:
            parts = []
            if record.numero_activite:
                parts.append(f"[{record.numero_activite}]")
            if record.name:
                parts.append(record.name)
            if record.type_activite:
                parts.append(f"({dict(record._fields['type_activite'].selection)[record.type_activite]})")
            
            record.display_name = ' '.join(parts) if parts else ''
    
    @api.depends('date_debut', 'date_fin')
    def _compute_duree_activite(self):
        """Calcule la durée de l'activité"""
        for record in self:
            if record.date_debut:
                date_fin = record.date_fin or fields.Date.today()
                delta = date_fin - record.date_debut
                record.duree_activite = delta.days
            else:
                record.duree_activite = 0
    
    def types_taxes_applicables(self):
        """
        Retourne les types de taxes applicables à cette activité
        
        Returns:
            recordset: Types de taxes applicables
        """
        self.ensure_one()
        
        domain = [
            ('active', '=', True),
            ('categorie', '=', 'professionnelle')
        ]
        
        # Ajouter des critères spécifiques selon le type d'activité
        if self.type_activite == 'commerce':
            # Taxes spécifiques au commerce
            pass
        elif self.type_activite == 'industrie':
            # Taxes spécifiques à l'industrie
            pass
        
        return self.env['fiscalite.type.taxe'].search(domain)
    
    def calculer_taxes_annuelles(self, annee=None):
        """
        Calcule les taxes annuelles pour cette activité
        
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
                base_calcul=self.chiffre_affaires,
                surface=self.surface_locale
            )
            
            # Appliquer le coefficient de zone
            if self.coefficient_zone and self.coefficient_zone != 1.0:
                montant *= self.coefficient_zone
            
            taxes[type_taxe.id] = {
                'type_taxe': type_taxe,
                'montant': montant,
                'base_calcul': self.chiffre_affaires,
                'coefficient_zone': self.coefficient_zone
            }
        
        return taxes
    
    def action_suspendre(self):
        """Suspend l'activité"""
        for record in self:
            record.statut_activite = 'suspendue'
    
    def action_reprendre(self):
        """Reprend l'activité"""
        for record in self:
            record.statut_activite = 'en_cours'
    
    def action_arreter(self):
        """Arrête l'activité"""
        for record in self:
            record.statut_activite = 'arretee'
            record.date_fin = fields.Date.today()
    
    def action_calculer_taxes(self):
        """Action pour calculer les taxes de l'activité"""
        self.ensure_one()
        taxes = self.calculer_taxes_annuelles()
        
        return {
            'name': _('Calcul des Taxes - %s') % self.display_name,
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.calcul.taxes.wizard',
            'view_mode': 'form',
            'context': {
                'default_activite_id': self.id,
                'taxes_calculees': taxes
            },
            'target': 'new',
        }