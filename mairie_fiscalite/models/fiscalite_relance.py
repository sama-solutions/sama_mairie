# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class FiscaliteRelance(models.Model):
    """Modèle pour la gestion des relances fiscales"""
    
    _name = 'fiscalite.relance'
    _description = 'Relance Fiscale'
    _inherit = ['mail.thread']
    _order = 'date_relance desc, name'
    _rec_name = 'name'
    
    # Identification
    name = fields.Char(
        string='Numéro de Relance',
        required=True,
        copy=False,
        default=lambda self: _('Nouveau'),
        help="Numéro unique de la relance"
    )
    
    # Relations
    contribuable_id = fields.Many2one(
        'fiscalite.contribuable',
        string='Contribuable',
        required=True,
        tracking=True,
        help="Contribuable concerné par la relance"
    )
    
    avis_imposition_id = fields.Many2one(
        'fiscalite.avis.imposition',
        string='Avis d\'Imposition',
        required=True,
        tracking=True,
        help="Avis d'imposition concerné"
    )
    
    # Type et niveau de relance
    type_relance = fields.Selection([
        ('amiable', 'Relance Amiable'),
        ('mise_demeure', 'Mise en Demeure'),
        ('contentieux', 'Contentieux'),
        ('saisie', 'Saisie')
    ], string='Type de Relance', required=True, default='amiable',
       tracking=True, help="Type de relance")
    
    niveau_relance = fields.Integer(
        string='Niveau de Relance',
        default=1,
        help="Numéro de la relance (1ère, 2ème, etc.)"
    )
    
    # Dates
    date_relance = fields.Date(
        string='Date de Relance',
        required=True,
        default=fields.Date.today,
        tracking=True,
        help="Date d'envoi de la relance"
    )
    
    date_limite_reponse = fields.Date(
        string='Date Limite de Réponse',
        required=True,
        tracking=True,
        help="Date limite pour la réponse du contribuable"
    )
    
    # Mode d'envoi
    mode_envoi = fields.Selection([
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('courrier', 'Courrier Postal'),
        ('huissier', 'Huissier'),
        ('main_propre', 'Remise en Main Propre'),
        ('affichage', 'Affichage Public')
    ], string='Mode d\'Envoi', required=True, default='email',
       tracking=True, help="Mode d'envoi de la relance")
    
    # Contenu de la relance
    objet = fields.Char(
        string='Objet',
        required=True,
        help="Objet de la relance"
    )
    
    message = fields.Html(
        string='Message',
        required=True,
        help="Contenu du message de relance"
    )
    
    # Informations de l'avis
    montant_du = fields.Float(
        string='Montant Dû (FCFA)',
        related='avis_imposition_id.solde_du',
        help="Montant dû au moment de la relance"
    )
    
    jours_retard = fields.Integer(
        string='Jours de Retard',
        related='avis_imposition_id.jours_retard',
        help="Nombre de jours de retard"
    )
    
    # Statut et suivi
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('envoye', 'Envoyé'),
        ('accuse_reception', 'Accusé de Réception'),
        ('reponse_recue', 'Réponse Reçue'),
        ('sans_suite', 'Sans Suite'),
        ('annule', 'Annulé')
    ], string='État', default='brouillon', tracking=True,
       help="État de la relance")
    
    # Informations d'envoi
    date_envoi = fields.Datetime(
        string='Date d\'Envoi',
        readonly=True,
        tracking=True
    )
    
    user_envoi_id = fields.Many2one(
        'res.users',
        string='Envoyé par',
        readonly=True
    )
    
    # Accusé de réception
    date_accuse_reception = fields.Datetime(
        string='Date Accusé de Réception',
        tracking=True
    )
    
    # Réponse du contribuable
    date_reponse = fields.Datetime(
        string='Date de Réponse',
        tracking=True
    )
    
    reponse_contribuable = fields.Text(
        string='Réponse du Contribuable',
        help="Réponse ou justification du contribuable"
    )
    
    # Informations de contact
    email_envoye = fields.Char(
        string='Email d\'Envoi',
        help="Adresse email utilisée pour l'envoi"
    )
    
    telephone_envoye = fields.Char(
        string='Téléphone d\'Envoi',
        help="Numéro de téléphone utilisé pour l'envoi"
    )
    
    adresse_envoi = fields.Text(
        string='Adresse d\'Envoi',
        help="Adresse postale utilisée pour l'envoi"
    )
    
    # Frais et coûts
    frais_envoi = fields.Float(
        string='Frais d\'Envoi (FCFA)',
        help="Coût de l'envoi de la relance"
    )
    
    frais_huissier = fields.Float(
        string='Frais d\'Huissier (FCFA)',
        help="Frais d'huissier si applicable"
    )
    
    # Pièces jointes et documents
    document_ids = fields.Many2many(
        'ir.attachment',
        'fiscalite_relance_attachment_rel',
        'relance_id',
        'attachment_id',
        string='Documents Joints',
        help="Documents joints à la relance"
    )
    
    # Suivi automatique
    relance_suivante_id = fields.Many2one(
        'fiscalite.relance',
        string='Relance Suivante',
        help="Relance suivante programmée"
    )
    
    relance_precedente_id = fields.Many2one(
        'fiscalite.relance',
        string='Relance Précédente',
        help="Relance précédente"
    )
    
    # Notes
    notes = fields.Text(
        string='Notes',
        help="Notes et commentaires sur la relance"
    )
    
    # Champs calculés
    delai_reponse = fields.Integer(
        string='Délai de Réponse (jours)',
        compute='_compute_delai_reponse',
        help="Délai accordé pour la réponse"
    )
    
    est_en_retard_reponse = fields.Boolean(
        string='En Retard de Réponse',
        compute='_compute_retard_reponse',
        help="Indique si la réponse est en retard"
    )
    
    # Contraintes
    _sql_constraints = [
        ('name_unique', 'UNIQUE(name)', 'Le numéro de relance doit être unique !'),
        ('date_limite_coherente', 'CHECK(date_limite_reponse >= date_relance)', 
         'La date limite doit être postérieure à la date de relance !'),
        ('niveau_positif', 'CHECK(niveau_relance > 0)', 
         'Le niveau de relance doit être positif !'),
        ('frais_positifs', 'CHECK(frais_envoi >= 0 AND frais_huissier >= 0)', 
         'Les frais doivent être positifs !'),
    ]
    
    @api.model
    def create(self, vals):
        """Génère automatiquement le numéro de relance à la création"""
        if vals.get('name', _('Nouveau')) == _('Nouveau'):
            vals['name'] = self.env['ir.sequence'].next_by_code('fiscalite.relance')
        
        # Calculer automatiquement le niveau de relance
        if not vals.get('niveau_relance') and vals.get('avis_imposition_id'):
            avis_id = vals['avis_imposition_id']
            nb_relances = self.search_count([('avis_imposition_id', '=', avis_id)])
            vals['niveau_relance'] = nb_relances + 1
        
        return super().create(vals)
    
    @api.depends('date_relance', 'date_limite_reponse')
    def _compute_delai_reponse(self):
        """Calcule le délai accordé pour la réponse"""
        for record in self:
            if record.date_relance and record.date_limite_reponse:
                delta = record.date_limite_reponse - record.date_relance
                record.delai_reponse = delta.days
            else:
                record.delai_reponse = 0
    
    @api.depends('date_limite_reponse', 'state')
    def _compute_retard_reponse(self):
        """Détermine si la réponse est en retard"""
        today = fields.Date.today()
        for record in self:
            record.est_en_retard_reponse = (
                record.state in ['envoye', 'accuse_reception'] and
                record.date_limite_reponse and
                today > record.date_limite_reponse
            )
    
    @api.onchange('avis_imposition_id')
    def _onchange_avis_imposition(self):
        """Met à jour les informations lors du changement d'avis"""
        if self.avis_imposition_id:
            self.contribuable_id = self.avis_imposition_id.contribuable_id
            
            # Définir l'objet par défaut
            if not self.objet:
                self.objet = f"Relance de paiement - Avis {self.avis_imposition_id.name}"
    
    @api.onchange('type_relance', 'niveau_relance')
    def _onchange_type_relance(self):
        """Met à jour le délai selon le type de relance"""
        delais = {
            'amiable': 15,
            'mise_demeure': 30,
            'contentieux': 15,
            'saisie': 8
        }
        
        if self.type_relance and self.date_relance:
            delai = delais.get(self.type_relance, 15)
            self.date_limite_reponse = self.date_relance + timedelta(days=delai)
    
    def action_envoyer(self):
        """Envoie la relance"""
        for record in self:
            if record.state != 'brouillon':
                raise ValidationError(_("Seules les relances en brouillon peuvent être envoyées."))
            
            # Vérifier les informations de contact
            record._verifier_informations_contact()
            
            # Envoyer selon le mode choisi
            if record.mode_envoi == 'email':
                record._envoyer_email()
            elif record.mode_envoi == 'sms':
                record._envoyer_sms()
            elif record.mode_envoi == 'courrier':
                record._generer_courrier()
            
            record.write({
                'state': 'envoye',
                'date_envoi': fields.Datetime.now(),
                'user_envoi_id': self.env.user.id
            })
            
            # Programmer la relance suivante si nécessaire
            record._programmer_relance_suivante()
    
    def action_accuse_reception(self):
        """Marque la relance comme ayant reçu un accusé de réception"""
        for record in self:
            record.write({
                'state': 'accuse_reception',
                'date_accuse_reception': fields.Datetime.now()
            })
    
    def action_reponse_recue(self):
        """Marque la relance comme ayant reçu une réponse"""
        for record in self:
            record.write({
                'state': 'reponse_recue',
                'date_reponse': fields.Datetime.now()
            })
    
    def action_sans_suite(self):
        """Marque la relance comme sans suite"""
        for record in self:
            record.state = 'sans_suite'
    
    def action_annuler(self):
        """Annule la relance"""
        for record in self:
            record.state = 'annule'
    
    def _verifier_informations_contact(self):
        """Vérifie que les informations de contact sont disponibles"""
        self.ensure_one()
        
        if self.mode_envoi == 'email':
            email = self.contribuable_id.email_fiscal or self.contribuable_id.email
            if not email:
                raise ValidationError(_("Aucune adresse email disponible pour le contribuable."))
            self.email_envoye = email
        
        elif self.mode_envoi == 'sms':
            telephone = self.contribuable_id.telephone_fiscal or self.contribuable_id.phone or self.contribuable_id.mobile
            if not telephone:
                raise ValidationError(_("Aucun numéro de téléphone disponible pour le contribuable."))
            self.telephone_envoye = telephone
        
        elif self.mode_envoi == 'courrier':
            adresse = self.contribuable_id.adresse_fiscale or self.contribuable_id.contact_address
            if not adresse:
                raise ValidationError(_("Aucune adresse postale disponible pour le contribuable."))
            self.adresse_envoi = adresse
    
    def _envoyer_email(self):
        """Envoie la relance par email"""
        self.ensure_one()
        
        template = self.env.ref('mairie_fiscalite.email_template_relance', raise_if_not_found=False)
        if template:
            template.send_mail(self.id, force_send=True)
    
    def _envoyer_sms(self):
        """Envoie la relance par SMS"""
        self.ensure_one()
        
        # Intégration avec un service SMS
        # À implémenter selon le fournisseur SMS choisi
        pass
    
    def _generer_courrier(self):
        """Génère le courrier de relance"""
        self.ensure_one()
        
        # Générer le rapport PDF
        report = self.env.ref('mairie_fiscalite.action_report_relance')
        pdf_content, _ = report._render_qweb_pdf([self.id])
        
        # Créer l'attachement
        attachment = self.env['ir.attachment'].create({
            'name': f'Relance_{self.name}.pdf',
            'type': 'binary',
            'datas': pdf_content,
            'res_model': self._name,
            'res_id': self.id,
            'mimetype': 'application/pdf'
        })
        
        self.document_ids = [(4, attachment.id)]
        
        return attachment
    
    def _programmer_relance_suivante(self):
        """Programme automatiquement la relance suivante"""
        self.ensure_one()
        
        if self.type_relance == 'amiable' and self.niveau_relance < 3:
            # Programmer une relance amiable suivante
            date_suivante = self.date_limite_reponse + timedelta(days=7)
            
            relance_suivante = self.create({
                'contribuable_id': self.contribuable_id.id,
                'avis_imposition_id': self.avis_imposition_id.id,
                'type_relance': 'amiable',
                'niveau_relance': self.niveau_relance + 1,
                'date_relance': date_suivante,
                'mode_envoi': self.mode_envoi,
                'relance_precedente_id': self.id,
                'objet': f"Relance de paiement #{self.niveau_relance + 1} - Avis {self.avis_imposition_id.name}",
            })
            
            self.relance_suivante_id = relance_suivante.id
        
        elif self.type_relance == 'amiable' and self.niveau_relance >= 3:
            # Programmer une mise en demeure
            date_suivante = self.date_limite_reponse + timedelta(days=7)
            
            relance_suivante = self.create({
                'contribuable_id': self.contribuable_id.id,
                'avis_imposition_id': self.avis_imposition_id.id,
                'type_relance': 'mise_demeure',
                'niveau_relance': 1,
                'date_relance': date_suivante,
                'mode_envoi': 'courrier',
                'relance_precedente_id': self.id,
                'objet': f"Mise en demeure - Avis {self.avis_imposition_id.name}",
            })
            
            self.relance_suivante_id = relance_suivante.id
    
    @api.model
    def traiter_relances_automatiques(self):
        """Méthode cron pour traiter les relances automatiques"""
        today = fields.Date.today()
        
        # Envoyer les relances programmées
        relances_a_envoyer = self.search([
            ('state', '=', 'brouillon'),
            ('date_relance', '<=', today)
        ])
        
        for relance in relances_a_envoyer:
            try:
                relance.action_envoyer()
            except Exception as e:
                # Logger l'erreur et continuer
                _logger.error(f"Erreur lors de l'envoi de la relance {relance.name}: {str(e)}")
        
        # Marquer les relances sans réponse comme sans suite
        relances_sans_suite = self.search([
            ('state', 'in', ['envoye', 'accuse_reception']),
            ('est_en_retard_reponse', '=', True),
            ('date_limite_reponse', '<', today - timedelta(days=30))
        ])
        relances_sans_suite.action_sans_suite()
        
        return True
    
    @api.model
    def generer_relances_automatiques(self):
        """Génère automatiquement des relances pour les avis en retard"""
        today = fields.Date.today()
        
        # Rechercher les avis en retard sans relance récente
        avis_en_retard = self.env['fiscalite.avis.imposition'].search([
            ('state', 'in', ['emis', 'impaye']),
            ('est_en_retard', '=', True),
            ('solde_du', '>', 0)
        ])
        
        for avis in avis_en_retard:
            # Vérifier s'il n'y a pas de relance récente
            derniere_relance = self.search([
                ('avis_imposition_id', '=', avis.id)
            ], order='date_relance desc', limit=1)
            
            if not derniere_relance or (today - derniere_relance.date_relance).days >= 15:
                # Créer une nouvelle relance
                self.create({
                    'contribuable_id': avis.contribuable_id.id,
                    'avis_imposition_id': avis.id,
                    'type_relance': 'amiable',
                    'date_relance': today,
                    'mode_envoi': 'email',
                    'objet': f"Relance de paiement - Avis {avis.name}",
                })
        
        return True