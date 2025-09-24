# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import re


class MairieCitoyen(models.Model):
    _name = 'mairie.citoyen'
    _description = 'Citoyen de la Mairie'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    # Champs de base
    name = fields.Char(
        string='Nom complet',
        required=True,
        help="Nom complet du citoyen"
    )
    
    image = fields.Image(
        string='Photo',
        help="Photo d'identité du citoyen"
    )
    
    cin = fields.Char(
        string='CIN (Numéro d\'Identification National)',
        required=True,
        tracking=True,
        help="Numéro d'identification national unique"
    )
    
    date_naissance = fields.Date(
        string='Date de Naissance',
        required=True,
        tracking=True
    )
    
    lieu_naissance = fields.Char(
        string='Lieu de Naissance',
        required=True,
        tracking=True
    )
    
    adresse = fields.Text(
        string='Adresse Complète',
        required=True,
        tracking=True
    )
    
    profession = fields.Char(
        string='Profession',
        tracking=True
    )
    
    # Champs calculés
    age = fields.Integer(
        string='Âge',
        compute='_compute_age',
        store=True
    )
    
    # Relations avec les partenaires (associations/entreprises)
    partner_id = fields.Many2one(
        'res.partner',
        string='Partenaire Associé',
        domain=[('is_company', '=', False)],
        help="Lien avec un partenaire pour les associations ou entreprises"
    )
    
    # Relations avec les cartes
    carte_ids = fields.One2many(
        'mairie.carte',
        'citoyen_id',
        string='Cartes'
    )
    
    carte_active_id = fields.Many2one(
        'mairie.carte',
        string='Carte Active',
        compute='_compute_carte_active',
        store=True
    )
    
    # Champs de contact
    email = fields.Char(
        string='Email',
        tracking=True
    )
    
    telephone = fields.Char(
        string='Téléphone',
        tracking=True
    )
    
    # Statut
    active = fields.Boolean(
        string='Actif',
        default=True,
        tracking=True
    )
    
    # Champs techniques
    qr_code_data = fields.Char(
        string='Données QR Code',
        compute='_compute_qr_code_data',
        store=True,
        help="Données encodées dans le QR code"
    )

    image_url = fields.Char(
        string='Image URL',
        compute='_compute_image_url'
    )

    @api.depends('date_naissance')
    def _compute_age(self):
        """Calcule l'âge du citoyen"""
        today = fields.Date.today()
        for record in self:
            if record.date_naissance:
                record.age = today.year - record.date_naissance.year - (
                    (today.month, today.day) < 
                    (record.date_naissance.month, record.date_naissance.day)
                )
            else:
                record.age = 0

    @api.depends('carte_ids', 'carte_ids.date_expiration', 'carte_ids.active')
    def _compute_carte_active(self):
        """Détermine la carte active (non expirée)"""
        today = fields.Date.today()
        for record in self:
            cartes_valides = record.carte_ids.filtered(
                lambda c: c.active and (
                    not c.date_expiration or c.date_expiration >= today
                )
            )
            record.carte_active_id = cartes_valides[:1] if cartes_valides else False

    @api.depends('cin', 'name')
    def _compute_qr_code_data(self):
        """Génère les données pour le QR code"""
        for record in self:
            if record.cin:
                record.qr_code_data = f"CITOYEN:{record.cin}:{record.name}"
            else:
                record.qr_code_data = ""

    def _compute_image_url(self):
        for record in self:
            record.image_url = f"/web/image?model=mairie.citoyen&id={record.id}&field=image"

    @api.constrains('cin')
    def _check_cin_unique(self):
        """Vérifie l'unicité du CIN"""
        for record in self:
            if record.cin:
                existing = self.search([
                    ('cin', '=', record.cin),
                    ('id', '!=', record.id)
                ])
                if existing:
                    raise ValidationError(
                        _("Le CIN '%s' est déjà utilisé par un autre citoyen.") % record.cin
                    )

    @api.constrains('cin')
    def _check_cin_format(self):
        """Vérifie le format du CIN (exemple pour le Sénégal)"""
        for record in self:
            if record.cin:
                # Format CIN sénégalais : 13 chiffres
                if not re.match(r'^\d{13}$', record.cin):
                    raise ValidationError(
                        _("Le CIN doit contenir exactement 13 chiffres.")
                    )

    @api.constrains('date_naissance')
    def _check_date_naissance(self):
        """Vérifie que la date de naissance est cohérente"""
        today = fields.Date.today()
        for record in self:
            if record.date_naissance:
                if record.date_naissance > today:
                    raise ValidationError(
                        _("La date de naissance ne peut pas être dans le futur.")
                    )
                
                # Vérification âge minimum (ex: 0 ans) et maximum (ex: 150 ans)
                age = today.year - record.date_naissance.year
                if age > 150:
                    raise ValidationError(
                        _("L'âge ne peut pas dépasser 150 ans.")
                    )

    def action_generer_carte(self):
        """Action pour générer une nouvelle carte"""
        self.ensure_one()
        
        # Désactiver les anciennes cartes
        self.carte_ids.write({'active': False})
        
        # Créer une nouvelle carte
        carte_vals = {
            'citoyen_id': self.id,
            'type_carte': 'citoyen',
            'duree_validite': '3_ans',
            'active': True,
        }
        
        carte = self.env['mairie.carte'].create(carte_vals)
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Carte Générée'),
            'res_model': 'mairie.carte',
            'res_id': carte.id,
            'view_mode': 'form',
            'target': 'current',
        }

    def action_renouveler_carte(self):
        """Action pour renouveler la carte active"""
        self.ensure_one()
        
        if not self.carte_active_id:
            raise ValidationError(
                _("Aucune carte active trouvée pour ce citoyen.")
            )
        
        return self.carte_active_id.action_renouveler()

    def action_imprimer_carte(self):
        """Action pour imprimer la carte active"""
        if self.carte_active_id:
            return self.carte_active_id.action_imprimer()
        else:
            raise UserError("Aucune carte active à imprimer pour ce citoyen.")
    
    def action_view_cartes(self):
        """Action pour voir toutes les cartes du citoyen"""
        action = self.env.ref('mairie_citoyen.action_mairie_carte').read()[0]
        action['domain'] = [('citoyen_id', '=', self.id)]
        action['context'] = {'default_citoyen_id': self.id}
        return action

    @api.model_create_multi
    def create(self, vals_list):
        """Surcharge de create pour créer automatiquement une carte"""
        citoyens = super().create(vals_list)
        
        for citoyen in citoyens:
            # Créer automatiquement une carte de citoyen
            self.env['mairie.carte'].create({
                'citoyen_id': citoyen.id,
                'type_carte': 'citoyen',
                'duree_validite': '3_ans',
                'active': True,
            })
        
        return citoyens

    def name_get(self):
        """Personnalise l'affichage du nom"""
        result = []
        for record in self:
            name = f"{record.name} ({record.cin})"
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(self, name, args=None, operator='ilike', limit=100, name_get_uid=None):
        """Permet la recherche par nom ou CIN"""
        args = args or []
        if name:
            domain = ['|', ('name', operator, name), ('cin', operator, name)]
            return self._search(domain + args, limit=limit, access_rights_uid=name_get_uid)
        return super()._name_search(name, args, operator, limit, name_get_uid)

    def get_portal_url(self, report_type=None, download=None, query_string=None, anchor=None):
        self.ensure_one()
        return f"/my/citizens/{self.id}"