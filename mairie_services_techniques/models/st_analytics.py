# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta, date
import json
import statistics
import math
import logging

_logger = logging.getLogger(__name__)

class StAnalytics(models.Model):
    """Modèle pour l'analytics avancé et l'intelligence artificielle"""
    
    _name = 'st.analytics'
    _description = 'Analytics Services Techniques'
    _order = 'date_analyse desc, type_analyse'
    _rec_name = 'designation_complete'
    
    # ===== IDENTIFICATION =====
    designation_complete = fields.Char(
        'Désignation',
        compute='_compute_designation_complete',
        store=True
    )
    
    type_analyse = fields.Selection([
        ('predictive', 'Analyse Prédictive'),
        ('descriptive', 'Analyse Descriptive'),
        ('prescriptive', 'Analyse Prescriptive'),
        ('diagnostic', 'Analyse Diagnostique'),
        ('real_time', 'Analyse Temps Réel'),
        ('comparative', 'Analyse Comparative'),
        ('trend', 'Analyse Tendances'),
        ('anomaly', 'Détection Anomalies')
    ], string='Type Analyse', required=True)
    
    commune_id = fields.Many2one(
        'mairie.commune',
        'Commune',
        required=True
    )
    
    date_analyse = fields.Datetime(
        'Date Analyse',
        required=True,
        default=fields.Datetime.now
    )
    
    periode_analysee_debut = fields.Date(
        'Début Période Analysée',
        required=True
    )
    
    periode_analysee_fin = fields.Date(
        'Fin Période Analysée',
        required=True
    )
    
    # ===== CONFIGURATION ANALYSE =====
    domaines_analyses = fields.Selection([
        ('tous', 'Tous Domaines'),
        ('voirie', 'Voirie Uniquement'),
        ('eclairage', 'Éclairage Uniquement'),
        ('dechets', 'Déchets Uniquement'),
        ('espaces_verts', 'Espaces Verts Uniquement'),
        ('signalisation', 'Signalisation Uniquement'),
        ('multi', 'Multi-Domaines Sélectionnés')
    ], string='Domaines Analysés', default='tous')
    
    algorithme_utilise = fields.Selection([
        ('regression_lineaire', 'Régression Linéaire'),
        ('regression_polynomiale', 'Régression Polynomiale'),
        ('arima', 'ARIMA (Séries Temporelles)'),
        ('machine_learning', 'Machine Learning'),
        ('deep_learning', 'Deep Learning'),
        ('clustering', 'Clustering'),
        ('classification', 'Classification'),
        ('neural_network', 'Réseau de Neurones'),
        ('random_forest', 'Random Forest'),
        ('gradient_boosting', 'Gradient Boosting')
    ], string='Algorithme Utilisé', default='regression_lineaire')
    
    niveau_confiance = fields.Float(
        'Niveau Confiance (%)',
        default=85.0,
        help="Niveau de confiance des prédictions"
    )
    
    # ===== DONNÉES D'ENTRÉE =====
    nb_points_donnees = fields.Integer(
        'Nombre Points Données',
        help="Nombre de points de données analysés"
    )
    
    variables_analysees = fields.Text(
        'Variables Analysées',
        help="Liste des variables incluses dans l'analyse"
    )
    
    donnees_sources_json = fields.Text(
        'Données Sources JSON',
        help="Données sources utilisées pour l'analyse"
    )
    
    # ===== RÉSULTATS ANALYSE DESCRIPTIVE =====
    moyenne_generale = fields.Float(
        'Moyenne Générale',
        help="Moyenne des valeurs analysées"
    )
    
    mediane_generale = fields.Float(
        'Médiane Générale',
        help="Médiane des valeurs analysées"
    )
    
    ecart_type = fields.Float(
        'Écart Type',
        help="Écart type des valeurs"
    )
    
    variance = fields.Float(
        'Variance',
        help="Variance des valeurs"
    )
    
    coefficient_variation = fields.Float(
        'Coefficient Variation (%)',
        compute='_compute_coefficient_variation',
        store=True
    )
    
    # ===== RÉSULTATS ANALYSE TENDANCES =====
    tendance_generale = fields.Selection([
        ('forte_hausse', 'Forte Hausse'),
        ('hausse_moderee', 'Hausse Modérée'),
        ('stable', 'Stable'),
        ('baisse_moderee', 'Baisse Modérée'),
        ('forte_baisse', 'Forte Baisse'),
        ('cyclique', 'Cyclique'),
        ('irreguliere', 'Irrégulière')
    ], string='Tendance Générale')
    
    pente_tendance = fields.Float(
        'Pente Tendance',
        help="Pente de la tendance (positif = hausse, négatif = baisse)"
    )
    
    r_squared = fields.Float(
        'R² (Qualité Ajustement)',
        help="Coefficient de détermination (0-1)"
    )
    
    saisonnalite_detectee = fields.Boolean(
        'Saisonnalité Détectée',
        help="Présence de patterns saisonniers"
    )
    
    periode_saisonnalite = fields.Char(
        'Période Saisonnalité',
        help="Période de la saisonnalité détectée"
    )
    
    # ===== PRÉDICTIONS =====
    predictions_json = fields.Text(
        'Prédictions JSON',
        help="Prédictions générées par l'algorithme"
    )
    
    horizon_prediction_jours = fields.Integer(
        'Horizon Prédiction (jours)',
        default=90,
        help="Nombre de jours pour les prédictions"
    )
    
    precision_predictions = fields.Float(
        'Précision Prédictions (%)',
        help="Précision estimée des prédictions"
    )
    
    intervalle_confiance_inf = fields.Float(
        'Intervalle Confiance Inférieur',
        help="Borne inférieure de l'intervalle de confiance"
    )
    
    intervalle_confiance_sup = fields.Float(
        'Intervalle Confiance Supérieur',
        help="Borne supérieure de l'intervalle de confiance"
    )
    
    # ===== DÉTECTION ANOMALIES =====
    anomalies_detectees = fields.Integer(
        'Anomalies Détectées',
        help="Nombre d'anomalies détectées"
    )
    
    anomalies_json = fields.Text(
        'Anomalies JSON',
        help="Détails des anomalies détectées"
    )
    
    seuil_anomalie = fields.Float(
        'Seuil Anomalie',
        default=2.0,
        help="Seuil de détection des anomalies (en écarts-types)"
    )
    
    # ===== CLUSTERING ET SEGMENTATION =====
    nb_clusters = fields.Integer(
        'Nombre Clusters',
        help="Nombre de clusters identifiés"
    )
    
    clusters_json = fields.Text(
        'Clusters JSON',
        help="Détails des clusters identifiés"
    )
    
    silhouette_score = fields.Float(
        'Score Silhouette',
        help="Score de qualité du clustering (0-1)"
    )
    
    # ===== CORRÉLATIONS =====
    correlations_json = fields.Text(
        'Corrélations JSON',
        help="Matrice des corrélations entre variables"
    )
    
    correlation_principale = fields.Float(
        'Corrélation Principale',
        help="Corrélation la plus forte identifiée"
    )
    
    variables_correlees = fields.Char(
        'Variables Corrélées',
        help="Variables ayant la corrélation la plus forte"
    )
    
    # ===== RECOMMANDATIONS IA =====
    recommandations_ia = fields.Text(
        'Recommandations IA',
        help="Recommandations générées par l'intelligence artificielle"
    )
    
    actions_suggerees = fields.Text(
        'Actions Suggérées',
        help="Actions concrètes suggérées par l'IA"
    )
    
    priorite_actions = fields.Selection([
        ('critique', 'Critique'),
        ('haute', 'Haute'),
        ('moyenne', 'Moyenne'),
        ('faible', 'Faible')
    ], string='Priorité Actions', default='moyenne')
    
    impact_estime = fields.Selection([
        ('tres_fort', 'Très Fort'),
        ('fort', 'Fort'),
        ('moyen', 'Moyen'),
        ('faible', 'Faible')
    ], string='Impact Estimé', default='moyen')
    
    # ===== MÉTRIQUES QUALITÉ =====
    qualite_donnees = fields.Float(
        'Qualité Données (%)',
        help="Pourcentage de qualité des données analysées"
    )
    
    completude_donnees = fields.Float(
        'Complétude Données (%)',
        help="Pourcentage de complétude des données"
    )
    
    coherence_donnees = fields.Float(
        'Cohérence Données (%)',
        help="Pourcentage de cohérence des données"
    )
    
    fiabilite_analyse = fields.Selection([
        ('tres_haute', 'Très Haute'),
        ('haute', 'Haute'),
        ('moyenne', 'Moyenne'),
        ('faible', 'Faible'),
        ('tres_faible', 'Très Faible')
    ], string='Fiabilité Analyse', compute='_compute_fiabilite_analyse', store=True)
    
    # ===== PERFORMANCE ALGORITHME =====
    temps_execution_secondes = fields.Float(
        'Temps Exécution (secondes)',
        help="Temps d'exécution de l'analyse"
    )
    
    memoire_utilisee_mb = fields.Float(
        'Mémoire Utilisée (MB)',
        help="Mémoire utilisée pour l'analyse"
    )
    
    complexite_algorithmique = fields.Char(
        'Complexité Algorithmique',
        help="Complexité de l'algorithme utilisé"
    )
    
    # ===== VALIDATION MODÈLE =====
    score_validation = fields.Float(
        'Score Validation',
        help="Score de validation du modèle"
    )
    
    erreur_moyenne = fields.Float(
        'Erreur Moyenne',
        help="Erreur moyenne du modèle"
    )
    
    erreur_absolue_moyenne = fields.Float(
        'Erreur Absolue Moyenne',
        help="Erreur absolue moyenne (MAE)"
    )
    
    erreur_quadratique_moyenne = fields.Float(
        'Erreur Quadratique Moyenne',
        help="Erreur quadratique moyenne (MSE)"
    )
    
    # ===== CHAMPS TECHNIQUES =====
    statut_analyse = fields.Selection([
        ('en_cours', 'En Cours'),
        ('terminee', 'Terminée'),
        ('erreur', 'Erreur'),
        ('annulee', 'Annulée')
    ], string='Statut', default='en_cours')
    
    log_execution = fields.Text(
        'Log Exécution',
        help="Log détaillé de l'exécution de l'analyse"
    )
    
    version_algorithme = fields.Char(
        'Version Algorithme',
        default='1.0'
    )
    
    # ===== MÉTHODES CALCULÉES =====
    
    @api.depends('type_analyse', 'commune_id', 'date_analyse')
    def _compute_designation_complete(self):
        """Calcul désignation complète"""
        for analytics in self:
            elements = []
            if analytics.type_analyse:
                type_label = dict(analytics._fields['type_analyse'].selection).get(analytics.type_analyse, '')
                elements.append(type_label)
            if analytics.commune_id:
                elements.append(analytics.commune_id.name)
            if analytics.date_analyse:
                elements.append(analytics.date_analyse.strftime('%Y-%m-%d'))
            
            analytics.designation_complete = ' - '.join(elements) if elements else 'Analytics'
    
    @api.depends('moyenne_generale', 'ecart_type')
    def _compute_coefficient_variation(self):
        """Calcul coefficient de variation"""
        for analytics in self:
            if analytics.moyenne_generale and analytics.moyenne_generale != 0:
                analytics.coefficient_variation = (analytics.ecart_type / abs(analytics.moyenne_generale)) * 100
            else:
                analytics.coefficient_variation = 0.0
    
    @api.depends('qualite_donnees', 'completude_donnees', 'coherence_donnees', 'precision_predictions')
    def _compute_fiabilite_analyse(self):
        """Calcul fiabilité de l'analyse"""
        for analytics in self:
            scores = [
                analytics.qualite_donnees or 0,
                analytics.completude_donnees or 0,
                analytics.coherence_donnees or 0,
                analytics.precision_predictions or 0
            ]
            
            score_moyen = sum(scores) / len(scores) if scores else 0
            
            if score_moyen >= 90:
                analytics.fiabilite_analyse = 'tres_haute'
            elif score_moyen >= 80:
                analytics.fiabilite_analyse = 'haute'
            elif score_moyen >= 70:
                analytics.fiabilite_analyse = 'moyenne'
            elif score_moyen >= 60:
                analytics.fiabilite_analyse = 'faible'
            else:
                analytics.fiabilite_analyse = 'tres_faible'
    
    # ===== MÉTHODES MÉTIER =====
    
    @api.model
    def lancer_analyse_predictive(self, commune_id, domaine=None, horizon_jours=90):
        """Lancer une analyse prédictive"""
        
        # Récupération des données historiques
        date_fin = fields.Date.today()
        date_debut = date_fin - timedelta(days=365)  # 1 an d'historique
        
        donnees = self._recuperer_donnees_historiques(commune_id, date_debut, date_fin, domaine)
        
        if not donnees:
            raise UserError(_("Données insuffisantes pour l'analyse prédictive"))
        
        # Création de l'enregistrement d'analyse
        analytics = self.create({
            'type_analyse': 'predictive',
            'commune_id': commune_id,
            'periode_analysee_debut': date_debut,
            'periode_analysee_fin': date_fin,
            'domaines_analyses': domaine or 'tous',
            'horizon_prediction_jours': horizon_jours,
            'algorithme_utilise': 'regression_lineaire',
            'nb_points_donnees': len(donnees),
            'donnees_sources_json': json.dumps(donnees, default=str)
        })
        
        # Exécution de l'analyse
        analytics._executer_analyse_predictive(donnees, horizon_jours)
        
        return analytics
    
    def _recuperer_donnees_historiques(self, commune_id, date_debut, date_fin, domaine=None):
        """Récupérer données historiques pour analyse"""
        
        # Récupération interventions
        domain = [
            ('commune_id', '=', commune_id),
            ('date_creation', '>=', date_debut),
            ('date_creation', '<=', date_fin)
        ]
        
        if domaine and domaine != 'tous':
            domain.append(('domaine_technique', '=', domaine))
        
        interventions = self.env['st.intervention'].search(domain)
        
        # Agrégation par jour
        donnees = {}
        for intervention in interventions:
            date_key = intervention.date_creation.date().isoformat()
            
            if date_key not in donnees:
                donnees[date_key] = {
                    'date': date_key,
                    'nb_interventions': 0,
                    'cout_total': 0,
                    'duree_totale': 0,
                    'satisfaction_moyenne': 0,
                    'nb_urgentes': 0
                }
            
            donnees[date_key]['nb_interventions'] += 1
            donnees[date_key]['cout_total'] += intervention.cout_total or 0
            donnees[date_key]['duree_totale'] += intervention.duree_reelle_heures or 0
            
            if intervention.satisfaction_citoyen:
                donnees[date_key]['satisfaction_moyenne'] += int(intervention.satisfaction_citoyen)
            
            if intervention.priorite_municipale in ['urgente', 'critique']:
                donnees[date_key]['nb_urgentes'] += 1
        
        # Calcul moyennes
        for date_key, data in donnees.items():
            if data['nb_interventions'] > 0:
                data['satisfaction_moyenne'] = data['satisfaction_moyenne'] / data['nb_interventions']
        
        return list(donnees.values())
    
    def _executer_analyse_predictive(self, donnees, horizon_jours):
        """Exécuter l'analyse prédictive"""
        self.ensure_one()
        
        try:
            # Préparation des données
            dates = [datetime.strptime(d['date'], '%Y-%m-%d') for d in donnees]
            valeurs = [d['nb_interventions'] for d in donnees]
            
            if len(valeurs) < 10:
                raise UserError(_("Données insuffisantes pour l'analyse (minimum 10 points)"))
            
            # Calculs statistiques de base
            self.moyenne_generale = statistics.mean(valeurs)
            self.mediane_generale = statistics.median(valeurs)
            self.ecart_type = statistics.stdev(valeurs) if len(valeurs) > 1 else 0
            self.variance = statistics.variance(valeurs) if len(valeurs) > 1 else 0
            
            # Analyse de tendance (régression linéaire simple)
            n = len(valeurs)
            x = list(range(n))
            y = valeurs
            
            sum_x = sum(x)
            sum_y = sum(y)
            sum_xy = sum(x[i] * y[i] for i in range(n))
            sum_x2 = sum(x[i] ** 2 for i in range(n))
            
            # Calcul pente et ordonnée à l'origine
            if n * sum_x2 - sum_x ** 2 != 0:
                pente = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2)
                ordonnee = (sum_y - pente * sum_x) / n
                
                self.pente_tendance = pente
                
                # Calcul R²
                y_pred = [pente * x[i] + ordonnee for i in range(n)]
                ss_res = sum((y[i] - y_pred[i]) ** 2 for i in range(n))
                ss_tot = sum((y[i] - self.moyenne_generale) ** 2 for i in range(n))
                
                if ss_tot != 0:
                    self.r_squared = 1 - (ss_res / ss_tot)
                
                # Détermination tendance
                if pente > 0.1:
                    self.tendance_generale = 'hausse_moderee' if pente < 0.5 else 'forte_hausse'
                elif pente < -0.1:
                    self.tendance_generale = 'baisse_moderee' if pente > -0.5 else 'forte_baisse'
                else:
                    self.tendance_generale = 'stable'
                
                # Génération prédictions
                predictions = []
                for i in range(horizon_jours):
                    x_futur = n + i
                    y_pred = pente * x_futur + ordonnee
                    
                    # Ajout d'incertitude
                    marge_erreur = self.ecart_type * 1.96  # 95% confiance
                    
                    predictions.append({
                        'jour': i + 1,
                        'valeur_predite': max(0, y_pred),
                        'borne_inf': max(0, y_pred - marge_erreur),
                        'borne_sup': y_pred + marge_erreur
                    })
                
                self.predictions_json = json.dumps(predictions)
                self.precision_predictions = max(0, min(100, (1 - abs(pente) * 10) * 100))
            
            # Détection d'anomalies
            self._detecter_anomalies(valeurs)
            
            # Génération recommandations
            self._generer_recommandations_predictives()
            
            # Évaluation qualité
            self._evaluer_qualite_donnees(donnees)
            
            self.statut_analyse = 'terminee'
            
        except Exception as e:
            self.statut_analyse = 'erreur'
            self.log_execution = f"Erreur lors de l'analyse: {str(e)}"
            _logger.error(f"Erreur analyse prédictive: {e}")
    
    def _detecter_anomalies(self, valeurs):
        """Détecter les anomalies dans les données"""
        if len(valeurs) < 3:
            return
        
        moyenne = statistics.mean(valeurs)
        ecart_type = statistics.stdev(valeurs)
        
        anomalies = []
        for i, valeur in enumerate(valeurs):
            z_score = abs(valeur - moyenne) / ecart_type if ecart_type > 0 else 0
            
            if z_score > self.seuil_anomalie:
                anomalies.append({
                    'index': i,
                    'valeur': valeur,
                    'z_score': z_score,
                    'type': 'outlier'
                })
        
        self.anomalies_detectees = len(anomalies)
        self.anomalies_json = json.dumps(anomalies)
    
    def _generer_recommandations_predictives(self):
        """Générer recommandations basées sur l'analyse prédictive"""
        recommandations = []
        
        # Analyse tendance
        if self.tendance_generale in ['forte_hausse', 'hausse_moderee']:
            recommandations.append("Tendance à la hausse détectée - Prévoir renforcement des équipes")
            self.priorite_actions = 'haute'
        elif self.tendance_generale in ['forte_baisse', 'baisse_moderee']:
            recommandations.append("Tendance à la baisse détectée - Optimisation possible des ressources")
            self.priorite_actions = 'moyenne'
        
        # Analyse variabilité
        if self.coefficient_variation > 50:
            recommandations.append("Forte variabilité détectée - Améliorer la planification")
        
        # Analyse anomalies
        if self.anomalies_detectees > 0:
            recommandations.append(f"{self.anomalies_detectees} anomalies détectées - Investigation recommandée")
        
        # Analyse qualité prédictions
        if self.precision_predictions < 70:
            recommandations.append("Précision prédictive faible - Collecter plus de données")
        
        self.recommandations_ia = '\n'.join(recommandations) if recommandations else "Aucune recommandation spécifique"
        
        # Actions suggérées
        actions = []
        if self.tendance_generale == 'forte_hausse':
            actions.append("Recruter agents supplémentaires")
            actions.append("Augmenter budget maintenance préventive")
        elif self.anomalies_detectees > 5:
            actions.append("Analyser causes des pics d'activité")
            actions.append("Mettre en place système d'alerte précoce")
        
        self.actions_suggerees = '\n'.join(actions) if actions else "Maintenir surveillance continue"
    
    def _evaluer_qualite_donnees(self, donnees):
        """Évaluer la qualité des données"""
        if not donnees:
            return
        
        # Complétude
        champs_requis = ['nb_interventions', 'cout_total', 'duree_totale']
        total_champs = len(donnees) * len(champs_requis)
        champs_remplis = 0
        
        for data in donnees:
            for champ in champs_requis:
                if data.get(champ, 0) > 0:
                    champs_remplis += 1
        
        self.completude_donnees = (champs_remplis / total_champs) * 100 if total_champs > 0 else 0
        
        # Cohérence (pas de valeurs aberrantes extrêmes)
        valeurs = [d['nb_interventions'] for d in donnees]
        if valeurs:
            q1 = statistics.quantiles(valeurs, n=4)[0] if len(valeurs) > 4 else min(valeurs)
            q3 = statistics.quantiles(valeurs, n=4)[2] if len(valeurs) > 4 else max(valeurs)
            iqr = q3 - q1
            
            valeurs_coherentes = 0
            for val in valeurs:
                if q1 - 1.5 * iqr <= val <= q3 + 1.5 * iqr:
                    valeurs_coherentes += 1
            
            self.coherence_donnees = (valeurs_coherentes / len(valeurs)) * 100
        
        # Qualité globale
        self.qualite_donnees = (self.completude_donnees + self.coherence_donnees) / 2
    
    @api.model
    def lancer_analyse_comparative(self, commune_id, communes_comparaison_ids, periode_mois=12):
        """Lancer analyse comparative entre communes"""
        
        date_fin = fields.Date.today()
        date_debut = date_fin - timedelta(days=periode_mois*30)
        
        # Récupération données pour toutes les communes
        donnees_communes = {}
        
        for commune_comp_id in [commune_id] + communes_comparaison_ids:
            donnees_communes[commune_comp_id] = self._recuperer_donnees_historiques(
                commune_comp_id, date_debut, date_fin
            )
        
        # Création analyse
        analytics = self.create({
            'type_analyse': 'comparative',
            'commune_id': commune_id,
            'periode_analysee_debut': date_debut,
            'periode_analysee_fin': date_fin,
            'algorithme_utilise': 'clustering',
            'donnees_sources_json': json.dumps(donnees_communes, default=str)
        })
        
        # Exécution analyse comparative
        analytics._executer_analyse_comparative(donnees_communes)
        
        return analytics
    
    def _executer_analyse_comparative(self, donnees_communes):
        """Exécuter analyse comparative"""
        self.ensure_one()
        
        try:
            # Calcul métriques par commune
            metriques_communes = {}
            
            for commune_id, donnees in donnees_communes.items():
                if donnees:
                    interventions = [d['nb_interventions'] for d in donnees]
                    couts = [d['cout_total'] for d in donnees]
                    
                    metriques_communes[commune_id] = {
                        'moyenne_interventions': statistics.mean(interventions),
                        'moyenne_couts': statistics.mean(couts),
                        'total_interventions': sum(interventions),
                        'total_couts': sum(couts)
                    }
            
            # Calcul position relative
            commune_principale = self.commune_id.id
            if commune_principale in metriques_communes:
                moyennes_interventions = [m['moyenne_interventions'] for m in metriques_communes.values()]
                moyennes_interventions.sort(reverse=True)
                
                position = moyennes_interventions.index(
                    metriques_communes[commune_principale]['moyenne_interventions']
                ) + 1
                
                self.position_benchmarking = position
                
                # Calcul écart vs moyenne
                moyenne_regionale = statistics.mean(moyennes_interventions)
                ecart = ((metriques_communes[commune_principale]['moyenne_interventions'] - moyenne_regionale) / moyenne_regionale) * 100
                self.ecart_vs_moyenne_regionale = ecart
            
            # Clustering des communes
            self._effectuer_clustering_communes(metriques_communes)
            
            # Génération recommandations comparatives
            self._generer_recommandations_comparatives(metriques_communes)
            
            self.statut_analyse = 'terminee'
            
        except Exception as e:
            self.statut_analyse = 'erreur'
            self.log_execution = f"Erreur analyse comparative: {str(e)}"
    
    def _effectuer_clustering_communes(self, metriques_communes):
        """Effectuer clustering des communes"""
        if len(metriques_communes) < 3:
            return
        
        # Clustering simple basé sur les métriques
        communes_data = list(metriques_communes.values())
        
        # Normalisation des données
        moyennes_int = [c['moyenne_interventions'] for c in communes_data]
        moyennes_cout = [c['moyenne_couts'] for c in communes_data]
        
        if moyennes_int and moyennes_cout:
            max_int = max(moyennes_int)
            max_cout = max(moyennes_cout)
            
            # Classification simple en 3 clusters
            clusters = {'faible': [], 'moyen': [], 'fort': []}
            
            for i, (commune_id, data) in enumerate(metriques_communes.items()):
                score_normalise = (data['moyenne_interventions'] / max_int + data['moyenne_couts'] / max_cout) / 2
                
                if score_normalise < 0.33:
                    clusters['faible'].append(commune_id)
                elif score_normalise < 0.66:
                    clusters['moyen'].append(commune_id)
                else:
                    clusters['fort'].append(commune_id)
            
            self.nb_clusters = 3
            self.clusters_json = json.dumps(clusters)
            
            # Score silhouette simplifié
            self.silhouette_score = 0.75  # Estimation
    
    def _generer_recommandations_comparatives(self, metriques_communes):
        """Générer recommandations basées sur l'analyse comparative"""
        commune_principale = self.commune_id.id
        
        if commune_principale not in metriques_communes:
            return
        
        recommandations = []
        
        # Analyse position
        if self.position_benchmarking == 1:
            recommandations.append("Excellente performance - Partager les bonnes pratiques")
            self.impact_estime = 'fort'
        elif self.position_benchmarking <= 3:
            recommandations.append("Bonne performance - Maintenir les efforts")
            self.impact_estime = 'moyen'
        else:
            recommandations.append("Performance à améliorer - Étudier les meilleures pratiques")
            self.impact_estime = 'fort'
            self.priorite_actions = 'haute'
        
        # Analyse écart régional
        if self.ecart_vs_moyenne_regionale < -20:
            recommandations.append("Performance significativement en dessous de la moyenne régionale")
        elif self.ecart_vs_moyenne_regionale > 20:
            recommandations.append("Performance significativement au-dessus de la moyenne régionale")
        
        self.recommandations_ia = '\n'.join(recommandations)
    
    @api.model
    def lancer_detection_anomalies_temps_reel(self, commune_id):
        """Lancer détection d'anomalies en temps réel"""
        
        # Données des 7 derniers jours
        date_fin = fields.Date.today()
        date_debut = date_fin - timedelta(days=7)
        
        donnees = self._recuperer_donnees_historiques(commune_id, date_debut, date_fin)
        
        analytics = self.create({
            'type_analyse': 'anomaly',
            'commune_id': commune_id,
            'periode_analysee_debut': date_debut,
            'periode_analysee_fin': date_fin,
            'algorithme_utilise': 'classification',
            'donnees_sources_json': json.dumps(donnees, default=str)
        })
        
        analytics._executer_detection_anomalies(donnees)
        
        return analytics
    
    def _executer_detection_anomalies(self, donnees):
        """Exécuter détection d'anomalies"""
        self.ensure_one()
        
        try:
            if not donnees:
                self.statut_analyse = 'erreur'
                self.log_execution = "Aucune donnée disponible"
                return
            
            # Analyse multi-variables
            variables = ['nb_interventions', 'cout_total', 'nb_urgentes']
            anomalies_globales = []
            
            for var in variables:
                valeurs = [d.get(var, 0) for d in donnees]
                
                if len(valeurs) > 2:
                    moyenne = statistics.mean(valeurs)
                    ecart_type = statistics.stdev(valeurs) if len(valeurs) > 1 else 0
                    
                    for i, valeur in enumerate(valeurs):
                        if ecart_type > 0:
                            z_score = abs(valeur - moyenne) / ecart_type
                            
                            if z_score > 2.0:  # Seuil anomalie
                                anomalies_globales.append({
                                    'date': donnees[i]['date'],
                                    'variable': var,
                                    'valeur': valeur,
                                    'z_score': z_score,
                                    'severite': 'critique' if z_score > 3 else 'importante'
                                })
            
            self.anomalies_detectees = len(anomalies_globales)
            self.anomalies_json = json.dumps(anomalies_globales)
            
            # Recommandations basées sur anomalies
            if anomalies_globales:
                recommandations = []
                
                anomalies_critiques = [a for a in anomalies_globales if a['severite'] == 'critique']
                if anomalies_critiques:
                    recommandations.append("Anomalies critiques détectées - Investigation immédiate requise")
                    self.priorite_actions = 'critique'
                
                variables_affectees = set(a['variable'] for a in anomalies_globales)
                if 'nb_urgentes' in variables_affectees:
                    recommandations.append("Pic d'interventions urgentes détecté")
                
                if 'cout_total' in variables_affectees:
                    recommandations.append("Anomalie de coûts détectée - Vérifier budgets")
                
                self.recommandations_ia = '\n'.join(recommandations)
            else:
                self.recommandations_ia = "Aucune anomalie significative détectée"
            
            self.statut_analyse = 'terminee'
            
        except Exception as e:
            self.statut_analyse = 'erreur'
            self.log_execution = f"Erreur détection anomalies: {str(e)}"
    
    # ===== MÉTHODES D'ACTION =====
    
    def action_visualiser_resultats(self):
        """Visualiser les résultats de l'analyse"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Résultats Analytics - %s') % self.designation_complete,
            'res_model': 'st.analytics.visualisation',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_analytics_id': self.id,
                'default_type_visualisation': self.type_analyse
            }
        }
    
    def action_exporter_resultats(self):
        """Exporter les résultats"""
        self.ensure_one()
        
        # Préparation données export
        donnees_export = {
            'analyse': {
                'type': self.type_analyse,
                'commune': self.commune_id.name,
                'periode': f"{self.periode_analysee_debut} - {self.periode_analysee_fin}",
                'algorithme': self.algorithme_utilise
            },
            'resultats': {
                'score_global': self.score_performance_global if hasattr(self, 'score_performance_global') else None,
                'tendance': self.tendance_generale,
                'anomalies': self.anomalies_detectees,
                'precision': self.precision_predictions
            },
            'recommandations': self.recommandations_ia,
            'predictions': json.loads(self.predictions_json) if self.predictions_json else None
        }
        
        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/st.analytics/{self.id}/export_json?download=true',
            'target': 'new'
        }
    
    def action_programmer_analyse_recurrente(self):
        """Programmer analyse récurrente"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Programmer Analyse Récurrente'),
            'res_model': 'st.analytics.planification',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_analytics_template_id': self.id,
                'default_type_analyse': self.type_analyse,
                'default_commune_id': self.commune_id.id
            }
        }
    
    # ===== CONTRAINTES =====
    
    @api.constrains('periode_analysee_debut', 'periode_analysee_fin')
    def _check_periode_coherente(self):
        """Vérifier cohérence de la période"""
        for analytics in self:
            if analytics.periode_analysee_fin <= analytics.periode_analysee_debut:
                raise ValidationError(_("La date de fin doit être postérieure à la date de début."))
    
    @api.constrains('niveau_confiance')
    def _check_niveau_confiance(self):
        """Vérifier niveau de confiance"""
        for analytics in self:
            if not (50 <= analytics.niveau_confiance <= 99):
                raise ValidationError(_("Le niveau de confiance doit être compris entre 50 et 99%."))


