# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta


class FiscaliteAvisImposition(models.Model):
    """Modèle pour la gestion des avis d'imposition"""
    
    _name = 'fiscalite.avis.imposition'
    _description = 'Avis d\'Imposition'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_emission desc, name'
    _rec_name = 'name'
    
    # Identification
    name = fields.Char(
        string='Numéro',
        required=True,
        copy=False,
        default=lambda self: _('Nouveau'),
        help="Numéro unique de l'avis d'imposition"
    )
    
    # Relations principales
    contribuable_id = fields.Many2one(
        'fiscalite.contribuable',
        string='Contribuable',
        required=True,
        tracking=True,
        help="Contribuable concerné par cet avis"
    )
    
    type_taxe_id = fields.Many2one(
        'fiscalite.type.taxe',
        string='Type de Taxe',
        required=True,
        tracking=True,
        help="Type de taxe concerné"
    )
    
    # Intégration avec le module urbanisme
    dossier_urbanisme_id = fields.Many2one(
        'urbanisme.dossier',
        string='Dossier Urbanisme',
        help="Dossier d'urbanisme associé (si applicable)"
    )
    
    # Dates importantes
    date_emission = fields.Date(
        string='Date d\'Émission',
        required=True,
        default=fields.Date.today,
        tracking=True,
        help="Date d'émission de l'avis"
    )
    
    date_echeance = fields.Date(
        string='Date d\'Échéance',
        required=True,
        tracking=True,
        help="Date limite de paiement"
    )
    
    date_limite_majoration = fields.Date(
        string='Date Limite avant Majoration',
        compute='_compute_dates_limites',
        store=True,
        help="Date limite avant application des majorations"
    )
    
    # Montants
    montant_principal = fields.Float(
        string='Montant Principal (FCFA)',
        required=True,
        tracking=True,
        help="Montant principal de la taxe"
    )
    
    montant_majoration = fields.Float(
        string='Majorations (FCFA)',
        compute='_compute_majorations',
        store=True,
        tracking=True,
        help="Montant des majorations de retard"
    )
    
    montant_exoneration = fields.Float(
        string='Montant Exonéré (FCFA)',
        compute='_compute_exonerations',
        store=True,
        help="Montant exonéré"
    )
    
    montant_total = fields.Float(
        string='Montant Total (FCFA)',
        compute='_compute_montant_total',
        store=True,
        tracking=True,
        help="Montant total à payer"
    )
    
    # Paiements
    paiement_ids = fields.One2many(
        'fiscalite.paiement',
        'avis_imposition_id',
        string='Paiements',
        help="Paiements effectués pour cet avis"
    )
    
    montant_paye = fields.Float(
        string='Montant Payé (FCFA)',
        compute='_compute_paiements',
        store=True,
        help="Montant total payé"
    )
    
    solde_du = fields.Float(
        string='Solde Dû (FCFA)',
        compute='_compute_paiements',
        store=True,
        tracking=True,
        help="Solde restant à payer"
    )
    
    # Détails de calcul
    base_calcul = fields.Float(
        string='Base de Calcul',
        help="Base utilisée pour le calcul de la taxe"
    )
    
    surface_taxable = fields.Float(
        string='Surface Taxable (m²)',
        help="Surface utilisée pour le calcul"
    )
    
    taux_applique = fields.Float(
        string='Taux Appliqué (%)',
        help="Taux utilisé pour le calcul"
    )
    
    coefficient_zone = fields.Float(
        string='Coefficient de Zone',
        default=1.0,
        help="Coefficient multiplicateur de la zone"
    )
    
    # Workflow et statut
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('emis', 'Émis'),
        ('paye', 'Payé'),
        ('impaye', 'Impayé'),
        ('contentieux', 'Contentieux'),
        ('annule', 'Annulé')
    ], string='État', default='brouillon', tracking=True,
       help="État de l'avis d'imposition")
    
    # Informations de suivi
    date_creation = fields.Datetime(
        string='Date de Création',
        default=fields.Datetime.now,
        readonly=True
    )
    
    user_creation_id = fields.Many2one(
        'res.users',
        string='Créé par',
        default=lambda self: self.env.user,
        readonly=True
    )
    
    date_emission_effective = fields.Datetime(
        string='Date d\'Émission Effective',
        readonly=True,
        tracking=True
    )
    
    user_emission_id = fields.Many2one(
        'res.users',
        string='Émis par',
        readonly=True
    )
    
    # Relances
    relance_ids = fields.One2many(
        'fiscalite.relance',
        'avis_imposition_id',
        string='Relances',
        help="Relances envoyées pour cet avis"
    )
    
    nb_relances = fields.Integer(
        string='Nombre de Relances',
        compute='_compute_relances',
        help="Nombre de relances envoyées"
    )
    
    derniere_relance = fields.Date(
        string='Dernière Relance',
        compute='_compute_relances',
        help="Date de la dernière relance"
    )
    
    # Champs calculés
    jours_retard = fields.Integer(
        string='Jours de Retard',
        compute='_compute_retard',
        help="Nombre de jours de retard"
    )
    
    est_en_retard = fields.Boolean(
        string='En Retard',
        compute='_compute_retard',
        help="Indique si l'avis est en retard"
    )
    
    annee_fiscale = fields.Integer(
        string='Année Fiscale',
        compute='_compute_annee_fiscale',
        store=True,
        help="Année fiscale de l'avis"
    )
    
    # Notes et commentaires
    notes = fields.Text(
        string='Notes',
        help="Notes et commentaires sur l'avis"
    )
    
    motif_annulation = fields.Text(
        string='Motif d\'Annulation',
        help="Motif de l'annulation de l'avis"
    )
    
    # Contraintes
    _sql_constraints = [
        ('name_unique', 'UNIQUE(name)', 'Le numéro d\'avis doit être unique !'),
        ('montant_principal_positif', 'CHECK(montant_principal >= 0)', 
         'Le montant principal doit être positif !'),
        ('date_echeance_coherente', 'CHECK(date_echeance >= date_emission)', 
         'La date d\'échéance doit être postérieure à la date d\'émission !'),
    ]
    
    @api.model
    def create(self, vals):
        """Génère automatiquement le numéro d'avis à la création"""
        if vals.get('name', _('Nouveau')) == _('Nouveau'):
            vals['name'] = self.env['ir.sequence'].next_by_code('fiscalite.avis.imposition')
        
        # Calculer la date d'échéance si non fournie
        if not vals.get('date_echeance') and vals.get('type_taxe_id'):
            type_taxe = self.env['fiscalite.type.taxe'].browse(vals['type_taxe_id'])
            date_emission = fields.Date.from_string(vals.get('date_emission', fields.Date.today()))
            vals['date_echeance'] = date_emission + timedelta(days=type_taxe.jour_echeance)
        
        return super().create(vals)
    
    @api.depends('date_emission')
    def _compute_annee_fiscale(self):
        """Calcule l'année fiscale"""
        for record in self:
            if record.date_emission:
                record.annee_fiscale = record.date_emission.year
            else:
                record.annee_fiscale = 0
    
    @api.depends('type_taxe_id', 'date_echeance')
    def _compute_dates_limites(self):
        """Calcule les dates limites pour les majorations"""
        for record in self:
            if record.date_echeance and record.type_taxe_id:
                record.date_limite_majoration = record.date_echeance + timedelta(
                    days=record.type_taxe_id.delai_majoration_1
                )
            else:
                record.date_limite_majoration = False
    
    @api.depends('montant_principal', 'jours_retard', 'type_taxe_id')
    def _compute_majorations(self):
        """Calcule les majorations de retard"""
        for record in self:
            if record.state in ['emis', 'impaye', 'contentieux'] and record.type_taxe_id:
                record.montant_majoration = record.type_taxe_id.calculer_majoration(
                    record.montant_principal, 
                    record.jours_retard
                )
            else:
                record.montant_majoration = 0.0
    
    @api.depends('contribuable_id', 'type_taxe_id', 'montant_principal')
    def _compute_exonerations(self):
        """Calcule les montants exonérés"""
        for record in self:
            montant_exonere = 0.0
            
            if record.contribuable_id and record.type_taxe_id:
                # Rechercher les exonérations applicables
                exonerations = record.contribuable_id.exoneration_ids.filtered(
                    lambda e: e.est_valide and (
                        e.toutes_taxes or record.type_taxe_id.id in e.taxes_concernees.ids
                    )
                )
                
                for exoneration in exonerations:
                    montant_exonere += exoneration.calculer_montant_exonere(
                        record.montant_principal, 
                        record.type_taxe_id.id
                    )
            
            record.montant_exoneration = montant_exonere
    
    @api.depends('montant_principal', 'montant_majoration', 'montant_exoneration')
    def _compute_montant_total(self):
        """Calcule le montant total à payer"""
        for record in self:
            record.montant_total = (
                record.montant_principal + 
                record.montant_majoration - 
                record.montant_exoneration
            )
    
    @api.depends('paiement_ids', 'paiement_ids.montant', 'paiement_ids.state')
    def _compute_paiements(self):
        """Calcule les montants payés et le solde"""
        for record in self:
            paiements_valides = record.paiement_ids.filtered(
                lambda p: p.state in ['valide', 'rapproche']
            )
            record.montant_paye = sum(paiements_valides.mapped('montant'))
            record.solde_du = record.montant_total - record.montant_paye
    
    @api.depends('date_echeance', 'state')
    def _compute_retard(self):
        """Calcule le retard de paiement"""
        today = fields.Date.today()
        for record in self:
            if record.date_echeance and record.state in ['emis', 'impaye', 'contentieux']:
                if today > record.date_echeance:
                    delta = today - record.date_echeance
                    record.jours_retard = delta.days
                    record.est_en_retard = True
                else:
                    record.jours_retard = 0
                    record.est_en_retard = False
            else:
                record.jours_retard = 0
                record.est_en_retard = False
    
    @api.depends('relance_ids')
    def _compute_relances(self):
        """Calcule les statistiques de relances"""
        for record in self:
            record.nb_relances = len(record.relance_ids)
            if record.relance_ids:
                record.derniere_relance = max(record.relance_ids.mapped('date_relance'))
            else:
                record.derniere_relance = False
    
    def action_emettre(self):
        """Émet l'avis d'imposition"""
        for record in self:
            if record.state != 'brouillon':
                raise UserError(_("Seuls les avis en brouillon peuvent être émis."))
            
            record.write({
                'state': 'emis',
                'date_emission_effective': fields.Datetime.now(),
                'user_emission_id': self.env.user.id
            })
            
            # Envoyer une notification au contribuable
            record._envoyer_notification_emission()
            
            # Créer une activité de suivi
            record.activity_schedule(
                'fiscalite.mail_activity_avis_emis',
                date_deadline=record.date_echeance,
                summary=_('Suivi du paiement de l\'avis %s') % record.name,
                user_id=record.user_emission_id.id
            )
    
    def action_marquer_paye(self):
        """Marque l'avis comme payé"""
        for record in self:
            if record.solde_du <= 0:
                record.state = 'paye'
                # Marquer les activités comme terminées
                record.activity_ids.action_done()
    
    def action_marquer_impaye(self):
        """Marque l'avis comme impayé"""
        for record in self:
            if record.est_en_retard and record.solde_du > 0:
                record.state = 'impaye'
    
    def action_contentieux(self):
        """Passe l'avis en contentieux"""
        for record in self:
            if record.state == 'impaye':
                record.state = 'contentieux'
                
                # Créer une activité pour le contentieux
                record.activity_schedule(
                    'fiscalite.mail_activity_contentieux',
                    summary=_('Procédure de contentieux pour l\'avis %s') % record.name,
                    user_id=self.env.user.id
                )
    
    def action_annuler(self):
        """Annule l'avis d'imposition"""
        for record in self:
            if record.state in ['paye', 'contentieux']:
                raise UserError(_("Impossible d'annuler un avis payé ou en contentieux."))
            
            record.state = 'annule'
            # Annuler les activités en cours
            record.activity_ids.unlink()
    
    def action_dupliquer(self):
        """Duplique l'avis d'imposition"""
        self.ensure_one()
        
        nouveau_avis = self.copy({
            'name': _('Nouveau'),
            'state': 'brouillon',
            'date_emission': fields.Date.today(),
            'date_emission_effective': False,
            'user_emission_id': False,
            'paiement_ids': [],
            'relance_ids': []
        })
        
        return {
            'name': _('Nouvel Avis d\'Imposition'),
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.avis.imposition',
            'res_id': nouveau_avis.id,
            'view_mode': 'form',
            'target': 'current',
        }
    
    def action_envoyer_relance(self):
        """Envoie une relance au contribuable"""
        self.ensure_one()
        
        return {
            'name': _('Envoyer une Relance'),
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.relance.wizard',
            'view_mode': 'form',
            'context': {'default_avis_imposition_id': self.id},
            'target': 'new',
        }
    
    def action_enregistrer_paiement(self):
        """Enregistre un nouveau paiement"""
        self.ensure_one()
        
        return {
            'name': _('Enregistrer un Paiement'),
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.paiement',
            'view_mode': 'form',
            'context': {
                'default_contribuable_id': self.contribuable_id.id,
                'default_avis_imposition_id': self.id,
                'default_montant': self.solde_du
            },
            'target': 'new',
        }
    
    def _envoyer_notification_emission(self):
        """Envoie une notification d'émission au contribuable"""
        self.ensure_one()
        
        if self.contribuable_id.email_fiscal or self.contribuable_id.email:
            template = self.env.ref('mairie_fiscalite.email_template_avis_emission', raise_if_not_found=False)
            if template:
                template.send_mail(self.id, force_send=True)
    
    @api.model
    def verifier_echeances(self):
        """Méthode cron pour vérifier les échéances"""
        today = fields.Date.today()
        
        # Marquer les avis en retard
        avis_en_retard = self.search([
            ('state', '=', 'emis'),
            ('date_echeance', '<', today),
            ('solde_du', '>', 0)
        ])
        avis_en_retard.action_marquer_impaye()
        
        # Marquer les avis payés
        avis_payes = self.search([
            ('state', 'in', ['emis', 'impaye']),
            ('solde_du', '<=', 0)
        ])
        avis_payes.action_marquer_paye()
        
        return True
    
    @api.model
    def generer_avis_automatiques(self, type_taxe_ids=None, contribuable_ids=None):
        """
        Génère automatiquement des avis d'imposition
        
        Args:
            type_taxe_ids (list): IDs des types de taxes
            contribuable_ids (list): IDs des contribuables
        """
        if not type_taxe_ids:
            type_taxe_ids = self.env['fiscalite.type.taxe'].search([
                ('active', '=', True),
                ('periodicite', '=', 'annuelle')
            ]).ids
        
        if not contribuable_ids:
            contribuable_ids = self.env['fiscalite.contribuable'].search([
                ('statut_fiscal', '=', 'actif')
            ]).ids
        
        avis_crees = self.env['fiscalite.avis.imposition']
        
        for contribuable_id in contribuable_ids:
            contribuable = self.env['fiscalite.contribuable'].browse(contribuable_id)
            
            for type_taxe_id in type_taxe_ids:
                type_taxe = self.env['fiscalite.type.taxe'].browse(type_taxe_id)
                
                # Vérifier si un avis n'existe pas déjà pour cette année
                annee_courante = fields.Date.today().year
                avis_existant = self.search([
                    ('contribuable_id', '=', contribuable_id),
                    ('type_taxe_id', '=', type_taxe_id),
                    ('annee_fiscale', '=', annee_courante)
                ])
                
                if not avis_existant:
                    # Calculer le montant
                    taxes = contribuable.calculer_taxes_annuelles(annee_courante)
                    
                    if type_taxe_id in taxes:
                        montant = taxes[type_taxe_id]['montant']
                        
                        if montant > 0:
                            avis_vals = {
                                'contribuable_id': contribuable_id,
                                'type_taxe_id': type_taxe_id,
                                'montant_principal': montant,
                                'base_calcul': taxes[type_taxe_id].get('base_calcul', 0),
                            }
                            
                            avis = self.create(avis_vals)
                            avis_crees |= avis
        
        return avis_crees