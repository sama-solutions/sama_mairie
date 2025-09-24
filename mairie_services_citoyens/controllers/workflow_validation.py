# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError

_logger = logging.getLogger(__name__)


class WorkflowValidation(http.Controller):
    """Système de workflow de validation pour SAMA MAIRIE
    
    Task 66: Système de workflow de validation
    - Workflow automatisé de validation des demandes
    - Étapes de validation configurables par service
    - Assignation automatique aux agents
    - Escalade et délais de traitement
    - Historique complet des validations
    """

    @http.route('/agent/workflow/dashboard', type='http', auth='user', website=True)
    def workflow_dashboard(self, **kw):
        """Tableau de bord du workflow pour les agents"""
        
        # Vérifier les droits d'agent
        if not self._is_agent():
            return request.redirect('/web/login?error=access_denied')
        
        agent = self._get_current_agent()
        
        # Récupérer les demandes assignées
        assigned_requests = self._get_agent_assigned_requests(agent)
        
        # Récupérer les demandes en attente
        pending_requests = self._get_pending_requests(agent)
        
        # Statistiques du workflow
        workflow_stats = self._get_workflow_statistics(agent)
        
        # Alertes et notifications
        alerts = self._get_workflow_alerts(agent)
        
        values = {
            'agent': agent,
            'assigned_requests': assigned_requests,
            'pending_requests': pending_requests,
            'workflow_stats': workflow_stats,
            'alerts': alerts,
            'page_name': 'workflow_dashboard',
            'page_title': 'Tableau de Bord Workflow'
        }
        
        return request.render("mairie_services_citoyens.workflow_dashboard", values)

    @http.route('/agent/workflow/request/<int:request_id>', type='http', auth='user', website=True)
    def workflow_request_detail(self, request_id, **kw):
        """Page de détail d'une demande dans le workflow"""
        
        if not self._is_agent():
            return request.redirect('/web/login?error=access_denied')
        
        agent = self._get_current_agent()
        
        # Récupérer la demande
        service_request = request.env['mairie.service.demande'].search([
            ('id', '=', request_id)
        ], limit=1)
        
        if not service_request:
            return request.redirect('/agent/workflow/dashboard')
        
        # Vérifier les droits d'accès
        if not self._can_agent_access_request(agent, service_request):
            return request.redirect('/agent/workflow/dashboard?error=access_denied')
        
        # Récupérer les détails du workflow
        workflow_details = self._get_request_workflow_details(service_request)
        
        # Récupérer l'historique de validation
        validation_history = self._get_validation_history(service_request)
        
        # Récupérer les actions possibles
        available_actions = self._get_available_actions(agent, service_request)
        
        # Récupérer les documents
        documents = self._get_request_documents(service_request)
        
        values = {
            'agent': agent,
            'service_request': service_request,
            'workflow_details': workflow_details,
            'validation_history': validation_history,
            'available_actions': available_actions,
            'documents': documents,
            'page_name': 'workflow_request_detail',
            'page_title': f'Demande {service_request.reference}'
        }
        
        return request.render("mairie_services_citoyens.workflow_request_detail", values)

    @http.route('/api/workflow/assign-request', type='json', auth='user', methods=['POST'], csrf=False)
    def assign_request(self, **kwargs):
        """API pour assigner une demande à un agent"""
        try:
            if not self._is_agent():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            request_id = kwargs.get('request_id')
            agent_id = kwargs.get('agent_id')
            priority = kwargs.get('priority', 'normale')
            deadline = kwargs.get('deadline')
            
            if not request_id:
                return {
                    'success': False,
                    'error': 'MISSING_REQUEST_ID',
                    'message': 'ID de demande manquant'
                }
            
            # Assigner la demande
            assignment = self._assign_request_to_agent(request_id, agent_id, priority, deadline)
            
            if assignment['success']:
                # Notifier l'agent assigné
                self._notify_agent_assignment(assignment['assignment'])
                
                return {
                    'success': True,
                    'data': {
                        'assignment_id': assignment['assignment']['id'],
                        'assigned_to': assignment['assignment']['agent_name'],
                        'deadline': assignment['assignment']['deadline'],
                        'message': 'Demande assignée avec succès'
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'ASSIGNMENT_FAILED',
                    'message': assignment['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur assignation demande: {str(e)}")
            return {
                'success': False,
                'error': 'ASSIGNMENT_ERROR',
                'message': 'Erreur lors de l\'assignation'
            }

    @http.route('/api/workflow/validate-step', type='json', auth='user', methods=['POST'], csrf=False)
    def validate_workflow_step(self, **kwargs):
        """API pour valider une étape du workflow"""
        try:
            if not self._is_agent():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            agent = self._get_current_agent()
            request_id = kwargs.get('request_id')
            step_id = kwargs.get('step_id')
            action = kwargs.get('action')  # approve, reject, request_info
            comment = kwargs.get('comment', '')
            attachments = kwargs.get('attachments', [])
            
            if not all([request_id, step_id, action]):
                return {
                    'success': False,
                    'error': 'MISSING_PARAMETERS',
                    'message': 'Paramètres manquants'
                }
            
            # Valider l'étape
            validation_result = self._validate_workflow_step(
                agent, request_id, step_id, action, comment, attachments
            )
            
            if validation_result['success']:
                # Déclencher la prochaine étape si nécessaire
                next_step = self._trigger_next_workflow_step(request_id, step_id, action)
                
                return {
                    'success': True,
                    'data': {
                        'validation_id': validation_result['validation_id'],
                        'next_step': next_step,
                        'new_status': validation_result['new_status'],
                        'message': 'Étape validée avec succès'
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'VALIDATION_FAILED',
                    'message': validation_result['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur validation étape: {str(e)}")
            return {
                'success': False,
                'error': 'VALIDATION_ERROR',
                'message': 'Erreur lors de la validation'
            }

    @http.route('/api/workflow/escalate-request', type='json', auth='user', methods=['POST'], csrf=False)
    def escalate_request(self, **kwargs):
        """API pour escalader une demande"""
        try:
            if not self._is_agent():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            agent = self._get_current_agent()
            request_id = kwargs.get('request_id')
            escalation_reason = kwargs.get('reason', '')
            escalation_level = kwargs.get('level', 'supervisor')
            
            if not request_id:
                return {
                    'success': False,
                    'error': 'MISSING_REQUEST_ID',
                    'message': 'ID de demande manquant'
                }
            
            # Escalader la demande
            escalation_result = self._escalate_request(
                agent, request_id, escalation_reason, escalation_level
            )
            
            if escalation_result['success']:
                return {
                    'success': True,
                    'data': {
                        'escalation_id': escalation_result['escalation_id'],
                        'escalated_to': escalation_result['escalated_to'],
                        'message': 'Demande escaladée avec succès'
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'ESCALATION_FAILED',
                    'message': escalation_result['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur escalade demande: {str(e)}")
            return {
                'success': False,
                'error': 'ESCALATION_ERROR',
                'message': 'Erreur lors de l\'escalade'
            }

    @http.route('/api/workflow/bulk-assign', type='json', auth='user', methods=['POST'], csrf=False)
    def bulk_assign_requests(self, **kwargs):
        """API pour assigner plusieurs demandes en lot"""
        try:
            if not self._is_agent():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            request_ids = kwargs.get('request_ids', [])
            agent_id = kwargs.get('agent_id')
            priority = kwargs.get('priority', 'normale')
            
            if not request_ids or not agent_id:
                return {
                    'success': False,
                    'error': 'MISSING_PARAMETERS',
                    'message': 'Paramètres manquants'
                }
            
            # Assigner en lot
            results = self._bulk_assign_requests(request_ids, agent_id, priority)
            
            return {
                'success': True,
                'data': {
                    'assigned_count': results['assigned_count'],
                    'failed_count': results['failed_count'],
                    'assignments': results['assignments'],
                    'message': f'{results["assigned_count"]} demandes assignées avec succès'
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur assignation en lot: {str(e)}")
            return {
                'success': False,
                'error': 'BULK_ASSIGN_ERROR',
                'message': 'Erreur lors de l\'assignation en lot'
            }

    @http.route('/api/workflow/statistics', type='json', auth='user', methods=['GET'], csrf=False)
    def get_workflow_statistics(self, **kwargs):
        """API pour récupérer les statistiques du workflow"""
        try:
            if not self._is_agent():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            agent = self._get_current_agent()
            period = kwargs.get('period', 'month')  # week, month, quarter, year
            
            # Récupérer les statistiques
            stats = self._get_detailed_workflow_statistics(agent, period)
            
            return {
                'success': True,
                'data': stats
            }
            
        except Exception as e:
            _logger.error(f"Erreur statistiques workflow: {str(e)}")
            return {
                'success': False,
                'error': 'STATS_ERROR',
                'message': 'Erreur lors de la récupération des statistiques'
            }

    # ========== MÉTHODES DE GESTION DU WORKFLOW ==========

    def _get_request_workflow_details(self, service_request):
        """Récupère les détails du workflow d'une demande"""
        try:
            # Récupérer la configuration du workflow pour ce type de service
            workflow_config = self._get_workflow_config(service_request.service_type_id)
            
            # Récupérer l'état actuel du workflow
            current_step = self._get_current_workflow_step(service_request)
            
            # Calculer la progression
            progress = self._calculate_workflow_progress(service_request, workflow_config)
            
            # Récupérer les délais
            deadlines = self._get_workflow_deadlines(service_request, workflow_config)
            
            return {
                'workflow_config': workflow_config,
                'current_step': current_step,
                'progress': progress,
                'deadlines': deadlines,
                'estimated_completion': self._estimate_workflow_completion(service_request),
                'bottlenecks': self._identify_workflow_bottlenecks(service_request),
                'sla_status': self._check_sla_status(service_request)
            }
            
        except Exception as e:
            _logger.error(f"Erreur détails workflow: {str(e)}")
            return {}

    def _get_workflow_config(self, service_type):
        """Récupère la configuration du workflow pour un type de service"""
        try:
            # Configuration par défaut selon la catégorie
            base_config = {
                'etat_civil': {
                    'steps': [
                        {
                            'id': 'reception',
                            'name': 'Réception',
                            'description': 'Réception et vérification initiale',
                            'required_role': 'agent_accueil',
                            'max_duration_hours': 24,
                            'auto_assign': True
                        },
                        {
                            'id': 'verification',
                            'name': 'Vérification',
                            'description': 'Vérification des documents et données',
                            'required_role': 'agent_etat_civil',
                            'max_duration_hours': 48,
                            'auto_assign': False
                        },
                        {
                            'id': 'validation',
                            'name': 'Validation',
                            'description': 'Validation finale et signature',
                            'required_role': 'responsable_etat_civil',
                            'max_duration_hours': 24,
                            'auto_assign': False
                        },
                        {
                            'id': 'emission',
                            'name': 'Émission',
                            'description': 'Émission du document final',
                            'required_role': 'agent_emission',
                            'max_duration_hours': 12,
                            'auto_assign': True
                        }
                    ],
                    'sla_days': 7,
                    'escalation_levels': ['supervisor', 'manager', 'director']
                },
                'urbanisme': {
                    'steps': [
                        {
                            'id': 'reception',
                            'name': 'Réception',
                            'description': 'Réception du dossier',
                            'required_role': 'agent_accueil',
                            'max_duration_hours': 24,
                            'auto_assign': True
                        },
                        {
                            'id': 'instruction_technique',
                            'name': 'Instruction Technique',
                            'description': 'Analyse technique du projet',
                            'required_role': 'instructeur_urbanisme',
                            'max_duration_hours': 240,  # 10 jours
                            'auto_assign': False
                        },
                        {
                            'id': 'consultation_services',
                            'name': 'Consultation Services',
                            'description': 'Consultation des services techniques',
                            'required_role': 'coordinateur_services',
                            'max_duration_hours': 120,  # 5 jours
                            'auto_assign': False
                        },
                        {
                            'id': 'decision',
                            'name': 'Décision',
                            'description': 'Décision finale sur la demande',
                            'required_role': 'responsable_urbanisme',
                            'max_duration_hours': 48,
                            'auto_assign': False
                        },
                        {
                            'id': 'notification',
                            'name': 'Notification',
                            'description': 'Notification de la décision',
                            'required_role': 'agent_notification',
                            'max_duration_hours': 24,
                            'auto_assign': True
                        }
                    ],
                    'sla_days': 30,
                    'escalation_levels': ['chef_service', 'directeur_technique', 'maire']
                },
                'fiscalite': {
                    'steps': [
                        {
                            'id': 'reception',
                            'name': 'Réception',
                            'description': 'Réception de la déclaration',
                            'required_role': 'agent_accueil',
                            'max_duration_hours': 24,
                            'auto_assign': True
                        },
                        {
                            'id': 'controle',
                            'name': 'Contrôle',
                            'description': 'Contrôle de la déclaration',
                            'required_role': 'controleur_fiscal',
                            'max_duration_hours': 72,
                            'auto_assign': False
                        },
                        {
                            'id': 'calcul',
                            'name': 'Calcul',
                            'description': 'Calcul des taxes et impôts',
                            'required_role': 'agent_calcul',
                            'max_duration_hours': 48,
                            'auto_assign': False
                        },
                        {
                            'id': 'validation',
                            'name': 'Validation',
                            'description': 'Validation du calcul',
                            'required_role': 'responsable_fiscal',
                            'max_duration_hours': 24,
                            'auto_assign': False
                        }
                    ],
                    'sla_days': 15,
                    'escalation_levels': ['chef_service', 'directeur_financier']
                },
                'social': {
                    'steps': [
                        {
                            'id': 'reception',
                            'name': 'Réception',
                            'description': 'Réception de la demande',
                            'required_role': 'agent_accueil',
                            'max_duration_hours': 24,
                            'auto_assign': True
                        },
                        {
                            'id': 'enquete_sociale',
                            'name': 'Enquête Sociale',
                            'description': 'Enquête sur la situation sociale',
                            'required_role': 'assistant_social',
                            'max_duration_hours': 120,  # 5 jours
                            'auto_assign': False
                        },
                        {
                            'id': 'evaluation',
                            'name': 'Évaluation',
                            'description': 'Évaluation de l\'éligibilité',
                            'required_role': 'evaluateur_social',
                            'max_duration_hours': 48,
                            'auto_assign': False
                        },
                        {
                            'id': 'decision',
                            'name': 'Décision',
                            'description': 'Décision d\'attribution',
                            'required_role': 'responsable_social',
                            'max_duration_hours': 24,
                            'auto_assign': False
                        }
                    ],
                    'sla_days': 20,
                    'escalation_levels': ['chef_service', 'directeur_social']
                }
            }
            
            category = service_type.category
            return base_config.get(category, base_config['etat_civil'])
            
        except Exception as e:
            _logger.error(f"Erreur config workflow: {str(e)}")
            return {}

    def _get_current_workflow_step(self, service_request):
        """Récupère l'étape actuelle du workflow"""
        try:
            # En production, récupérer depuis une table de workflow
            # Pour l'instant, déduire depuis le statut
            
            status_to_step = {
                'draft': None,
                'submitted': 'reception',
                'in_progress': 'verification',  # ou autre selon le contexte
                'completed': 'emission',
                'cancelled': None
            }
            
            current_step_id = status_to_step.get(service_request.statut)
            
            if current_step_id:
                workflow_config = self._get_workflow_config(service_request.service_type_id)
                for step in workflow_config.get('steps', []):
                    if step['id'] == current_step_id:
                        return {
                            'step': step,
                            'started_at': service_request.date_demande or service_request.create_date,
                            'assigned_agent': self._get_step_assigned_agent(service_request, current_step_id),
                            'deadline': self._calculate_step_deadline(service_request, step),
                            'is_overdue': self._is_step_overdue(service_request, step)
                        }
            
            return None
            
        except Exception as e:
            _logger.error(f"Erreur étape actuelle workflow: {str(e)}")
            return None

    def _calculate_workflow_progress(self, service_request, workflow_config):
        """Calcule la progression du workflow"""
        try:
            steps = workflow_config.get('steps', [])
            if not steps:
                return 0
            
            current_step = self._get_current_workflow_step(service_request)
            if not current_step:
                return 0
            
            current_step_id = current_step['step']['id']
            
            # Trouver l'index de l'étape actuelle
            current_index = 0
            for i, step in enumerate(steps):
                if step['id'] == current_step_id:
                    current_index = i
                    break
            
            # Calculer le pourcentage
            progress = ((current_index + 1) / len(steps)) * 100
            return min(100, max(0, progress))
            
        except Exception as e:
            _logger.error(f"Erreur calcul progression workflow: {str(e)}")
            return 0

    def _assign_request_to_agent(self, request_id, agent_id, priority, deadline):
        """Assigne une demande à un agent"""
        try:
            service_request = request.env['mairie.service.demande'].browse(request_id)
            
            if not service_request.exists():
                return {
                    'success': False,
                    'message': 'Demande non trouvée'
                }
            
            # Vérifier que l'agent existe et a les bonnes permissions
            agent = self._get_agent_by_id(agent_id)
            if not agent:
                return {
                    'success': False,
                    'message': 'Agent non trouvé'
                }
            
            # Créer l'assignation
            assignment = {
                'id': f"assign_{datetime.now().timestamp()}",
                'request_id': request_id,
                'agent_id': agent_id,
                'agent_name': agent['name'],
                'priority': priority,
                'deadline': deadline,
                'assigned_at': datetime.now().isoformat(),
                'status': 'active'
            }
            
            # En production, sauvegarder en base de données
            # request.env['mairie.workflow.assignment'].create(assignment)
            
            # Mettre à jour le statut de la demande si nécessaire
            if service_request.statut == 'submitted':
                service_request.write({'statut': 'in_progress'})
            
            return {
                'success': True,
                'assignment': assignment
            }
            
        except Exception as e:
            _logger.error(f"Erreur assignation demande: {str(e)}")
            return {
                'success': False,
                'message': 'Erreur lors de l\'assignation'
            }

    def _validate_workflow_step(self, agent, request_id, step_id, action, comment, attachments):
        """Valide une étape du workflow"""
        try:
            service_request = request.env['mairie.service.demande'].browse(request_id)
            
            if not service_request.exists():
                return {
                    'success': False,
                    'message': 'Demande non trouvée'
                }
            
            # Vérifier que l'agent peut valider cette étape
            if not self._can_agent_validate_step(agent, service_request, step_id):
                return {
                    'success': False,
                    'message': 'Vous n\'avez pas les droits pour valider cette étape'
                }
            
            # Créer la validation
            validation = {
                'id': f"valid_{datetime.now().timestamp()}",
                'request_id': request_id,
                'step_id': step_id,
                'agent_id': agent['id'],
                'agent_name': agent['name'],
                'action': action,
                'comment': comment,
                'attachments': attachments,
                'validated_at': datetime.now().isoformat()
            }
            
            # En production, sauvegarder en base de données
            # request.env['mairie.workflow.validation'].create(validation)
            
            # Mettre à jour le statut selon l'action
            new_status = self._get_new_status_from_action(service_request, step_id, action)
            if new_status:
                service_request.write({'statut': new_status})
            
            return {
                'success': True,
                'validation_id': validation['id'],
                'new_status': new_status
            }
            
        except Exception as e:
            _logger.error(f"Erreur validation étape: {str(e)}")
            return {
                'success': False,
                'message': 'Erreur lors de la validation'
            }

    def _trigger_next_workflow_step(self, request_id, current_step_id, action):
        """Déclenche la prochaine étape du workflow"""
        try:
            if action != 'approve':
                return None  # Pas de prochaine étape si rejet ou demande d'info
            
            service_request = request.env['mairie.service.demande'].browse(request_id)
            workflow_config = self._get_workflow_config(service_request.service_type_id)
            
            steps = workflow_config.get('steps', [])
            current_index = -1
            
            # Trouver l'index de l'étape actuelle
            for i, step in enumerate(steps):
                if step['id'] == current_step_id:
                    current_index = i
                    break
            
            # Vérifier s'il y a une prochaine étape
            if current_index >= 0 and current_index < len(steps) - 1:
                next_step = steps[current_index + 1]
                
                # Auto-assigner si configuré
                if next_step.get('auto_assign', False):
                    self._auto_assign_step(service_request, next_step)
                
                return {
                    'step': next_step,
                    'auto_assigned': next_step.get('auto_assign', False)
                }
            
            # Si c'était la dernière étape, marquer comme terminé
            if current_index == len(steps) - 1:
                service_request.write({
                    'statut': 'completed',
                    'date_completion': fields.Date.today()
                })
            
            return None
            
        except Exception as e:
            _logger.error(f"Erreur déclenchement prochaine étape: {str(e)}")
            return None

    def _escalate_request(self, agent, request_id, reason, level):
        """Escalade une demande"""
        try:
            service_request = request.env['mairie.service.demande'].browse(request_id)
            
            if not service_request.exists():
                return {
                    'success': False,
                    'message': 'Demande non trouvée'
                }
            
            # Déterminer le destinataire de l'escalade
            escalated_to = self._get_escalation_target(service_request, level)
            
            if not escalated_to:
                return {
                    'success': False,
                    'message': 'Aucun destinataire trouvé pour l\'escalade'
                }
            
            # Créer l'escalade
            escalation = {
                'id': f"escal_{datetime.now().timestamp()}",
                'request_id': request_id,
                'escalated_by': agent['id'],
                'escalated_to': escalated_to['id'],
                'level': level,
                'reason': reason,
                'escalated_at': datetime.now().isoformat(),
                'status': 'pending'
            }
            
            # En production, sauvegarder en base de données
            # request.env['mairie.workflow.escalation'].create(escalation)
            
            # Notifier le destinataire
            self._notify_escalation(escalation, escalated_to)
            
            return {
                'success': True,
                'escalation_id': escalation['id'],
                'escalated_to': escalated_to['name']
            }
            
        except Exception as e:
            _logger.error(f"Erreur escalade: {str(e)}")
            return {
                'success': False,
                'message': 'Erreur lors de l\'escalade'
            }

    # ========== MÉTHODES UTILITAIRES ==========

    def _is_agent(self):
        """Vérifie si l'utilisateur actuel est un agent"""
        try:
            user = request.env.user
            # Vérifier les groupes d'agents
            agent_groups = [
                'mairie_services_citoyens.group_agent_municipal',
                'mairie_services_citoyens.group_responsable_service',
                'mairie_services_citoyens.group_directeur'
            ]
            
            for group_xml_id in agent_groups:
                try:
                    group = request.env.ref(group_xml_id)
                    if group in user.groups_id:
                        return True
                except:
                    continue
            
            return False
        except Exception as e:
            _logger.error(f"Erreur vérification agent: {str(e)}")
            return False

    def _get_current_agent(self):
        """Récupère l'agent actuel"""
        try:
            user = request.env.user
            
            # En production, récupérer depuis une table d'agents
            # Pour l'instant, simuler
            return {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': 'agent_municipal',
                'department': 'services_citoyens',
                'permissions': ['read', 'write', 'validate']
            }
        except Exception as e:
            _logger.error(f"Erreur récupération agent actuel: {str(e)}")
            return None

    def _get_agent_assigned_requests(self, agent):
        """Récupère les demandes assignées à un agent"""
        try:
            # En production, récupérer depuis les assignations
            # Pour l'instant, simuler avec les demandes en cours
            
            requests = request.env['mairie.service.demande'].search([
                ('statut', 'in', ['submitted', 'in_progress'])
            ], limit=20, order='date_demande desc')
            
            assigned_requests = []
            for req in requests:
                assigned_requests.append({
                    'request': req,
                    'assigned_at': req.date_demande,
                    'priority': req.priorite,
                    'deadline': req.date_demande + timedelta(days=7) if req.date_demande else None,
                    'is_overdue': False,
                    'current_step': 'verification'
                })
            
            return assigned_requests
        except Exception as e:
            _logger.error(f"Erreur récupération demandes assignées: {str(e)}")
            return []

    def _get_pending_requests(self, agent):
        """Récupère les demandes en attente d'assignation"""
        try:
            # Demandes soumises mais pas encore assignées
            pending = request.env['mairie.service.demande'].search([
                ('statut', '=', 'submitted')
            ], limit=10, order='date_demande asc')
            
            return pending
        except Exception as e:
            _logger.error(f"Erreur récupération demandes en attente: {str(e)}")
            return request.env['mairie.service.demande']

    def _get_workflow_statistics(self, agent):
        """Récupère les statistiques du workflow pour un agent"""
        try:
            # Statistiques simulées
            return {
                'assigned_count': 15,
                'completed_today': 3,
                'overdue_count': 2,
                'average_processing_time': 4.5,  # jours
                'completion_rate': 85,  # pourcentage
                'escalation_count': 1
            }
        except Exception as e:
            _logger.error(f"Erreur statistiques workflow: {str(e)}")
            return {}

    def _get_workflow_alerts(self, agent):
        """Récupère les alertes du workflow"""
        try:
            alerts = []
            
            # Alertes de délais
            alerts.append({
                'type': 'deadline',
                'level': 'warning',
                'title': 'Délais approchants',
                'message': '2 demandes arrivent à échéance dans les 24h',
                'count': 2,
                'action_url': '/agent/workflow/dashboard?filter=deadline'
            })
            
            # Alertes d'escalade
            alerts.append({
                'type': 'escalation',
                'level': 'info',
                'title': 'Nouvelle escalade',
                'message': '1 demande a été escaladée vers vous',
                'count': 1,
                'action_url': '/agent/workflow/dashboard?filter=escalated'
            })
            
            return alerts
        except Exception as e:
            _logger.error(f"Erreur alertes workflow: {str(e)}")
            return []

    def _can_agent_access_request(self, agent, service_request):
        """Vérifie si un agent peut accéder à une demande"""
        try:
            # Vérifier les permissions selon le rôle et le département
            return True  # Simulation
        except Exception as e:
            _logger.error(f"Erreur vérification accès: {str(e)}")
            return False

    def _get_validation_history(self, service_request):
        """Récupère l'historique de validation d'une demande"""
        try:
            # En production, récupérer depuis la table des validations
            # Pour l'instant, simuler
            
            history = []
            
            if service_request.statut != 'draft':
                history.append({
                    'step': 'reception',
                    'agent': 'Agent Accueil',
                    'action': 'approve',
                    'comment': 'Dossier complet reçu',
                    'validated_at': service_request.date_demande,
                    'duration_hours': 2
                })
            
            if service_request.statut in ['in_progress', 'completed']:
                history.append({
                    'step': 'verification',
                    'agent': 'Agent Vérification',
                    'action': 'approve',
                    'comment': 'Documents vérifiés et conformes',
                    'validated_at': service_request.date_demande + timedelta(days=1) if service_request.date_demande else None,
                    'duration_hours': 24
                })
            
            return history
        except Exception as e:
            _logger.error(f"Erreur historique validation: {str(e)}")
            return []

    def _get_available_actions(self, agent, service_request):
        """Récupère les actions disponibles pour un agent sur une demande"""
        try:
            actions = []
            
            # Actions selon l'étape actuelle et le rôle de l'agent
            current_step = self._get_current_workflow_step(service_request)
            
            if current_step:
                step_id = current_step['step']['id']
                
                # Actions de validation
                actions.extend([
                    {
                        'id': 'approve',
                        'label': 'Approuver',
                        'icon': 'fa-check',
                        'color': 'success',
                        'requires_comment': False
                    },
                    {
                        'id': 'reject',
                        'label': 'Rejeter',
                        'icon': 'fa-times',
                        'color': 'danger',
                        'requires_comment': True
                    },
                    {
                        'id': 'request_info',
                        'label': 'Demander des informations',
                        'icon': 'fa-question',
                        'color': 'warning',
                        'requires_comment': True
                    }
                ])
                
                # Actions d'escalade
                actions.append({
                    'id': 'escalate',
                    'label': 'Escalader',
                    'icon': 'fa-arrow-up',
                    'color': 'info',
                    'requires_comment': True
                })
            
            return actions
        except Exception as e:
            _logger.error(f"Erreur actions disponibles: {str(e)}")
            return []

    def _get_request_documents(self, service_request):
        """Récupère les documents d'une demande"""
        try:
            # En production, récupérer les documents attachés
            # Pour l'instant, simuler
            
            documents = [
                {
                    'id': 1,
                    'name': 'Carte d\'identité',
                    'type': 'identity',
                    'filename': 'carte_identite.pdf',
                    'size': '1.2 MB',
                    'uploaded_at': service_request.create_date,
                    'url': '/documents/1'
                },
                {
                    'id': 2,
                    'name': 'Justificatif de domicile',
                    'type': 'residence_proof',
                    'filename': 'facture_electricite.pdf',
                    'size': '0.8 MB',
                    'uploaded_at': service_request.create_date,
                    'url': '/documents/2'
                }
            ]
            
            return documents
        except Exception as e:
            _logger.error(f"Erreur récupération documents: {str(e)}")
            return []

    def _notify_agent_assignment(self, assignment):
        """Notifie un agent de son assignation"""
        try:
            # En production, envoyer email/SMS
            _logger.info(f"Notification assignation: {assignment}")
        except Exception as e:
            _logger.error(f"Erreur notification assignation: {str(e)}")

    def _notify_escalation(self, escalation, escalated_to):
        """Notifie une escalade"""
        try:
            # En production, envoyer notification
            _logger.info(f"Notification escalade: {escalation}")
        except Exception as e:
            _logger.error(f"Erreur notification escalade: {str(e)}")

    def _bulk_assign_requests(self, request_ids, agent_id, priority):
        """Assigne plusieurs demandes en lot"""
        try:
            assigned_count = 0
            failed_count = 0
            assignments = []
            
            for request_id in request_ids:
                result = self._assign_request_to_agent(request_id, agent_id, priority, None)
                if result['success']:
                    assigned_count += 1
                    assignments.append(result['assignment'])
                else:
                    failed_count += 1
            
            return {
                'assigned_count': assigned_count,
                'failed_count': failed_count,
                'assignments': assignments
            }
        except Exception as e:
            _logger.error(f"Erreur assignation en lot: {str(e)}")
            return {'assigned_count': 0, 'failed_count': len(request_ids), 'assignments': []}

    def _get_detailed_workflow_statistics(self, agent, period):
        """Récupère les statistiques détaillées du workflow"""
        try:
            # Statistiques simulées selon la période
            base_stats = {
                'period': period,
                'requests_processed': 45,
                'average_processing_time': 4.2,
                'completion_rate': 87,
                'escalation_rate': 8,
                'sla_compliance': 92
            }
            
            # Ajuster selon la période
            if period == 'week':
                base_stats['requests_processed'] = 12
            elif period == 'quarter':
                base_stats['requests_processed'] = 180
            elif period == 'year':
                base_stats['requests_processed'] = 720
            
            return base_stats
        except Exception as e:
            _logger.error(f"Erreur statistiques détaillées: {str(e)}")
            return {}

    def _get_agent_by_id(self, agent_id):
        """Récupère un agent par son ID"""
        try:
            user = request.env['res.users'].browse(agent_id)
            if user.exists():
                return {
                    'id': user.id,
                    'name': user.name,
                    'email': user.email,
                    'role': 'agent_municipal'
                }
            return None
        except Exception as e:
            _logger.error(f"Erreur récupération agent: {str(e)}")
            return None

    def _can_agent_validate_step(self, agent, service_request, step_id):
        """Vérifie si un agent peut valider une étape"""
        try:
            # Vérifier les permissions selon le rôle et l'étape
            return True  # Simulation
        except Exception as e:
            _logger.error(f"Erreur vérification validation: {str(e)}")
            return False

    def _get_new_status_from_action(self, service_request, step_id, action):
        """Détermine le nouveau statut selon l'action"""
        try:
            if action == 'approve':
                # Vérifier si c'est la dernière étape
                workflow_config = self._get_workflow_config(service_request.service_type_id)
                steps = workflow_config.get('steps', [])
                
                if steps and step_id == steps[-1]['id']:
                    return 'completed'
                else:
                    return 'in_progress'
            
            elif action == 'reject':
                return 'cancelled'
            
            elif action == 'request_info':
                return 'pending_info'
            
            return None
        except Exception as e:
            _logger.error(f"Erreur nouveau statut: {str(e)}")
            return None

    def _auto_assign_step(self, service_request, step):
        """Auto-assigne une étape selon les règles"""
        try:
            # Logique d'auto-assignation selon le rôle requis
            required_role = step.get('required_role')
            
            # En production, trouver un agent disponible avec le bon rôle
            # Pour l'instant, simuler
            
            _logger.info(f"Auto-assignation étape {step['id']} pour demande {service_request.id}")
        except Exception as e:
            _logger.error(f"Erreur auto-assignation: {str(e)}")

    def _get_escalation_target(self, service_request, level):
        """Détermine le destinataire d'une escalade"""
        try:
            # En production, récupérer selon la hiérarchie
            # Pour l'instant, simuler
            
            escalation_targets = {
                'supervisor': {'id': 100, 'name': 'Superviseur Service'},
                'manager': {'id': 101, 'name': 'Chef de Service'},
                'director': {'id': 102, 'name': 'Directeur'}
            }
            
            return escalation_targets.get(level)
        except Exception as e:
            _logger.error(f"Erreur cible escalade: {str(e)}")
            return None

    def _get_workflow_deadlines(self, service_request, workflow_config):
        """Calcule les délais du workflow"""
        try:
            deadlines = {}
            
            submission_date = service_request.date_demande or service_request.create_date.date()
            sla_days = workflow_config.get('sla_days', 7)
            
            deadlines['sla_deadline'] = submission_date + timedelta(days=sla_days)
            deadlines['days_remaining'] = (deadlines['sla_deadline'] - datetime.now().date()).days
            deadlines['is_overdue'] = deadlines['days_remaining'] < 0
            
            return deadlines
        except Exception as e:
            _logger.error(f"Erreur calcul délais: {str(e)}")
            return {}

    def _estimate_workflow_completion(self, service_request):
        """Estime la date de completion du workflow"""
        try:
            workflow_config = self._get_workflow_config(service_request.service_type_id)
            sla_days = workflow_config.get('sla_days', 7)
            
            submission_date = service_request.date_demande or service_request.create_date.date()
            return submission_date + timedelta(days=sla_days)
        except Exception as e:
            _logger.error(f"Erreur estimation completion: {str(e)}")
            return None

    def _identify_workflow_bottlenecks(self, service_request):
        """Identifie les goulots d'étranglement du workflow"""
        try:
            # Analyser les étapes qui prennent le plus de temps
            bottlenecks = []
            
            # Simulation
            bottlenecks.append({
                'step': 'verification',
                'average_duration': 48,  # heures
                'max_duration': 72,
                'reason': 'Charge de travail élevée'
            })
            
            return bottlenecks
        except Exception as e:
            _logger.error(f"Erreur identification goulots: {str(e)}")
            return []

    def _check_sla_status(self, service_request):
        """Vérifie le statut SLA d'une demande"""
        try:
            workflow_config = self._get_workflow_config(service_request.service_type_id)
            deadlines = self._get_workflow_deadlines(service_request, workflow_config)
            
            if deadlines['is_overdue']:
                return {
                    'status': 'breached',
                    'days_overdue': abs(deadlines['days_remaining']),
                    'severity': 'high' if abs(deadlines['days_remaining']) > 3 else 'medium'
                }
            elif deadlines['days_remaining'] <= 1:
                return {
                    'status': 'at_risk',
                    'days_remaining': deadlines['days_remaining'],
                    'severity': 'medium'
                }
            else:
                return {
                    'status': 'on_track',
                    'days_remaining': deadlines['days_remaining'],
                    'severity': 'low'
                }
        except Exception as e:
            _logger.error(f"Erreur vérification SLA: {str(e)}")
            return {'status': 'unknown'}

    def _calculate_step_deadline(self, service_request, step):
        """Calcule la deadline d'une étape"""
        try:
            max_duration_hours = step.get('max_duration_hours', 24)
            start_date = service_request.date_demande or service_request.create_date
            
            return start_date + timedelta(hours=max_duration_hours)
        except Exception as e:
            _logger.error(f"Erreur calcul deadline étape: {str(e)}")
            return None

    def _is_step_overdue(self, service_request, step):
        """Vérifie si une étape est en retard"""
        try:
            deadline = self._calculate_step_deadline(service_request, step)
            if deadline:
                return datetime.now() > deadline
            return False
        except Exception as e:
            _logger.error(f"Erreur vérification retard étape: {str(e)}")
            return False

    def _get_step_assigned_agent(self, service_request, step_id):
        """Récupère l'agent assigné à une étape"""
        try:
            # En production, récupérer depuis les assignations
            # Pour l'instant, simuler
            return {
                'id': 1,
                'name': 'Agent Municipal',
                'role': 'agent_verification'
            }
        except Exception as e:
            _logger.error(f"Erreur récupération agent assigné: {str(e)}")
            return None