# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime
import logging

_logger = logging.getLogger(__name__)


class EtatCivilMention(models.Model):
    _name = 'etat_civil.mention'
    _description = 'Mention Marginale'
    _order = 'date_mention desc'
    _rec_name = 'name'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # Identification
    name = fields.Char(
        string='Référence',
        compute='_compute_name',
        store=True
    )
    
    # Relation avec l'acte
    acte_id = fields.Many2one(
        'etat_civil.acte',
        string='Acte Concerné',
        required=True,
        ondelete='cascade',
        tracking=True
    )
    
    # Type de mention
    type_mention = fields.Selection([
        ('mariage', 'Mariage'),
        ('divorce', 'Divorce'),
        ('deces', 'Décès'),
        ('adoption', 'Adoption'),
        ('reconnaissance', 'Reconnaissance'),
        ('rectification', 'Rectification'),
        ('transcription', 'Transcription'),
        ('naturalisation', 'Naturalisation'),
        ('changement_nom', 'Changement de Nom'),
        ('autre', 'Autre'),
    ], string='Type de Mention', required=True, tracking=True)
    
    # Date et agent
    date_mention = fields.Date(
        string='Date de la Mention',
        default=fields.Date.today,
        required=True,
        tracking=True
    )
    
    agent_id = fields.Many2one(
        'res.users',
        string='Agent',
        default=lambda self: self.env.user,
        required=True,
        tracking=True
    )
    
    # Contenu de la mention
    contenu = fields.Text(
        string='Contenu de la Mention',
        required=True,
        help="Texte complet de la mention marginale"
    )
    
    # Références
    acte_reference_id = fields.Many2one(
        'etat_civil.acte',
        string='Acte de Référence',
        help="Acte qui justifie cette mention (ex: acte de mariage pour mention sur acte de naissance)"
    )
    
    reference_externe = fields.Char(
        string='Référence Externe',
        help="Référence d'un document externe (jugement, décret, etc.)"
    )
    
    numero_jugement = fields.Char(
        string='Numéro de Jugement',
        help="Pour les mentions basées sur une décision de justice"
    )
    
    tribunal = fields.Char(
        string='Tribunal',
        help="Tribunal ayant rendu la décision"
    )
    
    date_jugement = fields.Date(
        string='Date du Jugement'
    )
    
    # Autorité compétente
    autorite_competente = fields.Selection([
        ('maire', 'Maire'),
        ('officier_etat_civil', 'Officier d\'État Civil'),
        ('tribunal', 'Tribunal'),
        ('procureur', 'Procureur'),
        ('prefet', 'Préfet'),
        ('ministre', 'Ministre'),
        ('autre', 'Autre'),
    ], string='Autorité Compétente', help="Autorité ayant ordonné la mention")
    
    # Statut
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('valide', 'Validée'),
        ('annule', 'Annulée'),
    ], string='État', default='brouillon', required=True, tracking=True)
    
    # Informations spécifiques selon le type
    # Pour mariage
    conjoint_id = fields.Many2one(
        'res.partner',
        string='Conjoint',
        help="Pour les mentions de mariage"
    )
    
    date_mariage = fields.Date(
        string='Date du Mariage'
    )
    
    lieu_mariage = fields.Char(
        string='Lieu du Mariage'
    )
    
    # Pour divorce
    date_divorce = fields.Date(
        string='Date du Divorce'
    )
    
    type_divorce = fields.Selection([
        ('consentement', 'Consentement Mutuel'),
        ('contentieux', 'Contentieux'),
    ], string='Type de Divorce')
    
    # Pour décès
    date_deces = fields.Date(
        string='Date du Décès'
    )
    
    lieu_deces = fields.Char(
        string='Lieu du Décès'
    )
    
    # Pour adoption
    adoptant_ids = fields.Many2many(
        'res.partner',
        string='Adoptants'
    )
    
    type_adoption = fields.Selection([
        ('simple', 'Adoption Simple'),
        ('pleniere', 'Adoption Plénière'),
    ], string='Type d\'Adoption')
    
    # Pour reconnaissance
    parent_reconnaissant_id = fields.Many2one(
        'res.partner',
        string='Parent Reconnaissant'
    )
    
    date_reconnaissance = fields.Date(
        string='Date de Reconnaissance'
    )
    
    # Pour rectification
    ancien_contenu = fields.Text(
        string='Ancien Contenu',
        help="Contenu avant rectification"
    )
    
    nouveau_contenu = fields.Text(
        string='Nouveau Contenu',
        help="Contenu après rectification"
    )
    
    motif_rectification = fields.Text(
        string='Motif de Rectification'
    )
    
    # Validation
    validee_par_id = fields.Many2one(
        'res.users',
        string='Validée par',
        tracking=True
    )
    
    date_validation = fields.Date(
        string='Date de Validation',
        tracking=True
    )
    
    # Observations
    observations = fields.Text(
        string='Observations'
    )
    
    # Champs de contrôle
    active = fields.Boolean(string='Actif', default=True)
    company_id = fields.Many2one(
        'res.company',
        string='Municipalité',
        default=lambda self: self.env.company
    )

    @api.depends('type_mention', 'acte_id', 'date_mention')
    def _compute_name(self):
        """Calcule la référence de la mention"""
        for mention in self:
            if mention.acte_id and mention.type_mention:
                type_label = dict(mention._fields['type_mention'].selection)[mention.type_mention]
                mention.name = f"Mention {type_label} - {mention.acte_id.name}"
            else:
                mention.name = "Nouvelle Mention"

    @api.constrains('date_mention', 'acte_id')
    def _check_date_mention(self):
        """Vérifie que la date de mention est cohérente"""
        for mention in self:
            if mention.date_mention < mention.acte_id.date_enregistrement:
                raise ValidationError(_(
                    "La date de la mention ne peut pas être antérieure à la date d'enregistrement de l'acte."
                ))

    @api.constrains('type_mention', 'acte_reference_id')
    def _check_coherence_mention(self):
        """Vérifie la cohérence de la mention"""
        for mention in self:
            if mention.type_mention == 'mariage':
                if mention.acte_id.type_acte != 'naissance':
                    raise ValidationError(_(
                        "Une mention de mariage ne peut être portée que sur un acte de naissance."
                    ))
                if not mention.conjoint_id or not mention.date_mariage:
                    raise ValidationError(_(
                        "Pour une mention de mariage, le conjoint et la date doivent être renseignés."
                    ))
            
            elif mention.type_mention == 'deces':
                if mention.acte_id.type_acte not in ['naissance', 'mariage']:
                    raise ValidationError(_(
                        "Une mention de décès ne peut être portée que sur un acte de naissance ou de mariage."
                    ))
                if not mention.date_deces:
                    raise ValidationError(_(
                        "Pour une mention de décès, la date doit être renseignée."
                    ))

    @api.onchange('type_mention')
    def _onchange_type_mention(self):
        """Met à jour les champs selon le type de mention"""
        if self.type_mention:
            # Réinitialiser les champs spécifiques
            self.conjoint_id = False
            self.date_mariage = False
            self.date_divorce = False
            self.date_deces = False
            self.adoptant_ids = [(5, 0, 0)]
            self.parent_reconnaissant_id = False
            
            # Générer un contenu par défaut
            self._generer_contenu_defaut()

    def _generer_contenu_defaut(self):
        """Génère un contenu par défaut selon le type de mention"""
        if not self.type_mention or not self.acte_id:
            return
        
        personne = self.acte_id.personne_principale_id.name if self.acte_id.personne_principale_id else "la personne concernée"
        
        templates = {
            'mariage': f"Marié(e) le [DATE] à [LIEU] avec [CONJOINT]",
            'divorce': f"Divorcé(e) le [DATE] par jugement du tribunal de [TRIBUNAL]",
            'deces': f"Décédé(e) le [DATE] à [LIEU]",
            'adoption': f"Adopté(e) le [DATE] par [ADOPTANTS]",
            'reconnaissance': f"Reconnu(e) le [DATE] par [PARENT]",
            'rectification': f"Rectification ordonnée le [DATE] : [MOTIF]",
            'transcription': f"Transcription de l'acte étranger en date du [DATE]",
            'naturalisation': f"Naturalisé(e) français(e) par décret du [DATE]",
            'changement_nom': f"Changement de nom autorisé le [DATE]",
        }
        
        self.contenu = templates.get(self.type_mention, f"Mention {self.type_mention} du [DATE]")

    def action_valider(self):
        """Valide la mention marginale"""
        for mention in self:
            if mention.state != 'brouillon':
                raise UserError(_("Seules les mentions en brouillon peuvent être validées."))
            
            # Vérifications avant validation
            mention._check_completude()
            
            mention.write({
                'state': 'valide',
                'validee_par_id': self.env.user.id,
                'date_validation': fields.Date.today()
            })
            
            # Mettre à jour l'acte principal
            mention.acte_id.message_post(
                body=_("Mention marginale ajoutée : %s") % mention.contenu[:100],
                message_type='notification'
            )

    def action_annuler(self):
        """Annule la mention"""
        for mention in self:
            if mention.state == 'annule':
                raise UserError(_("La mention est déjà annulée."))
            
            mention.state = 'annule'

    def _check_completude(self):
        """Vérifie que la mention est complète"""
        for mention in self:
            if not mention.contenu:
                raise ValidationError(_("Le contenu de la mention doit être renseigné."))
            
            # Vérifications spécifiques selon le type
            if mention.type_mention == 'mariage':
                if not mention.conjoint_id or not mention.date_mariage:
                    raise ValidationError(_("Le conjoint et la date de mariage doivent être renseignés."))
            
            elif mention.type_mention == 'divorce':
                if not mention.date_divorce:
                    raise ValidationError(_("La date de divorce doit être renseignée."))
            
            elif mention.type_mention == 'deces':
                if not mention.date_deces:
                    raise ValidationError(_("La date de décès doit être renseignée."))
            
            elif mention.type_mention in ['rectification'] and mention.autorite_competente == 'tribunal':
                if not mention.numero_jugement or not mention.tribunal:
                    raise ValidationError(_("Le numéro de jugement et le tribunal doivent être renseignés."))

    def action_generer_contenu_automatique(self):
        """Génère automatiquement le contenu de la mention"""
        self.ensure_one()
        
        if not self.type_mention:
            raise UserError(_("Le type de mention doit être sélectionné."))
        
        personne = self.acte_id.personne_principale_id.name if self.acte_id.personne_principale_id else ""
        
        if self.type_mention == 'mariage' and self.conjoint_id and self.date_mariage:
            self.contenu = f"Marié(e) le {self.date_mariage.strftime('%d/%m/%Y')} " \
                          f"à {self.lieu_mariage or '[LIEU]'} avec {self.conjoint_id.name}"
        
        elif self.type_mention == 'divorce' and self.date_divorce:
            self.contenu = f"Divorcé(e) le {self.date_divorce.strftime('%d/%m/%Y')}"
            if self.numero_jugement:
                self.contenu += f" par jugement n°{self.numero_jugement}"
            if self.tribunal:
                self.contenu += f" du tribunal de {self.tribunal}"
        
        elif self.type_mention == 'deces' and self.date_deces:
            self.contenu = f"Décédé(e) le {self.date_deces.strftime('%d/%m/%Y')}"
            if self.lieu_deces:
                self.contenu += f" à {self.lieu_deces}"
        
        elif self.type_mention == 'reconnaissance' and self.parent_reconnaissant_id:
            self.contenu = f"Reconnu(e) le {self.date_reconnaissance.strftime('%d/%m/%Y') if self.date_reconnaissance else '[DATE]'} " \
                          f"par {self.parent_reconnaissant_id.name}"

    def action_imprimer_mention(self):
        """Imprime la mention marginale"""
        self.ensure_one()
        
        if self.state != 'valide':
            raise UserError(_("Seules les mentions validées peuvent être imprimées."))
        
        return self.env.ref('mairie_etat_civil.report_mention_marginale').report_action(self)

    @api.model
    def creer_mention_automatique(self, acte_source, type_mention, **kwargs):
        """Crée automatiquement une mention (appelée par d'autres modules)"""
        
        # Trouver l'acte cible selon le type de mention
        if type_mention == 'mariage':
            # Mention sur les actes de naissance des époux
            actes_cibles = []
            if 'epoux_id' in kwargs:
                acte_naissance_epoux = self.env['etat_civil.acte'].search([
                    ('type_acte', '=', 'naissance'),
                    ('personne_principale_id', '=', kwargs['epoux_id'])
                ], limit=1)
                if acte_naissance_epoux:
                    actes_cibles.append(acte_naissance_epoux)
            
            if 'epouse_id' in kwargs:
                acte_naissance_epouse = self.env['etat_civil.acte'].search([
                    ('type_acte', '=', 'naissance'),
                    ('personne_principale_id', '=', kwargs['epouse_id'])
                ], limit=1)
                if acte_naissance_epouse:
                    actes_cibles.append(acte_naissance_epouse)
            
            # Créer les mentions
            for acte_cible in actes_cibles:
                self.create({
                    'acte_id': acte_cible.id,
                    'type_mention': 'mariage',
                    'acte_reference_id': acte_source.id,
                    'conjoint_id': kwargs.get('epouse_id') if acte_cible.personne_principale_id.id == kwargs.get('epoux_id') else kwargs.get('epoux_id'),
                    'date_mariage': kwargs.get('date_mariage'),
                    'lieu_mariage': kwargs.get('lieu_mariage'),
                    'state': 'valide',
                    'validee_par_id': self.env.user.id,
                    'date_validation': fields.Date.today(),
                })
        
        elif type_mention == 'deces':
            # Mention sur l'acte de naissance et éventuellement de mariage
            actes_cibles = self.env['etat_civil.acte'].search([
                ('personne_principale_id', '=', kwargs.get('defunt_id')),
                ('type_acte', 'in', ['naissance', 'mariage'])
            ])
            
            for acte_cible in actes_cibles:
                self.create({
                    'acte_id': acte_cible.id,
                    'type_mention': 'deces',
                    'acte_reference_id': acte_source.id,
                    'date_deces': kwargs.get('date_deces'),
                    'lieu_deces': kwargs.get('lieu_deces'),
                    'state': 'valide',
                    'validee_par_id': self.env.user.id,
                    'date_validation': fields.Date.today(),
                })

    @api.model
    def get_statistiques_mentions(self, date_debut, date_fin):
        """Retourne les statistiques des mentions pour une période"""
        domain = [
            ('date_mention', '>=', date_debut),
            ('date_mention', '<=', date_fin),
            ('state', '=', 'valide')
        ]
        
        mentions = self.search(domain)
        
        # Statistiques par type
        stats_par_type = {}
        for type_mention in ['mariage', 'divorce', 'deces', 'adoption', 'reconnaissance', 'rectification']:
            mentions_type = mentions.filtered(lambda m: m.type_mention == type_mention)
            stats_par_type[type_mention] = len(mentions_type)
        
        stats = {
            'total': len(mentions),
            'par_type': stats_par_type,
            'par_agent': {},
        }
        
        # Statistiques par agent
        for agent in mentions.mapped('agent_id'):
            mentions_agent = mentions.filtered(lambda m: m.agent_id == agent)
            stats['par_agent'][agent.name] = len(mentions_agent)
        
        return stats