# -*- coding: utf-8 -*-

from odoo import models, fields

class HrLeaveTypeInherit(models.Model):
    """Extension des types de congés pour la fonction publique"""
    
    _inherit = 'hr.leave.type'
    
    # Spécificités fonction publique
    is_fonction_publique = fields.Boolean(
        string='Spécifique Fonction Publique',
        help="Type de congé spécifique à la fonction publique sénégalaise",
        default=False
    )
    
    duree_legale_jours = fields.Integer(
        string='Durée légale (jours)',
        help="Durée légale selon la réglementation sénégalaise"
    )
    
    frequence_attribution = fields.Selection([
        ('annuelle', 'Annuelle'),
        ('unique', 'Une fois dans la carrière'),
        ('selon_anciennete', 'Selon ancienneté'),
        ('selon_situation', 'Selon situation'),
    ], string='Fréquence d\'attribution')
    
    conditions_attribution = fields.Text(
        string='Conditions d\'attribution',
        help="Conditions spécifiques pour bénéficier de ce type de congé"
    )
    
    pieces_justificatives = fields.Text(
        string='Pièces justificatives requises',
        help="Liste des documents à fournir"
    )
    
    anciennete_requise_annees = fields.Integer(
        string='Ancienneté requise (années)',
        help="Nombre d'années d'ancienneté requises"
    )