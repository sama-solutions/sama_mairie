# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta
import base64
import qrcode
from io import BytesIO


class MairieCarte(models.Model):
    _name = 'mairie.carte'
    _description = 'Carte de Citoyen'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_creation desc'

    # Relation avec le citoyen
    citoyen_id = fields.Many2one(
        'mairie.citoyen',
        string='Citoyen',
        required=True,
        ondelete='cascade',
        tracking=True
    )
    
    # Informations de la carte
    numero_carte = fields.Char(
        string='Numéro de Carte',
        required=True,
        default=lambda self: self._generate_numero_carte(),
        tracking=True,
        help="Numéro unique de la carte"
    )
    
    type_carte = fields.Selection([
        ('citoyen', 'Citoyen'),
        ('association', 'Association'),
        ('entreprise', 'Entreprise'),
    ], string='Type de Carte', required=True, default='citoyen', tracking=True)
    
    duree_validite = fields.Selection([
        ('1_an', '1 an'),
        ('3_ans', '3 ans'),
        ('5_ans', '5 ans'),
        ('illimitee', 'Illimitée'),
    ], string='Durée de Validité', required=True, default='3_ans', tracking=True)
    
    # Dates
    date_creation = fields.Date(
        string='Date de Création',
        default=fields.Date.today,
        required=True,
        tracking=True
    )
    
    date_expiration = fields.Date(
        string='Date d\'Expiration',
        compute='_compute_date_expiration',
        store=True,
        tracking=True
    )
    
    # Taxes et renouvellement
    taxe_renouvellement = fields.Float(
        string='Taxe de Renouvellement',
        compute='_compute_taxe_renouvellement',
        store=True,
        help="Montant de la taxe pour le renouvellement"
    )
    
    # Statut
    active = fields.Boolean(
        string='Active',
        default=True,
        tracking=True
    )
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('active', 'Active'),
        ('expired', 'Expirée'),
        ('cancelled', 'Annulée'),
    ], string='État', default='draft', tracking=True)
    
    # QR Code
    qr_code_image = fields.Binary(
        string='QR Code',
        compute='_compute_qr_code_image',
        store=True
    )
    
    # Relations avec associations/entreprises
    association_id = fields.Many2one(
        'res.partner',
        string='Association',
        domain=[('is_company', '=', True)],
        help="Association liée (si type_carte = association)"
    )
    
    entreprise_id = fields.Many2one(
        'res.partner',
        string='Entreprise',
        domain=[('is_company', '=', True)],
        help="Entreprise liée (si type_carte = entreprise)"
    )
    
    # Champs calculés pour l'affichage
    is_expired = fields.Boolean(
        string='Expirée',
        compute='_compute_is_expired',
        store=True,
        help="Indique si la carte a expiré"
    )
    
    days_to_expiration = fields.Integer(
        string="Jours avant expiration",
        compute='_compute_days_to_expiration',
        store=True,
        help="Nombre de jours avant l'expiration de la carte"
    )

    @api.model
    def _generate_numero_carte(self):
        """Génère un numéro de carte unique"""
        sequence = self.env['ir.sequence'].next_by_code('mairie.carte') or '0000'
        return f"MC{sequence}"

    @api.depends('date_creation', 'duree_validite')
    def _compute_date_expiration(self):
        """Calcule la date d'expiration selon la durée de validité"""
        for record in self:
            if record.date_creation and record.duree_validite != 'illimitee':
                if record.duree_validite == '1_an':
                    record.date_expiration = record.date_creation + timedelta(days=365)
                elif record.duree_validite == '3_ans':
                    record.date_expiration = record.date_creation + timedelta(days=1095)
                elif record.duree_validite == '5_ans':
                    record.date_expiration = record.date_creation + timedelta(days=1825)
            else:
                record.date_expiration = False

    @api.depends('type_carte', 'duree_validite')
    def _compute_taxe_renouvellement(self):
        """Calcule la taxe de renouvellement selon le type et la durée"""
        tarifs = {
            'citoyen': {
                '1_an': 5000,
                '3_ans': 12000,
                '5_ans': 18000,
                'illimitee': 25000,
            },
            'association': {
                '1_an': 10000,
                '3_ans': 25000,
                '5_ans': 40000,
                'illimitee': 50000,
            },
            'entreprise': {
                '1_an': 15000,
                '3_ans': 40000,
                '5_ans': 65000,
                'illimitee': 100000,
            },
        }
        
        for record in self:
            record.taxe_renouvellement = tarifs.get(
                record.type_carte, {}
            ).get(record.duree_validite, 0)

    @api.depends('citoyen_id', 'numero_carte', 'type_carte')
    def _compute_qr_code_image(self):
        """Génère l'image QR code"""
        for record in self:
            if record.citoyen_id and record.numero_carte:
                # Données à encoder dans le QR code
                qr_data = f"CARTE:{record.numero_carte}:{record.citoyen_id.cin}:{record.type_carte}"
                
                # Génération du QR code
                qr = qrcode.QRCode(
                    version=1,
                    error_correction=qrcode.constants.ERROR_CORRECT_L,
                    box_size=10,
                    border=4,
                )
                qr.add_data(qr_data)
                qr.make(fit=True)
                
                # Création de l'image
                img = qr.make_image(fill_color="black", back_color="white")
                
                # Conversion en base64
                buffer = BytesIO()
                img.save(buffer, format='PNG')
                img_data = base64.b64encode(buffer.getvalue())
                
                record.qr_code_image = img_data
            else:
                record.qr_code_image = False

    @api.depends('date_expiration')
    def _compute_is_expired(self):
        """Calcule si la carte est expirée"""
        today = fields.Date.today()
        for record in self:
            record.is_expired = (
                record.date_expiration and 
                record.date_expiration < today
            )

    @api.depends('date_expiration')
    def _compute_days_to_expiration(self):
        """Calcule le nombre de jours avant expiration"""
        today = fields.Date.today()
        for record in self:
            if record.date_expiration:
                delta = record.date_expiration - today
                record.days_to_expiration = delta.days
            else:
                record.days_to_expiration = 0

    @api.constrains('type_carte', 'association_id', 'entreprise_id')
    def _check_type_carte_consistency(self):
        """Vérifie la cohérence entre le type de carte et les relations"""
        for record in self:
            if record.type_carte == 'association' and not record.association_id:
                raise ValidationError(
                    _("Une association doit être sélectionnée pour une carte d'association.")
                )
            elif record.type_carte == 'entreprise' and not record.entreprise_id:
                raise ValidationError(
                    _("Une entreprise doit être sélectionnée pour une carte d'entreprise.")
                )

    def action_activer(self):
        """Active la carte"""
        self.ensure_one()
        self.write({
            'state': 'active',
            'active': True,
        })
        return True

    def action_renouveler(self):
        """Renouvelle la carte"""
        self.ensure_one()
        
        # Créer une nouvelle carte avec les mêmes paramètres
        new_carte_vals = {
            'citoyen_id': self.citoyen_id.id,
            'type_carte': self.type_carte,
            'duree_validite': self.duree_validite,
            'association_id': self.association_id.id if self.association_id else False,
            'entreprise_id': self.entreprise_id.id if self.entreprise_id else False,
            'active': True,
            'state': 'active',
        }
        
        new_carte = self.create(new_carte_vals)
        
        # Désactiver l'ancienne carte
        self.write({
            'active': False,
            'state': 'expired',
        })
        
        # Retourner la vue de la nouvelle carte
        return {
            'type': 'ir.actions.act_window',
            'name': _('Carte Renouvelée'),
            'res_model': 'mairie.carte',
            'res_id': new_carte.id,
            'view_mode': 'form',
            'target': 'current',
        }

    def action_annuler(self):
        """Annule la carte"""
        self.ensure_one()
        self.write({
            'state': 'cancelled',
            'active': False,
        })
        return True

    def action_imprimer(self):
        """Imprime la carte"""
        self.ensure_one()
        return self.env.ref('mairie_citoyen.action_report_carte_citoyen').report_action(self)

    @api.model_create_multi
    def create(self, vals_list):
        """Surcharge de create pour générer le numéro et activer automatiquement"""
        for vals in vals_list:
            if 'numero_carte' not in vals or not vals['numero_carte']:
                vals['numero_carte'] = self._generate_numero_carte()
        
        cartes = super().create(vals_list)
        
        for carte in cartes:
            # Activer automatiquement si c'est la première carte du citoyen
            if carte.active:
                carte.action_activer()
        
        return cartes

    def name_get(self):
        """Personnalise l'affichage du nom"""
        result = []
        for record in self:
            name = f"{record.numero_carte} - {record.citoyen_id.name} ({record.type_carte})"
            result.append((record.id, name))
        return result

    @api.model
    def _cron_check_expiring_cards(self):
        """Cron pour vérifier les cartes qui expirent bientôt"""
        today = fields.Date.today()
        warning_date = today + timedelta(days=30)  # Alerte 30 jours avant
        
        expiring_cards = self.search([
            ('date_expiration', '<=', warning_date),
            ('date_expiration', '>=', today),
            ('state', '=', 'active'),
        ])
        
        for carte in expiring_cards:
            # Envoyer une notification ou créer une activité
            carte.activity_schedule(
                'mail.mail_activity_data_todo',
                summary=_('Carte expirante'),
                note=_('La carte %s expire le %s') % (
                    carte.numero_carte, 
                    carte.date_expiration
                ),
                user_id=self.env.user.id,
            )

    @api.model
    def _cron_expire_cards(self):
        """Cron pour marquer les cartes expirées"""
        today = fields.Date.today()
        
        expired_cards = self.search([
            ('date_expiration', '<', today),
            ('state', '=', 'active'),
        ])
        
        expired_cards.write({'state': 'expired'})