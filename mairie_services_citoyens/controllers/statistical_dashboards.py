# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError

_logger = logging.getLogger(__name__)


class StatisticalDashboards(http.Controller):
    """Tableaux de bord statistiques pour SAMA MAIRIE
    
    Task 72: Tableaux de bord statistiques
    - Tableaux de bord interactifs en temps réel
    - Métriques et KPI personnalisables
    - Visualisations graphiques avancées
    - Filtres dynamiques et drill-down
    - Export et partage de tableaux de bord
    """

    @http.route('/admin/dashboards', type='http', auth='user', website=True)
    def dashboards_overview(self, **kw):
        """Vue d'ensemble des tableaux de bord"""
        
        if not self._is_dashboard_user():
            return request.redirect('/web/login?error=access_denied')
        
        user = self._get_current_user()
        
        # Récupérer les tableaux de bord disponibles
        available_dashboards = self._get_available_dashboards(user)
        
        # Récupérer les favoris
        favorite_dashboards = self._get_favorite_dashboards(user)
        
        # Récupérer les tableaux de bord récents
        recent_dashboards = self._get_recent_dashboards(user)
        
        values = {
            'user': user,
            'available_dashboards': available_dashboards,
            'favorite_dashboards': favorite_dashboards,
            'recent_dashboards': recent_dashboards,
            'page_name': 'dashboards_overview',
            'page_title': 'Tableaux de Bord'
        }
        
        return request.render("mairie_services_citoyens.dashboards_overview", values)

    @http.route('/admin/dashboard/<string:dashboard_id>', type='http', auth='user', website=True)
    def dashboard_view(self, dashboard_id, **kw):
        """Vue d'un tableau de bord spécifique"""
        
        if not self._is_dashboard_user():
            return request.redirect('/web/login?error=access_denied')
        
        user = self._get_current_user()
        
        # Récupérer la configuration du tableau de bord
        dashboard_config = self._get_dashboard_config(dashboard_id)
        
        if not dashboard_config:
            return request.redirect('/admin/dashboards?error=dashboard_not_found')
        
        # Vérifier les permissions
        if not self._can_access_dashboard(user, dashboard_config):
            return request.redirect('/admin/dashboards?error=access_denied')
        
        # Récupérer les données du tableau de bord
        dashboard_data = self._get_dashboard_data(dashboard_config, kw)
        
        # Récupérer les filtres disponibles
        available_filters = self._get_dashboard_filters(dashboard_config)
        
        values = {
            'user': user,
            'dashboard_config': dashboard_config,
            'dashboard_data': dashboard_data,
            'available_filters': available_filters,
            'current_filters': kw,
            'page_name': 'dashboard_view',
            'page_title': dashboard_config.get('title', 'Tableau de Bord')
        }
        
        return request.render("mairie_services_citoyens.dashboard_view", values)

    @http.route('/api/dashboard/data/<string:dashboard_id>', type='json', auth='user', methods=['POST'], csrf=False)
    def get_dashboard_data_api(self, dashboard_id, **kwargs):
        """API pour récupérer les données d'un tableau de bord"""
        try:
            if not self._is_dashboard_user():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            user = self._get_current_user()
            
            # Récupérer la configuration
            dashboard_config = self._get_dashboard_config(dashboard_id)
            
            if not dashboard_config:
                return {
                    'success': False,
                    'error': 'DASHBOARD_NOT_FOUND',
                    'message': 'Tableau de bord non trouvé'
                }
            
            # Vérifier les permissions
            if not self._can_access_dashboard(user, dashboard_config):
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé à ce tableau de bord'
                }
            
            # Récupérer les filtres
            filters = kwargs.get('filters', {})
            
            # Récupérer les données
            dashboard_data = self._get_dashboard_data(dashboard_config, filters)
            
            return {
                'success': True,
                'data': dashboard_data
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération données tableau de bord: {str(e)}")
            return {
                'success': False,
                'error': 'DATA_ERROR',
                'message': 'Erreur lors de la récupération des données'
            }

    @http.route('/api/dashboard/widget/<string:widget_id>', type='json', auth='user', methods=['POST'], csrf=False)
    def get_widget_data_api(self, widget_id, **kwargs):
        """API pour récupérer les données d'un widget spécifique"""
        try:
            if not self._is_dashboard_user():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            # Récupérer la configuration du widget
            widget_config = self._get_widget_config(widget_id)
            
            if not widget_config:
                return {
                    'success': False,
                    'error': 'WIDGET_NOT_FOUND',
                    'message': 'Widget non trouvé'
                }
            
            # Récupérer les paramètres
            filters = kwargs.get('filters', {})
            date_range = kwargs.get('date_range', {})
            
            # Récupérer les données du widget
            widget_data = self._get_widget_data(widget_config, filters, date_range)
            
            return {
                'success': True,
                'data': widget_data
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération données widget: {str(e)}")
            return {
                'success': False,
                'error': 'WIDGET_ERROR',
                'message': 'Erreur lors de la récupération des données du widget'
            }

    @http.route('/api/dashboard/kpi/<string:kpi_id>', type='json', auth='user', methods=['POST'], csrf=False)
    def get_kpi_data_api(self, kpi_id, **kwargs):
        """API pour récupérer les données d'un KPI"""
        try:
            if not self._is_dashboard_user():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            # Récupérer la configuration du KPI
            kpi_config = self._get_kpi_config(kpi_id)
            
            if not kpi_config:
                return {
                    'success': False,
                    'error': 'KPI_NOT_FOUND',
                    'message': 'KPI non trouvé'
                }
            
            # Récupérer les paramètres
            filters = kwargs.get('filters', {})
            date_range = kwargs.get('date_range', {})
            comparison_period = kwargs.get('comparison_period', 'previous_period')
            
            # Calculer le KPI
            kpi_data = self._calculate_kpi(kpi_config, filters, date_range, comparison_period)
            
            return {
                'success': True,
                'data': kpi_data
            }
            
        except Exception as e:
            _logger.error(f"Erreur calcul KPI: {str(e)}")
            return {
                'success': False,
                'error': 'KPI_ERROR',
                'message': 'Erreur lors du calcul du KPI'
            }

    @http.route('/api/dashboard/export', type='json', auth='user', methods=['POST'], csrf=False)
    def export_dashboard_api(self, **kwargs):
        """API pour exporter un tableau de bord"""
        try:
            if not self._is_dashboard_user():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            dashboard_id = kwargs.get('dashboard_id')
            export_format = kwargs.get('format', 'pdf')
            include_data = kwargs.get('include_data', True)
            filters = kwargs.get('filters', {})
            
            if not dashboard_id:
                return {
                    'success': False,
                    'error': 'MISSING_DASHBOARD_ID',
                    'message': 'ID du tableau de bord manquant'
                }
            
            # Exporter le tableau de bord
            export_result = self._export_dashboard(dashboard_id, export_format, include_data, filters)
            
            if export_result['success']:
                return {
                    'success': True,
                    'data': {
                        'download_url': export_result['download_url'],
                        'file_name': export_result['file_name'],
                        'file_size': export_result['file_size']
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'EXPORT_FAILED',
                    'message': export_result['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur export tableau de bord: {str(e)}")
            return {
                'success': False,
                'error': 'EXPORT_ERROR',
                'message': 'Erreur lors de l\'export'
            }

    @http.route('/api/dashboard/real-time/<string:dashboard_id>', type='json', auth='user', methods=['GET'], csrf=False)
    def get_real_time_data(self, dashboard_id, **kwargs):
        """API pour récupérer les données temps réel"""
        try:
            if not self._is_dashboard_user():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            # Récupérer les données temps réel
            real_time_data = self._get_real_time_dashboard_data(dashboard_id)
            
            return {
                'success': True,
                'data': real_time_data,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            _logger.error(f"Erreur données temps réel: {str(e)}")
            return {
                'success': False,
                'error': 'REAL_TIME_ERROR',
                'message': 'Erreur lors de la récupération des données temps réel'
            }

    # ========== MÉTHODES DE CONFIGURATION DES TABLEAUX DE BORD ==========

    def _get_available_dashboards(self, user):
        """Récupère les tableaux de bord disponibles pour un utilisateur"""
        try:
            dashboards = [
                {
                    'id': 'service_performance',
                    'title': 'Performance des Services',
                    'description': 'Métriques de performance et efficacité des services',
                    'category': 'performance',
                    'icon': 'fa-chart-line',
                    'access_level': 'manager',
                    'widgets_count': 8,
                    'last_updated': datetime.now().isoformat()
                },
                {
                    'id': 'citizen_engagement',
                    'title': 'Engagement Citoyen',
                    'description': 'Analyse de l\'engagement et satisfaction des citoyens',
                    'category': 'engagement',
                    'icon': 'fa-users',
                    'access_level': 'manager',
                    'widgets_count': 6,
                    'last_updated': datetime.now().isoformat()
                },
                {
                    'id': 'operational_overview',
                    'title': 'Vue d\'Ensemble Opérationnelle',
                    'description': 'Tableau de bord exécutif avec KPI principaux',
                    'category': 'executive',
                    'icon': 'fa-tachometer-alt',
                    'access_level': 'director',
                    'widgets_count': 12,
                    'last_updated': datetime.now().isoformat()
                },
                {
                    'id': 'workflow_analytics',
                    'title': 'Analytiques Workflow',
                    'description': 'Analyse détaillée des processus et workflow',
                    'category': 'analytics',
                    'icon': 'fa-project-diagram',
                    'access_level': 'analyst',
                    'widgets_count': 10,
                    'last_updated': datetime.now().isoformat()
                },
                {
                    'id': 'agent_productivity',
                    'title': 'Productivité Agents',
                    'description': 'Métriques de productivité et performance des agents',
                    'category': 'hr',
                    'icon': 'fa-user-tie',
                    'access_level': 'supervisor',
                    'widgets_count': 7,
                    'last_updated': datetime.now().isoformat()
                }
            ]
            
            # Filtrer selon les permissions de l'utilisateur
            user_dashboards = []
            for dashboard in dashboards:
                if self._user_has_dashboard_access(user, dashboard):
                    user_dashboards.append(dashboard)
            
            return user_dashboards
            
        except Exception as e:
            _logger.error(f"Erreur récupération tableaux de bord: {str(e)}")
            return []

    def _get_dashboard_config(self, dashboard_id):
        """Récupère la configuration d'un tableau de bord"""
        try:
            dashboard_configs = {
                'service_performance': {
                    'id': 'service_performance',
                    'title': 'Performance des Services',
                    'description': 'Métriques de performance et efficacité des services',
                    'layout': 'grid',
                    'refresh_interval': 300,  # 5 minutes
                    'widgets': [
                        {
                            'id': 'total_requests',
                            'type': 'metric',
                            'title': 'Total Demandes',
                            'position': {'row': 1, 'col': 1, 'width': 3, 'height': 2},
                            'data_source': 'service_requests',
                            'aggregation': 'count'
                        },
                        {
                            'id': 'completion_rate',
                            'type': 'metric',
                            'title': 'Taux de Completion',
                            'position': {'row': 1, 'col': 4, 'width': 3, 'height': 2},
                            'data_source': 'service_requests',
                            'aggregation': 'percentage'
                        },
                        {
                            'id': 'average_processing_time',
                            'type': 'metric',
                            'title': 'Temps Moyen de Traitement',
                            'position': {'row': 1, 'col': 7, 'width': 3, 'height': 2},
                            'data_source': 'service_requests',
                            'aggregation': 'average'
                        },
                        {
                            'id': 'requests_by_status',
                            'type': 'pie_chart',
                            'title': 'Demandes par Statut',
                            'position': {'row': 3, 'col': 1, 'width': 6, 'height': 4},
                            'data_source': 'service_requests',
                            'group_by': 'statut'
                        },
                        {
                            'id': 'requests_trend',
                            'type': 'line_chart',
                            'title': 'Tendance des Demandes',
                            'position': {'row': 3, 'col': 7, 'width': 6, 'height': 4},
                            'data_source': 'service_requests',
                            'time_series': True
                        },
                        {
                            'id': 'service_categories',
                            'type': 'bar_chart',
                            'title': 'Demandes par Catégorie',
                            'position': {'row': 7, 'col': 1, 'width': 6, 'height': 4},
                            'data_source': 'service_requests',
                            'group_by': 'service_type_id.category'
                        },
                        {
                            'id': 'sla_compliance',
                            'type': 'gauge',
                            'title': 'Conformité SLA',
                            'position': {'row': 7, 'col': 7, 'width': 3, 'height': 4},
                            'data_source': 'workflow_metrics',
                            'target': 95
                        },
                        {
                            'id': 'top_municipalities',
                            'type': 'table',
                            'title': 'Top Municipalités',
                            'position': {'row': 7, 'col': 10, 'width': 3, 'height': 4},
                            'data_source': 'service_requests',
                            'group_by': 'commune_traitement'
                        }
                    ],
                    'filters': [
                        {
                            'id': 'date_range',
                            'type': 'date_range',
                            'label': 'Période',
                            'default': 'last_30_days'
                        },
                        {
                            'id': 'municipality',
                            'type': 'select',
                            'label': 'Municipalité',
                            'options': 'municipalities',
                            'multiple': True
                        },
                        {
                            'id': 'service_category',
                            'type': 'select',
                            'label': 'Catégorie de Service',
                            'options': 'service_categories',
                            'multiple': True
                        }
                    ]
                },
                'citizen_engagement': {
                    'id': 'citizen_engagement',
                    'title': 'Engagement Citoyen',
                    'description': 'Analyse de l\'engagement et satisfaction des citoyens',
                    'layout': 'grid',
                    'refresh_interval': 600,  # 10 minutes
                    'widgets': [
                        {
                            'id': 'total_citizens',
                            'type': 'metric',
                            'title': 'Total Citoyens',
                            'position': {'row': 1, 'col': 1, 'width': 4, 'height': 2},
                            'data_source': 'citizens',
                            'aggregation': 'count'
                        },
                        {
                            'id': 'new_registrations',
                            'type': 'metric',
                            'title': 'Nouvelles Inscriptions',
                            'position': {'row': 1, 'col': 5, 'width': 4, 'height': 2},
                            'data_source': 'citizens',
                            'aggregation': 'count',
                            'filter': 'new_this_month'
                        },
                        {
                            'id': 'active_users',
                            'type': 'metric',
                            'title': 'Utilisateurs Actifs',
                            'position': {'row': 1, 'col': 9, 'width': 4, 'height': 2},
                            'data_source': 'citizens',
                            'aggregation': 'count',
                            'filter': 'active_last_30_days'
                        },
                        {
                            'id': 'satisfaction_score',
                            'type': 'gauge',
                            'title': 'Score de Satisfaction',
                            'position': {'row': 3, 'col': 1, 'width': 6, 'height': 4},
                            'data_source': 'satisfaction_surveys',
                            'target': 4.0,
                            'max': 5.0
                        },
                        {
                            'id': 'engagement_trend',
                            'type': 'line_chart',
                            'title': 'Tendance d\'Engagement',
                            'position': {'row': 3, 'col': 7, 'width': 6, 'height': 4},
                            'data_source': 'citizen_activities',
                            'time_series': True
                        },
                        {
                            'id': 'service_usage',
                            'type': 'bar_chart',
                            'title': 'Utilisation des Services',
                            'position': {'row': 7, 'col': 1, 'width': 12, 'height': 4},
                            'data_source': 'service_requests',
                            'group_by': 'service_type_id.name'
                        }
                    ]
                },
                'operational_overview': {
                    'id': 'operational_overview',
                    'title': 'Vue d\'Ensemble Opérationnelle',
                    'description': 'Tableau de bord exécutif avec KPI principaux',
                    'layout': 'executive',
                    'refresh_interval': 180,  # 3 minutes
                    'widgets': [
                        {
                            'id': 'kpi_summary',
                            'type': 'kpi_grid',
                            'title': 'KPI Principaux',
                            'position': {'row': 1, 'col': 1, 'width': 12, 'height': 3},
                            'kpis': [
                                'total_requests_today',
                                'completion_rate_week',
                                'citizen_satisfaction',
                                'sla_compliance',
                                'agent_productivity',
                                'system_availability'
                            ]
                        },
                        {
                            'id': 'performance_trends',
                            'type': 'multi_line_chart',
                            'title': 'Tendances de Performance',
                            'position': {'row': 4, 'col': 1, 'width': 8, 'height': 5},
                            'data_source': 'performance_metrics',
                            'time_series': True,
                            'metrics': ['requests', 'completions', 'satisfaction']
                        },
                        {
                            'id': 'alerts_summary',
                            'type': 'alert_list',
                            'title': 'Alertes Actives',
                            'position': {'row': 4, 'col': 9, 'width': 4, 'height': 5},
                            'data_source': 'system_alerts',
                            'max_items': 10
                        },
                        {
                            'id': 'geographic_distribution',
                            'type': 'map',
                            'title': 'Distribution Géographique',
                            'position': {'row': 9, 'col': 1, 'width': 6, 'height': 5},
                            'data_source': 'service_requests',
                            'group_by': 'commune_traitement'
                        },
                        {
                            'id': 'resource_utilization',
                            'type': 'stacked_bar_chart',
                            'title': 'Utilisation des Ressources',
                            'position': {'row': 9, 'col': 7, 'width': 6, 'height': 5},
                            'data_source': 'resource_metrics',
                            'stack_by': 'resource_type'
                        }
                    ]
                }
            }
            
            return dashboard_configs.get(dashboard_id)
            
        except Exception as e:
            _logger.error(f"Erreur récupération config tableau de bord: {str(e)}")
            return None

    def _get_dashboard_data(self, dashboard_config, filters):
        """Récupère les données d'un tableau de bord"""
        try:
            dashboard_data = {
                'config': dashboard_config,
                'widgets': {},
                'last_updated': datetime.now().isoformat(),
                'filters_applied': filters
            }
            
            # Récupérer les données pour chaque widget
            for widget in dashboard_config.get('widgets', []):
                widget_data = self._get_widget_data(widget, filters, {})
                dashboard_data['widgets'][widget['id']] = widget_data
            
            return dashboard_data
            
        except Exception as e:
            _logger.error(f"Erreur récupération données tableau de bord: {str(e)}")
            return {}

    def _get_widget_data(self, widget_config, filters, date_range):
        """Récupère les données d'un widget"""
        try:
            widget_type = widget_config.get('type')
            data_source = widget_config.get('data_source')
            
            # Récupérer les données selon le type de widget
            if widget_type == 'metric':
                return self._get_metric_data(widget_config, filters, date_range)
            elif widget_type in ['pie_chart', 'bar_chart', 'line_chart']:
                return self._get_chart_data(widget_config, filters, date_range)
            elif widget_type == 'table':
                return self._get_table_data(widget_config, filters, date_range)
            elif widget_type == 'gauge':
                return self._get_gauge_data(widget_config, filters, date_range)
            elif widget_type == 'kpi_grid':
                return self._get_kpi_grid_data(widget_config, filters, date_range)
            elif widget_type == 'alert_list':
                return self._get_alert_list_data(widget_config, filters, date_range)
            elif widget_type == 'map':
                return self._get_map_data(widget_config, filters, date_range)
            else:
                return {'error': f'Type de widget non supporté: {widget_type}'}
                
        except Exception as e:
            _logger.error(f"Erreur récupération données widget: {str(e)}")
            return {'error': str(e)}

    def _get_metric_data(self, widget_config, filters, date_range):
        """Récupère les données d'une métrique"""
        try:
            data_source = widget_config.get('data_source')
            aggregation = widget_config.get('aggregation', 'count')
            
            if data_source == 'service_requests':
                # Construire le domaine de recherche
                domain = self._build_search_domain(filters, date_range)
                
                # Récupérer les demandes
                requests = request.env['mairie.service.demande'].search(domain)
                
                if aggregation == 'count':
                    value = len(requests)
                elif aggregation == 'percentage':
                    total = len(requests)
                    completed = len(requests.filtered(lambda r: r.statut == 'completed'))
                    value = (completed / total * 100) if total > 0 else 0
                elif aggregation == 'average':
                    # Calculer le temps moyen de traitement
                    processing_times = []
                    for req in requests:
                        if req.date_demande and req.date_completion:
                            duration = (req.date_completion - req.date_demande).days
                            processing_times.append(duration)
                    value = sum(processing_times) / len(processing_times) if processing_times else 0
                else:
                    value = len(requests)
                
                # Calculer la tendance (comparaison avec période précédente)
                trend = self._calculate_metric_trend(widget_config, filters, date_range, value)
                
                return {
                    'value': value,
                    'trend': trend,
                    'unit': self._get_metric_unit(widget_config),
                    'format': self._get_metric_format(widget_config)
                }
            
            elif data_source == 'citizens':
                # Simuler les données citoyens
                if widget_config.get('filter') == 'new_this_month':
                    value = 45
                elif widget_config.get('filter') == 'active_last_30_days':
                    value = 1250
                else:
                    value = 3420
                
                return {
                    'value': value,
                    'trend': {'direction': 'up', 'percentage': 8.5},
                    'unit': 'citoyens',
                    'format': 'number'
                }
            
            else:
                # Données par défaut
                return {
                    'value': 0,
                    'trend': {'direction': 'stable', 'percentage': 0},
                    'unit': '',
                    'format': 'number'
                }
                
        except Exception as e:
            _logger.error(f"Erreur récupération données métrique: {str(e)}")
            return {'error': str(e)}

    def _get_chart_data(self, widget_config, filters, date_range):
        """Récupère les données d'un graphique"""
        try:
            data_source = widget_config.get('data_source')
            chart_type = widget_config.get('type')
            group_by = widget_config.get('group_by')
            time_series = widget_config.get('time_series', False)
            
            if data_source == 'service_requests':
                domain = self._build_search_domain(filters, date_range)
                requests = request.env['mairie.service.demande'].search(domain)
                
                if time_series:
                    # Données de série temporelle
                    chart_data = self._generate_time_series_data(requests, date_range)
                elif group_by:
                    # Données groupées
                    chart_data = self._generate_grouped_data(requests, group_by)
                else:
                    # Données par défaut
                    chart_data = self._generate_default_chart_data(requests)
                
                return {
                    'type': chart_type,
                    'data': chart_data,
                    'options': self._get_chart_options(widget_config)
                }
            
            else:
                # Données simulées
                return self._generate_sample_chart_data(chart_type)
                
        except Exception as e:
            _logger.error(f"Erreur récupération données graphique: {str(e)}")
            return {'error': str(e)}

    def _get_table_data(self, widget_config, filters, date_range):
        """Récupère les données d'un tableau"""
        try:
            data_source = widget_config.get('data_source')
            group_by = widget_config.get('group_by')
            
            if data_source == 'service_requests':
                domain = self._build_search_domain(filters, date_range)
                requests = request.env['mairie.service.demande'].search(domain)
                
                # Grouper les données
                grouped_data = {}
                for req in requests:
                    key = getattr(req, group_by.split('.')[0], 'Non défini')
                    if hasattr(key, 'name'):
                        key = key.name
                    
                    if key not in grouped_data:
                        grouped_data[key] = 0
                    grouped_data[key] += 1
                
                # Convertir en format tableau
                table_data = []
                for key, count in sorted(grouped_data.items(), key=lambda x: x[1], reverse=True):
                    table_data.append({
                        'label': key,
                        'value': count,
                        'percentage': (count / len(requests) * 100) if len(requests) > 0 else 0
                    })
                
                return {
                    'headers': ['Municipalité', 'Demandes', 'Pourcentage'],
                    'rows': table_data[:10],  # Top 10
                    'total_rows': len(table_data)
                }
            
            else:
                return {'headers': [], 'rows': [], 'total_rows': 0}
                
        except Exception as e:
            _logger.error(f"Erreur récupération données tableau: {str(e)}")
            return {'error': str(e)}

    def _get_gauge_data(self, widget_config, filters, date_range):
        """Récupère les données d'une jauge"""
        try:
            data_source = widget_config.get('data_source')
            target = widget_config.get('target', 100)
            max_value = widget_config.get('max', 100)
            
            if data_source == 'workflow_metrics':
                # Simuler les données de conformité SLA
                current_value = 92.3
            elif data_source == 'satisfaction_surveys':
                # Simuler les données de satisfaction
                current_value = 4.2
                max_value = 5.0
            else:
                current_value = 75
            
            return {
                'current_value': current_value,
                'target': target,
                'max_value': max_value,
                'percentage': (current_value / max_value * 100),
                'status': self._get_gauge_status(current_value, target),
                'trend': {'direction': 'up', 'percentage': 2.1}
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération données jauge: {str(e)}")
            return {'error': str(e)}

    def _get_kpi_grid_data(self, widget_config, filters, date_range):
        """Récupère les données d'une grille de KPI"""
        try:
            kpis = widget_config.get('kpis', [])
            kpi_data = {}
            
            for kpi_id in kpis:
                kpi_config = self._get_kpi_config(kpi_id)
                if kpi_config:
                    kpi_data[kpi_id] = self._calculate_kpi(kpi_config, filters, date_range, 'previous_period')
            
            return {
                'kpis': kpi_data,
                'layout': 'grid',
                'columns': 3
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération grille KPI: {str(e)}")
            return {'error': str(e)}

    # ========== MÉTHODES UTILITAIRES ==========

    def _is_dashboard_user(self):
        """Vérifie si l'utilisateur peut accéder aux tableaux de bord"""
        try:
            user = request.env.user
            dashboard_groups = [
                'mairie_services_citoyens.group_responsable_service',
                'mairie_services_citoyens.group_directeur',
                'mairie_services_citoyens.group_analyst',
                'mairie_services_citoyens.group_dashboard_user'
            ]
            
            for group_xml_id in dashboard_groups:
                try:
                    group = request.env.ref(group_xml_id)
                    if group in user.groups_id:
                        return True
                except:
                    continue
            
            return False
        except Exception as e:
            _logger.error(f"Erreur vérification utilisateur tableau de bord: {str(e)}")
            return False

    def _get_current_user(self):
        """Récupère l'utilisateur actuel"""
        try:
            user = request.env.user
            return {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': 'dashboard_user',
                'permissions': ['read', 'export']
            }
        except Exception as e:
            _logger.error(f"Erreur récupération utilisateur: {str(e)}")
            return None

    def _user_has_dashboard_access(self, user, dashboard):
        """Vérifie si un utilisateur peut accéder à un tableau de bord"""
        try:
            # Vérifier selon le niveau d'accès requis
            access_level = dashboard.get('access_level', 'user')
            
            # En production, vérifier les groupes réels
            # Pour l'instant, autoriser tous les tableaux de bord
            return True
        except Exception as e:
            _logger.error(f"Erreur vérification accès tableau de bord: {str(e)}")
            return False

    def _can_access_dashboard(self, user, dashboard_config):
        """Vérifie si un utilisateur peut accéder à un tableau de bord spécifique"""
        try:
            return True  # Simulation
        except Exception as e:
            _logger.error(f"Erreur vérification accès: {str(e)}")
            return False

    def _get_favorite_dashboards(self, user):
        """Récupère les tableaux de bord favoris"""
        try:
            # En production, récupérer depuis les préférences utilisateur
            return [
                {
                    'id': 'service_performance',
                    'title': 'Performance des Services',
                    'last_viewed': datetime.now().isoformat()
                }
            ]
        except Exception as e:
            _logger.error(f"Erreur récupération favoris: {str(e)}")
            return []

    def _get_recent_dashboards(self, user):
        """Récupère les tableaux de bord récemment consultés"""
        try:
            # En production, récupérer depuis l'historique
            return [
                {
                    'id': 'operational_overview',
                    'title': 'Vue d\'Ensemble Opérationnelle',
                    'last_viewed': (datetime.now() - timedelta(hours=2)).isoformat()
                }
            ]
        except Exception as e:
            _logger.error(f"Erreur récupération récents: {str(e)}")
            return []

    def _get_dashboard_filters(self, dashboard_config):
        """Récupère les filtres disponibles pour un tableau de bord"""
        try:
            filters = dashboard_config.get('filters', [])
            
            # Enrichir les filtres avec les options disponibles
            for filter_config in filters:
                if filter_config.get('options') == 'municipalities':
                    filter_config['options'] = self._get_municipality_options()
                elif filter_config.get('options') == 'service_categories':
                    filter_config['options'] = self._get_service_category_options()
            
            return filters
        except Exception as e:
            _logger.error(f"Erreur récupération filtres: {str(e)}")
            return []

    def _get_municipality_options(self):
        """Récupère les options de municipalités"""
        try:
            # En production, récupérer depuis la base de données
            return [
                {'value': 'DAKAR001', 'label': 'Dakar Centre'},
                {'value': 'THIES002', 'label': 'Thiès Nord'},
                {'value': 'KAOLACK003', 'label': 'Kaolack Sud'}
            ]
        except Exception as e:
            _logger.error(f"Erreur options municipalités: {str(e)}")
            return []

    def _get_service_category_options(self):
        """Récupère les options de catégories de service"""
        try:
            return [
                {'value': 'etat_civil', 'label': 'État Civil'},
                {'value': 'urbanisme', 'label': 'Urbanisme'},
                {'value': 'fiscalite', 'label': 'Fiscalité'},
                {'value': 'social', 'label': 'Social'},
                {'value': 'administrative', 'label': 'Administrative'}
            ]
        except Exception as e:
            _logger.error(f"Erreur options catégories: {str(e)}")
            return []

    def _build_search_domain(self, filters, date_range):
        """Construit le domaine de recherche selon les filtres"""
        try:
            domain = []
            
            # Filtres de date
            if date_range.get('start_date'):
                domain.append(('date_demande', '>=', date_range['start_date']))
            if date_range.get('end_date'):
                domain.append(('date_demande', '<=', date_range['end_date']))
            
            # Autres filtres
            if filters.get('municipality'):
                municipalities = filters['municipality'] if isinstance(filters['municipality'], list) else [filters['municipality']]
                domain.append(('commune_traitement', 'in', municipalities))
            
            if filters.get('service_category'):
                categories = filters['service_category'] if isinstance(filters['service_category'], list) else [filters['service_category']]
                domain.append(('service_type_id.category', 'in', categories))
            
            return domain
        except Exception as e:
            _logger.error(f"Erreur construction domaine: {str(e)}")
            return []

    def _generate_time_series_data(self, requests, date_range):
        """Génère des données de série temporelle"""
        try:
            # Grouper par jour
            daily_data = {}
            
            for req in requests:
                if req.date_demande:
                    date_key = req.date_demande.strftime('%Y-%m-%d')
                    if date_key not in daily_data:
                        daily_data[date_key] = 0
                    daily_data[date_key] += 1
            
            # Convertir en format graphique
            labels = sorted(daily_data.keys())
            data = [daily_data.get(label, 0) for label in labels]
            
            return {
                'labels': labels,
                'datasets': [{
                    'label': 'Demandes',
                    'data': data,
                    'borderColor': '#007bff',
                    'backgroundColor': 'rgba(0, 123, 255, 0.1)'
                }]
            }
        except Exception as e:
            _logger.error(f"Erreur génération série temporelle: {str(e)}")
            return {}

    def _generate_grouped_data(self, requests, group_by):
        """Génère des données groupées"""
        try:
            grouped_data = {}
            
            for req in requests:
                # Récupérer la valeur du champ de groupement
                field_parts = group_by.split('.')
                value = req
                for part in field_parts:
                    value = getattr(value, part, None)
                    if value is None:
                        break
                
                if hasattr(value, 'name'):
                    value = value.name
                elif value is None:
                    value = 'Non défini'
                
                if value not in grouped_data:
                    grouped_data[value] = 0
                grouped_data[value] += 1
            
            # Convertir en format graphique
            labels = list(grouped_data.keys())
            data = list(grouped_data.values())
            
            return {
                'labels': labels,
                'datasets': [{
                    'label': 'Demandes',
                    'data': data,
                    'backgroundColor': [
                        '#007bff', '#28a745', '#ffc107', '#dc3545', '#6c757d',
                        '#17a2b8', '#fd7e14', '#e83e8c', '#6f42c1', '#20c997'
                    ]
                }]
            }
        except Exception as e:
            _logger.error(f"Erreur génération données groupées: {str(e)}")
            return {}

    def _get_widget_config(self, widget_id):
        """Récupère la configuration d'un widget"""
        try:
            # En production, récupérer depuis la base de données
            # Pour l'instant, simuler
            return {
                'id': widget_id,
                'type': 'metric',
                'data_source': 'service_requests',
                'aggregation': 'count'
            }
        except Exception as e:
            _logger.error(f"Erreur récupération config widget: {str(e)}")
            return None

    def _get_kpi_config(self, kpi_id):
        """Récupère la configuration d'un KPI"""
        try:
            kpi_configs = {
                'total_requests_today': {
                    'id': 'total_requests_today',
                    'name': 'Demandes Aujourd\'hui',
                    'data_source': 'service_requests',
                    'calculation': 'count',
                    'filter': 'today',
                    'target': 50,
                    'unit': 'demandes'
                },
                'completion_rate_week': {
                    'id': 'completion_rate_week',
                    'name': 'Taux Completion Semaine',
                    'data_source': 'service_requests',
                    'calculation': 'percentage',
                    'filter': 'this_week',
                    'target': 85,
                    'unit': '%'
                },
                'citizen_satisfaction': {
                    'id': 'citizen_satisfaction',
                    'name': 'Satisfaction Citoyen',
                    'data_source': 'satisfaction_surveys',
                    'calculation': 'average',
                    'target': 4.0,
                    'unit': '/5'
                }
            }
            
            return kpi_configs.get(kpi_id)
        except Exception as e:
            _logger.error(f"Erreur récupération config KPI: {str(e)}")
            return None

    def _calculate_kpi(self, kpi_config, filters, date_range, comparison_period):
        """Calcule un KPI"""
        try:
            kpi_id = kpi_config['id']
            
            # Simuler le calcul des KPI
            kpi_values = {
                'total_requests_today': {'current': 23, 'previous': 18, 'target': 50},
                'completion_rate_week': {'current': 87.5, 'previous': 82.1, 'target': 85},
                'citizen_satisfaction': {'current': 4.2, 'previous': 4.0, 'target': 4.0}
            }
            
            values = kpi_values.get(kpi_id, {'current': 0, 'previous': 0, 'target': 0})
            
            # Calculer la tendance
            if values['previous'] > 0:
                trend_percentage = ((values['current'] - values['previous']) / values['previous']) * 100
            else:
                trend_percentage = 0
            
            trend_direction = 'up' if trend_percentage > 0 else 'down' if trend_percentage < 0 else 'stable'
            
            # Calculer le statut par rapport à la cible
            if values['current'] >= values['target']:
                status = 'success'
            elif values['current'] >= values['target'] * 0.8:
                status = 'warning'
            else:
                status = 'danger'
            
            return {
                'current_value': values['current'],
                'previous_value': values['previous'],
                'target': values['target'],
                'trend': {
                    'direction': trend_direction,
                    'percentage': abs(trend_percentage)
                },
                'status': status,
                'unit': kpi_config.get('unit', ''),
                'name': kpi_config.get('name', '')
            }
            
        except Exception as e:
            _logger.error(f"Erreur calcul KPI: {str(e)}")
            return {}

    def _export_dashboard(self, dashboard_id, export_format, include_data, filters):
        """Exporte un tableau de bord"""
        try:
            # Récupérer la configuration et les données
            dashboard_config = self._get_dashboard_config(dashboard_id)
            dashboard_data = self._get_dashboard_data(dashboard_config, filters)
            
            # Générer le fichier d'export
            export_id = f"export_{datetime.now().timestamp()}"
            
            if export_format == 'pdf':
                file_result = self._generate_pdf_export(dashboard_config, dashboard_data, export_id)
            elif export_format == 'excel':
                file_result = self._generate_excel_export(dashboard_config, dashboard_data, export_id)
            elif export_format == 'png':
                file_result = self._generate_image_export(dashboard_config, dashboard_data, export_id)
            else:
                return {
                    'success': False,
                    'message': f'Format d\'export non supporté: {export_format}'
                }
            
            return file_result
            
        except Exception as e:
            _logger.error(f"Erreur export tableau de bord: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur lors de l\'export: {str(e)}'
            }

    def _generate_pdf_export(self, config, data, export_id):
        """Génère un export PDF"""
        try:
            # En production, utiliser une bibliothèque PDF
            # Pour l'instant, simuler
            
            file_name = f"dashboard_{config['id']}_{export_id}.pdf"
            download_url = f"/downloads/dashboards/{file_name}"
            
            return {
                'success': True,
                'download_url': download_url,
                'file_name': file_name,
                'file_size': '2.5 MB'
            }
        except Exception as e:
            _logger.error(f"Erreur génération PDF: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur génération PDF: {str(e)}'
            }

    def _get_real_time_dashboard_data(self, dashboard_id):
        """Récupère les données temps réel d'un tableau de bord"""
        try:
            # Simuler les données temps réel
            real_time_data = {
                'active_users': 45,
                'requests_last_hour': 12,
                'system_status': 'operational',
                'response_time': 0.85,  # secondes
                'error_rate': 0.02,  # pourcentage
                'queue_size': 3
            }
            
            return real_time_data
        except Exception as e:
            _logger.error(f"Erreur données temps réel: {str(e)}")
            return {}

    def _calculate_metric_trend(self, widget_config, filters, date_range, current_value):
        """Calcule la tendance d'une métrique"""
        try:
            # Simuler le calcul de tendance
            # En production, comparer avec la période précédente
            
            import random
            trend_percentage = random.uniform(-15, 25)
            trend_direction = 'up' if trend_percentage > 0 else 'down' if trend_percentage < 0 else 'stable'
            
            return {
                'direction': trend_direction,
                'percentage': abs(trend_percentage)
            }
        except Exception as e:
            _logger.error(f"Erreur calcul tendance: {str(e)}")
            return {'direction': 'stable', 'percentage': 0}

    def _get_metric_unit(self, widget_config):
        """Récupère l'unité d'une métrique"""
        try:
            aggregation = widget_config.get('aggregation', 'count')
            
            if aggregation == 'count':
                return 'demandes'
            elif aggregation == 'percentage':
                return '%'
            elif aggregation == 'average':
                return 'jours'
            else:
                return ''
        except Exception as e:
            _logger.error(f"Erreur unité métrique: {str(e)}")
            return ''

    def _get_metric_format(self, widget_config):
        """Récupère le format d'une métrique"""
        try:
            aggregation = widget_config.get('aggregation', 'count')
            
            if aggregation == 'percentage':
                return 'percentage'
            elif aggregation == 'average':
                return 'decimal'
            else:
                return 'number'
        except Exception as e:
            _logger.error(f"Erreur format métrique: {str(e)}")
            return 'number'

    def _get_chart_options(self, widget_config):
        """Récupère les options d'un graphique"""
        try:
            chart_type = widget_config.get('type')
            
            base_options = {
                'responsive': True,
                'maintainAspectRatio': False,
                'plugins': {
                    'legend': {
                        'display': True,
                        'position': 'top'
                    }
                }
            }
            
            if chart_type == 'line_chart':
                base_options['scales'] = {
                    'x': {'display': True},
                    'y': {'display': True, 'beginAtZero': True}
                }
            
            return base_options
        except Exception as e:
            _logger.error(f"Erreur options graphique: {str(e)}")
            return {}

    def _generate_sample_chart_data(self, chart_type):
        """Génère des données d'exemple pour un graphique"""
        try:
            if chart_type == 'pie_chart':
                return {
                    'type': 'pie',
                    'data': {
                        'labels': ['Completed', 'In Progress', 'Submitted', 'Cancelled'],
                        'datasets': [{
                            'data': [45, 25, 20, 10],
                            'backgroundColor': ['#28a745', '#ffc107', '#007bff', '#dc3545']
                        }]
                    }
                }
            elif chart_type == 'bar_chart':
                return {
                    'type': 'bar',
                    'data': {
                        'labels': ['État Civil', 'Urbanisme', 'Fiscalité', 'Social'],
                        'datasets': [{
                            'label': 'Demandes',
                            'data': [120, 85, 65, 40],
                            'backgroundColor': '#007bff'
                        }]
                    }
                }
            else:
                return {'type': chart_type, 'data': {}}
        except Exception as e:
            _logger.error(f"Erreur génération données exemple: {str(e)}")
            return {}

    def _get_gauge_status(self, current_value, target):
        """Détermine le statut d'une jauge"""
        try:
            if current_value >= target:
                return 'success'
            elif current_value >= target * 0.8:
                return 'warning'
            else:
                return 'danger'
        except Exception as e:
            _logger.error(f"Erreur statut jauge: {str(e)}")
            return 'info'