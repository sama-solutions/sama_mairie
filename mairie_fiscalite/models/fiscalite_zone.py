# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class FiscaliteZone(models.Model):
    """Modèle pour la gestion des zones fiscales géographiques"""
    
    _name = 'fiscalite.zone'
    _description = 'Zone Fiscale'
    _order = 'code, name'
    _rec_name = 'name'
    
    # Identification
    name = fields.Char(
        string='Nom de la Zone',
        required=True,
        help="Nom de la zone fiscale"
    )
    
    code = fields.Char(
        string='Code',
        required=True,
        size=10,
        help="Code unique de la zone"
    )
    
    # Description géographique
    description = fields.Text(
        string='Description',
        help="Description détaillée de la zone géographique"
    )
    
    # Localisation
    quartiers = fields.Text(
        string='Quartiers/Secteurs',
        help="Liste des quartiers ou secteurs inclus dans cette zone"
    )
    
    limites_geographiques = fields.Text(
        string='Limites Géographiques',
        help="Description des limites géographiques de la zone"
    )
    
    # Classification
    type_zone = fields.Selection([
        ('centre', 'Centre-ville'),
        ('residentiel', 'Zone Résidentielle'),
        ('commercial', 'Zone Commerciale'),
        ('industriel', 'Zone Industrielle'),
        ('rural', 'Zone Rurale'),
        ('peripherie', 'Périphérie'),
        ('autre', 'Autre')
    ], string='Type de Zone', required=True, default='autre',
       help="Classification de la zone")
    
    niveau_developpement = fields.Selection([
        ('tres_eleve', 'Très Élevé'),
        ('eleve', 'Élevé'),
        ('moyen', 'Moyen'),
        ('faible', 'Faible'),
        ('tres_faible', 'Très Faible')
    ], string='Niveau de Développement', default='moyen',
       help="Niveau de développement de la zone")
    
    # Coefficients multiplicateurs
    coefficient_foncier = fields.Float(
        string='Coefficient Foncier',
        default=1.0,
        help="Coefficient multiplicateur pour les taxes foncières"
    )
    
    coefficient_commercial = fields.Float(
        string='Coefficient Commercial',
        default=1.0,
        help="Coefficient multiplicateur pour les taxes commerciales"
    )
    
    coefficient_industriel = fields.Float(
        string='Coefficient Industriel',
        default=1.0,
        help="Coefficient multiplicateur pour les taxes industrielles"
    )
    
    # Statut
    active = fields.Boolean(
        string='Active',
        default=True,
        help="Décocher pour désactiver la zone"
    )
    
    # Relations
    bareme_ids = fields.Many2many(
        'fiscalite.bareme',
        'fiscalite_bareme_zone_rel',
        'zone_id',
        'bareme_id',
        string='Barèmes Applicables',
        help="Barèmes fiscaux applicables dans cette zone"
    )
    
    propriete_ids = fields.One2many(
        'fiscalite.propriete',
        'zone_id',
        string='Propriétés',
        help="Propriétés situées dans cette zone"
    )
    
    # Champs calculés
    nb_proprietes = fields.Integer(
        string='Nombre de Propriétés',
        compute='_compute_statistiques',
        help="Nombre de propriétés dans cette zone"
    )
    
    nb_contribuables = fields.Integer(
        string='Nombre de Contribuables',
        compute='_compute_statistiques',
        help="Nombre de contribuables dans cette zone"
    )
    
    montant_total_taxes = fields.Float(
        string='Montant Total des Taxes',
        compute='_compute_statistiques',
        help="Montant total des taxes émises pour cette zone"
    )
    
    # Contraintes
    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'Le code de la zone doit être unique !'),
        ('coefficient_positif', 'CHECK(coefficient_foncier > 0 AND coefficient_commercial > 0 AND coefficient_industriel > 0)', 
         'Les coefficients doivent être positifs !'),
    ]
    
    @api.depends('propriete_ids')
    def _compute_statistiques(self):
        """Calcule les statistiques de la zone"""
        for record in self:
            record.nb_proprietes = len(record.propriete_ids)
            
            # Compter les contribuables uniques
            contribuables = record.propriete_ids.mapped('contribuable_id')
            record.nb_contribuables = len(contribuables)
            
            # Calculer le montant total des taxes
            avis_ids = self.env['fiscalite.avis.imposition'].search([
                ('contribuable_id', 'in', contribuables.ids)
            ])
            record.montant_total_taxes = sum(avis_ids.mapped('montant_total'))
    
    def action_voir_proprietes(self):
        """Action pour voir les propriétés de cette zone"""
        self.ensure_one()
        return {
            'name': _('Propriétés - %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.propriete',
            'view_mode': 'tree,form,kanban',
            'domain': [('zone_id', '=', self.id)],
            'context': {'default_zone_id': self.id},
        }
    
    def action_voir_contribuables(self):
        """Action pour voir les contribuables de cette zone"""
        self.ensure_one()
        contribuables_ids = self.propriete_ids.mapped('contribuable_id').ids
        return {
            'name': _('Contribuables - %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.contribuable',
            'view_mode': 'tree,form,kanban',
            'domain': [('id', 'in', contribuables_ids)],
        }