# -*- coding: utf-8 -*-

from odoo import models, fields, api, _


class ResPartner(models.Model):
    """Extension du modèle res.partner pour l'intégration fiscale"""
    
    _inherit = 'res.partner'
    
    # Informations fiscales
    is_contribuable = fields.Boolean(
        string='Est Contribuable',
        default=False,
        help="Indique si ce contact est un contribuable fiscal"
    )
    
    contribuable_id = fields.One2many(
        'fiscalite.contribuable',
        'partner_id',
        string='Fiche Contribuable',
        help="Fiche de contribuable associée"
    )
    
    # Résumé fiscal
    total_taxes_dues = fields.Float(
        string='Total Taxes Dues (FCFA)',
        compute='_compute_fiscal_summary',
        help="Montant total des taxes dues"
    )
    
    total_taxes_payees = fields.Float(
        string='Total Taxes Payées (FCFA)',
        compute='_compute_fiscal_summary',
        help="Montant total des taxes payées"
    )
    
    solde_fiscal = fields.Float(
        string='Solde Fiscal (FCFA)',
        compute='_compute_fiscal_summary',
        help="Solde fiscal (positif = dû, négatif = crédit)"
    )
    
    nb_avis_en_cours = fields.Integer(
        string='Avis en Cours',
        compute='_compute_fiscal_summary',
        help="Nombre d'avis d'imposition en cours"
    )
    
    nb_avis_en_retard = fields.Integer(
        string='Avis en Retard',
        compute='_compute_fiscal_summary',
        help="Nombre d'avis en retard de paiement"
    )
    
    # Statut fiscal
    statut_fiscal_global = fields.Selection([
        ('a_jour', 'À Jour'),
        ('retard_leger', 'Retard Léger'),
        ('retard_important', 'Retard Important'),
        ('contentieux', 'Contentieux'),
        ('exonere', 'Exonéré')
    ], string='Statut Fiscal Global', compute='_compute_statut_fiscal',
       help="Statut fiscal global du contact")
    
    # Dernière activité fiscale
    derniere_activite_fiscale = fields.Date(
        string='Dernière Activité Fiscale',
        compute='_compute_fiscal_summary',
        help="Date de la dernière activité fiscale"
    )
    
    @api.depends('contribuable_id', 'contribuable_id.total_du', 'contribuable_id.total_paye', 
                 'contribuable_id.avis_imposition_ids')
    def _compute_fiscal_summary(self):
        """Calcule le résumé fiscal du contact"""
        for record in self:
            if record.contribuable_id:
                contribuable = record.contribuable_id[0]  # Premier contribuable
                
                record.total_taxes_dues = contribuable.total_du
                record.total_taxes_payees = contribuable.total_paye
                record.solde_fiscal = contribuable.solde
                
                # Compter les avis en cours et en retard
                avis_en_cours = contribuable.avis_imposition_ids.filtered(
                    lambda a: a.state in ['emis', 'impaye'] and a.solde_du > 0
                )
                record.nb_avis_en_cours = len(avis_en_cours)
                
                avis_en_retard = avis_en_cours.filtered(lambda a: a.est_en_retard)
                record.nb_avis_en_retard = len(avis_en_retard)
                
                # Dernière activité
                if contribuable.derniere_activite:
                    record.derniere_activite_fiscale = contribuable.derniere_activite
                else:
                    record.derniere_activite_fiscale = False
            else:
                record.total_taxes_dues = 0.0
                record.total_taxes_payees = 0.0
                record.solde_fiscal = 0.0
                record.nb_avis_en_cours = 0
                record.nb_avis_en_retard = 0
                record.derniere_activite_fiscale = False
    
    @api.depends('solde_fiscal', 'nb_avis_en_retard', 'contribuable_id')
    def _compute_statut_fiscal(self):
        """Calcule le statut fiscal global"""
        for record in self:
            if not record.contribuable_id:
                record.statut_fiscal_global = False
            elif record.contribuable_id[0].categorie_contribuable == 'exonere':
                record.statut_fiscal_global = 'exonere'
            elif record.solde_fiscal <= 0:
                record.statut_fiscal_global = 'a_jour'
            elif record.nb_avis_en_retard == 0:
                record.statut_fiscal_global = 'retard_leger'
            elif record.nb_avis_en_retard <= 2:
                record.statut_fiscal_global = 'retard_important'
            else:
                record.statut_fiscal_global = 'contentieux'
    
    def action_creer_contribuable(self):
        """Action pour créer une fiche contribuable"""
        self.ensure_one()
        
        if self.contribuable_id:
            raise ValidationError(_("Ce contact a déjà une fiche contribuable."))
        
        contribuable = self.env['fiscalite.contribuable'].create({
            'partner_id': self.id,
            'categorie_contribuable': 'particulier',
        })
        
        self.is_contribuable = True
        
        return {
            'name': _('Fiche Contribuable'),
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.contribuable',
            'res_id': contribuable.id,
            'view_mode': 'form',
            'target': 'current',
        }
    
    def action_voir_contribuable(self):
        """Action pour voir la fiche contribuable"""
        self.ensure_one()
        
        if not self.contribuable_id:
            return self.action_creer_contribuable()
        
        return {
            'name': _('Fiche Contribuable'),
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.contribuable',
            'res_id': self.contribuable_id[0].id,
            'view_mode': 'form',
            'target': 'current',
        }
    
    def action_voir_avis_imposition(self):
        """Action pour voir les avis d'imposition"""
        self.ensure_one()
        
        if not self.contribuable_id:
            return {'type': 'ir.actions.act_window_close'}
        
        return {
            'name': _('Avis d\'Imposition - %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.avis.imposition',
            'view_mode': 'tree,form,kanban',
            'domain': [('contribuable_id', '=', self.contribuable_id[0].id)],
            'context': {'default_contribuable_id': self.contribuable_id[0].id},
        }
    
    def action_voir_paiements(self):
        """Action pour voir les paiements"""
        self.ensure_one()
        
        if not self.contribuable_id:
            return {'type': 'ir.actions.act_window_close'}
        
        return {
            'name': _('Paiements - %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.paiement',
            'view_mode': 'tree,form',
            'domain': [('contribuable_id', '=', self.contribuable_id[0].id)],
            'context': {'default_contribuable_id': self.contribuable_id[0].id},
        }