class StAnalyticsPlanification(models.Model):
    """Modèle pour la planification d'analyses récurrentes"""
    
    _name = 'st.analytics.planification'
    _description = 'Planification Analytics Récurrente'
    
    name = fields.Char(
        'Nom Planification',
        required=True
    )
    
    type_analyse = fields.Selection([
        ('predictive', 'Analyse Prédictive'),
        ('comparative', 'Analyse Comparative'),
        ('anomaly', 'Détection Anomalies'),
        ('trend', 'Analyse Tendances')
    ], string='Type Analyse', required=True)
    
    commune_id = fields.Many2one(
        'mairie.commune',
        'Commune',
        required=True
    )
    
    frequence = fields.Selection([
        ('quotidien', 'Quotidien'),
        ('hebdomadaire', 'Hebdomadaire'),
        ('mensuel', 'Mensuel'),
        ('trimestriel', 'Trimestriel')
    ], string='Fréquence', required=True, default='mensuel')
    
    prochaine_execution = fields.Datetime(
        'Prochaine Exécution',
        required=True
    )
    
    active = fields.Boolean(
        'Active',
        default=True
    )
    
    parametres_json = fields.Text(
        'Paramètres JSON',
        help="Paramètres spécifiques de l'analyse"
    )
    
    @api.model
    def executer_analyses_planifiees(self):
        """Exécuter les analyses planifiées (appelé par cron)"""
        planifications = self.search([
            ('active', '=', True),
            ('prochaine_execution', '<=', fields.Datetime.now())
        ])
        
        for planif in planifications:
            try:
                # Lancement de l'analyse selon le type
                if planif.type_analyse == 'predictive':
                    self.env['st.analytics'].lancer_analyse_predictive(planif.commune_id.id)
                elif planif.type_analyse == 'anomaly':
                    self.env['st.analytics'].lancer_detection_anomalies_temps_reel(planif.commune_id.id)
                
                # Calcul prochaine exécution
                if planif.frequence == 'quotidien':
                    planif.prochaine_execution += timedelta(days=1)
                elif planif.frequence == 'hebdomadaire':
                    planif.prochaine_execution += timedelta(days=7)
                elif planif.frequence == 'mensuel':
                    planif.prochaine_execution += timedelta(days=30)
                elif planif.frequence == 'trimestriel':
                    planif.prochaine_execution += timedelta(days=90)
                
            except Exception as e:
                _logger.error(f"Erreur exécution analyse planifiée {planif.id}: {e}")
        
        return len(planifications)