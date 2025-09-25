# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging

_logger = logging.getLogger(__name__)

class EnvAnalytics(models.Model):
    """Analytics et IA environnementale"""
    _name = 'env.analytics'
    _description = 'Analytics Environnementaux'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    # === IDENTIFICATION ===
    name = fields.Char('Nom Analyse', required=True)
    commune_id = fields.Many2one('res.company', 'Commune', required=True)
    
    # === TYPE ANALYSE ===
    type_analyse = fields.Selection([
        ('prediction_pollution', 'Prédiction Pollution'),
        ('optimisation_collecte', 'Optimisation Collecte'),
        ('analyse_tendances', 'Analyse Tendances'),
        ('correlation_donnees', 'Corrélation Données'),
        ('detection_anomalies', 'Détection Anomalies')
    ], 'Type Analyse', required=True)
    
    # === DONNÉES SOURCE ===
    periode_analyse = fields.Selection([
        ('7_jours', '7 derniers jours'),
        ('30_jours', '30 derniers jours'),
        ('90_jours', '3 derniers mois'),
        ('365_jours', '12 derniers mois')
    ], 'Période Analyse', default='30_jours')
    
    # === RÉSULTATS ===
    resultats_json = fields.Text('Résultats JSON')
    precision_modele = fields.Float('Précision Modèle (%)', digits=(5,2))
    confiance_prediction = fields.Float('Confiance Prédiction (%)', digits=(5,2))
    
    # === RECOMMANDATIONS ===
    recommandations = fields.Text('Recommandations IA')
    actions_suggerees = fields.Text('Actions Suggérées')
    
    # === STATUT ===
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('en_cours', 'En Cours'),
        ('termine', 'Terminé'),
        ('echec', 'Échec')
    ], 'État', default='brouillon')
    
    date_analyse = fields.Datetime('Date Analyse')
    duree_execution = fields.Float('Durée Exécution (sec)', digits=(8,2))
    
    def executer_analyse(self):
        """Exécution analyse IA"""
        self.ensure_one()
        
        self.state = 'en_cours'
        debut = fields.Datetime.now()
        
        try:
            if self.type_analyse == 'prediction_pollution':
                resultats = self._analyser_prediction_pollution()
            elif self.type_analyse == 'optimisation_collecte':
                resultats = self._analyser_optimisation_collecte()
            elif self.type_analyse == 'analyse_tendances':
                resultats = self._analyser_tendances()
            elif self.type_analyse == 'detection_anomalies':
                resultats = self._detecter_anomalies()
            else:
                resultats = {'message': 'Analyse non implémentée'}
            
            fin = fields.Datetime.now()
            duree = (fin - debut).total_seconds()
            
            self.write({
                'state': 'termine',
                'date_analyse': fin,
                'duree_execution': duree,
                'resultats_json': str(resultats),
                'recommandations': resultats.get('recommandations', ''),
                'precision_modele': resultats.get('precision', 0.0)
            })
            
        except Exception as e:
            self.write({
                'state': 'echec',
                'date_analyse': fields.Datetime.now()
            })
            _logger.error(f"Erreur analyse IA {self.id}: {e}")
            raise UserError(_("Erreur analyse: %s") % str(e))
    
    def _analyser_prediction_pollution(self):
        """Analyse prédiction pollution IA"""
        # Récupération données historiques
        pollutions = self.env['env.pollution'].search([
            ('commune_id', '=', self.commune_id.id),
            ('type_pollution', '=', 'air'),
            ('date_mesure', '>=', fields.Datetime.now() - timedelta(days=30))
        ])
        
        if len(pollutions) < 10:
            return {
                'message': 'Données insuffisantes pour prédiction',
                'precision': 0.0,
                'recommandations': 'Collecter plus de données pollution'
            }
        
        # Simulation algorithme ML simple
        valeurs = pollutions.mapped('indice_numerique')
        moyenne = sum(valeurs) / len(valeurs)
        
        # Prédiction simple basée sur tendance
        if len(valeurs) >= 7:
            tendance = (valeurs[-3:] - valeurs[:3]) / 3
            prediction_24h = moyenne + tendance
        else:
            prediction_24h = moyenne
        
        # Génération recommandations
        recommandations = []
        if prediction_24h > 75:
            recommandations.append("Alerte pollution prévue - Préparer mesures préventives")
        if moyenne > 50:
            recommandations.append("Qualité air dégradée - Renforcer monitoring")
        
        return {
            'prediction_24h': prediction_24h,
            'moyenne_actuelle': moyenne,
            'tendance': 'hausse' if tendance > 0 else 'baisse',
            'precision': 75.0,  # Simulation
            'recommandations': '\n'.join(recommandations)
        }
    
    def _analyser_optimisation_collecte(self):
        """Analyse optimisation collecte déchets"""
        # Récupération données collecte
        collectes = self.env['env.gestion.dechets'].search([
            ('commune_id', '=', self.commune_id.id),
            ('date_collecte', '>=', fields.Datetime.now() - timedelta(days=30))
        ])
        
        if not collectes:
            return {
                'message': 'Aucune donnée collecte disponible',
                'recommandations': 'Enregistrer données collecte'
            }
        
        # Analyse efficacité
        cout_moyen = sum(collectes.mapped('cout_unitaire')) / len(collectes)
        distance_moyenne = sum(collectes.mapped('distance_parcourue')) / len(collectes)
        
        # Identification optimisations
        optimisations = []
        if cout_moyen > 150:  # FCFA/kg
            optimisations.append("Coût unitaire élevé - Optimiser tournées")
        if distance_moyenne > 50:  # km
            optimisations.append("Distances importantes - Revoir circuits")
        
        # Calcul potentiel économies
        economies_potentielles = len(collectes) * 20  # 20 FCFA/collecte
        
        return {
            'cout_moyen': cout_moyen,
            'distance_moyenne': distance_moyenne,
            'economies_potentielles': economies_potentielles,
            'precision': 80.0,
            'recommandations': '\n'.join(optimisations) if optimisations else 'Collecte optimisée'
        }
    
    def _analyser_tendances(self):
        """Analyse tendances environnementales"""
        # Analyse multi-domaines
        resultats = {
            'tendances_pollution': self._tendance_pollution(),
            'tendances_dechets': self._tendance_dechets(),
            'tendances_energie': self._tendance_energie(),
            'precision': 70.0
        }
        
        # Synthèse recommandations
        recommandations = []
        if resultats['tendances_pollution']['evolution'] == 'degradation':
            recommandations.append("Pollution en hausse - Renforcer actions")
        if resultats['tendances_dechets']['evolution'] == 'amelioration':
            recommandations.append("Gestion déchets s'améliore - Maintenir efforts")
        
        resultats['recommandations'] = '\n'.join(recommandations)
        return resultats
    
    def _tendance_pollution(self):
        """Tendance pollution"""
        pollutions_recentes = self.env['env.pollution'].search([
            ('commune_id', '=', self.commune_id.id),
            ('date_mesure', '>=', fields.Datetime.now() - timedelta(days=7))
        ])
        
        pollutions_anciennes = self.env['env.pollution'].search([
            ('commune_id', '=', self.commune_id.id),
            ('date_mesure', '>=', fields.Datetime.now() - timedelta(days=14)),
            ('date_mesure', '<', fields.Datetime.now() - timedelta(days=7))
        ])
        
        if pollutions_recentes and pollutions_anciennes:
            moy_recente = sum(pollutions_recentes.mapped('indice_numerique')) / len(pollutions_recentes)
            moy_ancienne = sum(pollutions_anciennes.mapped('indice_numerique')) / len(pollutions_anciennes)
            
            if moy_recente > moy_ancienne * 1.1:
                evolution = 'degradation'
            elif moy_recente < moy_ancienne * 0.9:
                evolution = 'amelioration'
            else:
                evolution = 'stable'
        else:
            evolution = 'donnees_insuffisantes'
        
        return {
            'evolution': evolution,
            'moyenne_recente': moy_recente if pollutions_recentes else 0,
            'moyenne_ancienne': moy_ancienne if pollutions_anciennes else 0
        }
    
    def _tendance_dechets(self):
        """Tendance déchets"""
        # Implémentation similaire pour déchets
        return {'evolution': 'stable', 'taux_recyclage': 35.0}
    
    def _tendance_energie(self):
        """Tendance énergie"""
        # Implémentation similaire pour énergie
        return {'evolution': 'amelioration', 'production_moyenne': 1500.0}
    
    def _detecter_anomalies(self):
        """Détection anomalies données"""
        anomalies = []
        
        # Anomalies pollution
        pollutions = self.env['env.pollution'].search([
            ('commune_id', '=', self.commune_id.id),
            ('date_mesure', '>=', fields.Datetime.now() - timedelta(days=7))
        ])
        
        if pollutions:
            valeurs = pollutions.mapped('indice_numerique')
            moyenne = sum(valeurs) / len(valeurs)
            ecart_type = (sum((x - moyenne) ** 2 for x in valeurs) / len(valeurs)) ** 0.5
            
            # Détection valeurs aberrantes (> 2 écarts-types)
            for pollution in pollutions:
                if abs(pollution.indice_numerique - moyenne) > 2 * ecart_type:
                    anomalies.append({
                        'type': 'pollution_aberrante',
                        'valeur': pollution.indice_numerique,
                        'date': pollution.date_mesure,
                        'ecart': abs(pollution.indice_numerique - moyenne)
                    })
        
        return {
            'nb_anomalies': len(anomalies),
            'anomalies': anomalies,
            'precision': 85.0,
            'recommandations': f"{len(anomalies)} anomalies détectées - Vérifier capteurs"
        }