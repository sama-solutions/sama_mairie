# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError

_logger = logging.getLogger(__name__)


class AutomatedReports(http.Controller):
    """Système de rapports automatiques pour SAMA MAIRIE
    
    Task 71: Système de rapports automatiques
    - Génération automatique de rapports périodiques
    - Rapports de performance et statistiques
    - Planification et envoi automatique
    - Templates de rapports configurables
    - Historique et archivage des rapports
    """

    @http.route('/admin/reports/dashboard', type='http', auth='user', website=True)
    def reports_dashboard(self, **kw):
        """Tableau de bord des rapports automatiques"""
        
        if not self._is_report_manager():
            return request.redirect('/web/login?error=access_denied')
        
        manager = self._get_current_manager()
        
        # Récupérer les rapports récents
        recent_reports = self._get_recent_reports(manager, limit=10)
        
        # Récupérer les rapports planifiés
        scheduled_reports = self._get_scheduled_reports(manager)
        
        # Statistiques des rapports
        report_stats = self._get_report_statistics(manager)
        
        # Alertes et notifications
        report_alerts = self._get_report_alerts(manager)
        
        values = {
            'manager': manager,
            'recent_reports': recent_reports,
            'scheduled_reports': scheduled_reports,
            'report_stats': report_stats,
            'report_alerts': report_alerts,
            'page_name': 'reports_dashboard',
            'page_title': 'Tableau de Bord Rapports'
        }
        
        return request.render("mairie_services_citoyens.reports_dashboard", values)

    @http.route('/admin/reports/generate', type='http', auth='user', website=True)
    def generate_report_interface(self, **kw):
        """Interface de génération de rapport"""
        
        if not self._is_report_manager():
            return request.redirect('/web/login?error=access_denied')
        
        manager = self._get_current_manager()
        
        # Récupérer les templates disponibles
        available_templates = self._get_available_report_templates()
        
        # Récupérer les sources de données
        data_sources = self._get_available_data_sources()
        
        # Récupérer les formats d'export
        export_formats = self._get_available_export_formats()
        
        values = {
            'manager': manager,
            'available_templates': available_templates,
            'data_sources': data_sources,
            'export_formats': export_formats,
            'page_name': 'generate_report',
            'page_title': 'Générer un Rapport'
        }
        
        return request.render("mairie_services_citoyens.generate_report", values)

    @http.route('/api/reports/generate', type='json', auth='user', methods=['POST'], csrf=False)
    def generate_report_api(self, **kwargs):
        """API pour générer un rapport"""
        try:
            if not self._is_report_manager():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            report_config = {
                'template_id': kwargs.get('template_id'),
                'report_type': kwargs.get('report_type'),
                'date_range': kwargs.get('date_range', {}),
                'filters': kwargs.get('filters', {}),
                'format': kwargs.get('format', 'pdf'),
                'include_charts': kwargs.get('include_charts', True),
                'include_details': kwargs.get('include_details', True),
                'recipients': kwargs.get('recipients', []),
                'schedule': kwargs.get('schedule', None)
            }
            
            # Valider la configuration
            validation_result = self._validate_report_config(report_config)
            if not validation_result['valid']:
                return {
                    'success': False,
                    'error': 'INVALID_CONFIG',
                    'message': validation_result['message']
                }
            
            # Générer le rapport
            generation_result = self._generate_report(report_config)
            
            if generation_result['success']:
                return {
                    'success': True,
                    'data': {
                        'report_id': generation_result['report_id'],
                        'download_url': generation_result['download_url'],
                        'generation_time': generation_result['generation_time'],
                        'file_size': generation_result['file_size'],
                        'message': 'Rapport généré avec succès'
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'GENERATION_FAILED',
                    'message': generation_result['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur génération rapport: {str(e)}")
            return {
                'success': False,
                'error': 'GENERATION_ERROR',
                'message': 'Erreur lors de la génération du rapport'
            }

    @http.route('/api/reports/schedule', type='json', auth='user', methods=['POST'], csrf=False)
    def schedule_report(self, **kwargs):
        """API pour planifier un rapport automatique"""
        try:
            if not self._is_report_manager():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            schedule_config = {
                'report_config': kwargs.get('report_config', {}),
                'schedule_type': kwargs.get('schedule_type', 'weekly'),  # daily, weekly, monthly, quarterly
                'schedule_time': kwargs.get('schedule_time', '09:00'),
                'schedule_day': kwargs.get('schedule_day'),  # Pour weekly/monthly
                'recipients': kwargs.get('recipients', []),
                'active': kwargs.get('active', True),
                'start_date': kwargs.get('start_date'),
                'end_date': kwargs.get('end_date')
            }
            
            # Créer la planification
            schedule_result = self._create_report_schedule(schedule_config)
            
            if schedule_result['success']:
                return {
                    'success': True,
                    'data': {
                        'schedule_id': schedule_result['schedule_id'],
                        'next_execution': schedule_result['next_execution'],
                        'message': 'Rapport planifié avec succès'
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'SCHEDULE_FAILED',
                    'message': schedule_result['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur planification rapport: {str(e)}")
            return {
                'success': False,
                'error': 'SCHEDULE_ERROR',
                'message': 'Erreur lors de la planification'
            }

    @http.route('/api/reports/templates', type='json', auth='user', methods=['GET'], csrf=False)
    def get_report_templates(self, **kwargs):
        """API pour récupérer les templates de rapport"""
        try:
            if not self._is_report_manager():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            template_category = kwargs.get('category', 'all')
            
            # Récupérer les templates
            templates = self._get_report_templates(template_category)
            
            return {
                'success': True,
                'data': {
                    'templates': templates,
                    'category': template_category,
                    'total_count': len(templates)
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération templates: {str(e)}")
            return {
                'success': False,
                'error': 'TEMPLATES_ERROR',
                'message': 'Erreur lors de la récupération des templates'
            }

    @http.route('/api/reports/data-preview', type='json', auth='user', methods=['POST'], csrf=False)
    def preview_report_data(self, **kwargs):
        """API pour prévisualiser les données d'un rapport"""
        try:
            if not self._is_report_manager():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            preview_config = {
                'template_id': kwargs.get('template_id'),
                'date_range': kwargs.get('date_range', {}),
                'filters': kwargs.get('filters', {}),
                'limit': kwargs.get('limit', 100)
            }
            
            # Générer la prévisualisation
            preview_data = self._generate_report_preview(preview_config)
            
            return {
                'success': True,
                'data': preview_data
            }
            
        except Exception as e:
            _logger.error(f"Erreur prévisualisation données: {str(e)}")
            return {
                'success': False,
                'error': 'PREVIEW_ERROR',
                'message': 'Erreur lors de la prévisualisation'
            }

    @http.route('/api/reports/execute-scheduled', type='json', auth='user', methods=['POST'], csrf=False)
    def execute_scheduled_reports(self, **kwargs):
        """API pour exécuter les rapports planifiés"""
        try:
            if not self._is_system_admin():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès administrateur requis'
                }
            
            # Récupérer les rapports à exécuter
            due_reports = self._get_due_scheduled_reports()
            
            # Exécuter les rapports
            execution_results = self._execute_scheduled_reports_batch(due_reports)
            
            return {
                'success': True,
                'data': {
                    'executed_count': execution_results['executed_count'],
                    'failed_count': execution_results['failed_count'],
                    'results': execution_results['results']
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur exécution rapports planifiés: {str(e)}")
            return {
                'success': False,
                'error': 'EXECUTION_ERROR',
                'message': 'Erreur lors de l\'exécution des rapports planifiés'
            }

    # ========== MÉTHODES DE GÉNÉRATION DE RAPPORTS ==========

    def _generate_report(self, report_config):
        """Génère un rapport selon la configuration"""
        try:
            report_id = f"report_{datetime.now().timestamp()}"
            
            # Récupérer le template
            template = self._get_report_template(report_config['template_id'])
            if not template:
                return {
                    'success': False,
                    'message': 'Template de rapport non trouvé'
                }
            
            # Récupérer les données
            report_data = self._collect_report_data(report_config, template)
            
            # Générer le contenu du rapport
            report_content = self._generate_report_content(template, report_data, report_config)
            
            # Créer le fichier de rapport
            file_result = self._create_report_file(report_content, report_config['format'], report_id)
            
            if file_result['success']:
                # Enregistrer le rapport
                report_record = self._save_report_record(report_id, report_config, file_result)
                
                # Envoyer aux destinataires si spécifiés
                if report_config.get('recipients'):
                    self._send_report_to_recipients(report_record, report_config['recipients'])
                
                return {
                    'success': True,
                    'report_id': report_id,
                    'download_url': file_result['download_url'],
                    'generation_time': file_result['generation_time'],
                    'file_size': file_result['file_size']
                }
            else:
                return {
                    'success': False,
                    'message': file_result['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur génération rapport: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur lors de la génération: {str(e)}'
            }

    def _collect_report_data(self, report_config, template):
        """Collecte les données pour un rapport"""
        try:
            data_sources = template.get('data_sources', [])
            collected_data = {}
            
            for source in data_sources:
                source_type = source.get('type')
                source_config = source.get('config', {})
                
                if source_type == 'service_requests':
                    collected_data['service_requests'] = self._collect_service_requests_data(
                        report_config, source_config
                    )
                elif source_type == 'citizens':
                    collected_data['citizens'] = self._collect_citizens_data(
                        report_config, source_config
                    )
                elif source_type == 'agents_performance':
                    collected_data['agents_performance'] = self._collect_agents_performance_data(
                        report_config, source_config
                    )
                elif source_type == 'workflow_metrics':
                    collected_data['workflow_metrics'] = self._collect_workflow_metrics_data(
                        report_config, source_config
                    )
                elif source_type == 'notifications':
                    collected_data['notifications'] = self._collect_notifications_data(
                        report_config, source_config
                    )
                elif source_type == 'business_rules':
                    collected_data['business_rules'] = self._collect_business_rules_data(
                        report_config, source_config
                    )
            
            # Calculer les métriques dérivées
            collected_data['calculated_metrics'] = self._calculate_derived_metrics(collected_data)
            
            return collected_data
            
        except Exception as e:
            _logger.error(f"Erreur collecte données rapport: {str(e)}")
            return {}

    def _collect_service_requests_data(self, report_config, source_config):
        """Collecte les données des demandes de service"""
        try:
            date_range = report_config.get('date_range', {})
            filters = report_config.get('filters', {})
            
            # Construire le domaine de recherche
            domain = []
            
            # Filtres de date
            if date_range.get('start_date'):
                domain.append(('date_demande', '>=', date_range['start_date']))
            if date_range.get('end_date'):
                domain.append(('date_demande', '<=', date_range['end_date']))
            
            # Filtres additionnels
            if filters.get('service_category'):
                domain.append(('service_type_id.category', '=', filters['service_category']))
            if filters.get('municipality'):
                domain.append(('commune_traitement', '=', filters['municipality']))
            if filters.get('status'):
                domain.append(('statut', '=', filters['status']))
            
            # Récupérer les demandes
            requests = request.env['mairie.service.demande'].search(domain)
            
            # Analyser les données
            data = {
                'total_requests': len(requests),
                'by_status': self._group_by_field(requests, 'statut'),
                'by_category': self._group_by_field(requests, 'service_type_id.category'),
                'by_municipality': self._group_by_field(requests, 'commune_traitement'),
                'by_priority': self._group_by_field(requests, 'priorite'),
                'processing_times': self._calculate_processing_times(requests),
                'completion_rates': self._calculate_completion_rates(requests),
                'trend_data': self._calculate_trend_data(requests, date_range)
            }
            
            return data
            
        except Exception as e:
            _logger.error(f"Erreur collecte demandes service: {str(e)}")
            return {}

    def _collect_citizens_data(self, report_config, source_config):
        """Collecte les données des citoyens"""
        try:
            date_range = report_config.get('date_range', {})
            filters = report_config.get('filters', {})
            
            # Construire le domaine
            domain = []
            
            if date_range.get('start_date'):
                domain.append(('create_date', '>=', date_range['start_date']))
            if date_range.get('end_date'):
                domain.append(('create_date', '<=', date_range['end_date']))
            
            # Récupérer les citoyens
            citizens = request.env['mairie.citoyen'].search(domain)
            
            # Analyser les données
            data = {
                'total_citizens': len(citizens),
                'new_registrations': self._count_new_registrations(citizens, date_range),
                'by_municipality': self._group_citizens_by_municipality(citizens),
                'age_distribution': self._calculate_age_distribution(citizens),
                'service_usage': self._calculate_citizen_service_usage(citizens),
                'engagement_metrics': self._calculate_citizen_engagement(citizens)
            }
            
            return data
            
        except Exception as e:
            _logger.error(f"Erreur collecte données citoyens: {str(e)}")
            return {}

    def _collect_agents_performance_data(self, report_config, source_config):
        """Collecte les données de performance des agents"""
        try:
            date_range = report_config.get('date_range', {})
            
            # Récupérer les agents
            agents = request.env['res.users'].search([
                ('groups_id', 'in', [
                    request.env.ref('mairie_services_citoyens.group_agent_municipal').id,
                    request.env.ref('mairie_services_citoyens.group_agent_validation').id
                ])
            ])
            
            # Analyser les performances
            performance_data = []
            for agent in agents:
                agent_metrics = self._calculate_agent_metrics(agent, date_range)
                performance_data.append(agent_metrics)
            
            # Calculer les métriques globales
            data = {
                'total_agents': len(agents),
                'individual_performance': performance_data,
                'team_averages': self._calculate_team_averages(performance_data),
                'top_performers': self._identify_top_performers(performance_data),
                'performance_trends': self._calculate_performance_trends(performance_data, date_range)
            }
            
            return data
            
        except Exception as e:
            _logger.error(f"Erreur collecte performance agents: {str(e)}")
            return {}

    def _collect_workflow_metrics_data(self, report_config, source_config):
        """Collecte les métriques du workflow"""
        try:
            date_range = report_config.get('date_range', {})
            
            # Simuler les métriques de workflow
            # En production, récupérer depuis les tables de workflow
            
            data = {
                'total_workflow_steps': 1250,
                'average_step_duration': 2.5,  # heures
                'escalation_rate': 8.5,  # pourcentage
                'auto_approval_rate': 35.2,  # pourcentage
                'sla_compliance': 92.3,  # pourcentage
                'bottlenecks': [
                    {'step': 'verification', 'avg_duration': 4.2, 'count': 156},
                    {'step': 'approval', 'avg_duration': 3.8, 'count': 89}
                ],
                'efficiency_trends': self._calculate_workflow_efficiency_trends(date_range)
            }
            
            return data
            
        except Exception as e:
            _logger.error(f"Erreur collecte métriques workflow: {str(e)}")
            return {}

    def _collect_notifications_data(self, report_config, source_config):
        """Collecte les données des notifications"""
        try:
            date_range = report_config.get('date_range', {})
            
            # Simuler les données de notifications
            # En production, récupérer depuis les tables de notifications
            
            data = {
                'total_notifications': 5420,
                'by_channel': {
                    'web': 5420,
                    'email': 3250,
                    'sms': 890
                },
                'delivery_rates': {
                    'web': 99.8,
                    'email': 94.2,
                    'sms': 87.5
                },
                'by_type': {
                    'service_updates': 2100,
                    'deadlines': 1200,
                    'approvals': 980,
                    'rejections': 340,
                    'info_requests': 800
                },
                'engagement_metrics': {
                    'open_rate': 78.5,
                    'click_rate': 45.2,
                    'response_rate': 23.8
                }
            }
            
            return data
            
        except Exception as e:
            _logger.error(f"Erreur collecte données notifications: {str(e)}")
            return {}

    def _collect_business_rules_data(self, report_config, source_config):
        """Collecte les données des règles métier"""
        try:
            date_range = report_config.get('date_range', {})
            
            # Simuler les données des règles métier
            # En production, récupérer depuis les logs de validation
            
            data = {
                'total_validations': 2340,
                'auto_approvals': 820,
                'manual_reviews': 1520,
                'rule_violations': 156,
                'by_rule_type': {
                    'eligibility': 2340,
                    'data_validation': 2340,
                    'compliance': 2340,
                    'business_logic': 1890
                },
                'success_rates': {
                    'eligibility': 94.2,
                    'data_validation': 97.8,
                    'compliance': 91.5,
                    'business_logic': 88.9
                },
                'processing_times': {
                    'average': 0.85,  # secondes
                    'median': 0.62,
                    'p95': 2.1
                }
            }
            
            return data
            
        except Exception as e:
            _logger.error(f"Erreur collecte données règles métier: {str(e)}")
            return {}

    def _generate_report_content(self, template, data, config):
        """Génère le contenu du rapport"""
        try:
            content = {
                'header': self._generate_report_header(template, config),
                'summary': self._generate_executive_summary(data, config),
                'sections': [],
                'charts': [],
                'footer': self._generate_report_footer(template, config)
            }
            
            # Générer les sections selon le template
            for section_config in template.get('sections', []):
                section = self._generate_report_section(section_config, data, config)
                content['sections'].append(section)
            
            # Générer les graphiques si demandés
            if config.get('include_charts', True):
                content['charts'] = self._generate_report_charts(data, config)
            
            return content
            
        except Exception as e:
            _logger.error(f"Erreur génération contenu rapport: {str(e)}")
            return {}

    def _generate_report_header(self, template, config):
        """Génère l'en-tête du rapport"""
        try:
            return {
                'title': template.get('title', 'Rapport SAMA MAIRIE'),
                'subtitle': template.get('subtitle', ''),
                'generation_date': datetime.now().strftime('%d/%m/%Y %H:%M'),
                'period': self._format_date_range(config.get('date_range', {})),
                'logo_url': '/static/img/sama_mairie_logo.png',
                'municipality': config.get('filters', {}).get('municipality', 'Toutes les communes')
            }
        except Exception as e:
            _logger.error(f"Erreur génération en-tête: {str(e)}")
            return {}

    def _generate_executive_summary(self, data, config):
        """Génère le résumé exécutif"""
        try:
            summary = {
                'key_metrics': [],
                'highlights': [],
                'recommendations': []
            }
            
            # Métriques clés
            if 'service_requests' in data:
                sr_data = data['service_requests']
                summary['key_metrics'].extend([
                    {
                        'label': 'Total des demandes',
                        'value': sr_data.get('total_requests', 0),
                        'trend': 'up',
                        'change': '+12%'
                    },
                    {
                        'label': 'Taux de completion',
                        'value': f"{sr_data.get('completion_rates', {}).get('overall', 0):.1f}%",
                        'trend': 'up',
                        'change': '+3.2%'
                    }
                ])
            
            if 'workflow_metrics' in data:
                wf_data = data['workflow_metrics']
                summary['key_metrics'].append({
                    'label': 'Conformité SLA',
                    'value': f"{wf_data.get('sla_compliance', 0):.1f}%",
                    'trend': 'stable',
                    'change': '+0.8%'
                })
            
            # Points saillants
            summary['highlights'] = [
                'Amélioration significative des délais de traitement',
                'Augmentation de l\'utilisation des services en ligne',
                'Réduction des escalades grâce à l\'automatisation'
            ]
            
            # Recommandations
            summary['recommendations'] = [
                'Continuer l\'optimisation des processus automatisés',
                'Renforcer la formation des agents sur les nouveaux outils',
                'Étendre les services numériques aux communes rurales'
            ]
            
            return summary
            
        except Exception as e:
            _logger.error(f"Erreur génération résumé: {str(e)}")
            return {}

    # ========== MÉTHODES UTILITAIRES ==========

    def _is_report_manager(self):
        """Vérifie si l'utilisateur peut gérer les rapports"""
        try:
            user = request.env.user
            manager_groups = [
                'mairie_services_citoyens.group_responsable_service',
                'mairie_services_citoyens.group_directeur',
                'mairie_services_citoyens.group_report_manager'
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
            _logger.error(f"Erreur vérification gestionnaire rapports: {str(e)}")
            return False

    def _is_system_admin(self):
        """Vérifie si l'utilisateur est administrateur système"""
        try:
            user = request.env.user
            return user.has_group('base.group_system')
        except Exception as e:
            _logger.error(f"Erreur vérification admin système: {str(e)}")
            return False

    def _get_current_manager(self):
        """Récupère le gestionnaire actuel"""
        try:
            user = request.env.user
            return {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': 'report_manager',
                'permissions': ['read', 'write', 'generate', 'schedule']
            }
        except Exception as e:
            _logger.error(f"Erreur récupération gestionnaire: {str(e)}")
            return None

    def _get_recent_reports(self, manager, limit=10):
        """Récupère les rapports récents"""
        try:
            # En production, récupérer depuis la table des rapports
            # Pour l'instant, simuler
            
            reports = []
            for i in range(limit):
                reports.append({
                    'id': f'report_{i}',
                    'title': f'Rapport {i+1}',
                    'type': 'service_performance',
                    'generated_at': (datetime.now() - timedelta(days=i)).isoformat(),
                    'status': 'completed',
                    'file_size': f'{2.5 + i*0.3:.1f} MB',
                    'download_url': f'/reports/download/{i}'
                })
            
            return reports
        except Exception as e:
            _logger.error(f"Erreur récupération rapports récents: {str(e)}")
            return []

    def _get_scheduled_reports(self, manager):
        """Récupère les rapports planifiés"""
        try:
            # Simuler les rapports planifiés
            scheduled = [
                {
                    'id': 'sched_1',
                    'name': 'Rapport Hebdomadaire Performance',
                    'schedule': 'weekly',
                    'next_execution': (datetime.now() + timedelta(days=2)).isoformat(),
                    'active': True,
                    'recipients': ['manager@mairie.sn', 'director@mairie.sn']
                },
                {
                    'id': 'sched_2',
                    'name': 'Rapport Mensuel Statistiques',
                    'schedule': 'monthly',
                    'next_execution': (datetime.now() + timedelta(days=15)).isoformat(),
                    'active': True,
                    'recipients': ['stats@mairie.sn']
                }
            ]
            
            return scheduled
        except Exception as e:
            _logger.error(f"Erreur récupération rapports planifiés: {str(e)}")
            return []

    def _get_report_statistics(self, manager):
        """Récupère les statistiques des rapports"""
        try:
            return {
                'total_generated': 156,
                'this_month': 23,
                'scheduled_active': 8,
                'average_generation_time': 45,  # secondes
                'most_popular_type': 'service_performance',
                'total_downloads': 892
            }
        except Exception as e:
            _logger.error(f"Erreur statistiques rapports: {str(e)}")
            return {}

    def _get_report_alerts(self, manager):
        """Récupère les alertes des rapports"""
        try:
            alerts = []
            
            alerts.append({
                'type': 'schedule',
                'level': 'info',
                'title': 'Rapports planifiés',
                'message': '2 rapports seront générés dans les prochaines 24h',
                'count': 2
            })
            
            return alerts
        except Exception as e:
            _logger.error(f"Erreur alertes rapports: {str(e)}")
            return []

    def _get_available_report_templates(self):
        """Récupère les templates de rapport disponibles"""
        try:
            templates = [
                {
                    'id': 'service_performance',
                    'name': 'Performance des Services',
                    'description': 'Rapport détaillé sur la performance des services municipaux',
                    'category': 'performance',
                    'estimated_time': 30,  # secondes
                    'data_sources': ['service_requests', 'workflow_metrics']
                },
                {
                    'id': 'citizen_engagement',
                    'name': 'Engagement Citoyen',
                    'description': 'Analyse de l\'engagement et satisfaction des citoyens',
                    'category': 'engagement',
                    'estimated_time': 25,
                    'data_sources': ['citizens', 'service_requests', 'notifications']
                },
                {
                    'id': 'operational_efficiency',
                    'name': 'Efficacité Opérationnelle',
                    'description': 'Métriques d\'efficacité des processus et agents',
                    'category': 'operations',
                    'estimated_time': 40,
                    'data_sources': ['agents_performance', 'workflow_metrics', 'business_rules']
                },
                {
                    'id': 'compliance_audit',
                    'name': 'Audit de Conformité',
                    'description': 'Rapport de conformité réglementaire et qualité',
                    'category': 'compliance',
                    'estimated_time': 35,
                    'data_sources': ['business_rules', 'service_requests', 'workflow_metrics']
                }
            ]
            
            return templates
        except Exception as e:
            _logger.error(f"Erreur récupération templates: {str(e)}")
            return []

    def _get_available_data_sources(self):
        """Récupère les sources de données disponibles"""
        try:
            return [
                {
                    'id': 'service_requests',
                    'name': 'Demandes de Service',
                    'description': 'Données des demandes de services citoyens',
                    'fields': ['statut', 'priorite', 'service_type', 'commune', 'dates']
                },
                {
                    'id': 'citizens',
                    'name': 'Citoyens',
                    'description': 'Données des citoyens enregistrés',
                    'fields': ['demographics', 'presences', 'service_usage']
                },
                {
                    'id': 'agents_performance',
                    'name': 'Performance Agents',
                    'description': 'Métriques de performance des agents',
                    'fields': ['validations', 'temps_traitement', 'satisfaction']
                },
                {
                    'id': 'workflow_metrics',
                    'name': 'Métriques Workflow',
                    'description': 'Données du workflow de validation',
                    'fields': ['etapes', 'delais', 'escalades', 'sla']
                }
            ]
        except Exception as e:
            _logger.error(f"Erreur récupération sources données: {str(e)}")
            return []

    def _get_available_export_formats(self):
        """Récupère les formats d'export disponibles"""
        try:
            return [
                {
                    'id': 'pdf',
                    'name': 'PDF',
                    'description': 'Format PDF pour impression et archivage',
                    'mime_type': 'application/pdf',
                    'supports_charts': True
                },
                {
                    'id': 'excel',
                    'name': 'Excel',
                    'description': 'Fichier Excel pour analyse de données',
                    'mime_type': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    'supports_charts': True
                },
                {
                    'id': 'csv',
                    'name': 'CSV',
                    'description': 'Données brutes en format CSV',
                    'mime_type': 'text/csv',
                    'supports_charts': False
                },
                {
                    'id': 'html',
                    'name': 'HTML',
                    'description': 'Rapport web interactif',
                    'mime_type': 'text/html',
                    'supports_charts': True
                }
            ]
        except Exception as e:
            _logger.error(f"Erreur récupération formats export: {str(e)}")
            return []

    def _validate_report_config(self, config):
        """Valide la configuration d'un rapport"""
        try:
            if not config.get('template_id'):
                return {'valid': False, 'message': 'Template de rapport requis'}
            
            if not config.get('report_type'):
                return {'valid': False, 'message': 'Type de rapport requis'}
            
            date_range = config.get('date_range', {})
            if date_range.get('start_date') and date_range.get('end_date'):
                start = datetime.fromisoformat(date_range['start_date'])
                end = datetime.fromisoformat(date_range['end_date'])
                if start > end:
                    return {'valid': False, 'message': 'Date de fin antérieure à la date de début'}
            
            return {'valid': True, 'message': 'Configuration valide'}
        except Exception as e:
            return {'valid': False, 'message': f'Erreur de validation: {str(e)}'}

    def _group_by_field(self, records, field_name):
        """Groupe les enregistrements par champ"""
        try:
            groups = {}
            for record in records:
                field_value = getattr(record, field_name, 'Non défini')
                if hasattr(field_value, 'name'):
                    field_value = field_value.name
                
                if field_value not in groups:
                    groups[field_value] = 0
                groups[field_value] += 1
            
            return groups
        except Exception as e:
            _logger.error(f"Erreur groupement par champ: {str(e)}")
            return {}

    def _calculate_processing_times(self, requests):
        """Calcule les temps de traitement"""
        try:
            processing_times = []
            
            for req in requests:
                if req.date_demande and req.date_completion:
                    duration = (req.date_completion - req.date_demande).days
                    processing_times.append(duration)
            
            if processing_times:
                return {
                    'average': sum(processing_times) / len(processing_times),
                    'median': sorted(processing_times)[len(processing_times)//2],
                    'min': min(processing_times),
                    'max': max(processing_times)
                }
            
            return {'average': 0, 'median': 0, 'min': 0, 'max': 0}
        except Exception as e:
            _logger.error(f"Erreur calcul temps traitement: {str(e)}")
            return {}

    def _calculate_completion_rates(self, requests):
        """Calcule les taux de completion"""
        try:
            total = len(requests)
            if total == 0:
                return {'overall': 0}
            
            completed = len(requests.filtered(lambda r: r.statut == 'completed'))
            
            return {
                'overall': (completed / total) * 100,
                'completed_count': completed,
                'total_count': total
            }
        except Exception as e:
            _logger.error(f"Erreur calcul taux completion: {str(e)}")
            return {}

    def _calculate_trend_data(self, requests, date_range):
        """Calcule les données de tendance"""
        try:
            # Grouper par période (jour, semaine, mois selon la plage)
            trend_data = []
            
            # Simuler des données de tendance
            for i in range(7):  # 7 derniers jours
                date = datetime.now() - timedelta(days=i)
                count = len(requests.filtered(
                    lambda r: r.date_demande and r.date_demande.strftime('%Y-%m-%d') == date.strftime('%Y-%m-%d')
                ))
                
                trend_data.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'count': count
                })
            
            return sorted(trend_data, key=lambda x: x['date'])
        except Exception as e:
            _logger.error(f"Erreur calcul tendances: {str(e)}")
            return []

    def _format_date_range(self, date_range):
        """Formate une plage de dates"""
        try:
            if not date_range:
                return 'Toutes les périodes'
            
            start = date_range.get('start_date')
            end = date_range.get('end_date')
            
            if start and end:
                return f"Du {start} au {end}"
            elif start:
                return f"Depuis le {start}"
            elif end:
                return f"Jusqu'au {end}"
            else:
                return 'Toutes les périodes'
        except Exception as e:
            _logger.error(f"Erreur formatage plage dates: {str(e)}")
            return 'Période non définie'

    def _create_report_schedule(self, schedule_config):
        """Crée une planification de rapport"""
        try:
            schedule_id = f"schedule_{datetime.now().timestamp()}"
            
            # En production, créer en base de données
            # request.env['mairie.report.schedule'].create(schedule_config)
            
            # Calculer la prochaine exécution
            next_execution = self._calculate_next_execution(schedule_config)
            
            return {
                'success': True,
                'schedule_id': schedule_id,
                'next_execution': next_execution.isoformat()
            }
        except Exception as e:
            _logger.error(f"Erreur création planification: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur: {str(e)}'
            }

    def _calculate_next_execution(self, schedule_config):
        """Calcule la prochaine exécution d'un rapport planifié"""
        try:
            schedule_type = schedule_config.get('schedule_type', 'weekly')
            
            if schedule_type == 'daily':
                return datetime.now() + timedelta(days=1)
            elif schedule_type == 'weekly':
                return datetime.now() + timedelta(weeks=1)
            elif schedule_type == 'monthly':
                return datetime.now() + timedelta(days=30)
            elif schedule_type == 'quarterly':
                return datetime.now() + timedelta(days=90)
            else:
                return datetime.now() + timedelta(days=7)
        except Exception as e:
            _logger.error(f"Erreur calcul prochaine exécution: {str(e)}")
            return datetime.now() + timedelta(days=1)

    def _get_report_templates(self, category):
        """Récupère les templates selon la catégorie"""
        try:
            all_templates = self._get_available_report_templates()
            
            if category == 'all':
                return all_templates
            else:
                return [t for t in all_templates if t.get('category') == category]
        except Exception as e:
            _logger.error(f"Erreur récupération templates par catégorie: {str(e)}")
            return []

    def _generate_report_preview(self, preview_config):
        """Génère une prévisualisation des données"""
        try:
            template_id = preview_config.get('template_id')
            template = self._get_report_template(template_id)
            
            if not template:
                return {'error': 'Template non trouvé'}
            
            # Collecter un échantillon de données
            sample_data = self._collect_sample_data(preview_config, template)
            
            return {
                'template': template,
                'sample_data': sample_data,
                'estimated_records': self._estimate_total_records(preview_config),
                'estimated_generation_time': template.get('estimated_time', 30)
            }
        except Exception as e:
            _logger.error(f"Erreur prévisualisation: {str(e)}")
            return {'error': str(e)}

    def _get_report_template(self, template_id):
        """Récupère un template spécifique"""
        try:
            templates = self._get_available_report_templates()
            for template in templates:
                if template['id'] == template_id:
                    return template
            return None
        except Exception as e:
            _logger.error(f"Erreur récupération template: {str(e)}")
            return None

    def _collect_sample_data(self, config, template):
        """Collecte un échantillon de données"""
        try:
            # Limiter à 10 enregistrements pour la prévisualisation
            limited_config = config.copy()
            limited_config['limit'] = 10
            
            return self._collect_report_data(limited_config, template)
        except Exception as e:
            _logger.error(f"Erreur collecte échantillon: {str(e)}")
            return {}

    def _estimate_total_records(self, config):
        """Estime le nombre total d'enregistrements"""
        try:
            # Simulation d'estimation
            return 1250
        except Exception as e:
            _logger.error(f"Erreur estimation enregistrements: {str(e)}")
            return 0