# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError

_logger = logging.getLogger(__name__)


class AgentValidation(http.Controller):
    """Interface de validation pour agents SAMA MAIRIE
    
    Task 68: Interface de validation pour agents
    - Interface dédiée aux agents pour validation
    - Outils d'aide à la décision
    - Historique et commentaires de validation
    - Workflow de validation guidé
    - Tableaux de bord de performance
    """

    @http.route('/agent/validation/dashboard', type='http', auth='user', website=True)
    def validation_dashboard(self, **kw):
        """Tableau de bord de validation pour agents"""
        
        if not self._is_validation_agent():
            return request.redirect('/web/login?error=access_denied')
        
        agent = self._get_current_agent()
        
        # Récupérer les demandes à valider
        pending_validations = self._get_pending_validations(agent)
        
        # Récupérer les validations récentes
        recent_validations = self._get_recent_validations(agent)
        
        # Statistiques de validation
        validation_stats = self._get_validation_statistics(agent)
        
        # Alertes et priorités
        validation_alerts = self._get_validation_alerts(agent)
        
        values = {
            'agent': agent,
            'pending_validations': pending_validations,
            'recent_validations': recent_validations,
            'validation_stats': validation_stats,
            'validation_alerts': validation_alerts,
            'page_name': 'validation_dashboard',
            'page_title': 'Tableau de Bord Validation'
        }
        
        return request.render("mairie_services_citoyens.validation_dashboard", values)

    @http.route('/agent/validation/request/<int:request_id>', type='http', auth='user', website=True)
    def validation_interface(self, request_id, **kw):
        """Interface de validation d'une demande spécifique"""
        
        if not self._is_validation_agent():
            return request.redirect('/web/login?error=access_denied')
        
        agent = self._get_current_agent()
        
        # Récupérer la demande
        service_request = request.env['mairie.service.demande'].browse(request_id)
        
        if not service_request.exists():
            return request.redirect('/agent/validation/dashboard')
        
        # Vérifier les droits de validation
        if not self._can_agent_validate_request(agent, service_request):
            return request.redirect('/agent/validation/dashboard?error=access_denied')
        
        # Récupérer les données de validation
        validation_data = self._get_validation_interface_data(service_request, agent)
        
        values = {
            'agent': agent,
            'service_request': service_request,
            'validation_data': validation_data,
            'page_name': 'validation_interface',
            'page_title': f'Validation: {service_request.reference}'
        }
        
        return request.render("mairie_services_citoyens.validation_interface", values)

    @http.route('/api/agent/validation/business-rules-check', type='json', auth='user', methods=['POST'], csrf=False)
    def check_business_rules(self, **kwargs):
        """API pour vérifier les règles métier d'une demande"""
        try:
            if not self._is_validation_agent():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            request_id = kwargs.get('request_id')
            
            if not request_id:
                return {
                    'success': False,
                    'error': 'MISSING_REQUEST_ID',
                    'message': 'ID de demande manquant'
                }
            
            # Exécuter la vérification des règles métier
            from .business_rules import BusinessRules
            business_rules_controller = BusinessRules()
            
            validation_result = business_rules_controller.validate_business_rules(
                request_id=request_id,
                rule_set='all'
            )
            
            if validation_result['success']:
                # Enrichir avec des recommandations pour l'agent
                enriched_result = self._enrich_validation_result_for_agent(
                    validation_result['data']
                )
                
                return {
                    'success': True,
                    'data': enriched_result
                }
            else:
                return validation_result
                
        except Exception as e:
            _logger.error(f"Erreur vérification règles métier agent: {str(e)}")
            return {
                'success': False,
                'error': 'BUSINESS_RULES_ERROR',
                'message': 'Erreur lors de la vérification des règles métier'
            }

    @http.route('/api/agent/validation/submit', type='json', auth='user', methods=['POST'], csrf=False)
    def submit_validation(self, **kwargs):
        """API pour soumettre une validation d'agent"""
        try:
            if not self._is_validation_agent():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            agent = self._get_current_agent()
            request_id = kwargs.get('request_id')
            validation_decision = kwargs.get('decision')  # approve, reject, request_info
            validation_comment = kwargs.get('comment', '')
            validation_conditions = kwargs.get('conditions', [])
            attachments = kwargs.get('attachments', [])
            
            if not all([request_id, validation_decision]):
                return {
                    'success': False,
                    'error': 'MISSING_PARAMETERS',
                    'message': 'Paramètres de validation manquants'
                }
            
            # Soumettre la validation
            validation_result = self._submit_agent_validation(
                agent, request_id, validation_decision, validation_comment,
                validation_conditions, attachments
            )
            
            if validation_result['success']:
                return {
                    'success': True,
                    'data': {
                        'validation_id': validation_result['validation_id'],
                        'new_status': validation_result['new_status'],
                        'next_step': validation_result.get('next_step'),
                        'message': 'Validation soumise avec succès'
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'VALIDATION_FAILED',
                    'message': validation_result['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur soumission validation: {str(e)}")
            return {
                'success': False,
                'error': 'SUBMIT_ERROR',
                'message': 'Erreur lors de la soumission de la validation'
            }

    @http.route('/api/agent/validation/decision-support', type='json', auth='user', methods=['POST'], csrf=False)
    def get_decision_support(self, **kwargs):
        """API pour obtenir une aide à la décision"""
        try:
            if not self._is_validation_agent():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            request_id = kwargs.get('request_id')
            decision_context = kwargs.get('context', {})
            
            if not request_id:
                return {
                    'success': False,
                    'error': 'MISSING_REQUEST_ID',
                    'message': 'ID de demande manquant'
                }
            
            # Générer l'aide à la décision
            decision_support = self._generate_decision_support(request_id, decision_context)
            
            return {
                'success': True,
                'data': decision_support
            }
            
        except Exception as e:
            _logger.error(f"Erreur aide à la décision: {str(e)}")
            return {
                'success': False,
                'error': 'DECISION_SUPPORT_ERROR',
                'message': 'Erreur lors de la génération de l\'aide à la décision'
            }

    @http.route('/api/agent/validation/similar-cases', type='json', auth='user', methods=['POST'], csrf=False)
    def get_similar_cases(self, **kwargs):
        """API pour récupérer des cas similaires"""
        try:
            if not self._is_validation_agent():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            request_id = kwargs.get('request_id')
            similarity_criteria = kwargs.get('criteria', ['service_type', 'citizen_profile'])
            limit = min(kwargs.get('limit', 5), 10)
            
            if not request_id:
                return {
                    'success': False,
                    'error': 'MISSING_REQUEST_ID',
                    'message': 'ID de demande manquant'
                }
            
            # Rechercher des cas similaires
            similar_cases = self._find_similar_cases(request_id, similarity_criteria, limit)
            
            return {
                'success': True,
                'data': {
                    'similar_cases': similar_cases,
                    'criteria_used': similarity_criteria,
                    'total_found': len(similar_cases)
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur recherche cas similaires: {str(e)}")
            return {
                'success': False,
                'error': 'SIMILAR_CASES_ERROR',
                'message': 'Erreur lors de la recherche de cas similaires'
            }

    @http.route('/api/agent/validation/performance', type='json', auth='user', methods=['GET'], csrf=False)
    def get_validation_performance(self, **kwargs):
        """API pour récupérer les métriques de performance de validation"""
        try:
            if not self._is_validation_agent():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            agent = self._get_current_agent()
            period = kwargs.get('period', 'month')
            metrics = kwargs.get('metrics', ['all'])
            
            # Récupérer les métriques de performance
            performance_data = self._get_agent_performance_metrics(agent, period, metrics)
            
            return {
                'success': True,
                'data': performance_data
            }
            
        except Exception as e:
            _logger.error(f"Erreur métriques performance: {str(e)}")
            return {
                'success': False,
                'error': 'PERFORMANCE_ERROR',
                'message': 'Erreur lors de la récupération des métriques'
            }

    @http.route('/api/agent/validation/batch-process', type='json', auth='user', methods=['POST'], csrf=False)
    def batch_process_validations(self, **kwargs):
        """API pour traiter plusieurs validations en lot"""
        try:
            if not self._is_validation_agent():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            agent = self._get_current_agent()
            batch_validations = kwargs.get('validations', [])
            
            if not batch_validations:
                return {
                    'success': False,
                    'error': 'EMPTY_BATCH',
                    'message': 'Aucune validation à traiter'
                }
            
            # Traiter le lot de validations
            batch_result = self._process_validation_batch(agent, batch_validations)
            
            return {
                'success': True,
                'data': batch_result
            }
            
        except Exception as e:
            _logger.error(f"Erreur traitement lot validations: {str(e)}")
            return {
                'success': False,
                'error': 'BATCH_ERROR',
                'message': 'Erreur lors du traitement en lot'
            }

    # ========== MÉTHODES DE GESTION DE L'INTERFACE ==========

    def _get_validation_interface_data(self, service_request, agent):
        """Récupère toutes les données nécessaires à l'interface de validation"""
        try:
            validation_data = {
                'request_summary': self._get_request_summary(service_request),
                'citizen_profile': self._get_citizen_validation_profile(service_request.citoyen_id),
                'business_rules_status': self._get_business_rules_status(service_request),
                'documents_checklist': self._get_documents_checklist(service_request),
                'validation_history': self._get_request_validation_history(service_request),
                'decision_recommendations': self._get_decision_recommendations(service_request, agent),
                'similar_cases': self._get_quick_similar_cases(service_request),
                'validation_tools': self._get_validation_tools(service_request, agent),
                'workflow_context': self._get_workflow_context(service_request),
                'compliance_status': self._get_compliance_status(service_request)
            }
            
            return validation_data
            
        except Exception as e:
            _logger.error(f"Erreur données interface validation: {str(e)}")
            return {}

    def _get_request_summary(self, service_request):
        """Récupère un résumé de la demande pour validation"""
        try:
            return {
                'reference': service_request.reference,
                'service_type': service_request.service_type_id.name,
                'service_category': service_request.service_type_id.category,
                'submission_date': service_request.date_demande.isoformat() if service_request.date_demande else None,
                'priority': service_request.priorite,
                'municipality': service_request.commune_traitement,
                'current_status': service_request.statut,
                'description': service_request.description,
                'days_pending': (datetime.now().date() - service_request.date_demande).days if service_request.date_demande else 0,
                'sla_status': self._get_sla_status(service_request),
                'complexity_score': self._calculate_complexity_score(service_request)
            }
        except Exception as e:
            _logger.error(f"Erreur résumé demande: {str(e)}")
            return {}

    def _get_citizen_validation_profile(self, citizen):
        """Récupère le profil citoyen pour validation"""
        try:
            return {
                'basic_info': {
                    'name': f"{citizen.prenom} {citizen.nom}",
                    'identifiant_unique': citizen.identifiant_unique,
                    'email': citizen.email,
                    'phone': citizen.telephone,
                    'birth_date': citizen.date_naissance.isoformat() if citizen.date_naissance else None,
                    'birth_place': citizen.lieu_naissance
                },
                'presences': [
                    {
                        'municipality': p.municipality_name,
                        'type': p.type_presence,
                        'status': p.statut,
                        'start_date': p.date_debut.isoformat() if p.date_debut else None,
                        'duration_days': (datetime.now().date() - p.date_debut).days if p.date_debut else 0
                    }
                    for p in citizen.presence_communale_ids
                ],
                'service_history': {
                    'total_requests': len(citizen.service_demande_ids),
                    'completed_requests': len(citizen.service_demande_ids.filtered(lambda r: r.statut == 'completed')),
                    'recent_requests': [
                        {
                            'service_type': r.service_type_id.name,
                            'date': r.date_demande.isoformat() if r.date_demande else None,
                            'status': r.statut
                        }
                        for r in citizen.service_demande_ids.sorted('date_demande', reverse=True)[:5]
                    ]
                },
                'risk_indicators': self._calculate_citizen_risk_indicators(citizen),
                'verification_status': self._get_citizen_verification_status(citizen)
            }
        except Exception as e:
            _logger.error(f"Erreur profil citoyen validation: {str(e)}")
            return {}

    def _get_business_rules_status(self, service_request):
        """Récupère le statut des règles métier"""
        try:
            # Utiliser le contrôleur de règles métier
            from .business_rules import BusinessRules
            business_rules_controller = BusinessRules()
            
            # Exécuter la validation des règles métier
            validation_result = business_rules_controller._execute_business_rules_validation(
                service_request, 'all'
            )
            
            return {
                'overall_status': validation_result.get('overall_status', 'unknown'),
                'auto_approvable': validation_result.get('auto_approvable', False),
                'rules_summary': self._summarize_rules_results(validation_result.get('rules_results', [])),
                'critical_errors': validation_result.get('errors', []),
                'warnings': validation_result.get('warnings', []),
                'manual_review_required': validation_result.get('required_manual_review', []),
                'confidence_score': self._calculate_validation_confidence(validation_result)
            }
        except Exception as e:
            _logger.error(f"Erreur statut règles métier: {str(e)}")
            return {'overall_status': 'error'}

    def _get_documents_checklist(self, service_request):
        """Récupère la checklist des documents"""
        try:
            # Récupérer les documents requis
            from .service_request import ServiceRequest
            request_controller = ServiceRequest()
            
            required_documents = request_controller._get_required_documents(service_request.service_type_id)
            
            checklist = []
            for doc in required_documents:
                document_status = self._check_document_status(service_request, doc['type'])
                
                checklist.append({
                    'document_type': doc['type'],
                    'document_name': doc['name'],
                    'required': doc['required'],
                    'status': document_status['status'],
                    'issues': document_status.get('issues', []),
                    'verification_notes': document_status.get('notes', ''),
                    'last_verified': document_status.get('last_verified'),
                    'verified_by': document_status.get('verified_by')
                })
            
            return {
                'documents': checklist,
                'completion_rate': self._calculate_document_completion_rate(checklist),
                'critical_missing': [d for d in checklist if d['required'] and d['status'] == 'missing'],
                'verification_summary': self._get_document_verification_summary(checklist)
            }
        except Exception as e:
            _logger.error(f"Erreur checklist documents: {str(e)}")
            return {}

    def _get_decision_recommendations(self, service_request, agent):
        """Génère des recommandations de décision"""
        try:
            recommendations = []
            
            # Recommandation basée sur les règles métier
            business_rules_status = self._get_business_rules_status(service_request)
            
            if business_rules_status.get('auto_approvable', False):
                recommendations.append({
                    'decision': 'approve',
                    'confidence': 'high',
                    'reason': 'Toutes les règles métier sont respectées',
                    'conditions': [],
                    'priority': 1
                })
            elif business_rules_status.get('overall_status') == 'failed':
                recommendations.append({
                    'decision': 'reject',
                    'confidence': 'high',
                    'reason': 'Règles métier critiques non respectées',
                    'conditions': business_rules_status.get('critical_errors', []),
                    'priority': 1
                })
            elif business_rules_status.get('manual_review_required'):
                recommendations.append({
                    'decision': 'conditional_approve',
                    'confidence': 'medium',
                    'reason': 'Approbation conditionnelle possible',
                    'conditions': [r.get('rule_name', 'Condition à vérifier') for r in business_rules_status.get('manual_review_required', [])],
                    'priority': 2
                })
            
            # Recommandation basée sur l'historique
            similar_cases = self._get_quick_similar_cases(service_request)
            if similar_cases:
                most_common_decision = self._get_most_common_decision(similar_cases)
                recommendations.append({
                    'decision': most_common_decision['decision'],
                    'confidence': 'medium',
                    'reason': f'Décision la plus fréquente pour des cas similaires ({most_common_decision["percentage"]}%)',
                    'conditions': [],
                    'priority': 3
                })
            
            # Trier par priorité
            recommendations.sort(key=lambda x: x['priority'])
            
            return {
                'recommendations': recommendations,
                'primary_recommendation': recommendations[0] if recommendations else None,
                'decision_factors': self._get_decision_factors(service_request),
                'risk_assessment': self._assess_decision_risk(service_request)
            }
        except Exception as e:
            _logger.error(f"Erreur recommandations décision: {str(e)}")
            return {}

    def _get_validation_tools(self, service_request, agent):
        """Récupère les outils de validation disponibles"""
        try:
            tools = []
            
            # Outil de vérification d'identité
            tools.append({
                'id': 'identity_verification',
                'name': 'Vérification d\'identité',
                'description': 'Vérifier l\'identité du citoyen',
                'type': 'verification',
                'available': True,
                'url': f'/agent/tools/identity-check/{service_request.citoyen_id.id}'
            })
            
            # Outil de vérification de documents
            tools.append({
                'id': 'document_verification',
                'name': 'Vérification de documents',
                'description': 'Analyser et vérifier les documents fournis',
                'type': 'verification',
                'available': True,
                'url': f'/agent/tools/document-check/{service_request.id}'
            })
            
            # Outil de calcul automatique (pour services fiscaux)
            if service_request.service_type_id.category == 'fiscalite':
                tools.append({
                    'id': 'tax_calculator',
                    'name': 'Calculateur fiscal',
                    'description': 'Calculer automatiquement les taxes et impôts',
                    'type': 'calculator',
                    'available': True,
                    'url': f'/agent/tools/tax-calculator/{service_request.id}'
                })
            
            # Outil de vérification urbanistique
            if service_request.service_type_id.category == 'urbanisme':
                tools.append({
                    'id': 'urban_planning_check',
                    'name': 'Vérification urbanistique',
                    'description': 'Vérifier la conformité au plan d\'urbanisme',
                    'type': 'verification',
                    'available': True,
                    'url': f'/agent/tools/urban-check/{service_request.id}'
                })
            
            # Outil de communication avec le citoyen
            tools.append({
                'id': 'citizen_communication',
                'name': 'Communication citoyen',
                'description': 'Envoyer un message au citoyen',
                'type': 'communication',
                'available': True,
                'url': f'/agent/tools/communicate/{service_request.id}'
            })
            
            return {
                'available_tools': tools,
                'recommended_tools': [t for t in tools if t['type'] == 'verification'],
                'quick_actions': self._get_quick_validation_actions(service_request)
            }
        except Exception as e:
            _logger.error(f"Erreur outils validation: {str(e)}")
            return {}

    # ========== MÉTHODES DE TRAITEMENT ==========

    def _submit_agent_validation(self, agent, request_id, decision, comment, conditions, attachments):
        """Soumet une validation d'agent"""
        try:
            service_request = request.env['mairie.service.demande'].browse(request_id)
            
            if not service_request.exists():
                return {
                    'success': False,
                    'message': 'Demande non trouvée'
                }
            
            # Créer l'enregistrement de validation
            validation_record = {
                'id': f"agent_valid_{datetime.now().timestamp()}",
                'request_id': request_id,
                'agent_id': agent['id'],
                'agent_name': agent['name'],
                'decision': decision,
                'comment': comment,
                'conditions': conditions,
                'attachments': attachments,
                'validation_date': datetime.now().isoformat(),
                'validation_step': self._get_current_validation_step(service_request)
            }
            
            # En production, sauvegarder en base de données
            # request.env['mairie.agent.validation'].create(validation_record)
            
            # Mettre à jour le statut de la demande
            new_status = self._determine_new_status_from_decision(service_request, decision)
            if new_status:
                update_data = {'statut': new_status}
                
                # Ajouter la date de completion si approuvé et dernière étape
                if decision == 'approve' and self._is_final_validation_step(service_request):
                    update_data['date_completion'] = fields.Date.today()
                
                service_request.write(update_data)
            
            # Déclencher les notifications
            self._trigger_validation_notifications(service_request, validation_record)
            
            # Déterminer la prochaine étape
            next_step = self._determine_next_validation_step(service_request, decision)
            
            return {
                'success': True,
                'validation_id': validation_record['id'],
                'new_status': new_status,
                'next_step': next_step
            }
            
        except Exception as e:
            _logger.error(f"Erreur soumission validation agent: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur lors de la soumission: {str(e)}'
            }

    def _generate_decision_support(self, request_id, context):
        """Génère une aide à la décision complète"""
        try:
            service_request = request.env['mairie.service.demande'].browse(request_id)
            
            decision_support = {
                'request_analysis': self._analyze_request_for_decision(service_request),
                'risk_assessment': self._assess_validation_risks(service_request),
                'precedent_analysis': self._analyze_precedents(service_request),
                'regulatory_guidance': self._get_regulatory_guidance(service_request),
                'decision_tree': self._generate_decision_tree(service_request),
                'impact_assessment': self._assess_decision_impact(service_request),
                'recommendations': self._generate_ai_recommendations(service_request, context)
            }
            
            return decision_support
            
        except Exception as e:
            _logger.error(f"Erreur génération aide décision: {str(e)}")
            return {}

    def _find_similar_cases(self, request_id, criteria, limit):
        """Trouve des cas similaires pour aide à la décision"""
        try:
            service_request = request.env['mairie.service.demande'].browse(request_id)
            similar_cases = []
            
            # Construire les critères de recherche
            search_domain = []
            
            if 'service_type' in criteria:
                search_domain.append(('service_type_id', '=', service_request.service_type_id.id))
            
            if 'citizen_profile' in criteria:
                # Rechercher des citoyens avec profil similaire
                citizen = service_request.citoyen_id
                age_range = self._get_age_range(citizen)
                search_domain.append(('citoyen_id.date_naissance', '>=', age_range['min']))
                search_domain.append(('citoyen_id.date_naissance', '<=', age_range['max']))
            
            if 'municipality' in criteria:
                search_domain.append(('commune_traitement', '=', service_request.commune_traitement))
            
            # Exclure la demande actuelle
            search_domain.append(('id', '!=', request_id))
            
            # Rechercher les cas similaires
            similar_requests = request.env['mairie.service.demande'].search(
                search_domain, 
                limit=limit * 2,  # Récupérer plus pour filtrer
                order='date_demande desc'
            )
            
            # Analyser et scorer la similarité
            for req in similar_requests:
                similarity_score = self._calculate_similarity_score(service_request, req, criteria)
                
                if similarity_score > 0.6:  # Seuil de similarité
                    similar_cases.append({
                        'request': req,
                        'similarity_score': similarity_score,
                        'decision': self._get_final_decision(req),
                        'decision_rationale': self._get_decision_rationale(req),
                        'processing_time': self._calculate_processing_time(req),
                        'key_similarities': self._identify_key_similarities(service_request, req)
                    })
            
            # Trier par score de similarité
            similar_cases.sort(key=lambda x: x['similarity_score'], reverse=True)
            
            return similar_cases[:limit]
            
        except Exception as e:
            _logger.error(f"Erreur recherche cas similaires: {str(e)}")
            return []

    # ========== MÉTHODES UTILITAIRES ==========

    def _is_validation_agent(self):
        """Vérifie si l'utilisateur est un agent de validation"""
        try:
            user = request.env.user
            # Vérifier les groupes d'agents de validation
            validation_groups = [
                'mairie_services_citoyens.group_agent_validation',
                'mairie_services_citoyens.group_responsable_service',
                'mairie_services_citoyens.group_directeur'
            ]
            
            for group_xml_id in validation_groups:
                try:
                    group = request.env.ref(group_xml_id)
                    if group in user.groups_id:
                        return True
                except:
                    continue
            
            return False
        except Exception as e:
            _logger.error(f"Erreur vérification agent validation: {str(e)}")
            return False

    def _get_current_agent(self):
        """Récupère l'agent de validation actuel"""
        try:
            user = request.env.user
            
            return {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': 'agent_validation',
                'department': 'services_citoyens',
                'permissions': ['read', 'write', 'validate', 'approve'],
                'validation_level': self._get_agent_validation_level(user)
            }
        except Exception as e:
            _logger.error(f"Erreur récupération agent validation: {str(e)}")
            return None

    def _get_pending_validations(self, agent):
        """Récupère les validations en attente pour un agent"""
        try:
            # En production, récupérer selon les assignations
            # Pour l'instant, récupérer les demandes en cours
            
            pending_requests = request.env['mairie.service.demande'].search([
                ('statut', 'in', ['submitted', 'in_progress'])
            ], limit=20, order='priorite desc, date_demande asc')
            
            validations = []
            for req in pending_requests:
                validation_info = {
                    'request': req,
                    'priority_score': self._calculate_priority_score(req),
                    'complexity_level': self._assess_complexity_level(req),
                    'estimated_time': self._estimate_validation_time(req),
                    'deadline': self._calculate_validation_deadline(req),
                    'risk_level': self._assess_risk_level(req),
                    'auto_validation_possible': self._check_auto_validation_eligibility(req)
                }
                validations.append(validation_info)
            
            # Trier par priorité
            validations.sort(key=lambda x: x['priority_score'], reverse=True)
            
            return validations
        except Exception as e:
            _logger.error(f"Erreur récupération validations en attente: {str(e)}")
            return []

    def _get_recent_validations(self, agent):
        """Récupère les validations récentes d'un agent"""
        try:
            # En production, récupérer depuis l'historique des validations
            # Pour l'instant, simuler
            
            recent_requests = request.env['mairie.service.demande'].search([
                ('statut', 'in', ['completed', 'cancelled'])
            ], limit=10, order='write_date desc')
            
            validations = []
            for req in recent_requests:
                validations.append({
                    'request': req,
                    'validation_date': req.write_date,
                    'decision': 'approve' if req.statut == 'completed' else 'reject',
                    'processing_time': self._calculate_processing_time(req),
                    'satisfaction_score': self._get_citizen_satisfaction(req)
                })
            
            return validations
        except Exception as e:
            _logger.error(f"Erreur récupération validations récentes: {str(e)}")
            return []

    def _get_validation_statistics(self, agent):
        """Récupère les statistiques de validation d'un agent"""
        try:
            # Statistiques simulées
            return {
                'today': {
                    'validations_completed': 8,
                    'average_time_minutes': 25,
                    'approval_rate': 85
                },
                'week': {
                    'validations_completed': 45,
                    'average_time_minutes': 28,
                    'approval_rate': 82
                },
                'month': {
                    'validations_completed': 180,
                    'average_time_minutes': 30,
                    'approval_rate': 80
                },
                'performance_indicators': {
                    'efficiency_score': 92,
                    'accuracy_score': 95,
                    'citizen_satisfaction': 4.3,
                    'sla_compliance': 88
                }
            }
        except Exception as e:
            _logger.error(f"Erreur statistiques validation: {str(e)}")
            return {}

    def _get_validation_alerts(self, agent):
        """Récupère les alertes de validation"""
        try:
            alerts = []
            
            # Alertes de délais
            alerts.append({
                'type': 'deadline',
                'level': 'warning',
                'title': 'Délais de validation',
                'message': '3 demandes approchent de leur délai de validation',
                'count': 3,
                'action_url': '/agent/validation/dashboard?filter=deadline'
            })
            
            # Alertes de complexité
            alerts.append({
                'type': 'complexity',
                'level': 'info',
                'title': 'Cas complexes',
                'message': '2 demandes nécessitent une expertise spécialisée',
                'count': 2,
                'action_url': '/agent/validation/dashboard?filter=complex'
            })
            
            return alerts
        except Exception as e:
            _logger.error(f"Erreur alertes validation: {str(e)}")
            return []

    def _can_agent_validate_request(self, agent, service_request):
        """Vérifie si un agent peut valider une demande"""
        try:
            # Vérifier les permissions selon le niveau de validation requis
            validation_level = self._get_required_validation_level(service_request)
            agent_level = agent.get('validation_level', 1)
            
            return agent_level >= validation_level
        except Exception as e:
            _logger.error(f"Erreur vérification validation: {str(e)}")
            return False

    def _enrich_validation_result_for_agent(self, validation_result):
        """Enrichit le résultat de validation pour l'agent"""
        try:
            enriched_result = validation_result.copy()
            
            # Ajouter des recommandations d'action
            enriched_result['action_recommendations'] = self._generate_action_recommendations(validation_result)
            
            # Ajouter des explications détaillées
            enriched_result['detailed_explanations'] = self._generate_detailed_explanations(validation_result)
            
            # Ajouter des liens vers la documentation
            enriched_result['documentation_links'] = self._get_relevant_documentation(validation_result)
            
            return enriched_result
        except Exception as e:
            _logger.error(f"Erreur enrichissement résultat: {str(e)}")
            return validation_result

    def _calculate_complexity_score(self, service_request):
        """Calcule un score de complexité pour une demande"""
        try:
            score = 0
            
            # Complexité selon le type de service
            category_scores = {
                'etat_civil': 1,
                'fiscalite': 2,
                'social': 3,
                'urbanisme': 4,
                'administrative': 2
            }
            score += category_scores.get(service_request.service_type_id.category, 2)
            
            # Complexité selon le nombre de documents
            # En production, compter les documents réels
            score += 1  # Simulation
            
            # Complexité selon l'historique du citoyen
            citizen_requests = len(service_request.citoyen_id.service_demande_ids)
            if citizen_requests == 0:
                score += 1  # Premier demandeur
            
            return min(5, score)  # Score sur 5
        except Exception as e:
            _logger.error(f"Erreur calcul complexité: {str(e)}")
            return 3

    def _get_sla_status(self, service_request):
        """Récupère le statut SLA d'une demande"""
        try:
            if not service_request.date_demande:
                return {'status': 'unknown'}
            
            # Délais SLA selon la catégorie
            sla_days = {
                'etat_civil': 7,
                'fiscalite': 15,
                'social': 20,
                'urbanisme': 30,
                'administrative': 10
            }
            
            category = service_request.service_type_id.category
            deadline_days = sla_days.get(category, 10)
            
            days_elapsed = (datetime.now().date() - service_request.date_demande).days
            days_remaining = deadline_days - days_elapsed
            
            if days_remaining < 0:
                status = 'breached'
                severity = 'high'
            elif days_remaining <= 1:
                status = 'at_risk'
                severity = 'medium'
            else:
                status = 'on_track'
                severity = 'low'
            
            return {
                'status': status,
                'severity': severity,
                'days_remaining': days_remaining,
                'deadline_date': (service_request.date_demande + timedelta(days=deadline_days)).isoformat()
            }
        except Exception as e:
            _logger.error(f"Erreur statut SLA: {str(e)}")
            return {'status': 'unknown'}

    def _calculate_priority_score(self, service_request):
        """Calcule un score de priorité pour une demande"""
        try:
            score = 0
            
            # Score selon la priorité déclarée
            priority_scores = {
                'urgente': 10,
                'haute': 7,
                'normale': 5,
                'basse': 3
            }
            score += priority_scores.get(service_request.priorite, 5)
            
            # Score selon le délai SLA
            sla_status = self._get_sla_status(service_request)
            if sla_status['status'] == 'breached':
                score += 5
            elif sla_status['status'] == 'at_risk':
                score += 3
            
            # Score selon la complexité
            complexity = self._calculate_complexity_score(service_request)
            score += complexity
            
            return score
        except Exception as e:
            _logger.error(f"Erreur calcul priorité: {str(e)}")
            return 5

    def _process_validation_batch(self, agent, batch_validations):
        """Traite un lot de validations"""
        try:
            results = {
                'processed_count': 0,
                'success_count': 0,
                'error_count': 0,
                'results': []
            }
            
            for validation in batch_validations:
                try:
                    result = self._submit_agent_validation(
                        agent,
                        validation.get('request_id'),
                        validation.get('decision'),
                        validation.get('comment', ''),
                        validation.get('conditions', []),
                        validation.get('attachments', [])
                    )
                    
                    results['results'].append({
                        'request_id': validation.get('request_id'),
                        'success': result['success'],
                        'message': result.get('message', ''),
                        'validation_id': result.get('validation_id')
                    })
                    
                    if result['success']:
                        results['success_count'] += 1
                    else:
                        results['error_count'] += 1
                    
                    results['processed_count'] += 1
                    
                except Exception as e:
                    results['results'].append({
                        'request_id': validation.get('request_id'),
                        'success': False,
                        'message': f'Erreur: {str(e)}'
                    })
                    results['error_count'] += 1
                    results['processed_count'] += 1
            
            return results
        except Exception as e:
            _logger.error(f"Erreur traitement lot: {str(e)}")
            return {
                'processed_count': 0,
                'success_count': 0,
                'error_count': len(batch_validations),
                'error': str(e)
            }

    def _get_agent_performance_metrics(self, agent, period, metrics):
        """Récupère les métriques de performance d'un agent"""
        try:
            # Métriques simulées selon la période
            base_metrics = {
                'validations_completed': 45,
                'average_processing_time': 28,  # minutes
                'approval_rate': 82,  # pourcentage
                'rejection_rate': 15,  # pourcentage
                'info_request_rate': 3,  # pourcentage
                'citizen_satisfaction': 4.2,  # sur 5
                'sla_compliance': 88,  # pourcentage
                'accuracy_score': 95,  # pourcentage
                'efficiency_score': 92  # pourcentage
            }
            
            # Ajuster selon la période
            period_multipliers = {
                'day': 0.2,
                'week': 1.0,
                'month': 4.3,
                'quarter': 13.0,
                'year': 52.0
            }
            
            multiplier = period_multipliers.get(period, 1.0)
            
            performance_data = {
                'period': period,
                'agent_id': agent['id'],
                'metrics': {}
            }
            
            for metric, value in base_metrics.items():
                if metric in ['validations_completed']:
                    performance_data['metrics'][metric] = int(value * multiplier)
                else:
                    performance_data['metrics'][metric] = value
            
            # Ajouter des tendances
            performance_data['trends'] = self._calculate_performance_trends(agent, period)
            
            # Ajouter des comparaisons
            performance_data['comparisons'] = self._get_performance_comparisons(agent, period)
            
            return performance_data
        except Exception as e:
            _logger.error(f"Erreur métriques performance: {str(e)}")
            return {}

    def _calculate_performance_trends(self, agent, period):
        """Calcule les tendances de performance"""
        try:
            # Tendances simulées
            return {
                'validations_completed': {'trend': 'up', 'change_percent': 12},
                'average_processing_time': {'trend': 'down', 'change_percent': -8},
                'approval_rate': {'trend': 'stable', 'change_percent': 2},
                'citizen_satisfaction': {'trend': 'up', 'change_percent': 5}
            }
        except Exception as e:
            _logger.error(f"Erreur calcul tendances: {str(e)}")
            return {}

    def _get_performance_comparisons(self, agent, period):
        """Récupère les comparaisons de performance"""
        try:
            # Comparaisons simulées
            return {
                'vs_team_average': {
                    'validations_completed': {'agent': 45, 'team_avg': 38, 'percentile': 75},
                    'approval_rate': {'agent': 82, 'team_avg': 80, 'percentile': 65},
                    'citizen_satisfaction': {'agent': 4.2, 'team_avg': 4.0, 'percentile': 70}
                },
                'vs_department_average': {
                    'efficiency_score': {'agent': 92, 'dept_avg': 85, 'percentile': 80},
                    'sla_compliance': {'agent': 88, 'dept_avg': 85, 'percentile': 70}
                }
            }
        except Exception as e:
            _logger.error(f"Erreur comparaisons performance: {str(e)}")
            return {}

    # ========== MÉTHODES D'AIDE À LA DÉCISION ==========

    def _analyze_request_for_decision(self, service_request):
        """Analyse une demande pour aide à la décision"""
        try:
            return {
                'complexity_analysis': {
                    'score': self._calculate_complexity_score(service_request),
                    'factors': self._identify_complexity_factors(service_request)
                },
                'risk_factors': self._identify_risk_factors(service_request),
                'precedent_strength': self._assess_precedent_strength(service_request),
                'regulatory_clarity': self._assess_regulatory_clarity(service_request),
                'stakeholder_impact': self._assess_stakeholder_impact(service_request)
            }
        except Exception as e:
            _logger.error(f"Erreur analyse demande: {str(e)}")
            return {}

    def _generate_ai_recommendations(self, service_request, context):
        """Génère des recommandations basées sur l'IA"""
        try:
            # Simulation de recommandations IA
            recommendations = []
            
            # Analyse des patterns
            business_rules_status = self._get_business_rules_status(service_request)
            
            if business_rules_status.get('confidence_score', 0) > 80:
                recommendations.append({
                    'type': 'high_confidence',
                    'recommendation': 'Approbation recommandée',
                    'confidence': 0.85,
                    'reasoning': 'Forte conformité aux règles métier et précédents positifs'
                })
            
            # Recommandations basées sur l'historique
            similar_cases = self._get_quick_similar_cases(service_request)
            if len(similar_cases) >= 3:
                success_rate = len([c for c in similar_cases if c.get('decision') == 'approve']) / len(similar_cases)
                if success_rate > 0.8:
                    recommendations.append({
                        'type': 'historical_pattern',
                        'recommendation': 'Approbation basée sur l\'historique',
                        'confidence': success_rate,
                        'reasoning': f'Taux de succès de {success_rate*100:.0f}% pour des cas similaires'
                    })
            
            return {
                'recommendations': recommendations,
                'confidence_level': max([r['confidence'] for r in recommendations]) if recommendations else 0.5,
                'model_version': '1.0',
                'last_updated': datetime.now().isoformat()
            }
        except Exception as e:
            _logger.error(f"Erreur recommandations IA: {str(e)}")
            return {}

    # ========== MÉTHODES UTILITAIRES SUPPLÉMENTAIRES ==========

    def _summarize_rules_results(self, rules_results):
        """Résume les résultats des règles métier"""
        try:
            summary = {
                'total_rules': len(rules_results),
                'passed': len([r for r in rules_results if r.get('status') == 'passed']),
                'failed': len([r for r in rules_results if r.get('status') == 'failed']),
                'warnings': len([r for r in rules_results if r.get('status') == 'warning']),
                'manual_review': len([r for r in rules_results if r.get('status') == 'manual_review'])
            }
            
            summary['success_rate'] = (summary['passed'] / summary['total_rules'] * 100) if summary['total_rules'] > 0 else 0
            
            return summary
        except Exception as e:
            _logger.error(f"Erreur résumé règles: {str(e)}")
            return {}

    def _calculate_validation_confidence(self, validation_result):
        """Calcule un score de confiance pour la validation"""
        try:
            base_score = 100
            
            # Réduire selon les erreurs
            base_score -= len(validation_result.get('errors', [])) * 15
            
            # Réduire selon les avertissements
            base_score -= len(validation_result.get('warnings', [])) * 5
            
            # Réduire selon les révisions manuelles
            base_score -= len(validation_result.get('required_manual_review', [])) * 10
            
            return max(0, min(100, base_score))
        except Exception as e:
            _logger.error(f"Erreur calcul confiance: {str(e)}")
            return 50

    def _check_document_status(self, service_request, document_type):
        """Vérifie le statut d'un document"""
        try:
            # En production, vérifier dans la table des documents
            # Pour l'instant, simuler
            
            statuses = ['present', 'missing', 'invalid', 'expired']
            import random
            status = random.choice(statuses) if document_type != 'identity' else 'present'
            
            return {
                'status': status,
                'last_verified': datetime.now().isoformat(),
                'verified_by': 'Agent Validation',
                'issues': ['Format non standard'] if status == 'invalid' else [],
                'notes': 'Document vérifié automatiquement'
            }
        except Exception as e:
            _logger.error(f"Erreur statut document: {str(e)}")
            return {'status': 'unknown'}

    def _calculate_document_completion_rate(self, checklist):
        """Calcule le taux de completion des documents"""
        try:
            if not checklist:
                return 0
            
            present_docs = len([d for d in checklist if d['status'] == 'present'])
            return (present_docs / len(checklist)) * 100
        except Exception as e:
            _logger.error(f"Erreur taux completion: {str(e)}")
            return 0

    def _get_document_verification_summary(self, checklist):
        """Récupère un résumé de vérification des documents"""
        try:
            return {
                'total_documents': len(checklist),
                'verified_documents': len([d for d in checklist if d['status'] == 'present']),
                'missing_documents': len([d for d in checklist if d['status'] == 'missing']),
                'invalid_documents': len([d for d in checklist if d['status'] == 'invalid']),
                'last_verification': max([d.get('last_verified', '') for d in checklist if d.get('last_verified')], default='')
            }
        except Exception as e:
            _logger.error(f"Erreur résumé vérification: {str(e)}")
            return {}

    def _get_quick_similar_cases(self, service_request):
        """Récupère rapidement quelques cas similaires"""
        try:
            # Version simplifiée pour l'interface
            similar_requests = request.env['mairie.service.demande'].search([
                ('service_type_id', '=', service_request.service_type_id.id),
                ('id', '!=', service_request.id),
                ('statut', 'in', ['completed', 'cancelled'])
            ], limit=3, order='date_demande desc')
            
            return [
                {
                    'request': req,
                    'decision': 'approve' if req.statut == 'completed' else 'reject',
                    'similarity_score': 0.8  # Simulation
                }
                for req in similar_requests
            ]
        except Exception as e:
            _logger.error(f"Erreur cas similaires rapides: {str(e)}")
            return []

    def _get_most_common_decision(self, similar_cases):
        """Récupère la décision la plus commune"""
        try:
            if not similar_cases:
                return {'decision': 'approve', 'percentage': 50}
            
            decisions = [case.get('decision', 'approve') for case in similar_cases]
            approve_count = decisions.count('approve')
            total_count = len(decisions)
            
            if approve_count > total_count / 2:
                return {'decision': 'approve', 'percentage': int((approve_count / total_count) * 100)}
            else:
                return {'decision': 'reject', 'percentage': int(((total_count - approve_count) / total_count) * 100)}
        except Exception as e:
            _logger.error(f"Erreur décision commune: {str(e)}")
            return {'decision': 'approve', 'percentage': 50}

    def _get_decision_factors(self, service_request):
        """Récupère les facteurs de décision"""
        try:
            return [
                {'factor': 'Conformité réglementaire', 'weight': 0.4, 'status': 'positive'},
                {'factor': 'Complétude des documents', 'weight': 0.3, 'status': 'positive'},
                {'factor': 'Éligibilité du citoyen', 'weight': 0.2, 'status': 'positive'},
                {'factor': 'Précédents similaires', 'weight': 0.1, 'status': 'neutral'}
            ]
        except Exception as e:
            _logger.error(f"Erreur facteurs décision: {str(e)}")
            return []

    def _assess_decision_risk(self, service_request):
        """Évalue le risque d'une décision"""
        try:
            return {
                'overall_risk': 'low',
                'risk_factors': [
                    {'factor': 'Risque réglementaire', 'level': 'low', 'impact': 'medium'},
                    {'factor': 'Risque de recours', 'level': 'low', 'impact': 'high'},
                    {'factor': 'Risque opérationnel', 'level': 'medium', 'impact': 'low'}
                ],
                'mitigation_strategies': [
                    'Vérification supplémentaire des documents',
                    'Consultation du superviseur si nécessaire'
                ]
            }
        except Exception as e:
            _logger.error(f"Erreur évaluation risque: {str(e)}")
            return {}

    def _get_quick_validation_actions(self, service_request):
        """Récupère les actions rapides de validation"""
        try:
            actions = [
                {
                    'id': 'quick_approve',
                    'label': 'Approbation rapide',
                    'icon': 'fa-check',
                    'color': 'success',
                    'conditions': ['Toutes les règles métier respectées']
                },
                {
                    'id': 'request_documents',
                    'label': 'Demander des documents',
                    'icon': 'fa-file',
                    'color': 'warning',
                    'conditions': ['Documents manquants identifiés']
                },
                {
                    'id': 'escalate',
                    'label': 'Escalader',
                    'icon': 'fa-arrow-up',
                    'color': 'info',
                    'conditions': ['Cas complexe nécessitant expertise']
                }
            ]
            
            return actions
        except Exception as e:
            _logger.error(f"Erreur actions rapides: {str(e)}")
            return []

    def _get_current_validation_step(self, service_request):
        """Récupère l'étape actuelle de validation"""
        try:
            # En production, récupérer depuis le workflow
            return 'primary_validation'
        except Exception as e:
            _logger.error(f"Erreur étape validation: {str(e)}")
            return 'unknown'

    def _determine_new_status_from_decision(self, service_request, decision):
        """Détermine le nouveau statut selon la décision"""
        try:
            if decision == 'approve':
                if self._is_final_validation_step(service_request):
                    return 'completed'
                else:
                    return 'in_progress'
            elif decision == 'reject':
                return 'cancelled'
            elif decision == 'request_info':
                return 'pending_info'
            
            return None
        except Exception as e:
            _logger.error(f"Erreur nouveau statut: {str(e)}")
            return None

    def _is_final_validation_step(self, service_request):
        """Vérifie si c'est la dernière étape de validation"""
        try:
            # En production, vérifier selon le workflow
            return True  # Simulation
        except Exception as e:
            _logger.error(f"Erreur vérification étape finale: {str(e)}")
            return True

    def _trigger_validation_notifications(self, service_request, validation_record):
        """Déclenche les notifications de validation"""
        try:
            # Notifier le citoyen
            self._notify_citizen_validation(service_request, validation_record)
            
            # Notifier les superviseurs si nécessaire
            if validation_record['decision'] == 'reject':
                self._notify_supervisors_rejection(service_request, validation_record)
        except Exception as e:
            _logger.error(f"Erreur notifications validation: {str(e)}")

    def _notify_citizen_validation(self, service_request, validation_record):
        """Notifie le citoyen de la validation"""
        try:
            # En production, envoyer email/SMS
            _logger.info(f"Notification citoyen validation: {validation_record}")
        except Exception as e:
            _logger.error(f"Erreur notification citoyen: {str(e)}")

    def _notify_supervisors_rejection(self, service_request, validation_record):
        """Notifie les superviseurs d'un rejet"""
        try:
            # En production, notifier la hiérarchie
            _logger.info(f"Notification superviseurs rejet: {validation_record}")
        except Exception as e:
            _logger.error(f"Erreur notification superviseurs: {str(e)}")

    def _determine_next_validation_step(self, service_request, decision):
        """Détermine la prochaine étape de validation"""
        try:
            if decision == 'approve':
                if self._is_final_validation_step(service_request):
                    return None  # Terminé
                else:
                    return 'secondary_validation'
            elif decision == 'request_info':
                return 'citizen_response'
            else:
                return None  # Rejet ou autre
        except Exception as e:
            _logger.error(f"Erreur prochaine étape: {str(e)}")
            return None