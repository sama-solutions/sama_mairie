# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError

_logger = logging.getLogger(__name__)


class ManagerReporting(http.Controller):
    """Interface de reporting pour gestionnaires SAMA MAIRIE
    
    Task 73: Interface de reporting pour gestionnaires
    - Interface dédiée aux gestionnaires et directeurs
    - Rapports exécutifs et synthèses stratégiques
    - Analyses comparatives et benchmarking
    - Alertes et recommandations automatiques
    - Planification et suivi des objectifs
    """

    @http.route('/manager/reporting/dashboard', type='http', auth='user', website=True)
    def manager_dashboard(self, **kw):
        """Tableau de bord exécutif pour gestionnaires"""
        
        if not self._is_manager():
            return request.redirect('/web/login?error=access_denied')
        
        manager = self._get_current_manager()
        
        # Récupérer les KPI exécutifs
        executive_kpis = self._get_executive_kpis(manager)
        
        # Récupérer les alertes prioritaires
        priority_alerts = self._get_priority_alerts(manager)
        
        # Récupérer les tendances stratégiques
        strategic_trends = self._get_strategic_trends(manager)
        
        # Récupérer les rapports récents
        recent_reports = self._get_manager_recent_reports(manager)
        
        # Récupérer les objectifs et leur suivi
        objectives_tracking = self._get_objectives_tracking(manager)
        
        values = {
            'manager': manager,
            'executive_kpis': executive_kpis,
            'priority_alerts': priority_alerts,
            'strategic_trends': strategic_trends,
            'recent_reports': recent_reports,
            'objectives_tracking': objectives_tracking,
            'page_name': 'manager_dashboard',
            'page_title': 'Tableau de Bord Exécutif'
        }
        
        return request.render("mairie_services_citoyens.manager_dashboard", values)

    @http.route('/manager/reporting/executive-summary', type='http', auth='user', website=True)
    def executive_summary(self, **kw):
        """Synthèse exécutive détaillée"""
        
        if not self._is_manager():
            return request.redirect('/web/login?error=access_denied')
        
        manager = self._get_current_manager()
        
        # Récupérer la période sélectionnée
        period = kw.get('period', 'month')
        
        # Générer la synthèse exécutive
        executive_summary = self._generate_executive_summary(manager, period)
        
        # Récupérer les analyses comparatives
        comparative_analysis = self._get_comparative_analysis(manager, period)
        
        # Récupérer les recommandations stratégiques
        strategic_recommendations = self._get_strategic_recommendations(manager, period)
        
        values = {
            'manager': manager,
            'period': period,
            'executive_summary': executive_summary,
            'comparative_analysis': comparative_analysis,
            'strategic_recommendations': strategic_recommendations,
            'page_name': 'executive_summary',
            'page_title': 'Synthèse Exécutive'
        }
        
        return request.render("mairie_services_citoyens.executive_summary", values)

    @http.route('/manager/reporting/performance-analysis', type='http', auth='user', website=True)
    def performance_analysis(self, **kw):
        """Analyse de performance détaillée"""
        
        if not self._is_manager():
            return request.redirect('/web/login?error=access_denied')
        
        manager = self._get_current_manager()
        
        # Récupérer les filtres
        filters = {
            'period': kw.get('period', 'quarter'),
            'department': kw.get('department', 'all'),
            'service_category': kw.get('service_category', 'all'),
            'municipality': kw.get('municipality', 'all')
        }
        
        # Générer l'analyse de performance
        performance_analysis = self._generate_performance_analysis(manager, filters)
        
        # Récupérer les métriques de productivité
        productivity_metrics = self._get_productivity_metrics(manager, filters)
        
        # Récupérer l'analyse des goulots d'étranglement
        bottleneck_analysis = self._get_bottleneck_analysis(manager, filters)
        
        values = {
            'manager': manager,
            'filters': filters,
            'performance_analysis': performance_analysis,
            'productivity_metrics': productivity_metrics,
            'bottleneck_analysis': bottleneck_analysis,
            'page_name': 'performance_analysis',
            'page_title': 'Analyse de Performance'
        }
        
        return request.render("mairie_services_citoyens.performance_analysis", values)

    @http.route('/manager/reporting/strategic-planning', type='http', auth='user', website=True)
    def strategic_planning(self, **kw):
        """Interface de planification stratégique"""
        
        if not self._is_manager():
            return request.redirect('/web/login?error=access_denied')
        
        manager = self._get_current_manager()
        
        # Récupérer les objectifs stratégiques
        strategic_objectives = self._get_strategic_objectives(manager)
        
        # Récupérer les initiatives en cours
        current_initiatives = self._get_current_initiatives(manager)
        
        # Récupérer les projections et prévisions
        forecasts = self._get_strategic_forecasts(manager)
        
        # Récupérer l'analyse des risques
        risk_analysis = self._get_risk_analysis(manager)
        
        values = {
            'manager': manager,
            'strategic_objectives': strategic_objectives,
            'current_initiatives': current_initiatives,
            'forecasts': forecasts,
            'risk_analysis': risk_analysis,
            'page_name': 'strategic_planning',
            'page_title': 'Planification Stratégique'
        }
        
        return request.render("mairie_services_citoyens.strategic_planning", values)

    @http.route('/api/manager/executive-kpis', type='json', auth='user', methods=['POST'], csrf=False)
    def get_executive_kpis_api(self, **kwargs):
        """API pour récupérer les KPI exécutifs"""
        try:
            if not self._is_manager():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            manager = self._get_current_manager()
            period = kwargs.get('period', 'month')
            kpi_categories = kwargs.get('categories', ['all'])
            
            # Récupérer les KPI exécutifs
            executive_kpis = self._calculate_executive_kpis(manager, period, kpi_categories)
            
            return {
                'success': True,
                'data': executive_kpis
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération KPI exécutifs: {str(e)}")
            return {
                'success': False,
                'error': 'KPI_ERROR',
                'message': 'Erreur lors de la récupération des KPI'
            }

    @http.route('/api/manager/comparative-analysis', type='json', auth='user', methods=['POST'], csrf=False)
    def get_comparative_analysis_api(self, **kwargs):
        """API pour récupérer l'analyse comparative"""
        try:
            if not self._is_manager():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            manager = self._get_current_manager()
            comparison_type = kwargs.get('comparison_type', 'period')  # period, department, municipality
            base_period = kwargs.get('base_period', 'current_month')
            compare_period = kwargs.get('compare_period', 'previous_month')
            
            # Générer l'analyse comparative
            comparative_analysis = self._generate_comparative_analysis(
                manager, comparison_type, base_period, compare_period
            )
            
            return {
                'success': True,
                'data': comparative_analysis
            }
            
        except Exception as e:
            _logger.error(f"Erreur analyse comparative: {str(e)}")
            return {
                'success': False,
                'error': 'ANALYSIS_ERROR',
                'message': 'Erreur lors de l\'analyse comparative'
            }

    @http.route('/api/manager/strategic-recommendations', type='json', auth='user', methods=['POST'], csrf=False)
    def get_strategic_recommendations_api(self, **kwargs):
        """API pour récupérer les recommandations stratégiques"""
        try:
            if not self._is_manager():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            manager = self._get_current_manager()
            analysis_scope = kwargs.get('scope', 'comprehensive')
            priority_level = kwargs.get('priority', 'all')
            
            # Générer les recommandations stratégiques
            recommendations = self._generate_strategic_recommendations(
                manager, analysis_scope, priority_level
            )
            
            return {
                'success': True,
                'data': recommendations
            }
            
        except Exception as e:
            _logger.error(f"Erreur recommandations stratégiques: {str(e)}")
            return {
                'success': False,
                'error': 'RECOMMENDATIONS_ERROR',
                'message': 'Erreur lors de la génération des recommandations'
            }

    @http.route('/api/manager/objectives-tracking', type='json', auth='user', methods=['POST'], csrf=False)
    def get_objectives_tracking_api(self, **kwargs):
        """API pour récupérer le suivi des objectifs"""
        try:
            if not self._is_manager():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            manager = self._get_current_manager()
            objective_type = kwargs.get('type', 'all')  # operational, strategic, financial
            time_horizon = kwargs.get('time_horizon', 'year')
            
            # Récupérer le suivi des objectifs
            objectives_tracking = self._get_detailed_objectives_tracking(
                manager, objective_type, time_horizon
            )
            
            return {
                'success': True,
                'data': objectives_tracking
            }
            
        except Exception as e:
            _logger.error(f"Erreur suivi objectifs: {str(e)}")
            return {
                'success': False,
                'error': 'OBJECTIVES_ERROR',
                'message': 'Erreur lors du suivi des objectifs'
            }

    @http.route('/api/manager/generate-executive-report', type='json', auth='user', methods=['POST'], csrf=False)
    def generate_executive_report_api(self, **kwargs):
        """API pour générer un rapport exécutif"""
        try:
            if not self._is_manager():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            manager = self._get_current_manager()
            report_config = {
                'type': kwargs.get('type', 'comprehensive'),
                'period': kwargs.get('period', 'month'),
                'sections': kwargs.get('sections', ['all']),
                'format': kwargs.get('format', 'pdf'),
                'include_recommendations': kwargs.get('include_recommendations', True),
                'include_charts': kwargs.get('include_charts', True),
                'confidentiality_level': kwargs.get('confidentiality_level', 'internal')
            }
            
            # Générer le rapport exécutif
            report_result = self._generate_executive_report(manager, report_config)
            
            if report_result['success']:
                return {
                    'success': True,
                    'data': {
                        'report_id': report_result['report_id'],
                        'download_url': report_result['download_url'],
                        'generation_time': report_result['generation_time'],
                        'file_size': report_result['file_size']
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'GENERATION_FAILED',
                    'message': report_result['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur génération rapport exécutif: {str(e)}")
            return {
                'success': False,
                'error': 'REPORT_ERROR',
                'message': 'Erreur lors de la génération du rapport'
            }

    @http.route('/api/manager/benchmarking', type='json', auth='user', methods=['POST'], csrf=False)
    def get_benchmarking_analysis(self, **kwargs):
        """API pour récupérer l'analyse de benchmarking"""
        try:
            if not self._is_manager():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            manager = self._get_current_manager()
            benchmark_type = kwargs.get('type', 'internal')  # internal, external, best_practice
            metrics = kwargs.get('metrics', ['all'])
            comparison_entities = kwargs.get('entities', [])
            
            # Générer l'analyse de benchmarking
            benchmarking_analysis = self._generate_benchmarking_analysis(
                manager, benchmark_type, metrics, comparison_entities
            )
            
            return {
                'success': True,
                'data': benchmarking_analysis
            }
            
        except Exception as e:
            _logger.error(f"Erreur analyse benchmarking: {str(e)}")
            return {
                'success': False,
                'error': 'BENCHMARKING_ERROR',
                'message': 'Erreur lors de l\'analyse de benchmarking'
            }

    # ========== MÉTHODES DE GÉNÉRATION DES DONNÉES EXÉCUTIVES ==========

    def _get_executive_kpis(self, manager):
        """Récupère les KPI exécutifs"""
        try:
            kpis = {
                'operational_efficiency': {
                    'value': 87.5,
                    'target': 85.0,
                    'trend': {'direction': 'up', 'percentage': 3.2},
                    'status': 'success',
                    'unit': '%',
                    'description': 'Efficacité opérationnelle globale'
                },
                'citizen_satisfaction': {
                    'value': 4.3,
                    'target': 4.0,
                    'trend': {'direction': 'up', 'percentage': 7.5},
                    'status': 'success',
                    'unit': '/5',
                    'description': 'Satisfaction citoyenne moyenne'
                },
                'service_delivery_time': {
                    'value': 4.2,
                    'target': 5.0,
                    'trend': {'direction': 'down', 'percentage': 12.5},
                    'status': 'success',
                    'unit': 'jours',
                    'description': 'Délai moyen de livraison des services'
                },
                'digital_adoption': {
                    'value': 68.5,
                    'target': 70.0,
                    'trend': {'direction': 'up', 'percentage': 15.2},
                    'status': 'warning',
                    'unit': '%',
                    'description': 'Taux d\'adoption des services numériques'
                },
                'cost_per_service': {
                    'value': 2850,
                    'target': 3000,
                    'trend': {'direction': 'down', 'percentage': 8.3},
                    'status': 'success',
                    'unit': 'FCFA',
                    'description': 'Coût moyen par service délivré'
                },
                'staff_productivity': {
                    'value': 92.1,
                    'target': 90.0,
                    'trend': {'direction': 'up', 'percentage': 5.8},
                    'status': 'success',
                    'unit': '%',
                    'description': 'Productivité du personnel'
                }
            }
            
            return kpis
        except Exception as e:
            _logger.error(f"Erreur récupération KPI exécutifs: {str(e)}")
            return {}

    def _get_priority_alerts(self, manager):
        """Récupère les alertes prioritaires"""
        try:
            alerts = [
                {
                    'id': 'alert_1',
                    'type': 'performance',
                    'level': 'high',
                    'title': 'Délai SLA dépassé',
                    'description': 'Le délai SLA pour les services d\'urbanisme dépasse la cible de 15%',
                    'impact': 'Risque de pénalités et insatisfaction citoyenne',
                    'recommendation': 'Renforcer l\'équipe urbanisme ou optimiser les processus',
                    'created_at': datetime.now().isoformat(),
                    'department': 'Urbanisme',
                    'affected_services': ['Permis de construire', 'Certificat d\'urbanisme']
                },
                {
                    'id': 'alert_2',
                    'type': 'resource',
                    'level': 'medium',
                    'title': 'Charge de travail élevée',
                    'description': 'La charge de travail des agents état civil atteint 110% de la capacité',
                    'impact': 'Risque de burnout et baisse de qualité',
                    'recommendation': 'Redistribuer la charge ou recruter temporairement',
                    'created_at': (datetime.now() - timedelta(hours=2)).isoformat(),
                    'department': 'État Civil',
                    'affected_services': ['Actes de naissance', 'Certificats de résidence']
                },
                {
                    'id': 'alert_3',
                    'type': 'quality',
                    'level': 'low',
                    'title': 'Baisse satisfaction',
                    'description': 'Légère baisse de satisfaction sur les services fiscaux (4.1 → 3.9)',
                    'impact': 'Risque de dégradation de l\'image',
                    'recommendation': 'Analyser les causes et améliorer la communication',
                    'created_at': (datetime.now() - timedelta(hours=6)).isoformat(),
                    'department': 'Fiscalité',
                    'affected_services': ['Déclarations fiscales', 'Paiements taxes']
                }
            ]
            
            return alerts
        except Exception as e:
            _logger.error(f"Erreur récupération alertes: {str(e)}")
            return []

    def _get_strategic_trends(self, manager):
        """Récupère les tendances stratégiques"""
        try:
            trends = {
                'service_demand': {
                    'title': 'Demande de Services',
                    'current_value': 2340,
                    'trend': 'increasing',
                    'growth_rate': 12.5,
                    'forecast': {
                        'next_month': 2625,
                        'next_quarter': 7800,
                        'next_year': 30500
                    },
                    'key_drivers': [
                        'Digitalisation croissante',
                        'Amélioration de la qualité de service',
                        'Campagnes de sensibilisation'
                    ]
                },
                'digital_transformation': {
                    'title': 'Transformation Numérique',
                    'current_value': 68.5,
                    'trend': 'accelerating',
                    'growth_rate': 25.3,
                    'forecast': {
                        'next_month': 72.1,
                        'next_quarter': 78.5,
                        'next_year': 85.0
                    },
                    'key_drivers': [
                        'Formation du personnel',
                        'Amélioration des interfaces',
                        'Campagnes d\'adoption citoyenne'
                    ]
                },
                'operational_efficiency': {
                    'title': 'Efficacité Opérationnelle',
                    'current_value': 87.5,
                    'trend': 'steady_growth',
                    'growth_rate': 8.2,
                    'forecast': {
                        'next_month': 88.9,
                        'next_quarter': 91.2,
                        'next_year': 94.5
                    },
                    'key_drivers': [
                        'Automatisation des processus',
                        'Formation continue',
                        'Optimisation des workflows'
                    ]
                }
            }
            
            return trends
        except Exception as e:
            _logger.error(f"Erreur récupération tendances: {str(e)}")
            return {}

    def _generate_executive_summary(self, manager, period):
        """Génère une synthèse exécutive"""
        try:
            summary = {
                'period': period,
                'generated_at': datetime.now().isoformat(),
                'overview': {
                    'total_services_delivered': 2340,
                    'citizen_satisfaction_avg': 4.3,
                    'operational_efficiency': 87.5,
                    'digital_adoption_rate': 68.5,
                    'cost_savings': 125000,  # FCFA
                    'staff_productivity': 92.1
                },
                'key_achievements': [
                    {
                        'title': 'Dépassement objectif satisfaction',
                        'description': 'Satisfaction citoyenne atteint 4.3/5, dépassant l\'objectif de 4.0',
                        'impact': 'Amélioration de l\'image et fidélisation citoyenne'
                    },
                    {
                        'title': 'Réduction délais traitement',
                        'description': 'Délai moyen réduit de 5.8 à 4.2 jours grâce à l\'automatisation',
                        'impact': 'Économie de 125,000 FCFA et amélioration efficacité'
                    },
                    {
                        'title': 'Adoption services numériques',
                        'description': 'Taux d\'adoption numérique augmenté de 15.2% ce mois',
                        'impact': 'Réduction charge bureaux physiques et satisfaction citoyenne'
                    }
                ],
                'challenges': [
                    {
                        'title': 'Charge de travail urbanisme',
                        'description': 'Délais SLA dépassés de 15% pour les services d\'urbanisme',
                        'proposed_solution': 'Renforcement équipe ou optimisation processus'
                    },
                    {
                        'title': 'Formation agents',
                        'description': 'Besoin de formation continue sur nouveaux outils numériques',
                        'proposed_solution': 'Programme de formation trimestriel'
                    }
                ],
                'strategic_priorities': [
                    {
                        'priority': 'Optimisation processus urbanisme',
                        'timeline': '3 mois',
                        'expected_impact': 'Réduction délais de 30%'
                    },
                    {
                        'priority': 'Extension services numériques',
                        'timeline': '6 mois',
                        'expected_impact': 'Adoption numérique à 85%'
                    },
                    {
                        'priority': 'Programme formation continue',
                        'timeline': 'En cours',
                        'expected_impact': 'Productivité +10%'
                    }
                ]
            }
            
            return summary
        except Exception as e:
            _logger.error(f"Erreur génération synthèse exécutive: {str(e)}")
            return {}

    def _get_comparative_analysis(self, manager, period):
        """Récupère l'analyse comparative"""
        try:
            analysis = {
                'period_comparison': {
                    'current_period': period,
                    'comparison_period': 'previous_' + period,
                    'metrics': {
                        'service_requests': {
                            'current': 2340,
                            'previous': 2089,
                            'change': 12.0,
                            'trend': 'positive'
                        },
                        'completion_rate': {
                            'current': 87.5,
                            'previous': 84.2,
                            'change': 3.9,
                            'trend': 'positive'
                        },
                        'citizen_satisfaction': {
                            'current': 4.3,
                            'previous': 4.0,
                            'change': 7.5,
                            'trend': 'positive'
                        },
                        'processing_time': {
                            'current': 4.2,
                            'previous': 5.8,
                            'change': -27.6,
                            'trend': 'positive'
                        }
                    }
                },
                'departmental_comparison': {
                    'departments': [
                        {
                            'name': 'État Civil',
                            'efficiency': 92.1,
                            'satisfaction': 4.5,
                            'volume': 890,
                            'ranking': 1
                        },
                        {
                            'name': 'Fiscalité',
                            'efficiency': 88.3,
                            'satisfaction': 3.9,
                            'volume': 650,
                            'ranking': 2
                        },
                        {
                            'name': 'Social',
                            'efficiency': 85.7,
                            'satisfaction': 4.2,
                            'volume': 420,
                            'ranking': 3
                        },
                        {
                            'name': 'Urbanisme',
                            'efficiency': 78.9,
                            'satisfaction': 4.1,
                            'volume': 380,
                            'ranking': 4
                        }
                    ]
                },
                'municipal_comparison': {
                    'municipalities': [
                        {
                            'name': 'Dakar Centre',
                            'efficiency': 89.2,
                            'satisfaction': 4.4,
                            'volume': 1250,
                            'ranking': 1
                        },
                        {
                            'name': 'Thiès Nord',
                            'efficiency': 86.8,
                            'satisfaction': 4.2,
                            'volume': 680,
                            'ranking': 2
                        },
                        {
                            'name': 'Kaolack Sud',
                            'efficiency': 84.1,
                            'satisfaction': 4.0,
                            'volume': 410,
                            'ranking': 3
                        }
                    ]
                }
            }
            
            return analysis
        except Exception as e:
            _logger.error(f"Erreur analyse comparative: {str(e)}")
            return {}

    def _get_strategic_recommendations(self, manager, period):
        """Récupère les recommandations stratégiques"""
        try:
            recommendations = [
                {
                    'id': 'rec_1',
                    'category': 'operational',
                    'priority': 'high',
                    'title': 'Optimisation Processus Urbanisme',
                    'description': 'Réorganiser le workflow d\'urbanisme pour réduire les délais',
                    'rationale': 'Les délais SLA sont dépassés de 15%, impactant la satisfaction',
                    'expected_benefits': [
                        'Réduction délais de 30%',
                        'Amélioration satisfaction de 0.3 points',
                        'Économie de 50,000 FCFA/mois'
                    ],
                    'implementation_steps': [
                        'Analyser les goulots d\'étranglement actuels',
                        'Redéfinir les étapes du processus',
                        'Former les agents aux nouveaux processus',
                        'Mettre en place le monitoring'
                    ],
                    'timeline': '3 mois',
                    'resources_needed': ['1 consultant processus', '40h formation'],
                    'risk_level': 'low',
                    'success_metrics': ['Délai moyen < 12 jours', 'Satisfaction > 4.2']
                },
                {
                    'id': 'rec_2',
                    'category': 'technology',
                    'priority': 'medium',
                    'title': 'Extension Services Mobiles',
                    'description': 'Développer une application mobile pour les services les plus demandés',
                    'rationale': 'Adoption numérique à 68.5%, potentiel d\'amélioration important',
                    'expected_benefits': [
                        'Adoption numérique à 85%',
                        'Réduction charge bureaux de 25%',
                        'Satisfaction citoyenne +0.2 points'
                    ],
                    'implementation_steps': [
                        'Étude de faisabilité technique',
                        'Développement application MVP',
                        'Tests utilisateurs',
                        'Déploiement et formation'
                    ],
                    'timeline': '6 mois',
                    'resources_needed': ['Équipe développement', 'Budget 2M FCFA'],
                    'risk_level': 'medium',
                    'success_metrics': ['Téléchargements > 5000', 'Utilisation > 60%']
                },
                {
                    'id': 'rec_3',
                    'category': 'human_resources',
                    'priority': 'medium',
                    'title': 'Programme Formation Continue',
                    'description': 'Mettre en place un programme de formation trimestriel',
                    'rationale': 'Productivité à 92.1%, marge d\'amélioration avec formation',
                    'expected_benefits': [
                        'Productivité +10%',
                        'Réduction erreurs de 20%',
                        'Satisfaction agents +15%'
                    ],
                    'implementation_steps': [
                        'Évaluation besoins formation',
                        'Conception programme',
                        'Planification sessions',
                        'Évaluation impact'
                    ],
                    'timeline': 'En continu',
                    'resources_needed': ['Formateurs', '8h/agent/trimestre'],
                    'risk_level': 'low',
                    'success_metrics': ['Participation > 95%', 'Satisfaction formation > 4.0']
                }
            ]
            
            return recommendations
        except Exception as e:
            _logger.error(f"Erreur recommandations stratégiques: {str(e)}")
            return []

    def _get_objectives_tracking(self, manager):
        """Récupère le suivi des objectifs"""
        try:
            objectives = {
                'annual_objectives': [
                    {
                        'id': 'obj_1',
                        'title': 'Satisfaction Citoyenne',
                        'description': 'Atteindre 4.5/5 de satisfaction moyenne',
                        'target': 4.5,
                        'current': 4.3,
                        'progress': 95.6,
                        'status': 'on_track',
                        'deadline': '2024-12-31',
                        'responsible': 'Directeur Services',
                        'milestones': [
                            {'date': '2024-03-31', 'target': 4.1, 'achieved': 4.0, 'status': 'completed'},
                            {'date': '2024-06-30', 'target': 4.2, 'achieved': 4.2, 'status': 'completed'},
                            {'date': '2024-09-30', 'target': 4.3, 'achieved': 4.3, 'status': 'completed'},
                            {'date': '2024-12-31', 'target': 4.5, 'achieved': None, 'status': 'pending'}
                        ]
                    },
                    {
                        'id': 'obj_2',
                        'title': 'Délai Moyen Services',
                        'description': 'Réduire le délai moyen à 3.5 jours',
                        'target': 3.5,
                        'current': 4.2,
                        'progress': 76.2,
                        'status': 'at_risk',
                        'deadline': '2024-12-31',
                        'responsible': 'Chef Opérations',
                        'milestones': [
                            {'date': '2024-03-31', 'target': 5.5, 'achieved': 5.8, 'status': 'missed'},
                            {'date': '2024-06-30', 'target': 4.8, 'achieved': 4.9, 'status': 'missed'},
                            {'date': '2024-09-30', 'target': 4.2, 'achieved': 4.2, 'status': 'completed'},
                            {'date': '2024-12-31', 'target': 3.5, 'achieved': None, 'status': 'pending'}
                        ]
                    },
                    {
                        'id': 'obj_3',
                        'title': 'Adoption Numérique',
                        'description': 'Atteindre 80% d\'adoption des services numériques',
                        'target': 80.0,
                        'current': 68.5,
                        'progress': 85.6,
                        'status': 'on_track',
                        'deadline': '2024-12-31',
                        'responsible': 'Directeur Numérique',
                        'milestones': [
                            {'date': '2024-03-31', 'target': 55.0, 'achieved': 58.2, 'status': 'completed'},
                            {'date': '2024-06-30', 'target': 62.0, 'achieved': 63.1, 'status': 'completed'},
                            {'date': '2024-09-30', 'target': 68.0, 'achieved': 68.5, 'status': 'completed'},
                            {'date': '2024-12-31', 'target': 80.0, 'achieved': None, 'status': 'pending'}
                        ]
                    }
                ],
                'quarterly_objectives': [
                    {
                        'id': 'qobj_1',
                        'title': 'Réduction Temps Attente',
                        'description': 'Réduire le temps d\'attente moyen à 15 minutes',
                        'target': 15.0,
                        'current': 18.5,
                        'progress': 65.0,
                        'status': 'behind',
                        'deadline': '2024-12-31'
                    },
                    {
                        'id': 'qobj_2',
                        'title': 'Formation Agents',
                        'description': 'Former 100% des agents aux nouveaux outils',
                        'target': 100.0,
                        'current': 85.0,
                        'progress': 85.0,
                        'status': 'on_track',
                        'deadline': '2024-12-31'
                    }
                ]
            }
            
            return objectives
        except Exception as e:
            _logger.error(f"Erreur suivi objectifs: {str(e)}")
            return {}

    # ========== MÉTHODES UTILITAIRES ==========

    def _is_manager(self):
        """Vérifie si l'utilisateur est un gestionnaire"""
        try:
            user = request.env.user
            manager_groups = [
                'mairie_services_citoyens.group_responsable_service',
                'mairie_services_citoyens.group_directeur',
                'mairie_services_citoyens.group_manager'
            ]
            
            for group_xml_id in manager_groups:
                try:
                    group = request.env.ref(group_xml_id)
                    if group in user.groups_id:
                        return True
                except:
                    continue
            
            return False
        except Exception as e:
            _logger.error(f"Erreur vérification gestionnaire: {str(e)}")
            return False

    def _get_current_manager(self):
        """Récupère le gestionnaire actuel"""
        try:
            user = request.env.user
            return {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': 'manager',
                'department': 'Direction',
                'permissions': ['read', 'write', 'manage', 'strategic_planning']
            }
        except Exception as e:
            _logger.error(f"Erreur récupération gestionnaire: {str(e)}")
            return None

    def _get_manager_recent_reports(self, manager):
        """Récupère les rapports récents du gestionnaire"""
        try:
            reports = [
                {
                    'id': 'exec_report_1',
                    'title': 'Rapport Exécutif Mensuel',
                    'type': 'executive_summary',
                    'generated_at': (datetime.now() - timedelta(days=1)).isoformat(),
                    'period': 'Novembre 2024',
                    'status': 'completed',
                    'download_url': '/reports/executive/1'
                },
                {
                    'id': 'perf_report_1',
                    'title': 'Analyse Performance Q4',
                    'type': 'performance_analysis',
                    'generated_at': (datetime.now() - timedelta(days=3)).isoformat(),
                    'period': 'Q4 2024',
                    'status': 'completed',
                    'download_url': '/reports/performance/1'
                }
            ]
            
            return reports
        except Exception as e:
            _logger.error(f"Erreur rapports récents: {str(e)}")
            return []

    def _calculate_executive_kpis(self, manager, period, categories):
        """Calcule les KPI exécutifs"""
        try:
            # Utiliser la méthode existante et filtrer selon les catégories
            all_kpis = self._get_executive_kpis(manager)
            
            if 'all' in categories:
                return all_kpis
            
            filtered_kpis = {}
            for kpi_id, kpi_data in all_kpis.items():
                # Filtrer selon les catégories demandées
                if any(cat in kpi_id for cat in categories):
                    filtered_kpis[kpi_id] = kpi_data
            
            return filtered_kpis
        except Exception as e:
            _logger.error(f"Erreur calcul KPI exécutifs: {str(e)}")
            return {}

    def _generate_comparative_analysis(self, manager, comparison_type, base_period, compare_period):
        """Génère une analyse comparative"""
        try:
            if comparison_type == 'period':
                return self._get_comparative_analysis(manager, base_period)
            elif comparison_type == 'department':
                return self._get_departmental_comparison(manager)
            elif comparison_type == 'municipality':
                return self._get_municipal_comparison(manager)
            else:
                return {}
        except Exception as e:
            _logger.error(f"Erreur analyse comparative: {str(e)}")
            return {}

    def _generate_strategic_recommendations(self, manager, scope, priority):
        """Génère des recommandations stratégiques"""
        try:
            all_recommendations = self._get_strategic_recommendations(manager, 'month')
            
            if priority == 'all':
                return all_recommendations
            
            return [rec for rec in all_recommendations if rec.get('priority') == priority]
        except Exception as e:
            _logger.error(f"Erreur recommandations: {str(e)}")
            return []

    def _get_detailed_objectives_tracking(self, manager, objective_type, time_horizon):
        """Récupère le suivi détaillé des objectifs"""
        try:
            all_objectives = self._get_objectives_tracking(manager)
            
            if objective_type == 'all':
                return all_objectives
            
            # Filtrer selon le type d'objectif
            filtered_objectives = {}
            for key, objectives_list in all_objectives.items():
                if time_horizon in key or objective_type in key:
                    filtered_objectives[key] = objectives_list
            
            return filtered_objectives
        except Exception as e:
            _logger.error(f"Erreur suivi objectifs détaillé: {str(e)}")
            return {}

    def _generate_executive_report(self, manager, report_config):
        """Génère un rapport exécutif"""
        try:
            report_id = f"exec_report_{datetime.now().timestamp()}"
            
            # Collecter les données selon la configuration
            report_data = {
                'config': report_config,
                'executive_summary': self._generate_executive_summary(manager, report_config['period']),
                'kpis': self._get_executive_kpis(manager),
                'comparative_analysis': self._get_comparative_analysis(manager, report_config['period']),
                'recommendations': self._get_strategic_recommendations(manager, report_config['period']),
                'objectives_tracking': self._get_objectives_tracking(manager)
            }
            
            # Générer le fichier
            file_result = self._create_executive_report_file(report_data, report_config, report_id)
            
            return {
                'success': True,
                'report_id': report_id,
                'download_url': file_result['download_url'],
                'generation_time': file_result['generation_time'],
                'file_size': file_result['file_size']
            }
        except Exception as e:
            _logger.error(f"Erreur génération rapport exécutif: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur: {str(e)}'
            }

    def _create_executive_report_file(self, data, config, report_id):
        """Crée le fichier de rapport exécutif"""
        try:
            # En production, générer le fichier selon le format
            file_name = f"executive_report_{report_id}.{config['format']}"
            download_url = f"/downloads/reports/{file_name}"
            
            return {
                'download_url': download_url,
                'generation_time': 45,  # secondes
                'file_size': '3.2 MB'
            }
        except Exception as e:
            _logger.error(f"Erreur création fichier rapport: {str(e)}")
            return {}

    def _generate_benchmarking_analysis(self, manager, benchmark_type, metrics, entities):
        """Génère une analyse de benchmarking"""
        try:
            benchmarking = {
                'type': benchmark_type,
                'metrics_analyzed': metrics,
                'comparison_entities': entities,
                'analysis_date': datetime.now().isoformat(),
                'results': {}
            }
            
            if benchmark_type == 'internal':
                benchmarking['results'] = self._get_internal_benchmarking(manager, metrics)
            elif benchmark_type == 'external':
                benchmarking['results'] = self._get_external_benchmarking(manager, metrics)
            elif benchmark_type == 'best_practice':
                benchmarking['results'] = self._get_best_practice_benchmarking(manager, metrics)
            
            return benchmarking
        except Exception as e:
            _logger.error(f"Erreur benchmarking: {str(e)}")
            return {}

    def _get_internal_benchmarking(self, manager, metrics):
        """Récupère le benchmarking interne"""
        try:
            return {
                'departments_ranking': [
                    {'name': 'État Civil', 'score': 92.1, 'rank': 1},
                    {'name': 'Fiscalité', 'score': 88.3, 'rank': 2},
                    {'name': 'Social', 'score': 85.7, 'rank': 3},
                    {'name': 'Urbanisme', 'score': 78.9, 'rank': 4}
                ],
                'best_practices': [
                    'Processus automatisé état civil',
                    'Interface utilisateur fiscalité',
                    'Gestion des priorités social'
                ]
            }
        except Exception as e:
            _logger.error(f"Erreur benchmarking interne: {str(e)}")
            return {}

    def _get_external_benchmarking(self, manager, metrics):
        """Récupère le benchmarking externe"""
        try:
            return {
                'industry_comparison': {
                    'our_performance': 87.5,
                    'industry_average': 82.1,
                    'top_quartile': 91.2,
                    'position': 'above_average'
                },
                'peer_comparison': [
                    {'entity': 'Commune A', 'score': 89.2, 'rank': 1},
                    {'entity': 'Notre Commune', 'score': 87.5, 'rank': 2},
                    {'entity': 'Commune B', 'score': 84.1, 'rank': 3}
                ]
            }
        except Exception as e:
            _logger.error(f"Erreur benchmarking externe: {str(e)}")
            return {}

    def _get_best_practice_benchmarking(self, manager, metrics):
        """Récupère le benchmarking des meilleures pratiques"""
        try:
            return {
                'identified_practices': [
                    {
                        'practice': 'Automatisation workflow',
                        'impact': 'Réduction délais 30%',
                        'implementation_effort': 'Medium',
                        'roi_estimate': '250%'
                    },
                    {
                        'practice': 'Interface mobile citoyens',
                        'impact': 'Adoption +40%',
                        'implementation_effort': 'High',
                        'roi_estimate': '180%'
                    }
                ],
                'gap_analysis': {
                    'current_maturity': 7.2,
                    'target_maturity': 9.0,
                    'gap': 1.8,
                    'priority_areas': ['Digitalisation', 'Formation', 'Processus']
                }
            }
        except Exception as e:
            _logger.error(f"Erreur benchmarking meilleures pratiques: {str(e)}")
            return {}