# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class FiscaliteExoneration(models.Model):
    """Modèle pour la gestion des exonérations fiscales"""
    
    _name = 'fiscalite.exoneration'
    _description = 'Exonération Fiscale'
    _order = 'date_debut desc, name'
    _rec_name = 'display_name'
    
    # Identification
    name = fields.Char(
        string='Nom de l\'Exonération',
        required=True,
        help="Nom ou description de l'exonération"
    )
    
    numero_exoneration = fields.Char(
        string='Numéro d\'Exonération',
        required=True,
        copy=False,
        help="Numéro unique de l'exonération"
    )
    
    display_name = fields.Char(
        string='Nom Complet',
        compute='_compute_display_name',
        store=True
    )
    
    # Relations
    contribuable_id = fields.Many2one(
        'fiscalite.contribuable',
        string='Contribuable',
        required=True,
        ondelete='cascade',
        help="Contribuable bénéficiant de l'exonération"
    )
    
    # Type d'exonération
    type_exoneration = fields.Selection([
        ('totale', 'Exonération Totale'),
        ('partielle', 'Exonération Partielle'),
        ('temporaire', 'Exonération Temporaire'),
        ('permanente', 'Exonération Permanente')
    ], string='Type d\'Exonération', required=True,
       help="Type d'exonération accordée")
    
    motif_exoneration = fields.Selection([
        ('handicap', 'Handicap/Invalidité'),
        ('ancien_combattant', 'Ancien Combattant'),
        ('veuve_guerre', 'Veuve de Guerre'),
        ('diplomate', 'Statut Diplomatique'),
        ('ong', 'Organisation Non Gouvernementale'),
        ('association', 'Association d\'Utilité Publique'),
        ('religion', 'Organisation Religieuse'),
        ('education', 'Établissement d\'Enseignement'),
        ('sante', 'Établissement de Santé'),
        ('investissement', 'Incitation à l\'Investissement'),
        ('zone_franche', 'Zone Franche'),
        ('autre', 'Autre Motif')
    ], string='Motif d\'Exonération', required=True,
       help="Motif légal de l'exonération")
    
    # Portée de l'exonération
    taxes_concernees = fields.Many2many(
        'fiscalite.type.taxe',
        'fiscalite_exoneration_taxe_rel',
        'exoneration_id',
        'type_taxe_id',
        string='Taxes Concernées',
        help="Types de taxes concernés par l'exonération"
    )
    
    toutes_taxes = fields.Boolean(
        string='Toutes les Taxes',
        default=False,
        help="L'exonération s'applique à toutes les taxes"
    )
    
    # Période de validité
    date_debut = fields.Date(
        string='Date de Début',
        required=True,
        default=fields.Date.today,
        help="Date de début de l'exonération"
    )
    
    date_fin = fields.Date(
        string='Date de Fin',
        help="Date de fin de l'exonération (laisser vide pour permanente)"
    )
    
    # Pourcentage d'exonération
    pourcentage_exoneration = fields.Float(
        string='Pourcentage d\'Exonération (%)',
        default=100.0,
        help="Pourcentage d'exonération (100% = exonération totale)"
    )
    
    montant_maximum = fields.Float(
        string='Montant Maximum (FCFA)',
        help="Montant maximum de l'exonération (0 = illimité)"
    )
    
    # Documents justificatifs
    reference_decision = fields.Char(
        string='Référence de la Décision',
        help="Référence de la décision d'exonération"
    )
    
    autorite_accordant = fields.Char(
        string='Autorité Accordant l\'Exonération',
        help="Autorité ayant accordé l'exonération"
    )
    
    date_decision = fields.Date(
        string='Date de la Décision',
        help="Date de la décision d'exonération"
    )
    
    document_justificatif = fields.Binary(
        string='Document Justificatif',
        help="Document justifiant l'exonération"
    )
    
    nom_document = fields.Char(
        string='Nom du Document',
        help="Nom du fichier du document justificatif"
    )
    
    # Statut
    active = fields.Boolean(
        string='Active',
        default=True,
        help="Décocher pour désactiver l'exonération"
    )
    
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('en_cours', 'En Cours'),
        ('validee', 'Validée'),
        ('expiree', 'Expirée'),
        ('annulee', 'Annulée')
    ], string='État', default='brouillon',
       help="État de l'exonération")
    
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
    
    date_validation = fields.Datetime(
        string='Date de Validation',
        readonly=True
    )
    
    user_validation_id = fields.Many2one(
        'res.users',
        string='Validé par',
        readonly=True
    )
    
    # Notes
    notes = fields.Text(
        string='Notes',
        help="Notes et commentaires sur l'exonération"
    )
    
    # Champs calculés
    est_valide = fields.Boolean(
        string='Exonération Valide',
        compute='_compute_est_valide',
        help="Indique si l'exonération est actuellement valide"
    )
    
    duree_validite = fields.Integer(
        string='Durée de Validité (jours)',
        compute='_compute_duree_validite',
        help="Durée de validité en jours"
    )
    
    montant_total_exonere = fields.Float(
        string='Montant Total Exonéré (FCFA)',
        compute='_compute_montant_exonere',
        help="Montant total exonéré depuis le début"
    )
    
    # Contraintes
    _sql_constraints = [
        ('numero_exoneration_unique', 'UNIQUE(numero_exoneration)', 
         'Le numéro d\'exonération doit être unique !'),
        ('date_coherence', 'CHECK(date_fin IS NULL OR date_fin >= date_debut)', 
         'La date de fin doit être postérieure à la date de début !'),
        ('pourcentage_valide', 'CHECK(pourcentage_exoneration >= 0 AND pourcentage_exoneration <= 100)', 
         'Le pourcentage d\'exonération doit être entre 0 et 100% !'),
        ('montant_maximum_positif', 'CHECK(montant_maximum >= 0)', 
         'Le montant maximum doit être positif !'),
    ]
    
    @api.model
    def create(self, vals):
        """Génère automatiquement le numéro d'exonération à la création"""
        if not vals.get('numero_exoneration'):
            vals['numero_exoneration'] = self.env['ir.sequence'].next_by_code('fiscalite.exoneration')
        return super().create(vals)
    
    @api.depends('name', 'numero_exoneration', 'type_exoneration')
    def _compute_display_name(self):
        """Calcule le nom d'affichage complet"""
        for record in self:
            parts = []
            if record.numero_exoneration:
                parts.append(f"[{record.numero_exoneration}]")
            if record.name:
                parts.append(record.name)
            if record.type_exoneration:
                parts.append(f"({dict(record._fields['type_exoneration'].selection)[record.type_exoneration]})")
            
            record.display_name = ' '.join(parts) if parts else ''
    
    @api.depends('date_debut', 'date_fin', 'active', 'state')
    def _compute_est_valide(self):
        """Détermine si l'exonération est actuellement valide"""
        today = fields.Date.today()
        for record in self:
            record.est_valide = (
                record.active and 
                record.state == 'validee' and
                record.date_debut <= today and
                (not record.date_fin or record.date_fin >= today)
            )
    
    @api.depends('date_debut', 'date_fin')
    def _compute_duree_validite(self):
        """Calcule la durée de validité en jours"""
        for record in self:
            if record.date_debut and record.date_fin:
                delta = record.date_fin - record.date_debut
                record.duree_validite = delta.days
            else:
                record.duree_validite = 0
    
    def _compute_montant_exonere(self):
        """Calcule le montant total exonéré"""
        for record in self:
            # Rechercher les avis d'imposition concernés par cette exonération
            domain = [
                ('contribuable_id', '=', record.contribuable_id.id),
                ('date_emission', '>=', record.date_debut)
            ]
            
            if record.date_fin:
                domain.append(('date_emission', '<=', record.date_fin))
            
            if not record.toutes_taxes and record.taxes_concernees:
                domain.append(('type_taxe_id', 'in', record.taxes_concernees.ids))
            
            avis_ids = self.env['fiscalite.avis.imposition'].search(domain)
            
            montant_total = 0.0
            for avis in avis_ids:
                montant_exonere = (avis.montant_principal * record.pourcentage_exoneration) / 100
                
                if record.montant_maximum > 0:
                    montant_exonere = min(montant_exonere, record.montant_maximum)
                
                montant_total += montant_exonere
            
            record.montant_total_exonere = montant_total
    
    @api.constrains('toutes_taxes', 'taxes_concernees')
    def _check_taxes_concernees(self):
        """Vérifie la cohérence des taxes concernées"""
        for record in self:
            if not record.toutes_taxes and not record.taxes_concernees:
                raise ValidationError(_("Vous devez spécifier les taxes concernées ou cocher 'Toutes les taxes'."))
    
    def action_valider(self):
        """Valide l'exonération"""
        for record in self:
            if record.state != 'brouillon':
                raise ValidationError(_("Seules les exonérations en brouillon peuvent être validées."))
            
            record.write({
                'state': 'validee',
                'date_validation': fields.Datetime.now(),
                'user_validation_id': self.env.user.id
            })
    
    def action_annuler(self):
        """Annule l'exonération"""
        for record in self:
            record.write({
                'state': 'annulee',
                'active': False
            })
    
    def action_renouveler(self):
        """Renouvelle l'exonération"""
        self.ensure_one()
        
        # Calculer la nouvelle période
        if self.date_fin:
            nouvelle_date_debut = self.date_fin + fields.Date.from_string('0001-01-01')
            if self.duree_validite > 0:
                nouvelle_date_fin = nouvelle_date_debut + fields.Date.from_string(f'{self.duree_validite:04d}-01-01')
            else:
                nouvelle_date_fin = False
        else:
            nouvelle_date_debut = fields.Date.today()
            nouvelle_date_fin = False
        
        # Créer le renouvellement
        nouveau_record = self.copy({
            'name': f"{self.name} (Renouvellement)",
            'date_debut': nouvelle_date_debut,
            'date_fin': nouvelle_date_fin,
            'state': 'brouillon',
            'date_validation': False,
            'user_validation_id': False,
        })
        
        return {
            'name': _('Renouvellement d\'Exonération'),
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.exoneration',
            'res_id': nouveau_record.id,
            'view_mode': 'form',
            'target': 'current',
        }
    
    def calculer_montant_exonere(self, montant_taxe, type_taxe_id):
        """
        Calcule le montant exonéré pour une taxe donnée
        
        Args:
            montant_taxe (float): Montant de la taxe
            type_taxe_id (int): ID du type de taxe
            
        Returns:
            float: Montant exonéré
        """
        self.ensure_one()
        
        if not self.est_valide:
            return 0.0
        
        # Vérifier si la taxe est concernée
        if not self.toutes_taxes:
            if type_taxe_id not in self.taxes_concernees.ids:
                return 0.0
        
        # Calculer le montant exonéré
        montant_exonere = (montant_taxe * self.pourcentage_exoneration) / 100
        
        # Appliquer le plafond si défini
        if self.montant_maximum > 0:
            montant_exonere = min(montant_exonere, self.montant_maximum)
        
        return montant_exonere
    
    @api.model
    def verifier_exonerations_expirees(self):
        """Méthode cron pour vérifier les exonérations expirées"""
        today = fields.Date.today()
        
        exonerations_expirees = self.search([
            ('state', '=', 'validee'),
            ('date_fin', '<', today)
        ])
        
        exonerations_expirees.write({'state': 'expiree'})
        
        return True