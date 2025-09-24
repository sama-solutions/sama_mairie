# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class UrbanismeAutorisation(models.Model):
    """Modèle pour les autorisations d'urbanisme délivrées"""
    
    _name = 'urbanisme.autorisation'
    _description = 'Autorisation d\'Urbanisme'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_delivrance desc'
    _rec_name = 'name'

    # ========== CHAMPS PRINCIPAUX ==========
    
    name = fields.Char(
        string='Numéro d\'autorisation',
        required=True,
        copy=False,
        readonly=True,
        default='/',
        tracking=True,
        help="Numéro unique de l'autorisation"
    )
    
    dossier_id = fields.Many2one(
        'urbanisme.dossier',
        string='Dossier',
        required=True,
        ondelete='cascade',
        tracking=True,
        help="Dossier d'urbanisme associé"
    )
    
    type_autorisation = fields.Selection([
        ('cui', 'Certificat d\'Urbanisme d\'Information'),
        ('cuo', 'Certificat d\'Urbanisme Opérationnel'),
        ('pc_individuel', 'Permis de Construire Individuel'),
        ('pc_collectif', 'Permis de Construire Collectif'),
        ('pc_commercial', 'Permis de Construire Commercial'),
        ('autorisation_lotir', 'Autorisation de Lotir'),
        ('declaration_prealable', 'Déclaration Préalable'),
        ('certificat_conformite', 'Certificat de Conformité'),
    ], string='Type d\'autorisation', required=True, tracking=True,
       help="Type d'autorisation d'urbanisme")
    
    # ========== STATUT ==========
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('en_cours', 'En cours'),
        ('accorde', 'Accordé'),
        ('refuse', 'Refusé'),
        ('perime', 'Périmé'),
        ('annule', 'Annulé'),
    ], string='Statut', default='draft', tracking=True,
       help="Statut de l'autorisation")
    
    # ========== DATES ==========
    
    date_delivrance = fields.Date(
        string='Date de délivrance',
        tracking=True,
        help="Date de délivrance de l'autorisation"
    )
    
    date_expiration = fields.Date(
        string='Date d\'expiration',
        compute='_compute_date_expiration',
        store=True,
        help="Date d'expiration de l'autorisation"
    )
    
    duree_validite = fields.Integer(
        string='Durée de validité (mois)',
        compute='_compute_duree_validite',
        help="Durée de validité en mois selon la réglementation"
    )
    
    # ========== INFORMATIONS DU DOSSIER (RELATED) ==========
    
    demandeur_id = fields.Many2one(
        related='dossier_id.demandeur_id',
        string='Demandeur',
        readonly=True,
        store=True
    )
    
    adresse_projet = fields.Text(
        related='dossier_id.adresse_projet',
        string='Adresse du projet',
        readonly=True,
        store=True
    )
    
    parcelle_cadastrale = fields.Char(
        related='dossier_id.parcelle_cadastrale',
        string='Référence cadastrale',
        readonly=True,
        store=True
    )
    
    # ========== DÉTAILS TECHNIQUES ==========
    
    surface_plancher = fields.Float(
        string='Surface de plancher autorisée (m²)',
        digits=(10, 2),
        help="Surface de plancher autorisée"
    )
    
    hauteur_max = fields.Float(
        string='Hauteur maximale autorisée (m)',
        digits=(5, 2),
        help="Hauteur maximale autorisée pour la construction"
    )
    
    nombre_logements = fields.Integer(
        string='Nombre de logements autorisés',
        help="Nombre de logements autorisés"
    )
    
    coefficient_emprise = fields.Float(
        string='Coefficient d\'emprise au sol',
        digits=(3, 2),
        help="Coefficient d'emprise au sol autorisé"
    )
    
    coefficient_occupation = fields.Float(
        string='Coefficient d\'occupation des sols (COS)',
        digits=(3, 2),
        help="Coefficient d'occupation des sols autorisé"
    )
    
    # ========== PRESCRIPTIONS ==========
    
    prescriptions = fields.Text(
        string='Prescriptions',
        help="Prescriptions et conditions particulières"
    )
    
    servitudes = fields.Text(
        string='Servitudes',
        help="Servitudes applicables au terrain"
    )
    
    contraintes_techniques = fields.Text(
        string='Contraintes techniques',
        help="Contraintes techniques à respecter"
    )
    
    # ========== TAXES ET REDEVANCES ==========
    
    taxe_amenagement = fields.Float(
        string='Taxe d\'aménagement (FCFA)',
        digits=(12, 0),
        help="Montant de la taxe d'aménagement"
    )
    
    redevance_archeologie = fields.Float(
        string='Redevance d\'archéologie préventive (FCFA)',
        digits=(12, 0),
        help="Montant de la redevance d'archéologie préventive"
    )
    
    autres_taxes = fields.Float(
        string='Autres taxes (FCFA)',
        digits=(12, 0),
        help="Montant des autres taxes applicables"
    )
    
    total_taxes = fields.Float(
        string='Total des taxes (FCFA)',
        compute='_compute_total_taxes',
        store=True,
        help="Montant total des taxes et redevances"
    )
    
    # ========== DOCUMENTS GÉNÉRÉS ==========
    
    arrete_ids = fields.Many2many(
        'ir.attachment',
        'urbanisme_autorisation_arrete_rel',
        'autorisation_id',
        'attachment_id',
        string='Arrêtés',
        help="Arrêtés municipaux générés"
    )
    
    certificat_ids = fields.Many2many(
        'ir.attachment',
        'urbanisme_autorisation_certificat_rel',
        'autorisation_id',
        'attachment_id',
        string='Certificats',
        help="Certificats générés"
    )
    
    # ========== SUIVI ==========
    
    signataire_id = fields.Many2one(
        'res.users',
        string='Signataire',
        help="Autorité signataire de l'autorisation"
    )
    
    observations = fields.Text(
        string='Observations',
        help="Observations particulières"
    )
    
    # ========== CHAMPS CALCULÉS ==========
    
    jours_avant_expiration = fields.Integer(
        string='Jours avant expiration',
        compute='_compute_jours_avant_expiration',
        help="Nombre de jours avant expiration"
    )
    
    expire_bientot = fields.Boolean(
        string='Expire bientôt',
        compute='_compute_expire_bientot',
        help="Indique si l'autorisation expire dans moins de 30 jours"
    )
    
    # ========== MÉTHODES DE CALCUL ==========
    
    @api.depends('type_autorisation')
    def _compute_duree_validite(self):
        """Calcule la durée de validité selon le type d'autorisation"""
        durees = {
            'cui': 18,  # 18 mois
            'cuo': 18,  # 18 mois
            'pc_individuel': 36,  # 3 ans
            'pc_collectif': 36,   # 3 ans
            'pc_commercial': 36,  # 3 ans
            'autorisation_lotir': 60,  # 5 ans
            'declaration_prealable': 36,  # 3 ans
            'certificat_conformite': 0,   # Pas d'expiration
        }
        
        for record in self:
            record.duree_validite = durees.get(record.type_autorisation, 36)
    
    @api.depends('date_delivrance', 'duree_validite')
    def _compute_date_expiration(self):
        """Calcule la date d'expiration"""
        for record in self:
            if record.date_delivrance and record.duree_validite > 0:
                record.date_expiration = record.date_delivrance + timedelta(days=record.duree_validite * 30)
            else:
                record.date_expiration = False
    
    @api.depends('taxe_amenagement', 'redevance_archeologie', 'autres_taxes')
    def _compute_total_taxes(self):
        """Calcule le total des taxes"""
        for record in self:
            record.total_taxes = (record.taxe_amenagement + 
                                record.redevance_archeologie + 
                                record.autres_taxes)
    
    @api.depends('date_expiration')
    def _compute_jours_avant_expiration(self):
        """Calcule le nombre de jours avant expiration"""
        for record in self:
            if record.date_expiration and record.state == 'accorde':
                delta = record.date_expiration - fields.Date.today()
                record.jours_avant_expiration = delta.days
            else:
                record.jours_avant_expiration = 0
    
    @api.depends('jours_avant_expiration')
    def _compute_expire_bientot(self):
        """Détermine si l'autorisation expire bientôt"""
        for record in self:
            record.expire_bientot = (record.jours_avant_expiration > 0 and 
                                   record.jours_avant_expiration <= 30)
    
    # ========== MÉTHODES CRUD ==========
    
    @api.model
    def create(self, vals):
        """Génère automatiquement le numéro d'autorisation"""
        if vals.get('name', '/') == '/':
            type_auth = vals.get('type_autorisation', 'cui')
            sequence_code = f'urbanisme.autorisation.{type_auth}'
            vals['name'] = self.env['ir.sequence'].next_by_code(sequence_code) or '/'
        
        return super().create(vals)
    
    # ========== CONTRAINTES ==========
    
    @api.constrains('surface_plancher')
    def _check_surface_plancher(self):
        """Vérifie la cohérence de la surface de plancher"""
        for record in self:
            if record.surface_plancher and record.surface_plancher <= 0:
                raise ValidationError(_("La surface de plancher doit être positive."))
    
    @api.constrains('hauteur_max')
    def _check_hauteur_max(self):
        """Vérifie la hauteur maximale"""
        for record in self:
            if record.hauteur_max and record.hauteur_max <= 0:
                raise ValidationError(_("La hauteur maximale doit être positive."))
    
    @api.constrains('coefficient_emprise', 'coefficient_occupation')
    def _check_coefficients(self):
        """Vérifie les coefficients d'urbanisme"""
        for record in self:
            if record.coefficient_emprise and (record.coefficient_emprise < 0 or record.coefficient_emprise > 1):
                raise ValidationError(_("Le coefficient d'emprise doit être entre 0 et 1."))
            
            if record.coefficient_occupation and record.coefficient_occupation < 0:
                raise ValidationError(_("Le coefficient d'occupation doit être positif."))
    
    @api.constrains('date_delivrance', 'date_expiration')
    def _check_dates(self):
        """Vérifie la cohérence des dates"""
        for record in self:
            if record.date_delivrance and record.date_expiration:
                if record.date_expiration <= record.date_delivrance:
                    raise ValidationError(_(
                        "La date d'expiration doit être postérieure à la date de délivrance."
                    ))
    
    # ========== ACTIONS MÉTIER ==========
    
    def action_accorder(self):
        """Accorde l'autorisation"""
        for record in self:
            if record.state != 'en_cours':
                raise UserError(_("L'autorisation doit être en cours pour être accordée."))
            
            record.write({
                'state': 'accorde',
                'date_delivrance': fields.Date.today(),
                'signataire_id': self.env.user.id
            })
            
            # Générer les documents
            record._generate_documents()
    
    def action_refuser(self):
        """Refuse l'autorisation"""
        for record in self:
            if record.state != 'en_cours':
                raise UserError(_("L'autorisation doit être en cours pour être refusée."))
            
            record.state = 'refuse'
    
    def action_annuler(self):
        """Annule l'autorisation"""
        for record in self:
            if record.state not in ['accorde', 'perime']:
                raise UserError(_("Seules les autorisations accordées ou périmées peuvent être annulées."))
            
            record.state = 'annule'
    
    def action_renouveler(self):
        """Renouvelle l'autorisation"""
        for record in self:
            if record.state != 'perime':
                raise UserError(_("Seules les autorisations périmées peuvent être renouvelées."))
            
            # Créer une nouvelle autorisation
            new_vals = {
                'dossier_id': record.dossier_id.id,
                'type_autorisation': record.type_autorisation,
                'surface_plancher': record.surface_plancher,
                'hauteur_max': record.hauteur_max,
                'nombre_logements': record.nombre_logements,
                'prescriptions': record.prescriptions,
                'state': 'en_cours',
            }
            
            new_autorisation = self.create(new_vals)
            
            return {
                'type': 'ir.actions.act_window',
                'name': _('Autorisation Renouvelée'),
                'res_model': 'urbanisme.autorisation',
                'res_id': new_autorisation.id,
                'view_mode': 'form',
                'target': 'current',
            }
    
    # ========== MÉTHODES PRIVÉES ==========
    
    def _generate_documents(self):
        """Génère les documents officiels"""
        for record in self:
            if record.type_autorisation in ['cui', 'cuo']:
                record._generate_certificat()
            elif 'pc_' in record.type_autorisation:
                record._generate_permis()
            elif record.type_autorisation == 'autorisation_lotir':
                record._generate_autorisation_lotir()
    
    def _generate_certificat(self):
        """Génère le certificat d'urbanisme"""
        # TODO: Implémenter la génération du certificat
        pass
    
    def _generate_permis(self):
        """Génère le permis de construire"""
        # TODO: Implémenter la génération du permis
        pass
    
    def _generate_autorisation_lotir(self):
        """Génère l'autorisation de lotir"""
        # TODO: Implémenter la génération de l'autorisation
        pass
    
    # ========== CRON JOBS ==========
    
    @api.model
    def _cron_check_expiration(self):
        """Vérifie les autorisations qui expirent et met à jour leur statut"""
        today = fields.Date.today()
        
        # Marquer comme périmées les autorisations expirées
        expired_authorizations = self.search([
            ('state', '=', 'accorde'),
            ('date_expiration', '<', today)
        ])
        
        if expired_authorizations:
            expired_authorizations.write({'state': 'perime'})
            _logger.info(f"Marqué {len(expired_authorizations)} autorisations comme périmées")
        
        # Envoyer des alertes pour les autorisations qui expirent bientôt
        soon_expired = self.search([
            ('state', '=', 'accorde'),
            ('expire_bientot', '=', True)
        ])
        
        for auth in soon_expired:
            auth._send_expiration_alert()
    
    def _send_expiration_alert(self):
        """Envoie une alerte d'expiration prochaine"""
        template = self.env.ref('mairie_urbanisme.mail_template_expiration_alert', False)
        if template:
            template.send_mail(self.id, force_send=True)
    
    # ========== MÉTHODES D'AFFICHAGE ==========
    
    def name_get(self):
        """Personnalise l'affichage du nom"""
        result = []
        for record in self:
            type_name = dict(record._fields['type_autorisation'].selection)[record.type_autorisation]
            name = f"{record.name} - {type_name}"
            result.append((record.id, name))
        return result