# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError
import logging

_logger = logging.getLogger(__name__)

class ServicesCitoyensRequest(models.Model):
    _name = 'mairie.services_citoyens.request'
    _description = 'Demande citoyenne'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char(
        string='Référence', 
        required=True, 
        copy=False, 
        default=lambda self: self._get_next_sequence()
    )
    partner_id = fields.Many2one(
        'res.partner', 
        string='Citoyen', 
        required=True, 
        default=lambda self: self.env.user.partner_id
    )
    type_id = fields.Many2one(
        'mairie.services_citoyens.item', 
        string='Type de service', 
        required=True
    )
    # Référence optionnelle au citoyen (si le module mairie_citoyen est installé)
    citoyen_id = fields.Many2one(
        'mairie.citoyen', 
        string='Citoyen (facultatif)', 
        ondelete='set null'
    )
    description = fields.Text(string='Description')
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('submitted', 'Soumise'),
        ('in_progress', 'En cours'),
        ('done', 'Traitée'),
        ('cancel', 'Annulée'),
    ], default='draft', tracking=True, string='Statut')

    def _get_next_sequence(self):
        """Génère la prochaine séquence pour la demande"""
        try:
            return self.env['ir.sequence'].next_by_code('mairie.services_citoyens.request') or '/'
        except Exception as e:
            _logger.warning(f"Erreur lors de la génération de séquence: {e}")
            return '/'
    
    @api.model
    def create(self, vals):
        """Surcharge de create pour gérer les cas d'erreur"""
        # Vérifier si le citoyen_id est valide
        if 'citoyen_id' in vals and vals['citoyen_id']:
            try:
                # Vérifier si le modèle mairie.citoyen existe
                if 'mairie.citoyen' not in self.env:
                    _logger.warning("Module mairie.citoyen non installé, suppression de citoyen_id")
                    vals.pop('citoyen_id', None)
            except Exception as e:
                _logger.warning(f"Erreur lors de la vérification du citoyen: {e}")
                vals.pop('citoyen_id', None)
        
        return super().create(vals)

    def action_submit(self):
        """Soumettre la demande"""
        self.write({'state': 'submitted'})
        self.message_post(body="Demande soumise pour traitement")

    def action_start(self):
        """Démarrer le traitement"""
        self.write({'state': 'in_progress'})
        self.message_post(body="Traitement de la demande démarré")

    def action_done(self):
        """Marquer comme traitée"""
        self.write({'state': 'done'})
        self.message_post(body="Demande traitée avec succès")

    def action_cancel(self):
        """Annuler la demande"""
        self.write({'state': 'cancel'})
        self.message_post(body="Demande annulée")
    
    @api.constrains('partner_id', 'type_id')
    def _check_required_fields(self):
        """Vérifier les champs obligatoires"""
        for record in self:
            if not record.partner_id:
                raise ValidationError("Le citoyen est obligatoire")
            if not record.type_id:
                raise ValidationError("Le type de service est obligatoire")
