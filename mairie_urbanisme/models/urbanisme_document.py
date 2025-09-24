# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class UrbanismeDocument(models.Model):
    """Modèle pour les documents d'urbanisme (PDU, PUD, etc.)"""
    
    _name = 'urbanisme.document'
    _description = 'Document d\'Urbanisme'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_creation desc'
    _rec_name = 'name'

    name = fields.Char(
        string='Nom du document',
        required=True,
        tracking=True,
        help="Nom du document d'urbanisme"
    )
    
    type_document = fields.Selection([
        ('pdu', 'Plan Directeur d\'Urbanisme'),
        ('pud', 'Plan d\'Urbanisme de Détail'),
        ('schema_directeur', 'Schéma Directeur'),
        ('reglement', 'Règlement d\'Urbanisme'),
        ('zonage', 'Plan de Zonage'),
    ], string='Type de document', required=True, tracking=True)
    
    version = fields.Char(
        string='Version',
        default='1.0',
        help="Version du document"
    )
    
    date_creation = fields.Date(
        string='Date de création',
        default=fields.Date.today,
        required=True
    )
    
    date_approbation = fields.Date(
        string='Date d\'approbation',
        tracking=True
    )
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('en_cours', 'En cours d\'élaboration'),
        ('consultation', 'En consultation'),
        ('approuve', 'Approuvé'),
        ('archive', 'Archivé'),
    ], string='Statut', default='draft', tracking=True)
    
    description = fields.Text(
        string='Description',
        help="Description du contenu du document"
    )
    
    fichier_id = fields.Many2one(
        'ir.attachment',
        string='Fichier',
        help="Fichier du document"
    )
    
    @api.model
    def create(self, vals):
        if not vals.get('name'):
            type_doc = vals.get('type_document', 'document')
            sequence = self.env['ir.sequence'].next_by_code('urbanisme.document') or '001'
            vals['name'] = f"{type_doc.upper()}-{sequence}"
        return super().create(vals)