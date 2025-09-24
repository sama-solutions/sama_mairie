# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class EtatCivilMariage(models.Model):
    _name = 'etat_civil.mariage'
    _description = 'Acte de Mariage'
    _rec_name = 'nom_complet_epoux'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # Relation avec l'acte principal
    acte_id = fields.Many2one(
        'etat_civil.acte',
        string='Acte',
        required=True,
        ondelete='cascade'
    )
    
    # Époux
    epoux_id = fields.Many2one(
        'res.partner',
        string='Époux',
        required=True,
        tracking=True
    )
    
    epouse_id = fields.Many2one(
        'res.partner',
        string='Épouse',
        required=True,
        tracking=True
    )
    
    # Noms complets (calculés)
    nom_complet_epoux = fields.Char(
        string='Nom Complet Époux',
        compute='_compute_noms_complets',
        store=True
    )
    
    nom_complet_epouse = fields.Char(
        string='Nom Complet Épouse',
        compute='_compute_noms_complets',
        store=True
    )
    
    # Cérémonie
    date_mariage = fields.Datetime(
        string='Date et Heure du Mariage',
        required=True,
        tracking=True
    )
    
    lieu_mariage = fields.Char(
        string='Lieu du Mariage',
        required=True,
        help="Lieu précis de la célébration"
    )
    
    # Régime matrimonial
    regime_matrimonial = fields.Selection([
        ('communaute', 'Communauté de biens'),
        ('separation', 'Séparation de biens'),
        ('participation', 'Participation aux acquêts'),
    ], string='Régime Matrimonial', default='communaute', required=True, tracking=True)
    
    # Contrat de mariage
    contrat_mariage = fields.Boolean(
        string='Contrat de Mariage',
        help="Y a-t-il un contrat de mariage ?"
    )
    
    notaire_contrat = fields.Char(
        string='Notaire du Contrat',
        help="Notaire ayant établi le contrat de mariage"
    )
    
    date_contrat = fields.Date(
        string='Date du Contrat'
    )
    
    # Publications de bans
    publication_ids = fields.One2many(
        'etat_civil.publication',
        'mariage_id',
        string='Publications de Bans'
    )
    
    nb_publications = fields.Integer(
        string='Nombre de Publications',
        compute='_compute_nb_publications',
        store=True
    )
    
    publications_completes = fields.Boolean(
        string='Publications Complètes',
        compute='_compute_publications_completes',
        store=True
    )
    
    # Témoins de l'époux
    temoin_epoux_1_id = fields.Many2one(
        'res.partner',
        string='1er Témoin Époux'
    )
    
    temoin_epoux_2_id = fields.Many2one(
        'res.partner',
        string='2ème Témoin Époux'
    )
    
    # Témoins de l'épouse
    temoin_epouse_1_id = fields.Many2one(
        'res.partner',
        string='1er Témoin Épouse'
    )
    
    temoin_epouse_2_id = fields.Many2one(
        'res.partner',
        string='2ème Témoin Épouse'
    )
    
    # Informations sur les époux
    epoux_age = fields.Integer(
        string='Âge de l\'Époux',
        compute='_compute_ages_epoux'
    )
    
    epouse_age = fields.Integer(
        string='Âge de l\'Épouse',
        compute='_compute_ages_epoux'
    )
    
    epoux_situation_anterieure = fields.Selection([
        ('celibataire', 'Célibataire'),
        ('veuf', 'Veuf'),
        ('divorce', 'Divorcé'),
    ], string='Situation Antérieure Époux', default='celibataire')
    
    epouse_situation_anterieure = fields.Selection([
        ('celibataire', 'Célibataire'),
        ('veuve', 'Veuve'),
        ('divorcee', 'Divorcée'),
    ], string='Situation Antérieure Épouse', default='celibataire')
    
    # Pièces justificatives
    acte_naissance_epoux = fields.Boolean(
        string='Acte de Naissance Époux',
        help="Acte de naissance de l'époux fourni"
    )
    
    acte_naissance_epouse = fields.Boolean(
        string='Acte de Naissance Épouse',
        help="Acte de naissance de l'épouse fourni"
    )
    
    certificat_celibat_epoux = fields.Boolean(
        string='Certificat de Célibat Époux'
    )
    
    certificat_celibat_epouse = fields.Boolean(
        string='Certificat de Célibat Épouse'
    )
    
    # Consentements
    consentement_parents_epoux = fields.Boolean(
        string='Consentement Parents Époux',
        help="Pour les mineurs"
    )
    
    consentement_parents_epouse = fields.Boolean(
        string='Consentement Parents Épouse',
        help="Pour les mineures"
    )
    
    # Dispenses
    dispense_bans = fields.Boolean(
        string='Dispense de Bans',
        help="Dispense accordée pour les publications"
    )
    
    motif_dispense = fields.Text(
        string='Motif de la Dispense'
    )
    
    autorite_dispense = fields.Char(
        string='Autorité ayant accordé la Dispense'
    )
    
    # Opposition
    opposition = fields.Boolean(
        string='Opposition au Mariage',
        help="Y a-t-il eu opposition ?"
    )
    
    opposition_levee = fields.Boolean(
        string='Opposition Levée',
        help="L'opposition a-t-elle été levée ?"
    )
    
    # Observations
    observations = fields.Text(
        string='Observations',
        help="Observations particulières sur le mariage"
    )
    
    # Champs calculés
    duree_procedure = fields.Integer(
        string='Durée de la Procédure (jours)',
        compute='_compute_duree_procedure'
    )
    
    # Contraintes SQL
    _sql_constraints = [
        ('check_epoux_different', 'CHECK(epoux_id != epouse_id)', 
         'L\'époux et l\'épouse doivent être différents !'),
        ('check_temoins_epoux_different', 'CHECK(temoin_epoux_1_id != temoin_epoux_2_id)', 
         'Les témoins de l\'époux doivent être différents !'),
        ('check_temoins_epouse_different', 'CHECK(temoin_epouse_1_id != temoin_epouse_2_id)', 
         'Les témoins de l\'épouse doivent être différents !'),
    ]

    @api.depends('epoux_id', 'epouse_id')
    def _compute_noms_complets(self):
        """Calcule les noms complets des époux"""
        for mariage in self:
            mariage.nom_complet_epoux = mariage.epoux_id.name if mariage.epoux_id else ''
            mariage.nom_complet_epouse = mariage.epouse_id.name if mariage.epouse_id else ''

    @api.depends('publication_ids')
    def _compute_nb_publications(self):
        """Calcule le nombre de publications"""
        for mariage in self:
            mariage.nb_publications = len(mariage.publication_ids)

    @api.depends('publication_ids', 'publication_ids.state')
    def _compute_publications_completes(self):
        """Vérifie si les publications sont complètes"""
        for mariage in self:
            publications_publiees = mariage.publication_ids.filtered(lambda p: p.state == 'publiee')
            mariage.publications_completes = len(publications_publiees) >= 3

    @api.depends('epoux_id', 'epouse_id', 'date_mariage')
    def _compute_ages_epoux(self):
        """Calcule l'âge des époux au moment du mariage"""
        for mariage in self:
            if mariage.date_mariage:
                date_mariage = mariage.date_mariage.date()
                
                if mariage.epoux_id and mariage.epoux_id.birthdate:
                    delta = date_mariage - mariage.epoux_id.birthdate
                    mariage.epoux_age = delta.days // 365
                else:
                    mariage.epoux_age = 0
                
                if mariage.epouse_id and mariage.epouse_id.birthdate:
                    delta = date_mariage - mariage.epouse_id.birthdate
                    mariage.epouse_age = delta.days // 365
                else:
                    mariage.epouse_age = 0
            else:
                mariage.epoux_age = 0
                mariage.epouse_age = 0

    @api.depends('acte_id.date_enregistrement', 'date_mariage')
    def _compute_duree_procedure(self):
        """Calcule la durée de la procédure"""
        for mariage in self:
            if mariage.acte_id.date_enregistrement and mariage.date_mariage:
                # Calculer depuis la première publication ou l'enregistrement
                if mariage.publication_ids:
                    premiere_publication = min(mariage.publication_ids.mapped('date_publication'))
                    delta = mariage.date_mariage.date() - premiere_publication
                else:
                    delta = mariage.date_mariage.date() - mariage.acte_id.date_enregistrement
                mariage.duree_procedure = delta.days
            else:
                mariage.duree_procedure = 0

    @api.constrains('epoux_age', 'epouse_age')
    def _check_age_mariage(self):
        """Vérifie l'âge légal pour le mariage"""
        for mariage in self:
            # Âge légal au Sénégal : 18 ans pour les hommes, 16 ans pour les femmes
            if mariage.epoux_age and mariage.epoux_age < 18:
                if not mariage.consentement_parents_epoux:
                    raise ValidationError(_(
                        "L'époux est mineur (%d ans). Le consentement des parents est requis."
                    ) % mariage.epoux_age)
            
            if mariage.epouse_age and mariage.epouse_age < 16:
                if not mariage.consentement_parents_epouse:
                    raise ValidationError(_(
                        "L'épouse est mineure (%d ans). Le consentement des parents est requis."
                    ) % mariage.epouse_age)

    @api.constrains('date_mariage')
    def _check_date_mariage(self):
        """Vérifie la date du mariage"""
        for mariage in self:
            if mariage.date_mariage:
                # Ne peut pas être dans le futur (sauf planification)
                if mariage.date_mariage > datetime.now() + timedelta(days=365):
                    raise ValidationError(_("La date du mariage ne peut pas être trop dans le futur."))
                
                # Vérifier les publications si le mariage a eu lieu
                if mariage.date_mariage <= datetime.now() and not mariage.dispense_bans:
                    if not mariage.publications_completes:
                        raise ValidationError(_(
                            "Les publications de bans doivent être complètes avant la célébration."
                        ))

    @api.constrains('opposition', 'opposition_levee')
    def _check_opposition(self):
        """Vérifie la gestion des oppositions"""
        for mariage in self:
            if mariage.opposition and not mariage.opposition_levee:
                if mariage.acte_id.state == 'valide':
                    raise ValidationError(_(
                        "Le mariage ne peut pas être validé tant que l'opposition n'est pas levée."
                    ))

    def action_creer_publications(self):
        """Crée automatiquement les 3 publications de bans"""
        self.ensure_one()
        
        if self.publication_ids:
            raise UserError(_("Les publications existent déjà."))
        
        if not self.date_mariage:
            raise UserError(_("La date du mariage doit être fixée avant de créer les publications."))
        
        # Créer 3 publications espacées d'une semaine
        date_premiere_publication = self.date_mariage.date() - timedelta(days=21)  # 3 semaines avant
        
        for i in range(3):
            date_publication = date_premiere_publication + timedelta(days=i*7)
            self.env['etat_civil.publication'].create({
                'mariage_id': self.id,
                'numero_publication': i + 1,
                'date_publication': date_publication,
                'lieu_publication': 'Mairie',
            })

    def action_publier_bans(self):
        """Publie les bans de mariage"""
        self.ensure_one()
        
        publications_a_publier = self.publication_ids.filtered(
            lambda p: p.state == 'programmee' and p.date_publication <= fields.Date.today()
        )
        
        if not publications_a_publier:
            raise UserError(_("Aucune publication à effectuer aujourd'hui."))
        
        for publication in publications_a_publier:
            publication.action_publier()

    def action_celebrer_mariage(self):
        """Célèbre le mariage"""
        self.ensure_one()
        
        # Vérifications préalables
        if not self.publications_completes and not self.dispense_bans:
            raise UserError(_("Les publications de bans doivent être complètes."))
        
        if self.opposition and not self.opposition_levee:
            raise UserError(_("Une opposition non levée empêche la célébration."))
        
        if not self.acte_naissance_epoux or not self.acte_naissance_epouse:
            raise UserError(_("Les actes de naissance des époux doivent être fournis."))
        
        # Valider l'acte
        self.acte_id.action_valider()
        
        # Mettre à jour le statut marital des époux
        self.epoux_id.write({'marital': 'married'})
        self.epouse_id.write({'marital': 'married'})
        
        # Créer le lien de parenté
        self.epoux_id.write({'spouse_id': self.epouse_id.id})
        self.epouse_id.write({'spouse_id': self.epoux_id.id})

    def action_etablir_livret_famille(self):
        """Établit le livret de famille"""
        self.ensure_one()
        
        if self.acte_id.state != 'valide':
            raise UserError(_("Le mariage doit être célébré pour établir le livret de famille."))
        
        # Créer le livret de famille (à implémenter selon les besoins)
        # Pour l'instant, on crée une mention
        self.env['etat_civil.mention'].create({
            'acte_id': self.acte_id.id,
            'type_mention': 'autre',
            'contenu': f"Livret de famille établi pour {self.nom_complet_epoux} et {self.nom_complet_epouse}",
        })

    def action_generer_certificat_mariage(self):
        """Génère un certificat de mariage"""
        self.ensure_one()
        
        if self.acte_id.state not in ['valide', 'transcrit']:
            raise UserError(_("L'acte doit être validé pour générer un certificat."))
        
        return self.env.ref('mairie_etat_civil.report_certificat_mariage').report_action(self)

    @api.model
    def get_statistiques_mariages(self, date_debut, date_fin):
        """Retourne les statistiques des mariages pour une période"""
        domain = [
            ('date_mariage', '>=', date_debut),
            ('date_mariage', '<=', date_fin),
            ('acte_id.state', 'in', ['valide', 'transcrit'])
        ]
        
        mariages = self.search(domain)
        
        stats = {
            'total': len(mariages),
            'avec_contrat': len(mariages.filtered('contrat_mariage')),
            'avec_dispense': len(mariages.filtered('dispense_bans')),
            'avec_opposition': len(mariages.filtered('opposition')),
            'age_moyen_epoux': sum(mariages.mapped('epoux_age')) / len(mariages) if mariages else 0,
            'age_moyen_epouse': sum(mariages.mapped('epouse_age')) / len(mariages) if mariages else 0,
            'duree_moyenne_procedure': sum(mariages.mapped('duree_procedure')) / len(mariages) if mariages else 0,
        }
        
        return stats