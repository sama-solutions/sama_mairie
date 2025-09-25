# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta, date
import json
import statistics
import logging

_logger = logging.getLogger(__name__)

class StPerformance(models.Model):
    """Modèle pour le suivi de performance des services techniques"""
    
    _name = 'st.performance'
    _description = 'Performance Services Techniques'
    _order = 'date_mesure desc, commune_id'
    _rec_name = 'designation_complete'
    
    # ===== IDENTIFICATION =====
    designation_complete = fields.Char(
        'Désignation',
        compute='_compute_designation_complete',
        store=True
    )
    
    commune_id = fields.Many2one(
        'mairie.commune',
        'Commune',
        required=True
    )
    
    date_mesure = fields.Date(
        'Date Mesure',
        required=True,
        default=fields.Date.today
    )
    
    periode_type = fields.Selection([
        ('jour', 'Journalier'),
        ('semaine', 'Hebdomadaire'),
        ('mois', 'Mensuel'),
        ('trimestre', 'Trimestriel'),
        ('annee', 'Annuel')
    ], string='Type Période', required=True, default='mois')
    
    # ===== KPI INTERVENTIONS =====
    nb_interventions_total = fields.Integer(
        'Total Interventions',
        help="Nombre total d'interventions sur la période"
    )
    
    nb_interventions_terminees = fields.Integer(
        'Interventions Terminées',
        help="Nombre d'interventions terminées avec succès"
    )
    
    taux_completion = fields.Float(
        'Taux Completion (%)',
        compute='_compute_taux_completion',
        store=True,
        help="Pourcentage d'interventions terminées"
    )
    
    duree_moyenne_intervention = fields.Float(
        'Durée Moyenne (heures)',
        help="Durée moyenne des interventions en heures"
    )
    
    delai_moyen_planification = fields.Float(
        'Délai Moyen Planification (heures)',
        help="Délai moyen entre création et planification"
    )
    
    taux_respect_delais = fields.Float(
        'Taux Respect Délais (%)',
        help="Pourcentage d'interventions dans les délais"
    )
    
    # ===== KPI QUALITÉ =====
    satisfaction_moyenne = fields.Float(
        'Satisfaction Moyenne (/5)',
        help="Note moyenne de satisfaction citoyens"
    )
    
    note_qualite_moyenne = fields.Float(
        'Note Qualité Moyenne (/10)',
        help="Note moyenne de qualité d'exécution"
    )
    
    taux_reclamations = fields.Float(
        'Taux Réclamations (%)',
        help="Pourcentage d'interventions avec réclamations"
    )
    
    taux_reintervention = fields.Float(
        'Taux Réintervention (%)',
        help="Pourcentage nécessitant une réintervention"
    )
    
    # ===== KPI FINANCIERS =====
    cout_total_interventions = fields.Monetary(
        'Coût Total Interventions',
        currency_field='currency_id',
        help="Coût total des interventions sur la période"
    )
    
    cout_moyen_intervention = fields.Monetary(
        'Coût Moyen Intervention',
        currency_field='currency_id',
        compute='_compute_cout_moyen_intervention',
        store=True
    )
    
    budget_alloue_total = fields.Monetary(
        'Budget Alloué Total',
        currency_field='currency_id',
        help="Budget total alloué sur la période"
    )
    
    taux_utilisation_budget = fields.Float(
        'Taux Utilisation Budget (%)',
        compute='_compute_taux_utilisation_budget',
        store=True
    )
    
    economies_realisees = fields.Monetary(
        'Économies Réalisées',
        currency_field='currency_id',
        help="Économies par rapport au budget prévu"
    )
    
    roi_pourcentage = fields.Float(
        'ROI (%)',
        help="Retour sur investissement en pourcentage"
    )
    
    # ===== KPI RESSOURCES =====
    nb_agents_mobilises = fields.Integer(
        'Agents Mobilisés',
        help="Nombre d'agents mobilisés sur la période"
    )
    
    heures_travail_total = fields.Float(
        'Heures Travail Total',
        help="Total heures de travail sur la période"
    )
    
    productivite_agent = fields.Float(
        'Productivité Agent (interventions/agent)',
        compute='_compute_productivite_agent',
        store=True
    )
    
    taux_utilisation_vehicules = fields.Float(
        'Taux Utilisation Véhicules (%)',
        help="Pourcentage d'utilisation du parc véhicules"
    )
    
    taux_disponibilite_equipements = fields.Float(
        'Taux Disponibilité Équipements (%)',
        help="Pourcentage d'équipements disponibles"
    )
    
    # ===== KPI PAR DOMAINE =====
    performance_voirie = fields.Float(
        'Performance Voirie (/10)',
        help="Score performance domaine voirie"
    )
    
    performance_eclairage = fields.Float(
        'Performance Éclairage (/10)',
        help="Score performance éclairage public"
    )
    
    performance_dechets = fields.Float(
        'Performance Déchets (/10)',
        help="Score performance gestion déchets"
    )
    
    performance_espaces_verts = fields.Float(
        'Performance Espaces Verts (/10)',
        help="Score performance espaces verts"
    )
    
    performance_signalisation = fields.Float(
        'Performance Signalisation (/10)',
        help="Score performance signalisation"
    )
    
    # ===== INDICATEURS ENVIRONNEMENTAUX =====
    impact_environnemental_score = fields.Float(
        'Score Impact Environnemental (/10)',
        help="Score d'impact environnemental positif"
    )
    
    co2_economise_tonnes = fields.Float(
        'CO2 Économisé (tonnes)',
        help="Tonnes de CO2 économisées grâce aux actions"
    )
    
    energie_economisee_kwh = fields.Float(
        'Énergie Économisée (kWh)',
        help="Énergie économisée en kWh"
    )
    
    dechets_recycles_tonnes = fields.Float(
        'Déchets Recyclés (tonnes)',
        help="Tonnes de déchets recyclés"
    )
    
    # ===== INDICATEURS INNOVATION =====
    taux_digitalisation = fields.Float(
        'Taux Digitalisation (%)',
        help="Pourcentage de processus digitalisés"
    )
    
    taux_automatisation = fields.Float(
        'Taux Automatisation (%)',
        help="Pourcentage de tâches automatisées"
    )
    
    nb_innovations_implementees = fields.Integer(
        'Innovations Implémentées',
        help="Nombre d'innovations mises en place"
    )
    
    score_maturite_digitale = fields.Float(
        'Score Maturité Digitale (/10)',
        help="Score de maturité digitale des services"
    )
    
    # ===== SCORE GLOBAL =====
    score_performance_global = fields.Float(
        'Score Performance Global (/100)',
        compute='_compute_score_global',
        store=True,
        help="Score global de performance calculé automatiquement"
    )
    
    niveau_performance = fields.Selection([
        ('excellent', 'Excellent (90-100)'),
        ('tres_bon', 'Très Bon (80-89)'),
        ('bon', 'Bon (70-79)'),
        ('moyen', 'Moyen (60-69)'),
        ('faible', 'Faible (50-59)'),
        ('critique', 'Critique (<50)')
    ], string='Niveau Performance', compute='_compute_niveau_performance', store=True)
    
    # ===== COMPARAISONS =====
    evolution_vs_periode_precedente = fields.Float(
        'Évolution vs Période Précédente (%)',
        compute='_compute_evolution_precedente',
        store=True
    )
    
    position_benchmarking = fields.Integer(
        'Position Benchmarking',
        help="Position par rapport aux autres communes"
    )
    
    ecart_vs_moyenne_regionale = fields.Float(
        'Écart vs Moyenne Régionale (%)',
        help="Écart par rapport à la moyenne régionale"
    )
    
    # ===== PRÉDICTIONS =====
    tendance_prevue = fields.Selection([
        ('amelioration', 'Amélioration'),
        ('stable', 'Stable'),
        ('degradation', 'Dégradation')
    ], string='Tendance Prévue', help="Tendance prévue pour la prochaine période")
    
    score_prevu_periode_suivante = fields.Float(
        'Score Prévu Période Suivante',
        help="Score prévu pour la période suivante"
    )
    
    recommandations_ia = fields.Text(
        'Recommandations IA',
        help="Recommandations générées par l'intelligence artificielle"
    )
    
    # ===== CHAMPS TECHNIQUES =====
    currency_id = fields.Many2one(
        'res.currency',
        'Devise',
        default=lambda self: self.env.company.currency_id
    )
    
    donnees_brutes_json = fields.Text(
        'Données Brutes JSON',
        help="Données brutes utilisées pour les calculs"
    )
    
    date_calcul = fields.Datetime(
        'Date Calcul',
        default=fields.Datetime.now,
        readonly=True
    )
    
    # ===== MÉTHODES CALCULÉES =====
    
    @api.depends('commune_id', 'date_mesure', 'periode_type')
    def _compute_designation_complete(self):
        """Calcul désignation complète"""
        for perf in self:
            elements = []
            if perf.commune_id:
                elements.append(perf.commune_id.name)
            if perf.date_mesure:
                elements.append(perf.date_mesure.strftime('%Y-%m'))
            if perf.periode_type:
                elements.append(dict(perf._fields['periode_type'].selection)[perf.periode_type])
            
            perf.designation_complete = ' - '.join(elements) if elements else 'Performance'
    
    @api.depends('nb_interventions_total', 'nb_interventions_terminees')
    def _compute_taux_completion(self):
        """Calcul taux de completion"""
        for perf in self:
            if perf.nb_interventions_total > 0:
                perf.taux_completion = (perf.nb_interventions_terminees / perf.nb_interventions_total) * 100
            else:
                perf.taux_completion = 0.0
    
    @api.depends('cout_total_interventions', 'nb_interventions_total')
    def _compute_cout_moyen_intervention(self):
        """Calcul coût moyen intervention"""
        for perf in self:
            if perf.nb_interventions_total > 0:
                perf.cout_moyen_intervention = perf.cout_total_interventions / perf.nb_interventions_total
            else:
                perf.cout_moyen_intervention = 0.0
    
    @api.depends('cout_total_interventions', 'budget_alloue_total')
    def _compute_taux_utilisation_budget(self):
        """Calcul taux utilisation budget"""
        for perf in self:
            if perf.budget_alloue_total > 0:
                perf.taux_utilisation_budget = (perf.cout_total_interventions / perf.budget_alloue_total) * 100
            else:
                perf.taux_utilisation_budget = 0.0
    
    @api.depends('nb_interventions_total', 'nb_agents_mobilises')
    def _compute_productivite_agent(self):
        """Calcul productivité agent"""
        for perf in self:
            if perf.nb_agents_mobilises > 0:
                perf.productivite_agent = perf.nb_interventions_total / perf.nb_agents_mobilises
            else:
                perf.productivite_agent = 0.0
    
    @api.depends('taux_completion', 'satisfaction_moyenne', 'note_qualite_moyenne', 
                 'taux_utilisation_budget', 'performance_voirie', 'performance_eclairage',
                 'performance_dechets', 'performance_espaces_verts', 'performance_signalisation')
    def _compute_score_global(self):
        """Calcul score global de performance"""
        for perf in self:
            # Pondération des différents indicateurs
            score = 0.0
            
            # Performance opérationnelle (40%)
            score += (perf.taux_completion or 0) * 0.15  # 15%
            score += (perf.satisfaction_moyenne or 0) * 20 * 0.10  # 10% (conversion /5 vers /100)
            score += (perf.note_qualite_moyenne or 0) * 10 * 0.15  # 15% (conversion /10 vers /100)
            
            # Performance financière (20%)
            if perf.taux_utilisation_budget <= 100:
                score += (100 - abs(perf.taux_utilisation_budget - 85)) * 0.20  # Optimal à 85%
            
            # Performance par domaine (30%)
            domaines = [
                perf.performance_voirie or 0,
                perf.performance_eclairage or 0,
                perf.performance_dechets or 0,
                perf.performance_espaces_verts or 0,
                perf.performance_signalisation or 0
            ]
            if domaines:
                score += (sum(domaines) / len(domaines)) * 10 * 0.30  # 30%
            
            # Innovation et environnement (10%)
            score += (perf.impact_environnemental_score or 0) * 10 * 0.05  # 5%
            score += (perf.score_maturite_digitale or 0) * 10 * 0.05  # 5%
            
            perf.score_performance_global = min(100, max(0, score))
    
    @api.depends('score_performance_global')
    def _compute_niveau_performance(self):
        """Calcul niveau de performance"""
        for perf in self:
            score = perf.score_performance_global
            if score >= 90:
                perf.niveau_performance = 'excellent'
            elif score >= 80:
                perf.niveau_performance = 'tres_bon'
            elif score >= 70:
                perf.niveau_performance = 'bon'
            elif score >= 60:
                perf.niveau_performance = 'moyen'
            elif score >= 50:
                perf.niveau_performance = 'faible'
            else:
                perf.niveau_performance = 'critique'
    
    @api.depends('score_performance_global', 'commune_id', 'date_mesure', 'periode_type')
    def _compute_evolution_precedente(self):
        """Calcul évolution vs période précédente"""
        for perf in self:
            if perf.periode_type == 'mois':
                date_precedente = perf.date_mesure - timedelta(days=30)
            elif perf.periode_type == 'trimestre':
                date_precedente = perf.date_mesure - timedelta(days=90)
            elif perf.periode_type == 'annee':
                date_precedente = perf.date_mesure - timedelta(days=365)
            else:
                date_precedente = perf.date_mesure - timedelta(days=7)
            
            perf_precedente = self.search([
                ('commune_id', '=', perf.commune_id.id),
                ('periode_type', '=', perf.periode_type),
                ('date_mesure', '<=', date_precedente)
            ], limit=1, order='date_mesure desc')
            
            if perf_precedente and perf_precedente.score_performance_global > 0:
                evolution = ((perf.score_performance_global - perf_precedente.score_performance_global) / 
                           perf_precedente.score_performance_global) * 100
                perf.evolution_vs_periode_precedente = evolution
            else:
                perf.evolution_vs_periode_precedente = 0.0
    
    # ===== MÉTHODES MÉTIER =====
    
    @api.model
    def calculer_performance_periode(self, commune_id, date_debut, date_fin, periode_type='mois'):
        """Calculer la performance pour une période donnée"""
        
        # Récupération des interventions de la période
        interventions = self.env['st.intervention'].search([
            ('commune_id', '=', commune_id),
            ('date_creation', '>=', date_debut),
            ('date_creation', '<=', date_fin)
        ])
        
        # Calculs KPI interventions
        nb_total = len(interventions)
        nb_terminees = len(interventions.filtered(lambda i: i.state == 'terminee'))
        
        durees = interventions.filtered(lambda i: i.duree_reelle_heures > 0).mapped('duree_reelle_heures')
        duree_moyenne = sum(durees) / len(durees) if durees else 0
        
        delais = interventions.filtered(lambda i: i.delai_planification_heures > 0).mapped('delai_planification_heures')
        delai_moyen = sum(delais) / len(delais) if delais else 0
        
        # Calculs qualité
        satisfactions = interventions.filtered(lambda i: i.satisfaction_citoyen).mapped('satisfaction_citoyen')
        satisfaction_moy = sum(int(s) for s in satisfactions) / len(satisfactions) if satisfactions else 0
        
        notes_qualite = interventions.filtered(lambda i: i.note_globale > 0).mapped('note_globale')
        note_qualite_moy = sum(notes_qualite) / len(notes_qualite) if notes_qualite else 0
        
        # Calculs financiers
        cout_total = sum(interventions.mapped('cout_total'))
        budget_total = sum(interventions.mapped('budget_alloue'))
        
        # Calculs ressources
        agents = interventions.mapped('agents_ids')
        nb_agents = len(set(agents.ids)) if agents else 0
        
        heures_total = sum(interventions.mapped('duree_reelle_heures'))
        
        # Calculs par domaine
        performance_domaines = self._calculer_performance_domaines(commune_id, date_debut, date_fin)
        
        # Calculs environnementaux
        impact_env = self._calculer_impact_environnemental(commune_id, date_debut, date_fin)
        
        # Création enregistrement performance
        vals = {
            'commune_id': commune_id,
            'date_mesure': date_fin,
            'periode_type': periode_type,
            'nb_interventions_total': nb_total,
            'nb_interventions_terminees': nb_terminees,
            'duree_moyenne_intervention': duree_moyenne,
            'delai_moyen_planification': delai_moyen,
            'satisfaction_moyenne': satisfaction_moy,
            'note_qualite_moyenne': note_qualite_moy,
            'cout_total_interventions': cout_total,
            'budget_alloue_total': budget_total,
            'nb_agents_mobilises': nb_agents,
            'heures_travail_total': heures_total,
            'performance_voirie': performance_domaines.get('voirie', 0),
            'performance_eclairage': performance_domaines.get('eclairage', 0),
            'performance_dechets': performance_domaines.get('dechets', 0),
            'performance_espaces_verts': performance_domaines.get('espaces_verts', 0),
            'performance_signalisation': performance_domaines.get('signalisation', 0),
            'impact_environnemental_score': impact_env.get('score', 0),
            'co2_economise_tonnes': impact_env.get('co2_economise', 0),
            'energie_economisee_kwh': impact_env.get('energie_economisee', 0),
        }
        
        # Génération recommandations IA
        vals['recommandations_ia'] = self._generer_recommandations_ia(vals)
        
        # Données brutes pour traçabilité
        vals['donnees_brutes_json'] = json.dumps({
            'interventions_ids': interventions.ids,
            'calculs_details': performance_domaines,
            'impact_environnemental': impact_env
        }, default=str)
        
        return self.create(vals)
    
    def _calculer_performance_domaines(self, commune_id, date_debut, date_fin):
        """Calculer performance par domaine technique"""
        domaines = {}
        
        for domaine in ['voirie', 'maintenance', 'dechets', 'espaces_verts', 'signalisation']:
            interventions_domaine = self.env['st.intervention'].search([
                ('commune_id', '=', commune_id),
                ('domaine_technique', '=', domaine),
                ('date_creation', '>=', date_debut),
                ('date_creation', '<=', date_fin)
            ])
            
            if interventions_domaine:
                # Calcul score basé sur plusieurs critères
                taux_reussite = len(interventions_domaine.filtered(lambda i: i.state == 'terminee')) / len(interventions_domaine)
                
                notes = interventions_domaine.filtered(lambda i: i.note_globale > 0).mapped('note_globale')
                note_moyenne = sum(notes) / len(notes) if notes else 5
                
                # Score pondéré
                score = (taux_reussite * 5) + (note_moyenne * 0.5)
                domaines[domaine] = min(10, score)
            else:
                domaines[domaine] = 5.0  # Score neutre si pas d'interventions
        
        return domaines
    
    def _calculer_impact_environnemental(self, commune_id, date_debut, date_fin):
        """Calculer impact environnemental"""
        # Calculs basés sur les espaces verts et éclairage LED
        espaces_verts = self.env['st.espace.vert'].search([('commune_id', '=', commune_id)])
        co2_capte = sum(espaces_verts.mapped('captation_co2_tonnes_an'))
        
        points_led = self.env['st.point.lumineux'].search([
            ('commune_id', '=', commune_id),
            ('type_luminaire', '=', 'led')
        ])
        energie_economisee = len(points_led) * 100 * 12  # Estimation kWh/an
        
        # Score environnemental
        score = min(10, (co2_capte * 2) + (len(points_led) * 0.01))
        
        return {
            'score': score,
            'co2_economise': co2_capte,
            'energie_economisee': energie_economisee
        }
    
    def _generer_recommandations_ia(self, donnees):
        """Générer recommandations basées sur l'IA"""
        recommandations = []
        
        # Analyse taux de completion
        if donnees.get('nb_interventions_total', 0) > 0:
            taux = (donnees.get('nb_interventions_terminees', 0) / donnees['nb_interventions_total']) * 100
            if taux < 80:
                recommandations.append("Améliorer le taux de completion des interventions (actuellement {:.1f}%)".format(taux))
        
        # Analyse satisfaction
        if donnees.get('satisfaction_moyenne', 0) < 4:
            recommandations.append("Améliorer la satisfaction citoyens (note actuelle: {:.1f}/5)".format(donnees.get('satisfaction_moyenne', 0)))
        
        # Analyse budget
        if donnees.get('budget_alloue_total', 0) > 0:
            taux_budget = (donnees.get('cout_total_interventions', 0) / donnees['budget_alloue_total']) * 100
            if taux_budget > 95:
                recommandations.append("Optimiser l'utilisation du budget (dépassement prévu)")
            elif taux_budget < 70:
                recommandations.append("Sous-utilisation du budget détectée - possibilité d'augmenter les interventions préventives")
        
        # Analyse performance domaines
        domaines_faibles = []
        for domaine in ['voirie', 'eclairage', 'dechets', 'espaces_verts', 'signalisation']:
            score = donnees.get(f'performance_{domaine}', 0)
            if score < 6:
                domaines_faibles.append(domaine)
        
        if domaines_faibles:
            recommandations.append(f"Renforcer les domaines: {', '.join(domaines_faibles)}")
        
        # Recommandations environnementales
        if donnees.get('impact_environnemental_score', 0) < 5:
            recommandations.append("Développer les actions environnementales (espaces verts, éclairage LED)")
        
        return '\n'.join(recommandations) if recommandations else "Performance satisfaisante - Maintenir les efforts actuels"
    
    @api.model
    def generer_rapport_performance(self, commune_id, periode_mois=12):
        """Générer rapport de performance complet"""
        date_fin = fields.Date.today()
        date_debut = date_fin - timedelta(days=periode_mois*30)
        
        performances = self.search([
            ('commune_id', '=', commune_id),
            ('date_mesure', '>=', date_debut),
            ('date_mesure', '<=', date_fin)
        ], order='date_mesure')
        
        if not performances:
            return {'error': 'Aucune donnée de performance disponible'}
        
        # Calculs statistiques
        scores = performances.mapped('score_performance_global')
        
        rapport = {
            'periode': {
                'debut': date_debut,
                'fin': date_fin,
                'nb_mesures': len(performances)
            },
            'performance_globale': {
                'score_actuel': scores[-1] if scores else 0,
                'score_moyen': sum(scores) / len(scores) if scores else 0,
                'score_min': min(scores) if scores else 0,
                'score_max': max(scores) if scores else 0,
                'tendance': self._calculer_tendance(scores)
            },
            'evolution': {
                'evolution_totale': scores[-1] - scores[0] if len(scores) > 1 else 0,
                'evolution_moyenne_mensuelle': (scores[-1] - scores[0]) / len(scores) if len(scores) > 1 else 0
            },
            'domaines': self._analyser_domaines(performances),
            'recommandations': self._generer_recommandations_globales(performances),
            'predictions': self._generer_predictions(performances)
        }
        
        return rapport
    
    def _calculer_tendance(self, scores):
        """Calculer tendance des scores"""
        if len(scores) < 3:
            return 'stable'
        
        # Régression linéaire simple
        n = len(scores)
        x = list(range(n))
        y = scores
        
        sum_x = sum(x)
        sum_y = sum(y)
        sum_xy = sum(x[i] * y[i] for i in range(n))
        sum_x2 = sum(x[i] ** 2 for i in range(n))
        
        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2)
        
        if slope > 0.5:
            return 'amelioration'
        elif slope < -0.5:
            return 'degradation'
        else:
            return 'stable'
    
    def _analyser_domaines(self, performances):
        """Analyser performance par domaine"""
        domaines = {}
        
        for domaine in ['voirie', 'eclairage', 'dechets', 'espaces_verts', 'signalisation']:
            scores = performances.mapped(f'performance_{domaine}')
            if scores:
                domaines[domaine] = {
                    'score_actuel': scores[-1],
                    'score_moyen': sum(scores) / len(scores),
                    'evolution': scores[-1] - scores[0] if len(scores) > 1 else 0,
                    'niveau': 'excellent' if scores[-1] >= 8 else 'bon' if scores[-1] >= 6 else 'moyen' if scores[-1] >= 4 else 'faible'
                }
        
        return domaines
    
    def _generer_recommandations_globales(self, performances):
        """Générer recommandations globales"""
        derniere_perf = performances[-1] if performances else None
        if not derniere_perf:
            return []
        
        recommandations = []
        
        # Analyse score global
        if derniere_perf.score_performance_global < 70:
            recommandations.append({
                'priorite': 'haute',
                'domaine': 'global',
                'action': 'Plan d\'amélioration global requis',
                'impact_estime': 'Fort'
            })
        
        # Analyse par domaine
        domaines_critiques = []
        for domaine in ['voirie', 'eclairage', 'dechets', 'espaces_verts', 'signalisation']:
            score = getattr(derniere_perf, f'performance_{domaine}', 0)
            if score < 5:
                domaines_critiques.append(domaine)
        
        if domaines_critiques:
            recommandations.append({
                'priorite': 'haute',
                'domaine': 'technique',
                'action': f'Renforcement urgent: {", ".join(domaines_critiques)}',
                'impact_estime': 'Fort'
            })
        
        # Analyse financière
        if derniere_perf.taux_utilisation_budget > 95:
            recommandations.append({
                'priorite': 'moyenne',
                'domaine': 'financier',
                'action': 'Optimisation budgétaire nécessaire',
                'impact_estime': 'Moyen'
            })
        
        return recommandations
    
    def _generer_predictions(self, performances):
        """Générer prédictions basées sur les tendances"""
        if len(performances) < 3:
            return {'message': 'Données insuffisantes pour prédictions'}
        
        scores = performances.mapped('score_performance_global')
        tendance = self._calculer_tendance(scores)
        
        # Prédiction simple basée sur la tendance
        score_actuel = scores[-1]
        if tendance == 'amelioration':
            score_prevu = min(100, score_actuel + 5)
            confiance = 'Moyenne'
        elif tendance == 'degradation':
            score_prevu = max(0, score_actuel - 5)
            confiance = 'Moyenne'
        else:
            score_prevu = score_actuel
            confiance = 'Haute'
        
        return {
            'score_prevu_3_mois': score_prevu,
            'tendance': tendance,
            'confiance': confiance,
            'facteurs_risque': self._identifier_facteurs_risque(performances[-1]),
            'opportunites': self._identifier_opportunites(performances[-1])
        }
    
    def _identifier_facteurs_risque(self, performance):
        """Identifier facteurs de risque"""
        risques = []
        
        if performance.taux_completion < 80:
            risques.append('Taux de completion faible')
        
        if performance.satisfaction_moyenne < 3.5:
            risques.append('Satisfaction citoyens dégradée')
        
        if performance.taux_utilisation_budget > 95:
            risques.append('Dépassement budgétaire')
        
        return risques
    
    def _identifier_opportunites(self, performance):
        """Identifier opportunités d'amélioration"""
        opportunites = []
        
        if performance.taux_digitalisation < 70:
            opportunites.append('Digitalisation des processus')
        
        if performance.impact_environnemental_score < 7:
            opportunites.append('Développement actions environnementales')
        
        if performance.taux_utilisation_budget < 80:
            opportunites.append('Augmentation interventions préventives')
        
        return opportunites
    
    # ===== MÉTHODES D'ACTION =====
    
    def action_generer_plan_amelioration(self):
        """Générer plan d'amélioration personnalisé"""
        self.ensure_one()
        
        plan = {
            'objectifs': self._definir_objectifs_amelioration(),
            'actions': self._proposer_actions_amelioration(),
            'planning': self._etablir_planning_amelioration(),
            'budget_estime': self._estimer_budget_amelioration(),
            'indicateurs_suivi': self._definir_indicateurs_suivi()
        }
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Plan d\'Amélioration'),
            'res_model': 'st.plan.amelioration',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_performance_id': self.id,
                'default_plan_json': json.dumps(plan, default=str)
            }
        }
    
    def _definir_objectifs_amelioration(self):
        """Définir objectifs d'amélioration"""
        objectifs = []
        
        if self.score_performance_global < 80:
            objectifs.append({
                'indicateur': 'Score Performance Global',
                'valeur_actuelle': self.score_performance_global,
                'valeur_cible': min(100, self.score_performance_global + 15),
                'delai_mois': 6
            })
        
        if self.satisfaction_moyenne < 4:
            objectifs.append({
                'indicateur': 'Satisfaction Citoyens',
                'valeur_actuelle': self.satisfaction_moyenne,
                'valeur_cible': 4.5,
                'delai_mois': 3
            })
        
        return objectifs
    
    def _proposer_actions_amelioration(self):
        """Proposer actions d'amélioration"""
        actions = []
        
        # Actions basées sur les faiblesses identifiées
        if self.performance_voirie < 6:
            actions.append({
                'domaine': 'Voirie',
                'action': 'Renforcement maintenance préventive',
                'priorite': 'Haute',
                'cout_estime': 500000,
                'impact_estime': 'Fort'
            })
        
        if self.taux_digitalisation < 60:
            actions.append({
                'domaine': 'Digital',
                'action': 'Déploiement outils mobiles équipes',
                'priorite': 'Moyenne',
                'cout_estime': 200000,
                'impact_estime': 'Moyen'
            })
        
        return actions
    
    def _etablir_planning_amelioration(self):
        """Établir planning d'amélioration"""
        return {
            'phase_1': 'Mois 1-2: Actions urgentes',
            'phase_2': 'Mois 3-4: Optimisations',
            'phase_3': 'Mois 5-6: Consolidation'
        }
    
    def _estimer_budget_amelioration(self):
        """Estimer budget nécessaire"""
        # Estimation basée sur les actions proposées
        return {
            'budget_total': 1000000,  # FCFA
            'repartition': {
                'formation': 200000,
                'equipement': 500000,
                'digitalisation': 300000
            }
        }
    
    def _definir_indicateurs_suivi(self):
        """Définir indicateurs de suivi"""
        return [
            'Score Performance Global',
            'Satisfaction Citoyens',
            'Taux Completion Interventions',
            'Respect Délais',
            'Utilisation Budget'
        ]
    
    # ===== CONTRAINTES =====
    
    @api.constrains('score_performance_global')
    def _check_score_global(self):
        """Vérifier score global"""
        for perf in self:
            if not (0 <= perf.score_performance_global <= 100):
                raise ValidationError(_("Le score global doit être compris entre 0 et 100."))
    
    @api.constrains('date_mesure')
    def _check_date_mesure(self):
        """Vérifier date mesure"""
        for perf in self:
            if perf.date_mesure > fields.Date.today():
                raise ValidationError(_("La date de mesure ne peut pas être dans le futur."))


