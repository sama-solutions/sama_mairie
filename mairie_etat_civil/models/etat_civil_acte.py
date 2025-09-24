# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class EtatCivilActe(models.Model):
    _name = 'etat_civil.acte'
    _description = 'Acte d\'État Civil'
    _order = 'date_acte desc, numero_registre desc'
    _rec_name = 'name'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # Identification
    name = fields.Char(
        string='Numéro d\'Acte',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('Nouveau')
    )
    
    type_acte = fields.Selection([
        ('naissance', 'Naissance'),
        ('mariage', 'Mariage'),
        ('deces', 'Décès'),
        ('reconnaissance', 'Reconnaissance'),
        ('adoption', 'Adoption'),
        ('divorce', 'Divorce'),
    ], string='Type d\'Acte', required=True, tracking=True)
    
    # Dates importantes
    date_acte = fields.Date(
        string='Date de l\'Acte',
        required=True,
        tracking=True,
        help="Date à laquelle l'événement s'est produit"
    )
    
    date_declaration = fields.Date(
        string='Date de Déclaration',
        tracking=True,
        help="Date à laquelle l'acte a été déclaré"
    )
    
    date_enregistrement = fields.Date(
        string='Date d\'Enregistrement',
        default=fields.Date.today,
        required=True,
        tracking=True
    )
    
    # Registre
    registre_id = fields.Many2one(
        'etat_civil.registre',
        string='Registre',
        required=True,
        tracking=True
    )
    
    numero_registre = fields.Integer(
        string='Numéro dans le Registre',
        required=True,
        tracking=True
    )
    
    # Statut
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('valide', 'Validé'),
        ('transcrit', 'Transcrit'),
        ('annule', 'Annulé'),
    ], string='État', default='brouillon', required=True, tracking=True)
    
    # Relations principales
    personne_principale_id = fields.Many2one(
        'res.partner',
        string='Personne Principale',
        required=True,
        help="Personne concernée par l'acte (nouveau-né, époux/épouse, défunt)"
    )
    
    declarant_id = fields.Many2one(
        'res.partner',
        string='Déclarant',
        required=True,
        help="Personne qui déclare l'acte"
    )
    
    officier_id = fields.Many2one(
        'res.users',
        string='Officier d\'État Civil',
        default=lambda self: self.env.user,
        required=True,
        tracking=True
    )
    
    # Informations complémentaires
    lieu_acte = fields.Char(
        string='Lieu de l\'Acte',
        required=True,
        help="Lieu où s'est déroulé l'événement"
    )
    
    observations = fields.Text(
        string='Observations',
        help="Observations particulières sur l'acte"
    )
    
    # Relations spécialisées
    naissance_id = fields.One2many(
        'etat_civil.naissance',
        'acte_id',
        string='Détails Naissance'
    )
    
    mariage_id = fields.One2many(
        'etat_civil.mariage',
        'acte_id',
        string='Détails Mariage'
    )
    
    deces_id = fields.One2many(
        'etat_civil.deces',
        'acte_id',
        string='Détails Décès'
    )
    
    # Mentions marginales
    mention_ids = fields.One2many(
        'etat_civil.mention',
        'acte_id',
        string='Mentions Marginales'
    )
    
    # Délivrances
    delivrance_ids = fields.One2many(
        'etat_civil.delivrance',
        'acte_id',
        string='Délivrances'
    )
    
    # Champs calculés
    nb_mentions = fields.Integer(
        string='Nombre de Mentions',
        compute='_compute_nb_mentions',
        store=True
    )
    
    nb_delivrances = fields.Integer(
        string='Nombre de Délivrances',
        compute='_compute_nb_delivrances',
        store=True
    )
    
    delai_declaration = fields.Integer(
        string='Délai de Déclaration (jours)',
        compute='_compute_delai_declaration',
        store=True,
        help="Nombre de jours entre l'acte et sa déclaration"
    )
    
    # Champs de contrôle
    active = fields.Boolean(string='Actif', default=True)
    company_id = fields.Many2one(
        'res.company',
        string='Municipalité',
        default=lambda self: self.env.company
    )
    
    # Contraintes SQL
    _sql_constraints = [
        ('unique_numero_registre', 
         'UNIQUE(registre_id, numero_registre)', 
         'Le numéro dans le registre doit être unique !'),
        ('check_date_acte', 
         'CHECK(date_acte <= date_enregistrement)', 
         'La date de l\'acte ne peut pas être postérieure à la date d\'enregistrement !'),
    ]

    @api.depends('mention_ids')
    def _compute_nb_mentions(self):
        """Calcule le nombre de mentions marginales"""
        for acte in self:
            acte.nb_mentions = len(acte.mention_ids)

    @api.depends('delivrance_ids')
    def _compute_nb_delivrances(self):
        """Calcule le nombre de délivrances"""
        for acte in self:
            acte.nb_delivrances = len(acte.delivrance_ids.filtered(lambda d: d.state == 'delivre'))

    @api.depends('date_acte', 'date_declaration')
    def _compute_delai_declaration(self):
        """Calcule le délai de déclaration"""
        for acte in self:
            if acte.date_acte and acte.date_declaration:
                delta = acte.date_declaration - acte.date_acte
                acte.delai_declaration = delta.days
            else:
                acte.delai_declaration = 0

    @api.model
    def create(self, vals):
        """Surcharge de la création pour générer le numéro d'acte"""
        if vals.get('name', _('Nouveau')) == _('Nouveau'):
            vals['name'] = self._generate_numero_acte(vals.get('type_acte'), vals.get('registre_id'))
        
        # Générer le numéro dans le registre si non fourni
        if not vals.get('numero_registre') and vals.get('registre_id'):
            registre = self.env['etat_civil.registre'].browse(vals['registre_id'])
            vals['numero_registre'] = registre._get_next_numero()
        
        return super().create(vals)

    def _generate_numero_acte(self, type_acte, registre_id):
        """Génère un numéro d'acte unique"""
        if not type_acte or not registre_id:
            return _('Nouveau')
        
        registre = self.env['etat_civil.registre'].browse(registre_id)
        sequence_code = f'etat_civil.acte.{type_acte}'
        
        # Créer la séquence si elle n'existe pas
        sequence = self.env['ir.sequence'].search([('code', '=', sequence_code)], limit=1)
        if not sequence:
            sequence = self.env['ir.sequence'].create({
                'name': f'Acte {type_acte.title()}',
                'code': sequence_code,
                'prefix': f'{type_acte[0].upper()}{registre.annee}/',
                'padding': 4,
                'number_increment': 1,
            })
        
        return sequence.next_by_code(sequence_code)

    @api.onchange('type_acte')
    def _onchange_type_acte(self):
        """Met à jour le registre selon le type d'acte"""
        if self.type_acte:
            # Chercher un registre ouvert pour ce type d'acte
            registre = self.env['etat_civil.registre'].search([
                ('type_acte', '=', self.type_acte),
                ('state', '=', 'ouvert'),
                ('annee', '=', datetime.now().year)
            ], limit=1)
            
            if registre:
                self.registre_id = registre
            else:
                # Créer un nouveau registre si nécessaire
                self.registre_id = self._create_registre_if_needed()

    def _create_registre_if_needed(self):
        """Crée un nouveau registre si nécessaire"""
        if not self.type_acte:
            return False
        
        annee_courante = datetime.now().year
        registre = self.env['etat_civil.registre'].create({
            'name': f'Registre {self.type_acte.title()} {annee_courante}',
            'type_acte': self.type_acte,
            'annee': annee_courante,
        })
        return registre

    @api.constrains('date_acte', 'type_acte', 'date_declaration')
    def _check_delai_declaration(self):
        """Vérifie le délai de déclaration selon le type d'acte"""
        for acte in self:
            if acte.type_acte == 'naissance' and acte.date_declaration:
                delai = (acte.date_declaration - acte.date_acte).days
                if delai > 30:
                    raise ValidationError(_(
                        "La déclaration de naissance doit être faite dans les 30 jours. "
                        "Délai actuel: %d jours"
                    ) % delai)
            
            elif acte.type_acte == 'deces' and acte.date_declaration:
                delai = (acte.date_declaration - acte.date_acte).days
                if delai > 3:
                    raise ValidationError(_(
                        "La déclaration de décès doit être faite dans les 3 jours. "
                        "Délai actuel: %d jours"
                    ) % delai)

    @api.constrains('date_acte')
    def _check_date_acte(self):
        """Vérifie que la date de l'acte est cohérente"""
        for acte in self:
            if acte.date_acte > fields.Date.today():
                raise ValidationError(_("La date de l'acte ne peut pas être dans le futur."))
            
            # Vérifier que la date n'est pas trop ancienne (plus de 100 ans)
            date_limite = fields.Date.today() - timedelta(days=36500)  # ~100 ans
            if acte.date_acte < date_limite:
                raise ValidationError(_("La date de l'acte semble trop ancienne."))

    def action_valider(self):
        """Valide l'acte d'état civil"""
        for acte in self:
            if acte.state != 'brouillon':
                raise UserError(_("Seuls les actes en brouillon peuvent être validés."))
            
            # Vérifications avant validation
            acte._check_completude()
            
            acte.write({
                'state': 'valide',
                'date_enregistrement': fields.Date.today()
            })
            
            # Envoyer une notification
            acte._send_validation_notification()

    def action_transcrire(self):
        """Transcrit l'acte (pour les actes étrangers)"""
        for acte in self:
            if acte.state != 'valide':
                raise UserError(_("Seuls les actes validés peuvent être transcrits."))
            
            acte.state = 'transcrit'

    def action_annuler(self):
        """Annule l'acte"""
        for acte in self:
            if acte.state == 'annule':
                raise UserError(_("L'acte est déjà annulé."))
            
            acte.state = 'annule'

    def action_remettre_en_brouillon(self):
        """Remet l'acte en brouillon"""
        for acte in self:
            if acte.state not in ['valide', 'transcrit']:
                raise UserError(_("Impossible de remettre cet acte en brouillon."))
            
            acte.state = 'brouillon'

    def _check_completude(self):
        """Vérifie que l'acte est complet avant validation"""
        for acte in self:
            if not acte.personne_principale_id:
                raise ValidationError(_("La personne principale doit être renseignée."))
            
            if not acte.declarant_id:
                raise ValidationError(_("Le déclarant doit être renseigné."))
            
            if not acte.lieu_acte:
                raise ValidationError(_("Le lieu de l'acte doit être renseigné."))
            
            # Vérifications spécifiques par type
            if acte.type_acte == 'naissance' and not acte.naissance_id:
                raise ValidationError(_("Les détails de naissance doivent être renseignés."))
            
            elif acte.type_acte == 'mariage' and not acte.mariage_id:
                raise ValidationError(_("Les détails de mariage doivent être renseignés."))
            
            elif acte.type_acte == 'deces' and not acte.deces_id:
                raise ValidationError(_("Les détails de décès doivent être renseignés."))

    def _send_validation_notification(self):
        """Envoie une notification de validation"""
        for acte in self:
            # Notification à l'officier d'état civil
            acte.message_post(
                body=_("L'acte %s a été validé par %s") % (acte.name, self.env.user.name),
                message_type='notification'
            )

    def action_ajouter_mention(self):
        """Ouvre l'assistant pour ajouter une mention marginale"""
        self.ensure_one()
        return {
            'name': _('Ajouter une Mention Marginale'),
            'type': 'ir.actions.act_window',
            'res_model': 'etat_civil.mention',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_acte_id': self.id,
                'default_date_mention': fields.Date.today(),
            }
        }

    def action_delivrer_extrait(self):
        """Ouvre l'assistant pour délivrer un extrait"""
        self.ensure_one()
        return {
            'name': _('Délivrer un Extrait'),
            'type': 'ir.actions.act_window',
            'res_model': 'etat_civil.delivrance',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_acte_id': self.id,
                'default_type_delivrance': 'extrait',
                'default_date_demande': fields.Date.today(),
            }
        }

    def action_imprimer_acte(self):
        """Imprime l'acte officiel"""
        self.ensure_one()
        if self.state not in ['valide', 'transcrit']:
            raise UserError(_("Seuls les actes validés peuvent être imprimés."))
        
        # Retourner l'action d'impression selon le type d'acte
        report_name = f'mairie_etat_civil.report_acte_{self.type_acte}'
        return self.env.ref(report_name).report_action(self)

    @api.model
    def get_statistiques_periode(self, date_debut, date_fin):
        """Retourne les statistiques pour une période donnée"""
        domain = [
            ('date_acte', '>=', date_debut),
            ('date_acte', '<=', date_fin),
            ('state', 'in', ['valide', 'transcrit'])
        ]
        
        actes = self.search(domain)
        
        stats = {}
        for type_acte in ['naissance', 'mariage', 'deces']:
            actes_type = actes.filtered(lambda a: a.type_acte == type_acte)
            stats[type_acte] = {
                'nombre': len(actes_type),
                'delai_moyen': sum(actes_type.mapped('delai_declaration')) / len(actes_type) if actes_type else 0
            }
        
        return stats