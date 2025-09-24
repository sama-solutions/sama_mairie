# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError


class FiscalitePaiement(models.Model):
    """Modèle pour la gestion des paiements fiscaux"""
    
    _name = 'fiscalite.paiement'
    _description = 'Paiement Fiscal'
    _inherit = ['mail.thread']
    _order = 'date_paiement desc, name'
    _rec_name = 'name'
    
    # Identification
    name = fields.Char(
        string='Numéro de Quittance',
        required=True,
        copy=False,
        default=lambda self: _('Nouveau'),
        help="Numéro unique de la quittance"
    )
    
    # Relations principales
    contribuable_id = fields.Many2one(
        'fiscalite.contribuable',
        string='Contribuable',
        required=True,
        tracking=True,
        help="Contribuable effectuant le paiement"
    )
    
    avis_imposition_id = fields.Many2one(
        'fiscalite.avis.imposition',
        string='Avis d\'Imposition',
        required=True,
        tracking=True,
        help="Avis d'imposition concerné"
    )
    
    # Informations de paiement
    date_paiement = fields.Date(
        string='Date de Paiement',
        required=True,
        default=fields.Date.today,
        tracking=True,
        help="Date effective du paiement"
    )
    
    montant = fields.Float(
        string='Montant (FCFA)',
        required=True,
        tracking=True,
        help="Montant du paiement"
    )
    
    mode_paiement = fields.Selection([
        ('especes', 'Espèces'),
        ('cheque', 'Chèque'),
        ('virement', 'Virement Bancaire'),
        ('mobile_money', 'Mobile Money'),
        ('carte', 'Carte Bancaire'),
        ('mandat', 'Mandat Postal'),
        ('compensation', 'Compensation')
    ], string='Mode de Paiement', required=True, tracking=True,
       help="Mode de paiement utilisé")
    
    # Références et détails
    reference_paiement = fields.Char(
        string='Référence',
        help="Référence du paiement (numéro de chèque, transaction, etc.)"
    )
    
    banque_id = fields.Many2one(
        'res.bank',
        string='Banque',
        help="Banque émettrice (pour chèques et virements)"
    )
    
    compte_bancaire = fields.Char(
        string='Compte Bancaire',
        help="Numéro de compte bancaire"
    )
    
    # Informations Mobile Money
    operateur_mobile = fields.Selection([
        ('orange', 'Orange Money'),
        ('free', 'Free Money'),
        ('wave', 'Wave'),
        ('autre', 'Autre')
    ], string='Opérateur Mobile',
       help="Opérateur de mobile money")
    
    numero_mobile = fields.Char(
        string='Numéro Mobile',
        help="Numéro de téléphone pour mobile money"
    )
    
    # Personnel et validation
    caissier_id = fields.Many2one(
        'res.users',
        string='Caissier',
        default=lambda self: self.env.user,
        required=True,
        tracking=True,
        help="Caissier ayant enregistré le paiement"
    )
    
    # Statut et workflow
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('valide', 'Validé'),
        ('rapproche', 'Rapproché'),
        ('annule', 'Annulé')
    ], string='État', default='brouillon', tracking=True,
       help="État du paiement")
    
    # Dates de suivi
    date_creation = fields.Datetime(
        string='Date de Création',
        default=fields.Datetime.now,
        readonly=True
    )
    
    date_validation = fields.Datetime(
        string='Date de Validation',
        readonly=True,
        tracking=True
    )
    
    user_validation_id = fields.Many2one(
        'res.users',
        string='Validé par',
        readonly=True
    )
    
    date_rapprochement = fields.Datetime(
        string='Date de Rapprochement',
        readonly=True
    )
    
    user_rapprochement_id = fields.Many2one(
        'res.users',
        string='Rapproché par',
        readonly=True
    )
    
    # Informations complémentaires
    notes = fields.Text(
        string='Notes',
        help="Notes et commentaires sur le paiement"
    )
    
    motif_annulation = fields.Text(
        string='Motif d\'Annulation',
        help="Motif de l'annulation du paiement"
    )
    
    # Champs calculés et liés
    type_taxe_id = fields.Many2one(
        'fiscalite.type.taxe',
        string='Type de Taxe',
        related='avis_imposition_id.type_taxe_id',
        store=True,
        help="Type de taxe de l'avis"
    )
    
    montant_avis = fields.Float(
        string='Montant de l\'Avis (FCFA)',
        related='avis_imposition_id.montant_total',
        help="Montant total de l'avis d'imposition"
    )
    
    solde_avant_paiement = fields.Float(
        string='Solde Avant Paiement (FCFA)',
        compute='_compute_soldes',
        help="Solde de l'avis avant ce paiement"
    )
    
    solde_apres_paiement = fields.Float(
        string='Solde Après Paiement (FCFA)',
        compute='_compute_soldes',
        help="Solde de l'avis après ce paiement"
    )
    
    est_paiement_complet = fields.Boolean(
        string='Paiement Complet',
        compute='_compute_soldes',
        help="Indique si ce paiement solde complètement l'avis"
    )
    
    # Informations de l'avis
    numero_avis = fields.Char(
        string='Numéro d\'Avis',
        related='avis_imposition_id.name',
        help="Numéro de l'avis d'imposition"
    )
    
    date_emission_avis = fields.Date(
        string='Date Émission Avis',
        related='avis_imposition_id.date_emission',
        help="Date d'émission de l'avis"
    )
    
    date_echeance_avis = fields.Date(
        string='Date Échéance Avis',
        related='avis_imposition_id.date_echeance',
        help="Date d'échéance de l'avis"
    )
    
    # Contraintes
    _sql_constraints = [
        ('name_unique', 'UNIQUE(name)', 'Le numéro de quittance doit être unique !'),
        ('montant_positif', 'CHECK(montant > 0)', 'Le montant doit être positif !'),
        ('date_paiement_valide', 'CHECK(date_paiement <= CURRENT_DATE)', 
         'La date de paiement ne peut pas être dans le futur !'),
    ]
    
    @api.model
    def create(self, vals):
        """Génère automatiquement le numéro de quittance à la création"""
        if vals.get('name', _('Nouveau')) == _('Nouveau'):
            vals['name'] = self.env['ir.sequence'].next_by_code('fiscalite.paiement')
        return super().create(vals)
    
    @api.depends('avis_imposition_id', 'montant', 'state')
    def _compute_soldes(self):
        """Calcule les soldes avant et après paiement"""
        for record in self:
            if record.avis_imposition_id:
                # Calculer le solde avant ce paiement
                autres_paiements = record.avis_imposition_id.paiement_ids.filtered(
                    lambda p: p.id != record.id and p.state in ['valide', 'rapproche']
                )
                montant_autres_paiements = sum(autres_paiements.mapped('montant'))
                
                record.solde_avant_paiement = record.avis_imposition_id.montant_total - montant_autres_paiements
                
                # Calculer le solde après ce paiement
                if record.state in ['valide', 'rapproche']:
                    record.solde_apres_paiement = record.solde_avant_paiement - record.montant
                else:
                    record.solde_apres_paiement = record.solde_avant_paiement
                
                # Vérifier si c'est un paiement complet
                record.est_paiement_complet = record.solde_apres_paiement <= 0
            else:
                record.solde_avant_paiement = 0.0
                record.solde_apres_paiement = 0.0
                record.est_paiement_complet = False
    
    @api.constrains('montant', 'avis_imposition_id')
    def _check_montant_paiement(self):
        """Vérifie que le montant du paiement ne dépasse pas le solde dû"""
        for record in self:
            if record.avis_imposition_id and record.montant > record.solde_avant_paiement:
                raise ValidationError(_(
                    "Le montant du paiement (%.2f FCFA) ne peut pas dépasser le solde dû (%.2f FCFA)."
                ) % (record.montant, record.solde_avant_paiement))
    
    @api.constrains('mode_paiement', 'reference_paiement', 'banque_id')
    def _check_references_paiement(self):
        """Vérifie la cohérence des références selon le mode de paiement"""
        for record in self:
            if record.mode_paiement == 'cheque':
                if not record.reference_paiement:
                    raise ValidationError(_("Le numéro de chèque est obligatoire."))
                if not record.banque_id:
                    raise ValidationError(_("La banque émettrice est obligatoire pour un chèque."))
            
            elif record.mode_paiement == 'virement':
                if not record.reference_paiement:
                    raise ValidationError(_("La référence de virement est obligatoire."))
                if not record.banque_id:
                    raise ValidationError(_("La banque est obligatoire pour un virement."))
            
            elif record.mode_paiement == 'mobile_money':
                if not record.operateur_mobile:
                    raise ValidationError(_("L'opérateur mobile money est obligatoire."))
                if not record.numero_mobile:
                    raise ValidationError(_("Le numéro de téléphone est obligatoire."))
    
    @api.onchange('avis_imposition_id')
    def _onchange_avis_imposition(self):
        """Met à jour les informations lors du changement d'avis"""
        if self.avis_imposition_id:
            self.contribuable_id = self.avis_imposition_id.contribuable_id
            if not self.montant:
                self.montant = self.avis_imposition_id.solde_du
    
    def action_valider(self):
        """Valide le paiement"""
        for record in self:
            if record.state != 'brouillon':
                raise UserError(_("Seuls les paiements en brouillon peuvent être validés."))
            
            record.write({
                'state': 'valide',
                'date_validation': fields.Datetime.now(),
                'user_validation_id': self.env.user.id
            })
            
            # Mettre à jour l'état de l'avis d'imposition
            record.avis_imposition_id._compute_paiements()
            if record.avis_imposition_id.solde_du <= 0:
                record.avis_imposition_id.action_marquer_paye()
            
            # Générer la quittance
            record._generer_quittance()
    
    def action_rapprocher(self):
        """Rapproche le paiement (confirmation bancaire)"""
        for record in self:
            if record.state != 'valide':
                raise UserError(_("Seuls les paiements validés peuvent être rapprochés."))
            
            record.write({
                'state': 'rapproche',
                'date_rapprochement': fields.Datetime.now(),
                'user_rapprochement_id': self.env.user.id
            })
    
    def action_annuler(self):
        """Annule le paiement"""
        for record in self:
            if record.state == 'rapproche':
                raise UserError(_("Impossible d'annuler un paiement rapproché."))
            
            record.write({
                'state': 'annule'
            })
            
            # Mettre à jour l'état de l'avis d'imposition
            record.avis_imposition_id._compute_paiements()
            if record.avis_imposition_id.state == 'paye' and record.avis_imposition_id.solde_du > 0:
                record.avis_imposition_id.state = 'emis'
    
    def action_imprimer_quittance(self):
        """Imprime la quittance de paiement"""
        self.ensure_one()
        return self.env.ref('mairie_fiscalite.action_report_quittance_paiement').report_action(self)
    
    def action_dupliquer(self):
        """Duplique le paiement"""
        self.ensure_one()
        
        nouveau_paiement = self.copy({
            'name': _('Nouveau'),
            'state': 'brouillon',
            'date_paiement': fields.Date.today(),
            'date_validation': False,
            'user_validation_id': False,
            'date_rapprochement': False,
            'user_rapprochement_id': False,
        })
        
        return {
            'name': _('Nouveau Paiement'),
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.paiement',
            'res_id': nouveau_paiement.id,
            'view_mode': 'form',
            'target': 'current',
        }
    
    def _generer_quittance(self):
        """Génère automatiquement la quittance PDF"""
        self.ensure_one()
        
        # Générer le rapport PDF
        report = self.env.ref('mairie_fiscalite.action_report_quittance_paiement')
        pdf_content, _ = report._render_qweb_pdf([self.id])
        
        # Créer l'attachement
        attachment = self.env['ir.attachment'].create({
            'name': f'Quittance_{self.name}.pdf',
            'type': 'binary',
            'datas': pdf_content,
            'res_model': self._name,
            'res_id': self.id,
            'mimetype': 'application/pdf'
        })
        
        # Envoyer par email si configuré
        if self.contribuable_id.accepte_email and (
            self.contribuable_id.email_fiscal or self.contribuable_id.email
        ):
            self._envoyer_quittance_email(attachment)
        
        return attachment
    
    def _envoyer_quittance_email(self, attachment):
        """Envoie la quittance par email"""
        self.ensure_one()
        
        template = self.env.ref('mairie_fiscalite.email_template_quittance_paiement', raise_if_not_found=False)
        if template:
            # Attacher la quittance au template
            template.attachment_ids = [(6, 0, [attachment.id])]
            template.send_mail(self.id, force_send=True)
            # Retirer l'attachement du template pour éviter les envois multiples
            template.attachment_ids = [(5, 0, 0)]
    
    @api.model
    def rapprocher_paiements_automatique(self):
        """Méthode cron pour rapprocher automatiquement les paiements"""
        # Rapprocher automatiquement les paiements en espèces après 24h
        paiements_especes = self.search([
            ('state', '=', 'valide'),
            ('mode_paiement', '=', 'especes'),
            ('date_validation', '<=', fields.Datetime.now() - timedelta(days=1))
        ])
        paiements_especes.action_rapprocher()
        
        return True
    
    @api.model
    def generer_rapport_encaissements(self, date_debut, date_fin, caissier_id=None):
        """
        Génère un rapport des encaissements pour une période
        
        Args:
            date_debut (date): Date de début
            date_fin (date): Date de fin
            caissier_id (int): ID du caissier (optionnel)
            
        Returns:
            dict: Rapport des encaissements
        """
        domain = [
            ('state', 'in', ['valide', 'rapproche']),
            ('date_paiement', '>=', date_debut),
            ('date_paiement', '<=', date_fin)
        ]
        
        if caissier_id:
            domain.append(('caissier_id', '=', caissier_id))
        
        paiements = self.search(domain)
        
        rapport = {
            'periode': f"{date_debut} - {date_fin}",
            'nb_paiements': len(paiements),
            'montant_total': sum(paiements.mapped('montant')),
            'par_mode_paiement': {},
            'par_caissier': {},
            'par_type_taxe': {},
            'paiements': paiements
        }
        
        # Répartition par mode de paiement
        for mode in paiements.mapped('mode_paiement'):
            paiements_mode = paiements.filtered(lambda p: p.mode_paiement == mode)
            rapport['par_mode_paiement'][mode] = {
                'nb_paiements': len(paiements_mode),
                'montant': sum(paiements_mode.mapped('montant'))
            }
        
        # Répartition par caissier
        for caissier in paiements.mapped('caissier_id'):
            paiements_caissier = paiements.filtered(lambda p: p.caissier_id == caissier)
            rapport['par_caissier'][caissier.name] = {
                'nb_paiements': len(paiements_caissier),
                'montant': sum(paiements_caissier.mapped('montant'))
            }
        
        # Répartition par type de taxe
        for type_taxe in paiements.mapped('type_taxe_id'):
            paiements_taxe = paiements.filtered(lambda p: p.type_taxe_id == type_taxe)
            rapport['par_type_taxe'][type_taxe.name] = {
                'nb_paiements': len(paiements_taxe),
                'montant': sum(paiements_taxe.mapped('montant'))
            }
        
        return rapport