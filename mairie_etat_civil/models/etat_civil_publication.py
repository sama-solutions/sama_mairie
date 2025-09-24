# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime
import logging

_logger = logging.getLogger(__name__)


class EtatCivilPublication(models.Model):
    _name = 'etat_civil.publication'
    _description = 'Publication de Bans de Mariage'
    _order = 'date_publication desc, numero_publication'
    _rec_name = 'name'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # Identification
    name = fields.Char(
        string='Référence',
        compute='_compute_name',
        store=True
    )
    
    # Relation avec le mariage
    mariage_id = fields.Many2one(
        'etat_civil.mariage',
        string='Mariage',
        required=True,
        ondelete='cascade'
    )
    
    # Informations de publication
    numero_publication = fields.Integer(
        string='Numéro de Publication',
        required=True,
        help="1ère, 2ème ou 3ème publication"
    )
    
    date_publication = fields.Date(
        string='Date de Publication',
        required=True,
        tracking=True
    )
    
    lieu_publication = fields.Char(
        string='Lieu de Publication',
        required=True,
        default='Mairie',
        help="Lieu où la publication est affichée"
    )
    
    # Statut
    state = fields.Selection([
        ('programmee', 'Programmée'),
        ('publiee', 'Publiée'),
        ('opposition', 'Opposition'),
    ], string='État', default='programmee', required=True, tracking=True)
    
    # Dates de gestion
    date_affichage = fields.Date(
        string='Date d\'Affichage',
        tracking=True,
        help="Date effective d'affichage de la publication"
    )
    
    date_retrait = fields.Date(
        string='Date de Retrait',
        help="Date de retrait de l'affichage"
    )
    
    # Agent responsable
    agent_publication_id = fields.Many2one(
        'res.users',
        string='Agent de Publication',
        tracking=True
    )
    
    # Opposition
    opposition_date = fields.Date(
        string='Date d\'Opposition',
        tracking=True
    )
    
    opposition_motif = fields.Text(
        string='Motif d\'Opposition'
    )
    
    opposition_auteur = fields.Char(
        string='Auteur de l\'Opposition',
        help="Personne ayant fait opposition"
    )
    
    opposition_autorite = fields.Char(
        string='Autorité Compétente',
        help="Autorité devant statuer sur l'opposition"
    )
    
    # Informations complémentaires
    observations = fields.Text(
        string='Observations',
        help="Observations sur la publication"
    )
    
    # Champs calculés
    delai_publication = fields.Integer(
        string='Délai avant Mariage (jours)',
        compute='_compute_delai_publication'
    )
    
    duree_affichage = fields.Integer(
        string='Durée d\'Affichage (jours)',
        compute='_compute_duree_affichage'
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
        ('unique_numero_mariage', 
         'UNIQUE(mariage_id, numero_publication)', 
         'Le numéro de publication doit être unique pour un mariage !'),
        ('check_numero_publication', 
         'CHECK(numero_publication >= 1 AND numero_publication <= 3)', 
         'Le numéro de publication doit être entre 1 et 3 !'),
    ]

    @api.depends('mariage_id', 'numero_publication', 'date_publication')
    def _compute_name(self):
        """Calcule la référence de la publication"""
        for publication in self:
            if publication.mariage_id and publication.numero_publication:
                epoux = publication.mariage_id.nom_complet_epoux
                epouse = publication.mariage_id.nom_complet_epouse
                publication.name = f"Publication {publication.numero_publication} - {epoux} & {epouse}"
            else:
                publication.name = "Nouvelle Publication"

    @api.depends('date_publication', 'mariage_id.date_mariage')
    def _compute_delai_publication(self):
        """Calcule le délai entre la publication et le mariage"""
        for publication in self:
            if publication.date_publication and publication.mariage_id.date_mariage:
                delta = publication.mariage_id.date_mariage.date() - publication.date_publication
                publication.delai_publication = delta.days
            else:
                publication.delai_publication = 0

    @api.depends('date_affichage', 'date_retrait')
    def _compute_duree_affichage(self):
        """Calcule la durée d'affichage"""
        for publication in self:
            if publication.date_affichage and publication.date_retrait:
                delta = publication.date_retrait - publication.date_affichage
                publication.duree_affichage = delta.days
            elif publication.date_affichage:
                delta = fields.Date.today() - publication.date_affichage
                publication.duree_affichage = delta.days
            else:
                publication.duree_affichage = 0

    @api.constrains('date_publication', 'mariage_id')
    def _check_date_publication(self):
        """Vérifie la cohérence de la date de publication"""
        for publication in self:
            if publication.date_publication and publication.mariage_id.date_mariage:
                # La publication doit être antérieure au mariage
                if publication.date_publication >= publication.mariage_id.date_mariage.date():
                    raise ValidationError(_(
                        "La date de publication doit être antérieure à la date du mariage."
                    ))
                
                # Délai minimum selon le numéro de publication
                delai_minimum = {1: 21, 2: 14, 3: 7}  # jours avant le mariage
                delai_requis = delai_minimum.get(publication.numero_publication, 7)
                
                if publication.delai_publication < delai_requis:
                    raise ValidationError(_(
                        "La %dème publication doit être faite au moins %d jours avant le mariage."
                    ) % (publication.numero_publication, delai_requis))

    @api.constrains('numero_publication', 'mariage_id')
    def _check_ordre_publications(self):
        """Vérifie l'ordre chronologique des publications"""
        for publication in self:
            if publication.numero_publication > 1:
                publication_precedente = self.search([
                    ('mariage_id', '=', publication.mariage_id.id),
                    ('numero_publication', '=', publication.numero_publication - 1)
                ])
                
                if publication_precedente and publication.date_publication <= publication_precedente.date_publication:
                    raise ValidationError(_(
                        "La %dème publication doit être postérieure à la %dème publication."
                    ) % (publication.numero_publication, publication.numero_publication - 1))

    @api.constrains('opposition_date', 'date_publication')
    def _check_opposition_date(self):
        """Vérifie la date d'opposition"""
        for publication in self:
            if publication.opposition_date:
                if publication.opposition_date < publication.date_publication:
                    raise ValidationError(_(
                        "La date d'opposition ne peut pas être antérieure à la date de publication."
                    ))

    def action_publier(self):
        """Publie les bans"""
        for publication in self:
            if publication.state != 'programmee':
                raise UserError(_("Seules les publications programmées peuvent être publiées."))
            
            if publication.date_publication > fields.Date.today():
                raise UserError(_("La date de publication n'est pas encore arrivée."))
            
            publication.write({
                'state': 'publiee',
                'date_affichage': fields.Date.today(),
                'agent_publication_id': self.env.user.id
            })
            
            # Notification
            publication.message_post(
                body=_("Publication %d effectuée par %s") % (
                    publication.numero_publication, self.env.user.name
                ),
                message_type='notification'
            )

    def action_faire_opposition(self):
        """Enregistre une opposition"""
        self.ensure_one()
        
        if self.state != 'publiee':
            raise UserError(_("L'opposition ne peut être faite que sur une publication publiée."))
        
        return {
            'name': _('Enregistrer une Opposition'),
            'type': 'ir.actions.act_window',
            'res_model': 'etat_civil.publication',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_state': 'opposition',
                'default_opposition_date': fields.Date.today(),
            }
        }

    def action_lever_opposition(self):
        """Lève l'opposition"""
        for publication in self:
            if publication.state != 'opposition':
                raise UserError(_("Il n'y a pas d'opposition à lever."))
            
            publication.write({
                'state': 'publiee',
                'opposition_date': False,
                'opposition_motif': False,
                'opposition_auteur': False,
            })
            
            # Mettre à jour le mariage
            publication.mariage_id.write({
                'opposition': False,
                'opposition_levee': True
            })

    def action_retirer_affichage(self):
        """Retire l'affichage"""
        for publication in self:
            if publication.state != 'publiee':
                raise UserError(_("Seules les publications publiées peuvent être retirées."))
            
            if not publication.date_affichage:
                raise UserError(_("La publication n'a pas encore été affichée."))
            
            publication.date_retrait = fields.Date.today()

    def action_imprimer_publication(self):
        """Imprime la publication"""
        self.ensure_one()
        return self.env.ref('mairie_etat_civil.report_publication_bans').report_action(self)

    @api.model
    def verifier_oppositions_expirees(self):
        """Vérifie les oppositions expirées (à exécuter périodiquement)"""
        # Les oppositions expirent après 1 an
        date_limite = fields.Date.today() - timedelta(days=365)
        
        oppositions_expirees = self.search([
            ('state', '=', 'opposition'),
            ('opposition_date', '<=', date_limite)
        ])
        
        for opposition in oppositions_expirees:
            opposition.action_lever_opposition()
            _logger.info(f"Opposition expirée levée automatiquement: {opposition.name}")

    @api.model
    def get_publications_du_jour(self):
        """Retourne les publications à effectuer aujourd'hui"""
        return self.search([
            ('date_publication', '=', fields.Date.today()),
            ('state', '=', 'programmee')
        ])

    @api.model
    def get_publications_en_cours(self):
        """Retourne les publications en cours d'affichage"""
        return self.search([
            ('state', '=', 'publiee'),
            ('date_affichage', '!=', False),
            ('date_retrait', '=', False)
        ])

    def get_contenu_publication(self):
        """Retourne le contenu de la publication pour affichage"""
        self.ensure_one()
        
        mariage = self.mariage_id
        
        contenu = f"""
PUBLICATION DE BANS DE MARIAGE
{self.numero_publication}ème PUBLICATION

Il y a projet de mariage entre :

Monsieur {mariage.nom_complet_epoux}
{mariage.epoux_age} ans, {mariage.epoux_situation_anterieure}

et

Madame {mariage.nom_complet_epouse}
{mariage.epouse_age} ans, {mariage.epouse_situation_anterieure}

Le mariage aura lieu le {mariage.date_mariage.strftime('%d/%m/%Y à %H:%M')}
à {mariage.lieu_mariage}

Toute personne qui connaîtrait des empêchements à ce mariage
est tenue d'en faire la déclaration à la mairie.

Publié le {self.date_publication.strftime('%d/%m/%Y')}
        """
        
        return contenu.strip()