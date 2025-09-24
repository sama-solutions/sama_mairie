# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime, timedelta
import calendar
import logging

_logger = logging.getLogger(__name__)


class EtatCivilStatistique(models.Model):
    _name = 'etat_civil.statistique'
    _description = 'Statistiques d\'État Civil'
    _order = 'date_debut desc'
    _rec_name = 'name'

    # Identification
    name = fields.Char(
        string='Nom de la Période',
        required=True,
        help="Nom descriptif de la période statistique"
    )
    
    # Période
    date_debut = fields.Date(
        string='Date de Début',
        required=True
    )
    
    date_fin = fields.Date(
        string='Date de Fin',
        required=True
    )
    
    type_periode = fields.Selection([
        ('mensuel', 'Mensuel'),
        ('trimestriel', 'Trimestriel'),
        ('semestriel', 'Semestriel'),
        ('annuel', 'Annuel'),
        ('personnalise', 'Personnalisé'),
    ], string='Type de Période', required=True, default='mensuel')
    
    annee = fields.Integer(
        string='Année',
        compute='_compute_annee',
        store=True
    )
    
    mois = fields.Integer(
        string='Mois',
        compute='_compute_mois',
        store=True
    )
    
    # Statistiques générales
    nb_naissances = fields.Integer(
        string='Naissances',
        compute='_compute_statistiques',
        store=True
    )
    
    nb_mariages = fields.Integer(
        string='Mariages',
        compute='_compute_statistiques',
        store=True
    )
    
    nb_deces = fields.Integer(
        string='Décès',
        compute='_compute_statistiques',
        store=True
    )
    
    nb_delivrances = fields.Integer(
        string='Délivrances',
        compute='_compute_statistiques',
        store=True
    )
    
    nb_mentions = fields.Integer(
        string='Mentions Marginales',
        compute='_compute_statistiques',
        store=True
    )
    
    nb_recherches = fields.Integer(
        string='Recherches',
        compute='_compute_statistiques',
        store=True
    )
    
    # Statistiques détaillées naissances
    nb_naissances_masculines = fields.Integer(
        string='Naissances Masculines',
        compute='_compute_statistiques_detaillees',
        store=True
    )
    
    nb_naissances_feminines = fields.Integer(
        string='Naissances Féminines',
        compute='_compute_statistiques_detaillees',
        store=True
    )
    
    nb_naissances_multiples = fields.Integer(
        string='Naissances Multiples',
        compute='_compute_statistiques_detaillees',
        store=True
    )
    
    nb_reconnaissances = fields.Integer(
        string='Reconnaissances Paternelles',
        compute='_compute_statistiques_detaillees',
        store=True
    )
    
    # Statistiques mariages
    age_moyen_epoux = fields.Float(
        string='Âge Moyen Époux',
        compute='_compute_statistiques_detaillees',
        store=True
    )
    
    age_moyen_epouse = fields.Float(
        string='Âge Moyen Épouse',
        compute='_compute_statistiques_detaillees',
        store=True
    )
    
    # Statistiques décès
    nb_deces_masculins = fields.Integer(
        string='Décès Masculins',
        compute='_compute_statistiques_detaillees',
        store=True
    )
    
    nb_deces_feminins = fields.Integer(
        string='Décès Féminins',
        compute='_compute_statistiques_detaillees',
        store=True
    )
    
    nb_deces_infantiles = fields.Integer(
        string='Décès Infantiles (< 1 an)',
        compute='_compute_statistiques_detaillees',
        store=True
    )
    
    nb_morts_violentes = fields.Integer(
        string='Morts Violentes',
        compute='_compute_statistiques_detaillees',
        store=True
    )
    
    age_moyen_deces = fields.Float(
        string='Âge Moyen au Décès',
        compute='_compute_statistiques_detaillees',
        store=True
    )
    
    # Ratios démographiques
    taux_natalite = fields.Float(
        string='Taux de Natalité (‰)',
        compute='_compute_taux_demographiques',
        store=True,
        help="Nombre de naissances pour 1000 habitants"
    )
    
    taux_mortalite = fields.Float(
        string='Taux de Mortalité (‰)',
        compute='_compute_taux_demographiques',
        store=True,
        help="Nombre de décès pour 1000 habitants"
    )
    
    taux_nuptialite = fields.Float(
        string='Taux de Nuptialité (‰)',
        compute='_compute_taux_demographiques',
        store=True,
        help="Nombre de mariages pour 1000 habitants"
    )
    
    taux_mortalite_infantile = fields.Float(
        string='Taux de Mortalité Infantile (‰)',
        compute='_compute_taux_demographiques',
        store=True,
        help="Nombre de décès d'enfants < 1 an pour 1000 naissances"
    )
    
    solde_naturel = fields.Integer(
        string='Solde Naturel',
        compute='_compute_taux_demographiques',
        store=True,
        help="Différence entre naissances et décès"
    )
    
    # Population de référence
    population_reference = fields.Integer(
        string='Population de Référence',
        help="Population municipale pour le calcul des taux"
    )
    
    # Recettes
    recettes_delivrances = fields.Monetary(
        string='Recettes Délivrances',
        currency_field='currency_id',
        compute='_compute_recettes',
        store=True
    )
    
    recettes_recherches = fields.Monetary(
        string='Recettes Recherches',
        currency_field='currency_id',
        compute='_compute_recettes',
        store=True
    )
    
    recettes_totales = fields.Monetary(
        string='Recettes Totales',
        currency_field='currency_id',
        compute='_compute_recettes',
        store=True
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id
    )
    
    # Statut
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('calcule', 'Calculé'),
        ('valide', 'Validé'),
    ], string='État', default='brouillon', required=True)
    
    # Dates de calcul
    date_calcul = fields.Datetime(
        string='Date de Calcul',
        readonly=True
    )
    
    # Observations
    observations = fields.Text(
        string='Observations'
    )
    
    # Champs de contrôle
    company_id = fields.Many2one(
        'res.company',
        string='Municipalité',
        default=lambda self: self.env.company
    )

    @api.depends('date_debut')
    def _compute_annee(self):
        """Calcule l'année de la période"""
        for stat in self:
            if stat.date_debut:
                stat.annee = stat.date_debut.year
            else:
                stat.annee = 0

    @api.depends('date_debut')
    def _compute_mois(self):
        """Calcule le mois de la période"""
        for stat in self:
            if stat.date_debut and stat.type_periode == 'mensuel':
                stat.mois = stat.date_debut.month
            else:
                stat.mois = 0

    @api.depends('date_debut', 'date_fin')
    def _compute_statistiques(self):
        """Calcule les statistiques de base"""
        for stat in self:
            if not stat.date_debut or not stat.date_fin:
                continue
            
            # Naissances
            naissances = self.env['etat_civil.naissance'].search([
                ('date_naissance', '>=', stat.date_debut),
                ('date_naissance', '<=', stat.date_fin),
                ('acte_id.state', 'in', ['valide', 'transcrit'])
            ])
            stat.nb_naissances = len(naissances)
            
            # Mariages
            mariages = self.env['etat_civil.mariage'].search([
                ('date_mariage', '>=', stat.date_debut),
                ('date_mariage', '<=', stat.date_fin),
                ('acte_id.state', 'in', ['valide', 'transcrit'])
            ])
            stat.nb_mariages = len(mariages)
            
            # Décès
            deces = self.env['etat_civil.deces'].search([
                ('date_deces', '>=', stat.date_debut),
                ('date_deces', '<=', stat.date_fin),
                ('acte_id.state', 'in', ['valide', 'transcrit'])
            ])
            stat.nb_deces = len(deces)
            
            # Délivrances
            delivrances = self.env['etat_civil.delivrance'].search([
                ('date_demande', '>=', stat.date_debut),
                ('date_demande', '<=', stat.date_fin)
            ])
            stat.nb_delivrances = len(delivrances)
            
            # Mentions
            mentions = self.env['etat_civil.mention'].search([
                ('date_mention', '>=', stat.date_debut),
                ('date_mention', '<=', stat.date_fin),
                ('state', '=', 'valide')
            ])
            stat.nb_mentions = len(mentions)
            
            # Recherches
            recherches = self.env['etat_civil.recherche'].search([
                ('date_demande', '>=', stat.date_debut),
                ('date_demande', '<=', stat.date_fin)
            ])
            stat.nb_recherches = len(recherches)

    @api.depends('date_debut', 'date_fin')
    def _compute_statistiques_detaillees(self):
        """Calcule les statistiques détaillées"""
        for stat in self:
            if not stat.date_debut or not stat.date_fin:
                continue
            
            # Naissances détaillées
            naissances = self.env['etat_civil.naissance'].search([
                ('date_naissance', '>=', stat.date_debut),
                ('date_naissance', '<=', stat.date_fin),
                ('acte_id.state', 'in', ['valide', 'transcrit'])
            ])
            
            stat.nb_naissances_masculines = len(naissances.filtered(lambda n: n.sexe == 'M'))
            stat.nb_naissances_feminines = len(naissances.filtered(lambda n: n.sexe == 'F'))
            stat.nb_naissances_multiples = len(naissances.filtered('naissance_multiple'))
            stat.nb_reconnaissances = len(naissances.filtered('reconnaissance_paternelle'))
            
            # Mariages détaillés
            mariages = self.env['etat_civil.mariage'].search([
                ('date_mariage', '>=', stat.date_debut),
                ('date_mariage', '<=', stat.date_fin),
                ('acte_id.state', 'in', ['valide', 'transcrit'])
            ])
            
            if mariages:
                stat.age_moyen_epoux = sum(mariages.mapped('epoux_age')) / len(mariages)
                stat.age_moyen_epouse = sum(mariages.mapped('epouse_age')) / len(mariages)
            
            # Décès détaillés
            deces = self.env['etat_civil.deces'].search([
                ('date_deces', '>=', stat.date_debut),
                ('date_deces', '<=', stat.date_fin),
                ('acte_id.state', 'in', ['valide', 'transcrit'])
            ])
            
            stat.nb_deces_masculins = len(deces.filtered(lambda d: d.sexe_defunt == 'male'))
            stat.nb_deces_feminins = len(deces.filtered(lambda d: d.sexe_defunt == 'female'))
            stat.nb_deces_infantiles = len(deces.filtered(lambda d: d.age_deces <= 1))
            stat.nb_morts_violentes = len(deces.filtered('mort_violente'))
            
            if deces:
                stat.age_moyen_deces = sum(deces.mapped('age_deces')) / len(deces)

    @api.depends('nb_naissances', 'nb_deces', 'nb_mariages', 'nb_deces_infantiles', 'population_reference')
    def _compute_taux_demographiques(self):
        """Calcule les taux démographiques"""
        for stat in self:
            if stat.population_reference and stat.population_reference > 0:
                stat.taux_natalite = (stat.nb_naissances / stat.population_reference) * 1000
                stat.taux_mortalite = (stat.nb_deces / stat.population_reference) * 1000
                stat.taux_nuptialite = (stat.nb_mariages / stat.population_reference) * 1000
            else:
                stat.taux_natalite = 0
                stat.taux_mortalite = 0
                stat.taux_nuptialite = 0
            
            # Taux de mortalité infantile
            if stat.nb_naissances > 0:
                stat.taux_mortalite_infantile = (stat.nb_deces_infantiles / stat.nb_naissances) * 1000
            else:
                stat.taux_mortalite_infantile = 0
            
            # Solde naturel
            stat.solde_naturel = stat.nb_naissances - stat.nb_deces

    @api.depends('date_debut', 'date_fin')
    def _compute_recettes(self):
        """Calcule les recettes"""
        for stat in self:
            if not stat.date_debut or not stat.date_fin:
                continue
            
            # Recettes délivrances
            delivrances = self.env['etat_civil.delivrance'].search([
                ('date_demande', '>=', stat.date_debut),
                ('date_demande', '<=', stat.date_fin),
                ('paiement_effectue', '=', True)
            ])
            stat.recettes_delivrances = sum(delivrances.mapped('montant_taxe'))
            
            # Recettes recherches
            recherches = self.env['etat_civil.recherche'].search([
                ('date_demande', '>=', stat.date_debut),
                ('date_demande', '<=', stat.date_fin),
                ('paiement_id', '!=', False)
            ])
            stat.recettes_recherches = sum(recherches.mapped('cout_recherche'))
            
            # Total
            stat.recettes_totales = stat.recettes_delivrances + stat.recettes_recherches

    @api.constrains('date_debut', 'date_fin')
    def _check_dates(self):
        """Vérifie la cohérence des dates"""
        for stat in self:
            if stat.date_debut and stat.date_fin:
                if stat.date_debut > stat.date_fin:
                    raise ValidationError(_("La date de début doit être antérieure à la date de fin."))

    def action_calculer_statistiques(self):
        """Calcule toutes les statistiques"""
        for stat in self:
            if stat.state != 'brouillon':
                raise UserError(_("Seules les statistiques en brouillon peuvent être calculées."))
            
            # Forcer le recalcul de tous les champs calculés
            stat._compute_statistiques()
            stat._compute_statistiques_detaillees()
            stat._compute_taux_demographiques()
            stat._compute_recettes()
            
            stat.write({
                'state': 'calcule',
                'date_calcul': fields.Datetime.now()
            })

    def action_valider(self):
        """Valide les statistiques"""
        for stat in self:
            if stat.state != 'calcule':
                raise UserError(_("Les statistiques doivent être calculées avant validation."))
            
            stat.state = 'valide'

    @api.model
    def generer_statistiques_automatiques(self, type_periode='mensuel'):
        """Génère automatiquement les statistiques pour la période précédente"""
        
        if type_periode == 'mensuel':
            # Mois précédent
            aujourd_hui = datetime.now().date()
            premier_jour_mois_precedent = (aujourd_hui.replace(day=1) - timedelta(days=1)).replace(day=1)
            dernier_jour_mois_precedent = aujourd_hui.replace(day=1) - timedelta(days=1)
            
            name = f"Statistiques {calendar.month_name[premier_jour_mois_precedent.month]} {premier_jour_mois_precedent.year}"
            
        elif type_periode == 'annuel':
            # Année précédente
            annee_precedente = datetime.now().year - 1
            premier_jour_annee = datetime(annee_precedente, 1, 1).date()
            dernier_jour_annee = datetime(annee_precedente, 12, 31).date()
            
            name = f"Statistiques Annuelles {annee_precedente}"
            premier_jour_mois_precedent = premier_jour_annee
            dernier_jour_mois_precedent = dernier_jour_annee
        
        # Vérifier si les statistiques existent déjà
        stat_existante = self.search([
            ('date_debut', '=', premier_jour_mois_precedent),
            ('date_fin', '=', dernier_jour_mois_precedent),
            ('type_periode', '=', type_periode)
        ])
        
        if stat_existante:
            _logger.info(f"Statistiques déjà existantes pour {name}")
            return stat_existante
        
        # Créer les nouvelles statistiques
        stat = self.create({
            'name': name,
            'date_debut': premier_jour_mois_precedent,
            'date_fin': dernier_jour_mois_precedent,
            'type_periode': type_periode,
        })
        
        # Calculer automatiquement
        stat.action_calculer_statistiques()
        
        _logger.info(f"Statistiques générées automatiquement: {name}")
        return stat

    def action_generer_rapport_statistiques(self):
        """Génère un rapport statistique"""
        self.ensure_one()
        
        if self.state != 'valide':
            raise UserError(_("Les statistiques doivent être validées pour générer un rapport."))
        
        return self.env.ref('mairie_etat_civil.report_statistiques_etat_civil').report_action(self)