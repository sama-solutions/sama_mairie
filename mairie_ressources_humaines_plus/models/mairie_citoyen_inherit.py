# -*- coding: utf-8 -*-

from odoo import models, fields, api

class MairieCitoyenInherit(models.Model):
    """Extension du modèle citoyen pour la liaison RH"""
    
    _inherit = 'mairie.citoyen'
    
    # Lien inverse vers employé
    employee_ids = fields.One2many(
        'hr.employee',
        'citoyen_id',
        string='Employés Municipaux'
    )
    
    is_employee = fields.Boolean(
        string='Est Employé Municipal',
        compute='_compute_is_employee',
        store=True
    )
    
    employee_count = fields.Integer(
        string='Nombre d\'emplois',
        compute='_compute_employee_count'
    )
    
    @api.depends('employee_ids')
    def _compute_is_employee(self):
        """Indique si le citoyen est un employé municipal"""
        for record in self:
            record.is_employee = bool(record.employee_ids.filtered(lambda e: e.active))
    
    @api.depends('employee_ids')
    def _compute_employee_count(self):
        """Compte le nombre d'emplois actifs"""
        for record in self:
            record.employee_count = len(record.employee_ids.filtered(lambda e: e.active))
    
    def action_view_employees(self):
        """Action pour voir les employés liés"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': f'Emplois de {self.nom_complet}',
            'res_model': 'hr.employee',
            'view_mode': 'tree,form',
            'domain': [('citoyen_id', '=', self.id)],
            'context': {'default_citoyen_id': self.id},
        }