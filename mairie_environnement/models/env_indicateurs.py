# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)

class EnvIndicateurs(models.Model):
    """Indicateurs KPI environnementaux"""
    _name = 'env.indicateurs'
    _description = 'Indicateurs Environnementaux'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'commune_id, date_calcul desc'
    
    # === IDENTIFICATION ===
    name = fields.Char('Nom Indicateur', required=True)
    commune_id = fields.Many2one('res.company', 'Commune', required=True, 
                                default=lambda self: self.env.company)
    date_calcul = fields.Date('Date Calcul', default=fields.Date.today, required=True)
    periode = fields.Selection([
        ('quotidien', 'Quotidien'),
        ('hebdomadaire', 'Hebdomadaire'),
        ('mensuel', 'Mensuel'),
        ('trimestriel', 'Trimestriel'),
        ('annuel', 'Annuel')
    ], 'Période', default='mensuel', required=True)
    
    # === INDICATEURS DÉCHETS ===
    tonnage_dechets_total = fields.Float('Tonnage Déchets Total (tonnes)', digits=(10,2))
    tonnage_dechets_recycles = fields.Float('Tonnage Recyclé (tonnes)', digits=(10,2))
    taux_recyclage = fields.Float('Taux Recyclage (%)', compute='_compute_taux_recyclage', store=True)
    cout_gestion_dechets = fields.Monetary('Coût Gestion Déchets', currency_field='currency_id')
    revenus_valorisation = fields.Monetary('Revenus Valorisation', currency_field='currency_id')
    
    # === INDICATEURS POLLUTION ===
    indice_qualite_air_moyen = fields.Float('Indice Qualité Air Moyen', digits=(5,1))
    nb_depassements_seuils = fields.Integer('Dépassements Seuils Pollution')
    nb_alertes_pollution = fields.Integer('Alertes Pollution')
    niveau_bruit_moyen = fields.Float('Niveau Bruit Moyen (dB)', digits=(5,1))
    
    # === INDICATEURS BIODIVERSITÉ ===
    surface_espaces_verts = fields.Float('Surface Espaces Verts (ha)', digits=(10,2))
    nb_arbres_plantes = fields.Integer('Arbres Plantés')
    indice_biodiversite_moyen = fields.Float('Indice Biodiversité Moyen', digits=(3,2))
    nb_especes_recensees = fields.Integer('Espèces Recensées')
    
    # === INDICATEURS ÉNERGIE ===
    production_energie_renouvelable = fields.Float('Production Énergie Renouvelable (kWh)', digits=(12,2))
    economies_energie = fields.Float('Économies Énergie (kWh)', digits=(12,2))
    reduction_co2 = fields.Float('Réduction CO2 (tonnes)', digits=(8,2))
    taux_autonomie_energetique = fields.Float('Taux Autonomie Énergétique (%)', digits=(5,2))
    
    # === INDICATEURS PARTICIPATION ===
    nb_signalements_citoyens = fields.Integer('Signalements Citoyens')
    nb_projets_participatifs = fields.Integer('Projets Participatifs')
    nb_citoyens_sensibilises = fields.Integer('Citoyens Sensibilisés')
    taux_satisfaction_citoyens = fields.Float('Satisfaction Citoyens (%)', digits=(5,2))
    
    # === INDICATEURS ÉCONOMIQUES ===
    budget_environnement = fields.Monetary('Budget Environnement', currency_field='currency_id')
    subventions_obtenues = fields.Monetary('Subventions Obtenues', currency_field='currency_id')
    economies_totales = fields.Monetary('Économies Totales', currency_field='currency_id')
    roi_investissements = fields.Float('ROI Investissements (%)', digits=(5,2))
    
    # === INDICATEURS ODD ===
    score_odd_6 = fields.Float('Score ODD 6 - Eau Propre', digits=(3,1))
    score_odd_7 = fields.Float('Score ODD 7 - Énergie Propre', digits=(3,1))
    score_odd_11 = fields.Float('Score ODD 11 - Villes Durables', digits=(3,1))
    score_odd_13 = fields.Float('Score ODD 13 - Climat', digits=(3,1))
    score_odd_15 = fields.Float('Score ODD 15 - Biodiversité', digits=(3,1))
    score_odd_global = fields.Float('Score ODD Global', compute='_compute_score_odd_global', store=True)
    
    # === SYSTÈME ===
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id)
    
    @api.depends('tonnage_dechets_total', 'tonnage_dechets_recycles')
    def _compute_taux_recyclage(self):
        for record in self:
            if record.tonnage_dechets_total > 0:
                record.taux_recyclage = (record.tonnage_dechets_recycles / record.tonnage_dechets_total) * 100
            else:
                record.taux_recyclage = 0.0
    
    @api.depends('score_odd_6', 'score_odd_7', 'score_odd_11', 'score_odd_13', 'score_odd_15')
    def _compute_score_odd_global(self):
        for record in self:
            scores = [record.score_odd_6, record.score_odd_7, record.score_odd_11, 
                     record.score_odd_13, record.score_odd_15]
            scores_valides = [s for s in scores if s > 0]
            if scores_valides:
                record.score_odd_global = sum(scores_valides) / len(scores_valides)
            else:
                record.score_odd_global = 0.0
    
    @api.model
    def calculer_indicateurs_periode(self, commune_id, periode='mensuel'):
        """Calcul automatique indicateurs période"""
        # Détermination dates période
        if periode == 'mensuel':
            date_debut = fields.Date.today().replace(day=1)
            date_fin = fields.Date.today()
        elif periode == 'annuel':
            date_debut = fields.Date.today().replace(month=1, day=1)
            date_fin = fields.Date.today()
        else:
            date_debut = fields.Date.today() - timedelta(days=30)
            date_fin = fields.Date.today()
        
        # Calcul indicateurs déchets
        dechets = self.env['env.gestion.dechets'].search([
            ('commune_id', '=', commune_id),
            ('date_collecte', '>=', date_debut),
            ('date_collecte', '<=', date_fin)
        ])
        
        tonnage_total = sum(dechets.mapped('tonnage_collecte'))
        tonnage_recycle = sum(dechets.mapped('tonnage_recycle'))
        cout_total = sum(dechets.mapped('cout_collecte'))
        revenus_total = sum(dechets.mapped('revenus_valorisation'))
        
        # Calcul indicateurs pollution
        pollutions = self.env['env.pollution'].search([
            ('commune_id', '=', commune_id),
            ('date_mesure', '>=', date_debut),
            ('date_mesure', '<=', date_fin)
        ])
        
        if pollutions:
            indice_air_moyen = sum(pollutions.mapped('indice_numerique')) / len(pollutions)
            nb_alertes = len(pollutions.filtered(lambda p: p.niveau_alerte in ['alerte', 'urgence']))
        else:
            indice_air_moyen = 0.0
            nb_alertes = 0
        
        # Calcul indicateurs biodiversité
        biodiversites = self.env['env.biodiversite'].search([
            ('commune_id', '=', commune_id)
        ])
        
        surface_verte = sum(biodiversites.mapped('surface_totale')) / 10000  # Conversion en ha
        nb_arbres = sum(biodiversites.mapped('nombre_arbres'))
        
        # Calcul indicateurs énergie
        energies = self.env['env.energie'].search([
            ('commune_id', '=', commune_id),
            ('state', '=', 'operationnel')
        ])
        
        production_totale = sum(energies.mapped('production_annuelle'))
        economies_totales = sum(energies.mapped('economies_fcfa'))
        reduction_co2_totale = sum(energies.mapped('reduction_co2'))
        
        # Création enregistrement indicateurs
        indicateur = self.create({
            'name': f'Indicateurs {periode} - {fields.Date.today()}',
            'commune_id': commune_id,
            'periode': periode,
            'tonnage_dechets_total': tonnage_total,
            'tonnage_dechets_recycles': tonnage_recycle,
            'cout_gestion_dechets': cout_total,
            'revenus_valorisation': revenus_total,
            'indice_qualite_air_moyen': indice_air_moyen,
            'nb_alertes_pollution': nb_alertes,
            'surface_espaces_verts': surface_verte,
            'nb_arbres_plantes': nb_arbres,
            'production_energie_renouvelable': production_totale,
            'economies_totales': economies_totales,
            'reduction_co2': reduction_co2_totale
        })
        
        # Calcul scores ODD
        indicateur._calculer_scores_odd()
        
        return indicateur
    
    def _calculer_scores_odd(self):
        """Calcul scores Objectifs Développement Durable"""
        self.ensure_one()
        
        # ODD 6 - Eau propre et assainissement
        score_6 = 5.0  # Score de base
        pollutions_eau = self.env['env.pollution'].search_count([
            ('commune_id', '=', self.commune_id.id),
            ('type_pollution', '=', 'eau'),
            ('niveau_alerte', 'in', ['alerte', 'urgence'])
        ])
        if pollutions_eau == 0:
            score_6 += 3.0
        elif pollutions_eau < 5:
            score_6 += 1.0
        
        # ODD 7 - Énergie propre et abordable
        score_7 = 5.0
        if self.production_energie_renouvelable > 0:
            score_7 += 3.0
        if self.taux_autonomie_energetique > 20:
            score_7 += 2.0
        
        # ODD 11 - Villes et communautés durables
        score_11 = 5.0
        if self.taux_recyclage > 30:
            score_11 += 2.0
        if self.surface_espaces_verts > 10:  # >10 ha
            score_11 += 2.0
        if self.nb_signalements_citoyens > 0:
            score_11 += 1.0
        
        # ODD 13 - Mesures relatives à la lutte contre les changements climatiques
        score_13 = 5.0
        if self.reduction_co2 > 10:  # >10 tonnes
            score_13 += 3.0
        elif self.reduction_co2 > 5:
            score_13 += 1.0
        if self.nb_alertes_pollution < 5:
            score_13 += 2.0
        
        # ODD 15 - Vie terrestre
        score_15 = 5.0
        if self.indice_biodiversite_moyen > 7:
            score_15 += 3.0
        elif self.indice_biodiversite_moyen > 5:
            score_15 += 1.0
        if self.nb_arbres_plantes > 100:
            score_15 += 2.0
        
        self.write({
            'score_odd_6': min(score_6, 10.0),
            'score_odd_7': min(score_7, 10.0),
            'score_odd_11': min(score_11, 10.0),
            'score_odd_13': min(score_13, 10.0),
            'score_odd_15': min(score_15, 10.0)
        })