class StPerformanceIndicateur(models.Model):
    """Modèle pour les indicateurs de performance personnalisés"""
    
    _name = 'st.performance.indicateur'
    _description = 'Indicateur Performance Personnalisé'
    _order = 'sequence, name'
    
    name = fields.Char(
        'Nom Indicateur',
        required=True
    )
    
    code = fields.Char(
        'Code',
        required=True,
        help="Code unique pour l'indicateur"
    )
    
    description = fields.Text(
        'Description'
    )
    
    type_indicateur = fields.Selection([
        ('kpi', 'KPI'),
        ('ratio', 'Ratio'),
        ('pourcentage', 'Pourcentage'),
        ('score', 'Score'),
        ('compteur', 'Compteur')
    ], string='Type', required=True, default='kpi')
    
    unite_mesure = fields.Char(
        'Unité Mesure',
        help="Unité de mesure (%, €, heures, etc.)"
    )
    
    formule_calcul = fields.Text(
        'Formule Calcul',
        help="Formule de calcul de l'indicateur"
    )
    
    seuil_critique = fields.Float(
        'Seuil Critique',
        help="Valeur en dessous de laquelle l'indicateur est critique"
    )
    
    seuil_alerte = fields.Float(
        'Seuil Alerte',
        help="Valeur en dessous de laquelle l'indicateur est en alerte"
    )
    
    objectif_cible = fields.Float(
        'Objectif Cible',
        help="Valeur cible à atteindre"
    )
    
    sequence = fields.Integer(
        'Séquence',
        default=10
    )
    
    active = fields.Boolean(
        'Actif',
        default=True
    )
    
    @api.constrains('code')
    def _check_code_unique(self):
        """Vérifier unicité du code"""
        for indicateur in self:
            if self.search_count([('code', '=', indicateur.code)]) > 1:
                raise ValidationError(_("Le code de l'indicateur doit être unique."))