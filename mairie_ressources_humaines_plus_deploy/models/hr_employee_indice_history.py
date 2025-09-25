# -*- coding: utf-8 -*-

from odoo import models, fields

class HrEmployeeIndiceHistory(models.Model):
    """Historique des indices de rémunération"""
    
    _name = 'hr.employee.indice.history'
    _description = 'Historique Indices Rémunération'
    _order = 'date_changement desc'
    
    employee_id = fields.Many2one(
        'hr.employee', 
        string='Employé',
        required=True, 
        ondelete='cascade'
    )
    
    date_changement = fields.Date(
        'Date Changement', 
        required=True,
        default=fields.Date.today
    )
    
    ancien_indice = fields.Integer('Ancien Indice')
    nouvel_indice = fields.Integer('Nouvel Indice')
    
    motif_changement = fields.Selection([
        ('avancement', 'Avancement Échelon'),
        ('promotion', 'Promotion Grade'),
        ('revision_grille', 'Révision Grille'),
        ('regularisation', 'Régularisation'),
        ('correction', 'Correction'),
    ], string='Motif', required=True)
    
    numero_decision = fields.Char('Numéro Décision')
    
    notes = fields.Text('Notes et observations')