class EnvTableauBord(models.Model):
    """Tableau de bord environnemental"""
    _name = 'env.tableau.bord'
    _description = 'Tableau de Bord Environnemental'
    
    name = fields.Char('Nom Tableau', required=True)
    commune_id = fields.Many2one('res.company', 'Commune', required=True)
    
    # KPI Temps Réel
    kpi_ids = fields.One2many('env.kpi.temps.reel', 'tableau_id', 'KPI Temps Réel')
    
    # Configuration
    auto_refresh = fields.Boolean('Actualisation Auto', default=True)
    refresh_interval = fields.Integer('Intervalle Actualisation (sec)', default=300)


class EnvKpiTempsReel(models.Model):
    """KPI temps réel"""
    _name = 'env.kpi.temps.reel'
    _description = 'KPI Temps Réel'
    
    name = fields.Char('Nom KPI', required=True)
    tableau_id = fields.Many2one('env.tableau.bord', 'Tableau', required=True)
    
    type_kpi = fields.Selection([
        ('pollution_air', 'Qualité Air'),
        ('niveau_dechets', 'Niveau Déchets'),
        ('production_energie', 'Production Énergie'),
        ('alertes_actives', 'Alertes Actives')
    ], 'Type KPI', required=True)
    
    valeur_actuelle = fields.Float('Valeur Actuelle', digits=(10,2))
    unite = fields.Char('Unité')
    seuil_alerte = fields.Float('Seuil Alerte', digits=(10,2))
    
    derniere_maj = fields.Datetime('Dernière MAJ')
    
    def actualiser_kpi(self):
        """Actualisation KPI temps réel"""
        if self.type_kpi == 'pollution_air':
            # Moyenne qualité air dernière heure
            pollutions = self.env['env.pollution'].search([
                ('type_pollution', '=', 'air'),
                ('date_mesure', '>=', fields.Datetime.now() - timedelta(hours=1))
            ])
            if pollutions:
                self.valeur_actuelle = sum(pollutions.mapped('indice_numerique')) / len(pollutions)
        
        elif self.type_kpi == 'niveau_dechets':
            # Niveau moyen conteneurs
            conteneurs = self.env['env.conteneur'].search([])
            if conteneurs:
                self.valeur_actuelle = sum(conteneurs.mapped('niveau_actuel')) / len(conteneurs)
        
        self.derniere_maj = fields.Datetime.now()