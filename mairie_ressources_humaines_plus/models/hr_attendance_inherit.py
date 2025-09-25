# -*- coding: utf-8 -*-

from odoo import models, fields

class HrAttendanceInherit(models.Model):
    """Extension du pointage pour les spécificités municipales"""
    
    _inherit = 'hr.attendance'
    
    # ========== SPÉCIFICITÉS MUNICIPALES ==========
    
    justificatif_retard = fields.Text(
        string='Justificatif de retard',
        help="Justification en cas de retard"
    )
    
    retard_justifie = fields.Boolean(
        string='Retard justifié',
        default=False,
        help="Indique si le retard est justifié"
    )
    
    type_pointage = fields.Selection([
        ('normal', 'Pointage Normal'),
        ('mission', 'Mission Extérieure'),
        ('formation', 'Formation'),
        ('conge', 'Congé'),
    ], string='Type de pointage', default='normal')
    
    lieu_mission = fields.Char(
        string='Lieu de mission',
        help="Lieu de la mission si applicable"
    )