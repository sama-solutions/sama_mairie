# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class WizardGenerationAvis(models.TransientModel):
    _name = 'fiscalite.wizard.generation.avis'
    _description = 'Assistant de Generation d\'Avis d\'Imposition'

    # Criteres de selection
    type_generation = fields.Selection([
        ('tous', 'Tous les contribuables'),
        ('selection', 'Selection de contribuables'),
        ('criteres', 'Selon criteres'),
    ], string='Type de Generation', default='criteres', required=True)
    
    contribuable_ids = fields.Many2many(
        'fiscalite.contribuable',
        string='Contribuables Selectionnes',
        help="Contribuables pour lesquels generer les avis"
    )
    
    # Criteres de filtrage
    categorie_contribuable = fields.Selection([
        ('particulier', 'Particulier'),
        ('professionnel', 'Professionnel'),
        ('collectivite', 'Collectivite'),
        ('exonere', 'Exonere'),
    ], string='Categorie de Contribuable')
    
    zone_ids = fields.Many2many(
        'fiscalite.zone',
        string='Zones Fiscales',
        help="Limiter a certaines zones"
    )
    
    # Configuration des avis
    type_taxe_ids = fields.Many2many(
        'fiscalite.type.taxe',
        string='Types de Taxes',
        required=True,
        help="Types de taxes pour lesquels generer les avis"
    )
    
    exercice_fiscal = fields.Char(
        string='Exercice Fiscal',
        default=lambda self: str(datetime.now().year),
        required=True,
        help="Annee fiscale pour les avis"
    )
    
    date_emission = fields.Date(
        string='Date d\'Emission',
        default=fields.Date.today,
        required=True
    )
    
    date_echeance = fields.Date(
        string='Date d\'Echeance',
        required=True,
        help="Date limite de paiement"
    )
    
    # Options avancees
    generer_automatiquement = fields.Boolean(
        string='Generer Automatiquement',
        default=True,
        help="Calculer automatiquement les montants selon les baremes"
    )
    
    envoyer_notifications = fields.Boolean(
        string='Envoyer Notifications',
        default=True,
        help="Envoyer les notifications par email/SMS"
    )
    
    mode_test = fields.Boolean(
        string='Mode Test',
        default=False,
        help="Generer en mode test (avis non emis)"
    )
    
    # Resultats
    nb_contribuables_eligibles = fields.Integer(
        string='Contribuables Eligibles',
        readonly=True,
        compute='_compute_nb_contribuables_eligibles'
    )
    
    nb_avis_generes = fields.Integer(
        string='Avis Generes',
        readonly=True
    )
    
    montant_total_genere = fields.Monetary(
        string='Montant Total Genere',
        currency_field='currency_id',
        readonly=True
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id
    )
    
    # Messages et logs
    message_resultat = fields.Text(
        string='Resultat de la Generation',
        readonly=True
    )
    
    log_generation = fields.Text(
        string='Log de Generation',
        readonly=True
    )

    @api.depends('type_generation', 'contribuable_ids', 'categorie_contribuable', 'zone_ids')
    def _compute_nb_contribuables_eligibles(self):
        """Calcule le nombre de contribuables eligibles"""
        for wizard in self:
            domain = wizard._get_contribuables_domain()
            wizard.nb_contribuables_eligibles = self.env['fiscalite.contribuable'].search_count(domain)

    @api.onchange('date_emission')
    def _onchange_date_emission(self):
        """Met a jour la date d'echeance selon le type de taxe"""
        if self.date_emission and self.type_taxe_ids:
            # Prendre le delai du premier type de taxe
            type_taxe = self.type_taxe_ids[0]
            if type_taxe.jour_echeance:
                self.date_echeance = self.date_emission + timedelta(days=type_taxe.jour_echeance)

    def _get_contribuables_domain(self):
        """Construit le domaine pour filtrer les contribuables"""
        domain = [('statut_fiscal', '=', 'actif')]
        
        if self.type_generation == 'selection':
            domain.append(('id', 'in', self.contribuable_ids.ids))
        elif self.type_generation == 'criteres':
            if self.categorie_contribuable:
                domain.append(('categorie_contribuable', '=', self.categorie_contribuable))
            if self.zone_ids:
                # Contribuables ayant des proprietes dans les zones selectionnees
                proprietes = self.env['fiscalite.propriete'].search([
                    ('zone_id', 'in', self.zone_ids.ids)
                ])
                domain.append(('id', 'in', proprietes.mapped('contribuable_id').ids))
        
        return domain

    def action_previsualiser(self):
        """Previsualise les contribuables qui seront concernes"""
        self.ensure_one()
        
        domain = self._get_contribuables_domain()
        contribuables = self.env['fiscalite.contribuable'].search(domain)
        
        return {
            'name': _('Contribuables Eligibles'),
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.contribuable',
            'view_mode': 'tree,form',
            'domain': [('id', 'in', contribuables.ids)],
            'context': {'create': False, 'edit': False},
            'target': 'new',
        }

    def action_generer_avis(self):
        """Genere les avis d'imposition"""
        self.ensure_one()
        
        if not self.type_taxe_ids:
            raise UserError(_("Veuillez selectionner au moins un type de taxe."))
        
        if self.date_echeance <= self.date_emission:
            raise UserError(_("La date d'echeance doit etre posterieure a la date d'emission."))
        
        # Recuperer les contribuables
        domain = self._get_contribuables_domain()
        contribuables = self.env['fiscalite.contribuable'].search(domain)
        
        if not contribuables:
            raise UserError(_("Aucun contribuable ne correspond aux criteres selectionnes."))
        
        # Generer les avis
        avis_generes = []
        montant_total = 0
        log_messages = []
        
        try:
            for contribuable in contribuables:
                for type_taxe in self.type_taxe_ids:
                    # Verifier s'il n'y a pas deja un avis pour cette periode
                    avis_existant = self.env['fiscalite.avis.imposition'].search([
                        ('contribuable_id', '=', contribuable.id),
                        ('type_taxe_id', '=', type_taxe.id),
                        ('exercice_fiscal', '=', self.exercice_fiscal),
                        ('state', '!=', 'annule')
                    ])
                    
                    if avis_existant:
                        log_messages.append(
                            f"Avis deja existant pour {contribuable.name} - {type_taxe.name}"
                        )
                        continue
                    
                    # Calculer le montant
                    montant = self._calculer_montant_avis(contribuable, type_taxe)
                    
                    if montant <= 0:
                        log_messages.append(
                            f"Montant nul pour {contribuable.name} - {type_taxe.name}"
                        )
                        continue
                    
                    # Creer l'avis
                    avis_vals = {
                        'contribuable_id': contribuable.id,
                        'type_taxe_id': type_taxe.id,
                        'exercice_fiscal': self.exercice_fiscal,
                        'date_emission': self.date_emission,
                        'date_echeance': self.date_echeance,
                        'montant_principal': montant,
                        'state': 'brouillon' if self.mode_test else 'emis',
                    }
                    
                    avis = self.env['fiscalite.avis.imposition'].create(avis_vals)
                    
                    # Emettre l'avis si pas en mode test
                    if not self.mode_test:
                        avis.action_emettre()
                        
                        # Envoyer notification si demande
                        if self.envoyer_notifications:
                            avis.action_envoyer_notification()
                    
                    avis_generes.append(avis)
                    montant_total += montant
                    
                    log_messages.append(
                        f"Avis genere pour {contribuable.name} - {type_taxe.name}: {montant:,.0f} FCFA"
                    )
        
        except Exception as e:
            _logger.error(f"Erreur lors de la generation d'avis: {str(e)}")
            raise UserError(_("Erreur lors de la generation: %s") % str(e))
        
        # Mettre a jour les resultats
        self.nb_avis_generes = len(avis_generes)
        self.montant_total_genere = montant_total
        self.log_generation = '\n'.join(log_messages)
        
        if self.mode_test:
            self.message_resultat = _(
                "Generation en mode test terminee:\n"
                "- %d avis auraient ete generes\n"
                "- Montant total: %s FCFA"
            ) % (self.nb_avis_generes, f"{montant_total:,.0f}")
        else:
            self.message_resultat = _(
                "Generation terminee avec succes:\n"
                "- %d avis generes et emis\n"
                "- Montant total: %s FCFA"
            ) % (self.nb_avis_generes, f"{montant_total:,.0f}")
        
        # Retourner la vue des avis generes
        if avis_generes:
            return {
                'name': _('Avis d\'Imposition Generes'),
                'type': 'ir.actions.act_window',
                'res_model': 'fiscalite.avis.imposition',
                'view_mode': 'tree,form',
                'domain': [('id', 'in', [a.id for a in avis_generes])],
                'context': {'create': False},
            }
        
        return {'type': 'ir.actions.act_window_close'}

    def _calculer_montant_avis(self, contribuable, type_taxe):
        """Calcule le montant de l'avis selon le type de taxe"""
        if not self.generer_automatiquement:
            return 0
        
        # Recuperer le bareme actuel
        bareme = type_taxe.bareme_actuel_id
        if not bareme:
            _logger.warning(f"Aucun bareme actuel pour {type_taxe.name}")
            return 0
        
        montant = 0
        
        # Calcul selon le mode
        if type_taxe.mode_calcul == 'fixe':
            montant = bareme.montant_fixe
            
        elif type_taxe.mode_calcul == 'surface':
            # Calculer selon les proprietes du contribuable
            proprietes = contribuable.propriete_ids.filtered('active')
            for propriete in proprietes:
                surface = propriete.surface_totale or 0
                montant_propriete = surface * bareme.montant_par_m2
                
                # Appliquer le coefficient de zone
                if propriete.zone_id:
                    if type_taxe.categorie == 'fonciere':
                        coefficient = propriete.zone_id.coefficient_foncier
                    elif type_taxe.categorie == 'urbanisme':
                        coefficient = propriete.zone_id.coefficient_commercial
                    else:
                        coefficient = 1.0
                    montant_propriete *= coefficient
                
                montant += montant_propriete
                
        elif type_taxe.mode_calcul == 'valeur_locative':
            # Calculer selon la valeur locative
            proprietes = contribuable.propriete_ids.filtered('active')
            valeur_locative_totale = sum(proprietes.mapped('valeur_locative'))
            montant = valeur_locative_totale * (bareme.taux_pourcentage / 100)
            
        elif type_taxe.mode_calcul == 'tranche':
            # Calcul par tranches (pour la patente)
            activites = contribuable.activite_ids.filtered('active')
            for activite in activites:
                ca = activite.chiffre_affaires or 0
                montant_activite = self._calculer_montant_tranche(ca, bareme)
                montant += montant_activite
        
        # Appliquer les limites du bareme
        if bareme.montant_minimum and montant < bareme.montant_minimum:
            montant = bareme.montant_minimum
        if bareme.montant_maximum and montant > bareme.montant_maximum:
            montant = bareme.montant_maximum
        
        # Appliquer les exonerations
        montant = self._appliquer_exonerations(contribuable, type_taxe, montant)
        
        return round(montant, 0)

    def _calculer_montant_tranche(self, base, bareme):
        """Calcule le montant selon les tranches du bareme"""
        montant = 0
        tranches = bareme.tranche_ids.sorted('seuil_min')
        
        for tranche in tranches:
            if base <= tranche.seuil_min:
                break
                
            base_tranche = min(base, tranche.seuil_max or base) - tranche.seuil_min
            if base_tranche > 0:
                montant += tranche.montant_fixe + (base_tranche * tranche.taux / 100)
        
        return montant

    def _appliquer_exonerations(self, contribuable, type_taxe, montant):
        """Applique les exonerations valides"""
        exonerations = contribuable.exoneration_ids.filtered(
            lambda e: e.est_valide and (e.toutes_taxes or type_taxe in e.taxes_concernees)
        )
        
        for exoneration in exonerations:
            if exoneration.type_exoneration == 'totale':
                return 0
            elif exoneration.type_exoneration == 'partielle':
                reduction = montant * (exoneration.pourcentage_exoneration / 100)
                if exoneration.montant_maximum and reduction > exoneration.montant_maximum:
                    reduction = exoneration.montant_maximum
                montant -= reduction
        
        return max(montant, 0)

    def action_fermer(self):
        """Ferme l'assistant"""
        return {'type': 'ir.actions.act_window_close'}