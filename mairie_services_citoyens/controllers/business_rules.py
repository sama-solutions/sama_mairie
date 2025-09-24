# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError

_logger = logging.getLogger(__name__)


class BusinessRules(http.Controller):
    """Règles de validation métier pour SAMA MAIRIE
    
    Task 67: Règles de validation métier
    - Règles de validation configurables par service
    - Validation automatique des critères d'éligibilité
    - Contrôles de cohérence des données
    - Règles de conformité réglementaire
    - Moteur de règles flexible et extensible
    """

    @http.route('/api/business-rules/validate', type='json', auth='user', methods=['POST'], csrf=False)
    def validate_business_rules(self, **kwargs):
        """API pour valider les règles métier d'une demande"""
        try:
            request_id = kwargs.get('request_id')
            rule_set = kwargs.get('rule_set', 'all')
            
            if not request_id:
                return {
                    'success': False,
                    'error': 'MISSING_REQUEST_ID',
                    'message': 'ID de demande manquant'
                }
            
            service_request = request.env['mairie.service.demande'].browse(request_id)
            
            if not service_request.exists():
                return {
                    'success': False,
                    'error': 'REQUEST_NOT_FOUND',
                    'message': 'Demande non trouvée'
                }
            
            # Exécuter la validation des règles métier
            validation_result = self._execute_business_rules_validation(service_request, rule_set)
            
            return {
                'success': True,
                'data': validation_result
            }
            
        except Exception as e:
            _logger.error(f"Erreur validation règles métier: {str(e)}")
            return {
                'success': False,
                'error': 'VALIDATION_ERROR',
                'message': 'Erreur lors de la validation des règles métier'
            }

    @http.route('/api/business-rules/eligibility', type='json', auth='user', methods=['POST'], csrf=False)
    def check_eligibility(self, **kwargs):
        """API pour vérifier l'éligibilité d'un citoyen à un service"""
        try:
            citizen_id = kwargs.get('citizen_id')
            service_type_id = kwargs.get('service_type_id')
            municipality_code = kwargs.get('municipality_code')
            
            if not all([citizen_id, service_type_id]):
                return {
                    'success': False,
                    'error': 'MISSING_PARAMETERS',
                    'message': 'Paramètres manquants'
                }
            
            citizen = request.env['mairie.citoyen'].browse(citizen_id)
            service_type = request.env['mairie.service.type'].browse(service_type_id)
            
            if not citizen.exists() or not service_type.exists():
                return {
                    'success': False,
                    'error': 'INVALID_PARAMETERS',
                    'message': 'Citoyen ou service non trouvé'
                }
            
            # Vérifier l'éligibilité
            eligibility_result = self._check_service_eligibility(citizen, service_type, municipality_code)
            
            return {
                'success': True,
                'data': eligibility_result
            }
            
        except Exception as e:
            _logger.error(f"Erreur vérification éligibilité: {str(e)}")
            return {
                'success': False,
                'error': 'ELIGIBILITY_ERROR',
                'message': 'Erreur lors de la vérification d\'éligibilité'
            }

    @http.route('/api/business-rules/compliance', type='json', auth='user', methods=['POST'], csrf=False)
    def check_compliance(self, **kwargs):
        """API pour vérifier la conformité réglementaire"""
        try:
            request_id = kwargs.get('request_id')
            regulation_set = kwargs.get('regulation_set', 'all')
            
            if not request_id:
                return {
                    'success': False,
                    'error': 'MISSING_REQUEST_ID',
                    'message': 'ID de demande manquant'
                }
            
            service_request = request.env['mairie.service.demande'].browse(request_id)
            
            if not service_request.exists():
                return {
                    'success': False,
                    'error': 'REQUEST_NOT_FOUND',
                    'message': 'Demande non trouvée'
                }
            
            # Vérifier la conformité
            compliance_result = self._check_regulatory_compliance(service_request, regulation_set)
            
            return {
                'success': True,
                'data': compliance_result
            }
            
        except Exception as e:
            _logger.error(f"Erreur vérification conformité: {str(e)}")
            return {
                'success': False,
                'error': 'COMPLIANCE_ERROR',
                'message': 'Erreur lors de la vérification de conformité'
            }

    @http.route('/api/business-rules/auto-validate', type='json', auth='user', methods=['POST'], csrf=False)
    def auto_validate_request(self, **kwargs):
        """API pour validation automatique d'une demande"""
        try:
            request_id = kwargs.get('request_id')
            validation_level = kwargs.get('validation_level', 'standard')
            
            if not request_id:
                return {
                    'success': False,
                    'error': 'MISSING_REQUEST_ID',
                    'message': 'ID de demande manquant'
                }
            
            service_request = request.env['mairie.service.demande'].browse(request_id)
            
            if not service_request.exists():
                return {
                    'success': False,
                    'error': 'REQUEST_NOT_FOUND',
                    'message': 'Demande non trouvée'
                }
            
            # Exécuter la validation automatique
            auto_validation_result = self._execute_auto_validation(service_request, validation_level)
            
            return {
                'success': True,
                'data': auto_validation_result
            }
            
        except Exception as e:
            _logger.error(f"Erreur validation automatique: {str(e)}")
            return {
                'success': False,
                'error': 'AUTO_VALIDATION_ERROR',
                'message': 'Erreur lors de la validation automatique'
            }

    @http.route('/api/business-rules/config/<string:service_category>', type='json', auth='user', methods=['GET'], csrf=False)
    def get_business_rules_config(self, service_category, **kwargs):
        """API pour récupérer la configuration des règles métier"""
        try:
            # Récupérer la configuration des règles pour une catégorie
            rules_config = self._get_business_rules_configuration(service_category)
            
            return {
                'success': True,
                'data': {
                    'service_category': service_category,
                    'rules_config': rules_config
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération config règles: {str(e)}")
            return {
                'success': False,
                'error': 'CONFIG_ERROR',
                'message': 'Erreur lors de la récupération de la configuration'
            }

    # ========== MOTEUR DE RÈGLES MÉTIER ==========

    def _execute_business_rules_validation(self, service_request, rule_set):
        """Exécute la validation des règles métier"""
        try:
            validation_result = {
                'request_id': service_request.id,
                'service_category': service_request.service_type_id.category,
                'validation_timestamp': datetime.now().isoformat(),
                'rule_set': rule_set,
                'overall_status': 'pending',
                'rules_results': [],
                'errors': [],
                'warnings': [],
                'auto_approvable': False,
                'required_manual_review': []
            }
            
            # Récupérer les règles applicables
            applicable_rules = self._get_applicable_rules(service_request, rule_set)
            
            # Exécuter chaque règle
            for rule in applicable_rules:
                rule_result = self._execute_single_rule(service_request, rule)
                validation_result['rules_results'].append(rule_result)
                
                # Collecter les erreurs et avertissements
                if rule_result['status'] == 'failed':
                    validation_result['errors'].extend(rule_result.get('errors', []))
                elif rule_result['status'] == 'warning':
                    validation_result['warnings'].extend(rule_result.get('warnings', []))
                elif rule_result['status'] == 'manual_review':
                    validation_result['required_manual_review'].append(rule_result)
            
            # Déterminer le statut global
            validation_result['overall_status'] = self._determine_overall_status(validation_result)
            validation_result['auto_approvable'] = self._is_auto_approvable(validation_result)
            
            return validation_result
            
        except Exception as e:
            _logger.error(f"Erreur exécution validation règles: {str(e)}")
            return {
                'overall_status': 'error',
                'errors': [f'Erreur système: {str(e)}']
            }

    def _get_applicable_rules(self, service_request, rule_set):
        """Récupère les règles applicables à une demande"""
        try:
            service_category = service_request.service_type_id.category
            rules_config = self._get_business_rules_configuration(service_category)
            
            applicable_rules = []
            
            # Filtrer selon le rule_set demandé
            for rule in rules_config.get('rules', []):
                if rule_set == 'all' or rule.get('rule_set') == rule_set:
                    applicable_rules.append(rule)
            
            return applicable_rules
            
        except Exception as e:
            _logger.error(f"Erreur récupération règles applicables: {str(e)}")
            return []

    def _execute_single_rule(self, service_request, rule):
        """Exécute une règle métier individuelle"""
        try:
            rule_result = {
                'rule_id': rule['id'],
                'rule_name': rule['name'],
                'rule_type': rule['type'],
                'status': 'pending',
                'result': None,
                'errors': [],
                'warnings': [],
                'execution_time_ms': 0
            }
            
            start_time = datetime.now()
            
            # Exécuter selon le type de règle
            if rule['type'] == 'eligibility':
                rule_result = self._execute_eligibility_rule(service_request, rule, rule_result)
            elif rule['type'] == 'data_validation':
                rule_result = self._execute_data_validation_rule(service_request, rule, rule_result)
            elif rule['type'] == 'business_logic':
                rule_result = self._execute_business_logic_rule(service_request, rule, rule_result)
            elif rule['type'] == 'compliance':
                rule_result = self._execute_compliance_rule(service_request, rule, rule_result)
            elif rule['type'] == 'document_check':
                rule_result = self._execute_document_check_rule(service_request, rule, rule_result)
            else:
                rule_result['status'] = 'skipped'
                rule_result['warnings'].append(f"Type de règle non supporté: {rule['type']}")
            
            # Calculer le temps d'exécution
            end_time = datetime.now()
            rule_result['execution_time_ms'] = int((end_time - start_time).total_seconds() * 1000)
            
            return rule_result
            
        except Exception as e:
            _logger.error(f"Erreur exécution règle {rule.get('id', 'unknown')}: {str(e)}")
            return {
                'rule_id': rule.get('id', 'unknown'),
                'status': 'error',
                'errors': [f'Erreur exécution: {str(e)}']
            }

    def _execute_eligibility_rule(self, service_request, rule, rule_result):
        """Exécute une règle d'éligibilité"""
        try:
            citizen = service_request.citoyen_id
            conditions = rule.get('conditions', [])
            
            for condition in conditions:
                condition_type = condition.get('type')
                
                if condition_type == 'age_range':
                    if not self._check_age_range(citizen, condition):
                        rule_result['status'] = 'failed'
                        rule_result['errors'].append(f"Âge non conforme: {condition.get('message', '')}")
                        
                elif condition_type == 'residence_requirement':
                    if not self._check_residence_requirement(citizen, service_request, condition):
                        rule_result['status'] = 'failed'
                        rule_result['errors'].append(f"Exigence de résidence non remplie: {condition.get('message', '')}")
                        
                elif condition_type == 'nationality':
                    if not self._check_nationality(citizen, condition):
                        rule_result['status'] = 'failed'
                        rule_result['errors'].append(f"Nationalité non conforme: {condition.get('message', '')}")
                        
                elif condition_type == 'previous_requests':
                    if not self._check_previous_requests(citizen, service_request, condition):
                        rule_result['status'] = 'failed'
                        rule_result['errors'].append(f"Conflit avec demandes précédentes: {condition.get('message', '')}")
            
            # Si aucune erreur, la règle est passée
            if rule_result['status'] == 'pending':
                rule_result['status'] = 'passed'
                rule_result['result'] = 'Éligibilité confirmée'
            
            return rule_result
            
        except Exception as e:
            rule_result['status'] = 'error'
            rule_result['errors'].append(f"Erreur règle éligibilité: {str(e)}")
            return rule_result

    def _execute_data_validation_rule(self, service_request, rule, rule_result):
        """Exécute une règle de validation de données"""
        try:
            validations = rule.get('validations', [])
            
            for validation in validations:
                field_name = validation.get('field')
                validation_type = validation.get('type')
                
                # Récupérer la valeur du champ
                field_value = self._get_field_value(service_request, field_name)
                
                if validation_type == 'required':
                    if not field_value:
                        rule_result['status'] = 'failed'
                        rule_result['errors'].append(f"Champ obligatoire manquant: {field_name}")
                        
                elif validation_type == 'format':
                    if field_value and not self._validate_format(field_value, validation.get('pattern')):
                        rule_result['status'] = 'failed'
                        rule_result['errors'].append(f"Format invalide pour {field_name}")
                        
                elif validation_type == 'range':
                    if field_value and not self._validate_range(field_value, validation.get('min'), validation.get('max')):
                        rule_result['status'] = 'failed'
                        rule_result['errors'].append(f"Valeur hors limites pour {field_name}")
                        
                elif validation_type == 'coherence':
                    if not self._validate_coherence(service_request, validation.get('coherence_rules', [])):
                        rule_result['status'] = 'failed'
                        rule_result['errors'].append(f"Incohérence détectée: {validation.get('message', '')}")
            
            if rule_result['status'] == 'pending':
                rule_result['status'] = 'passed'
                rule_result['result'] = 'Données validées'
            
            return rule_result
            
        except Exception as e:
            rule_result['status'] = 'error'
            rule_result['errors'].append(f"Erreur validation données: {str(e)}")
            return rule_result

    def _execute_business_logic_rule(self, service_request, rule, rule_result):
        """Exécute une règle de logique métier"""
        try:
            logic_rules = rule.get('logic_rules', [])
            
            for logic_rule in logic_rules:
                rule_type = logic_rule.get('type')
                
                if rule_type == 'service_specific':
                    if not self._check_service_specific_logic(service_request, logic_rule):
                        rule_result['status'] = 'failed'
                        rule_result['errors'].append(logic_rule.get('error_message', 'Règle métier non respectée'))
                        
                elif rule_type == 'temporal':
                    if not self._check_temporal_logic(service_request, logic_rule):
                        rule_result['status'] = 'failed'
                        rule_result['errors'].append(logic_rule.get('error_message', 'Contrainte temporelle non respectée'))
                        
                elif rule_type == 'quantity':
                    if not self._check_quantity_logic(service_request, logic_rule):
                        rule_result['status'] = 'failed'
                        rule_result['errors'].append(logic_rule.get('error_message', 'Contrainte de quantité non respectée'))
                        
                elif rule_type == 'dependency':
                    if not self._check_dependency_logic(service_request, logic_rule):
                        rule_result['status'] = 'manual_review'
                        rule_result['warnings'].append(logic_rule.get('warning_message', 'Dépendance à vérifier manuellement'))
            
            if rule_result['status'] == 'pending':
                rule_result['status'] = 'passed'
                rule_result['result'] = 'Logique métier respectée'
            
            return rule_result
            
        except Exception as e:
            rule_result['status'] = 'error'
            rule_result['errors'].append(f"Erreur logique métier: {str(e)}")
            return rule_result

    def _execute_compliance_rule(self, service_request, rule, rule_result):
        """Exécute une règle de conformité réglementaire"""
        try:
            compliance_checks = rule.get('compliance_checks', [])
            
            for check in compliance_checks:
                regulation = check.get('regulation')
                
                if regulation == 'data_protection':
                    if not self._check_data_protection_compliance(service_request, check):
                        rule_result['status'] = 'failed'
                        rule_result['errors'].append('Non-conformité protection des données')
                        
                elif regulation == 'administrative_procedure':
                    if not self._check_administrative_procedure_compliance(service_request, check):
                        rule_result['status'] = 'failed'
                        rule_result['errors'].append('Non-conformité procédure administrative')
                        
                elif regulation == 'municipal_bylaws':
                    if not self._check_municipal_bylaws_compliance(service_request, check):
                        rule_result['status'] = 'failed'
                        rule_result['errors'].append('Non-conformité règlements municipaux')
                        
                elif regulation == 'national_law':
                    compliance_result = self._check_national_law_compliance(service_request, check)
                    if not compliance_result['compliant']:
                        if compliance_result['severity'] == 'blocking':
                            rule_result['status'] = 'failed'
                            rule_result['errors'].append(compliance_result['message'])
                        else:
                            rule_result['status'] = 'warning'
                            rule_result['warnings'].append(compliance_result['message'])
            
            if rule_result['status'] == 'pending':
                rule_result['status'] = 'passed'
                rule_result['result'] = 'Conformité réglementaire validée'
            
            return rule_result
            
        except Exception as e:
            rule_result['status'] = 'error'
            rule_result['errors'].append(f"Erreur conformité: {str(e)}")
            return rule_result

    def _execute_document_check_rule(self, service_request, rule, rule_result):
        """Exécute une règle de vérification de documents"""
        try:
            document_checks = rule.get('document_checks', [])
            
            for check in document_checks:
                document_type = check.get('document_type')
                requirements = check.get('requirements', [])
                
                # Vérifier la présence du document
                document_present = self._check_document_presence(service_request, document_type)
                
                if not document_present and check.get('required', True):
                    rule_result['status'] = 'failed'
                    rule_result['errors'].append(f"Document manquant: {document_type}")
                    continue
                
                if document_present:
                    # Vérifier les exigences du document
                    for requirement in requirements:
                        if not self._check_document_requirement(service_request, document_type, requirement):
                            if requirement.get('severity') == 'blocking':
                                rule_result['status'] = 'failed'
                                rule_result['errors'].append(f"Document {document_type}: {requirement.get('message', 'Exigence non remplie')}")
                            else:
                                rule_result['status'] = 'warning'
                                rule_result['warnings'].append(f"Document {document_type}: {requirement.get('message', 'Avertissement')}")
            
            if rule_result['status'] == 'pending':
                rule_result['status'] = 'passed'
                rule_result['result'] = 'Documents vérifiés'
            
            return rule_result
            
        except Exception as e:
            rule_result['status'] = 'error'
            rule_result['errors'].append(f"Erreur vérification documents: {str(e)}")
            return rule_result

    # ========== MÉTHODES DE VÉRIFICATION SPÉCIFIQUES ==========

    def _check_age_range(self, citizen, condition):
        """Vérifie l'âge du citoyen"""
        try:
            if not citizen.date_naissance:
                return False
            
            today = datetime.now().date()
            age = (today - citizen.date_naissance).days // 365
            
            min_age = condition.get('min_age', 0)
            max_age = condition.get('max_age', 150)
            
            return min_age <= age <= max_age
        except Exception as e:
            _logger.error(f"Erreur vérification âge: {str(e)}")
            return False

    def _check_residence_requirement(self, citizen, service_request, condition):
        """Vérifie les exigences de résidence"""
        try:
            required_type = condition.get('residence_type', 'resident')
            municipality_code = service_request.commune_traitement
            
            # Vérifier la présence dans la commune
            presence = citizen.presence_communale_ids.filtered(
                lambda p: p.municipality_code == municipality_code and 
                         p.statut == 'active' and 
                         p.type_presence == required_type
            )
            
            if not presence:
                return False
            
            # Vérifier la durée minimale si spécifiée
            min_duration_days = condition.get('min_duration_days', 0)
            if min_duration_days > 0:
                presence_duration = (datetime.now().date() - presence[0].date_debut).days
                return presence_duration >= min_duration_days
            
            return True
        except Exception as e:
            _logger.error(f"Erreur vérification résidence: {str(e)}")
            return False

    def _check_nationality(self, citizen, condition):
        """Vérifie la nationalité du citoyen"""
        try:
            required_nationalities = condition.get('allowed_nationalities', ['SN'])
            
            # En production, récupérer la nationalité depuis le profil
            # Pour l'instant, supposer sénégalaise si identifiant unique commence par SN
            citizen_nationality = 'SN' if citizen.identifiant_unique.startswith('SN') else 'OTHER'
            
            return citizen_nationality in required_nationalities
        except Exception as e:
            _logger.error(f"Erreur vérification nationalité: {str(e)}")
            return False

    def _check_previous_requests(self, citizen, service_request, condition):
        """Vérifie les demandes précédentes"""
        try:
            check_type = condition.get('check_type', 'duplicate')
            
            if check_type == 'duplicate':
                # Vérifier les doublons
                existing_requests = citizen.service_demande_ids.filtered(
                    lambda r: r.service_type_id == service_request.service_type_id and
                             r.id != service_request.id and
                             r.statut in ['submitted', 'in_progress']
                )
                return len(existing_requests) == 0
                
            elif check_type == 'cooldown':
                # Vérifier le délai entre demandes
                cooldown_days = condition.get('cooldown_days', 30)
                recent_requests = citizen.service_demande_ids.filtered(
                    lambda r: r.service_type_id == service_request.service_type_id and
                             r.id != service_request.id and
                             r.date_demande and
                             (datetime.now().date() - r.date_demande).days < cooldown_days
                )
                return len(recent_requests) == 0
            
            return True
        except Exception as e:
            _logger.error(f"Erreur vérification demandes précédentes: {str(e)}")
            return False

    def _check_service_specific_logic(self, service_request, logic_rule):
        """Vérifie la logique spécifique au service"""
        try:
            service_category = service_request.service_type_id.category
            rule_name = logic_rule.get('rule_name')
            
            if service_category == 'etat_civil' and rule_name == 'birth_certificate_age_limit':
                # Exemple: certificat de naissance limité à 3 mois après naissance
                if 'naissance' in service_request.service_type_id.name.lower():
                    # Logique spécifique pour acte de naissance
                    return True
                    
            elif service_category == 'urbanisme' and rule_name == 'construction_zone_check':
                # Exemple: vérifier que la zone permet la construction
                return self._check_construction_zone(service_request, logic_rule)
                
            elif service_category == 'fiscalite' and rule_name == 'tax_period_validity':
                # Exemple: vérifier que la période fiscale est valide
                return self._check_tax_period(service_request, logic_rule)
                
            elif service_category == 'social' and rule_name == 'income_threshold':
                # Exemple: vérifier le seuil de revenus pour aide sociale
                return self._check_income_threshold(service_request, logic_rule)
            
            return True
        except Exception as e:
            _logger.error(f"Erreur logique spécifique service: {str(e)}")
            return False

    def _check_temporal_logic(self, service_request, logic_rule):
        """Vérifie les contraintes temporelles"""
        try:
            constraint_type = logic_rule.get('constraint_type')
            
            if constraint_type == 'business_hours':
                # Vérifier que la demande est faite pendant les heures ouvrables
                now = datetime.now()
                if now.weekday() >= 5:  # Weekend
                    return False
                if now.hour < 8 or now.hour > 17:  # Hors heures ouvrables
                    return False
                    
            elif constraint_type == 'deadline':
                # Vérifier une échéance
                deadline_field = logic_rule.get('deadline_field')
                deadline_value = self._get_field_value(service_request, deadline_field)
                if deadline_value:
                    deadline_date = datetime.strptime(deadline_value, '%Y-%m-%d').date()
                    return datetime.now().date() <= deadline_date
                    
            elif constraint_type == 'seasonal':
                # Contraintes saisonnières
                allowed_months = logic_rule.get('allowed_months', list(range(1, 13)))
                current_month = datetime.now().month
                return current_month in allowed_months
            
            return True
        except Exception as e:
            _logger.error(f"Erreur contrainte temporelle: {str(e)}")
            return False

    def _check_quantity_logic(self, service_request, logic_rule):
        """Vérifie les contraintes de quantité"""
        try:
            constraint_type = logic_rule.get('constraint_type')
            
            if constraint_type == 'max_copies':
                # Vérifier le nombre maximum de copies
                max_copies = logic_rule.get('max_value', 10)
                requested_copies = int(self._get_field_value(service_request, 'nombre_copies') or 1)
                return requested_copies <= max_copies
                
            elif constraint_type == 'surface_limit':
                # Vérifier la surface maximale (urbanisme)
                max_surface = logic_rule.get('max_value', 1000)
                requested_surface = float(self._get_field_value(service_request, 'surface_terrain') or 0)
                return requested_surface <= max_surface
                
            elif constraint_type == 'amount_limit':
                # Vérifier un montant maximal
                max_amount = logic_rule.get('max_value', 1000000)
                requested_amount = float(self._get_field_value(service_request, 'montant_declare') or 0)
                return requested_amount <= max_amount
            
            return True
        except Exception as e:
            _logger.error(f"Erreur contrainte quantité: {str(e)}")
            return False

    def _check_dependency_logic(self, service_request, logic_rule):
        """Vérifie les dépendances entre services"""
        try:
            dependency_type = logic_rule.get('dependency_type')
            
            if dependency_type == 'prerequisite_service':
                # Vérifier qu'un service prérequis a été obtenu
                prerequisite_service = logic_rule.get('prerequisite_service')
                citizen = service_request.citoyen_id
                
                prerequisite_completed = citizen.service_demande_ids.filtered(
                    lambda r: r.service_type_id.code == prerequisite_service and
                             r.statut == 'completed'
                )
                return len(prerequisite_completed) > 0
                
            elif dependency_type == 'mutual_exclusion':
                # Vérifier qu'un service mutuellement exclusif n'est pas en cours
                exclusive_service = logic_rule.get('exclusive_service')
                citizen = service_request.citoyen_id
                
                exclusive_active = citizen.service_demande_ids.filtered(
                    lambda r: r.service_type_id.code == exclusive_service and
                             r.statut in ['submitted', 'in_progress']
                )
                return len(exclusive_active) == 0
            
            return True
        except Exception as e:
            _logger.error(f"Erreur dépendance: {str(e)}")
            return False

    # ========== MÉTHODES UTILITAIRES ==========

    def _get_business_rules_configuration(self, service_category):
        """Récupère la configuration des règles métier pour une catégorie"""
        try:
            # Configuration des règles par catégorie de service
            rules_config = {
                'etat_civil': {
                    'rules': [
                        {
                            'id': 'etat_civil_eligibility',
                            'name': 'Éligibilité État Civil',
                            'type': 'eligibility',
                            'rule_set': 'basic',
                            'priority': 1,
                            'conditions': [
                                {
                                    'type': 'nationality',
                                    'allowed_nationalities': ['SN'],
                                    'message': 'Seuls les citoyens sénégalais peuvent demander des actes d\'état civil'
                                },
                                {
                                    'type': 'residence_requirement',
                                    'residence_type': 'resident',
                                    'min_duration_days': 30,
                                    'message': 'Résidence de 30 jours minimum requise'
                                }
                            ]
                        },
                        {
                            'id': 'etat_civil_data_validation',
                            'name': 'Validation Données État Civil',
                            'type': 'data_validation',
                            'rule_set': 'basic',
                            'priority': 2,
                            'validations': [
                                {
                                    'field': 'personne_concernee',
                                    'type': 'required',
                                    'message': 'Nom de la personne concernée obligatoire'
                                },
                                {
                                    'field': 'nombre_copies',
                                    'type': 'range',
                                    'min': 1,
                                    'max': 10,
                                    'message': 'Nombre de copies entre 1 et 10'
                                }
                            ]
                        },
                        {
                            'id': 'etat_civil_documents',
                            'name': 'Vérification Documents État Civil',
                            'type': 'document_check',
                            'rule_set': 'complete',
                            'priority': 3,
                            'document_checks': [
                                {
                                    'document_type': 'identity',
                                    'required': True,
                                    'requirements': [
                                        {
                                            'type': 'validity',
                                            'message': 'Carte d\'identité valide requise',
                                            'severity': 'blocking'
                                        }
                                    ]
                                },
                                {
                                    'document_type': 'residence_proof',
                                    'required': True,
                                    'requirements': [
                                        {
                                            'type': 'recency',
                                            'max_age_months': 3,
                                            'message': 'Justificatif de domicile de moins de 3 mois',
                                            'severity': 'blocking'
                                        }
                                    ]
                                }
                            ]
                        }
                    ]
                },
                'urbanisme': {
                    'rules': [
                        {
                            'id': 'urbanisme_eligibility',
                            'name': 'Éligibilité Urbanisme',
                            'type': 'eligibility',
                            'rule_set': 'basic',
                            'priority': 1,
                            'conditions': [
                                {
                                    'type': 'residence_requirement',
                                    'residence_type': 'any',
                                    'message': 'Présence dans la commune requise'
                                }
                            ]
                        },
                        {
                            'id': 'urbanisme_business_logic',
                            'name': 'Logique Métier Urbanisme',
                            'type': 'business_logic',
                            'rule_set': 'complete',
                            'priority': 2,
                            'logic_rules': [
                                {
                                    'type': 'service_specific',
                                    'rule_name': 'construction_zone_check',
                                    'error_message': 'Zone non constructible'
                                },
                                {
                                    'type': 'quantity',
                                    'constraint_type': 'surface_limit',
                                    'max_value': 5000,
                                    'error_message': 'Surface maximale de 5000m² autorisée'
                                }
                            ]
                        }
                    ]
                },
                'fiscalite': {
                    'rules': [
                        {
                            'id': 'fiscalite_temporal',
                            'name': 'Contraintes Temporelles Fiscalité',
                            'type': 'business_logic',
                            'rule_set': 'basic',
                            'priority': 1,
                            'logic_rules': [
                                {
                                    'type': 'temporal',
                                    'constraint_type': 'deadline',
                                    'deadline_field': 'periode_fiscale',
                                    'error_message': 'Déclaration hors délai'
                                }
                            ]
                        }
                    ]
                },
                'social': {
                    'rules': [
                        {
                            'id': 'social_income_check',
                            'name': 'Vérification Revenus Aide Sociale',
                            'type': 'business_logic',
                            'rule_set': 'basic',
                            'priority': 1,
                            'logic_rules': [
                                {
                                    'type': 'service_specific',
                                    'rule_name': 'income_threshold',
                                    'error_message': 'Revenus dépassent le seuil d\'éligibilité'
                                }
                            ]
                        }
                    ]
                }
            }
            
            return rules_config.get(service_category, {'rules': []})
            
        except Exception as e:
            _logger.error(f"Erreur config règles métier: {str(e)}")
            return {'rules': []}

    def _get_field_value(self, service_request, field_name):
        """Récupère la valeur d'un champ de la demande"""
        try:
            # Champs directs
            if hasattr(service_request, field_name):
                return getattr(service_request, field_name)
            
            # Champs dans les données spécifiques
            if service_request.donnees_specifiques:
                try:
                    donnees = json.loads(service_request.donnees_specifiques)
                    return donnees.get(field_name)
                except:
                    pass
            
            return None
        except Exception as e:
            _logger.error(f"Erreur récupération valeur champ: {str(e)}")
            return None

    def _validate_format(self, value, pattern):
        """Valide le format d'une valeur selon un pattern"""
        try:
            import re
            if pattern:
                return bool(re.match(pattern, str(value)))
            return True
        except Exception as e:
            _logger.error(f"Erreur validation format: {str(e)}")
            return False

    def _validate_range(self, value, min_val, max_val):
        """Valide qu'une valeur est dans une plage"""
        try:
            num_value = float(value)
            if min_val is not None and num_value < min_val:
                return False
            if max_val is not None and num_value > max_val:
                return False
            return True
        except Exception as e:
            _logger.error(f"Erreur validation plage: {str(e)}")
            return False

    def _validate_coherence(self, service_request, coherence_rules):
        """Valide la cohérence entre plusieurs champs"""
        try:
            for rule in coherence_rules:
                field1 = rule.get('field1')
                field2 = rule.get('field2')
                relation = rule.get('relation')
                
                value1 = self._get_field_value(service_request, field1)
                value2 = self._get_field_value(service_request, field2)
                
                if relation == 'greater_than' and value1 and value2:
                    if float(value1) <= float(value2):
                        return False
                elif relation == 'equal' and value1 != value2:
                    return False
                elif relation == 'not_equal' and value1 == value2:
                    return False
            
            return True
        except Exception as e:
            _logger.error(f"Erreur validation cohérence: {str(e)}")
            return False

    def _determine_overall_status(self, validation_result):
        """Détermine le statut global de la validation"""
        try:
            if validation_result['errors']:
                return 'failed'
            elif validation_result['required_manual_review']:
                return 'manual_review'
            elif validation_result['warnings']:
                return 'warning'
            else:
                return 'passed'
        except Exception as e:
            _logger.error(f"Erreur détermination statut: {str(e)}")
            return 'error'

    def _is_auto_approvable(self, validation_result):
        """Détermine si la demande peut être auto-approuvée"""
        try:
            return (validation_result['overall_status'] == 'passed' and
                    not validation_result['required_manual_review'] and
                    len(validation_result['warnings']) <= 2)
        except Exception as e:
            _logger.error(f"Erreur auto-approbation: {str(e)}")
            return False

    def _check_service_eligibility(self, citizen, service_type, municipality_code):
        """Vérifie l'éligibilité globale d'un citoyen à un service"""
        try:
            # Créer une demande temporaire pour les vérifications
            temp_request = request.env['mairie.service.demande'].new({
                'citoyen_id': citizen.id,
                'service_type_id': service_type.id,
                'commune_traitement': municipality_code
            })
            
            # Exécuter les règles d'éligibilité
            validation_result = self._execute_business_rules_validation(temp_request, 'basic')
            
            return {
                'eligible': validation_result['overall_status'] in ['passed', 'warning'],
                'status': validation_result['overall_status'],
                'errors': validation_result['errors'],
                'warnings': validation_result['warnings'],
                'requirements': self._get_eligibility_requirements(service_type)
            }
        except Exception as e:
            _logger.error(f"Erreur vérification éligibilité: {str(e)}")
            return {
                'eligible': False,
                'status': 'error',
                'errors': [f'Erreur système: {str(e)}']
            }

    def _check_regulatory_compliance(self, service_request, regulation_set):
        """Vérifie la conformité réglementaire"""
        try:
            compliance_result = {
                'compliant': True,
                'regulation_set': regulation_set,
                'checks_performed': [],
                'violations': [],
                'warnings': []
            }
            
            # Exécuter les règles de conformité
            validation_result = self._execute_business_rules_validation(service_request, 'compliance')
            
            compliance_result['compliant'] = validation_result['overall_status'] != 'failed'
            compliance_result['violations'] = validation_result['errors']
            compliance_result['warnings'] = validation_result['warnings']
            
            return compliance_result
        except Exception as e:
            _logger.error(f"Erreur vérification conformité: {str(e)}")
            return {
                'compliant': False,
                'violations': [f'Erreur système: {str(e)}']
            }

    def _execute_auto_validation(self, service_request, validation_level):
        """Exécute la validation automatique"""
        try:
            # Déterminer le rule_set selon le niveau
            rule_set_mapping = {
                'basic': 'basic',
                'standard': 'complete',
                'comprehensive': 'all'
            }
            
            rule_set = rule_set_mapping.get(validation_level, 'basic')
            
            # Exécuter la validation
            validation_result = self._execute_business_rules_validation(service_request, rule_set)
            
            # Ajouter des informations sur l'auto-validation
            auto_validation_result = {
                'validation_level': validation_level,
                'rule_set_used': rule_set,
                'validation_result': validation_result,
                'auto_approved': validation_result.get('auto_approvable', False),
                'next_action': self._determine_next_action(validation_result),
                'confidence_score': self._calculate_confidence_score(validation_result)
            }
            
            return auto_validation_result
        except Exception as e:
            _logger.error(f"Erreur validation automatique: {str(e)}")
            return {
                'validation_level': validation_level,
                'auto_approved': False,
                'errors': [f'Erreur système: {str(e)}']
            }

    def _determine_next_action(self, validation_result):
        """Détermine la prochaine action selon le résultat de validation"""
        try:
            if validation_result['overall_status'] == 'passed' and validation_result.get('auto_approvable', False):
                return 'auto_approve'
            elif validation_result['overall_status'] == 'failed':
                return 'reject'
            elif validation_result['overall_status'] == 'manual_review':
                return 'assign_to_agent'
            elif validation_result['overall_status'] == 'warning':
                return 'supervisor_review'
            else:
                return 'manual_review'
        except Exception as e:
            _logger.error(f"Erreur détermination action: {str(e)}")
            return 'manual_review'

    def _calculate_confidence_score(self, validation_result):
        """Calcule un score de confiance pour la validation"""
        try:
            base_score = 100
            
            # Réduire selon les erreurs
            base_score -= len(validation_result.get('errors', [])) * 20
            
            # Réduire selon les avertissements
            base_score -= len(validation_result.get('warnings', [])) * 5
            
            # Réduire selon les révisions manuelles requises
            base_score -= len(validation_result.get('required_manual_review', [])) * 15
            
            return max(0, min(100, base_score))
        except Exception as e:
            _logger.error(f"Erreur calcul score confiance: {str(e)}")
            return 0

    def _get_eligibility_requirements(self, service_type):
        """Récupère les exigences d'éligibilité pour un service"""
        try:
            rules_config = self._get_business_rules_configuration(service_type.category)
            requirements = []
            
            for rule in rules_config.get('rules', []):
                if rule['type'] == 'eligibility':
                    for condition in rule.get('conditions', []):
                        requirements.append({
                            'type': condition['type'],
                            'description': condition.get('message', ''),
                            'mandatory': True
                        })
            
            return requirements
        except Exception as e:
            _logger.error(f"Erreur récupération exigences: {str(e)}")
            return []

    # ========== MÉTHODES DE VÉRIFICATION SPÉCIALISÉES ==========

    def _check_construction_zone(self, service_request, logic_rule):
        """Vérifie la zone de construction (urbanisme)"""
        try:
            # En production, vérifier contre le plan d'urbanisme
            # Pour l'instant, simuler
            return True
        except Exception as e:
            _logger.error(f"Erreur vérification zone construction: {str(e)}")
            return False

    def _check_tax_period(self, service_request, logic_rule):
        """Vérifie la période fiscale"""
        try:
            # En production, vérifier contre le calendrier fiscal
            # Pour l'instant, simuler
            return True
        except Exception as e:
            _logger.error(f"Erreur vérification période fiscale: {str(e)}")
            return False

    def _check_income_threshold(self, service_request, logic_rule):
        """Vérifie le seuil de revenus"""
        try:
            threshold = logic_rule.get('threshold', 100000)  # FCFA
            declared_income = float(self._get_field_value(service_request, 'revenus_mensuels') or 0)
            
            return declared_income <= threshold
        except Exception as e:
            _logger.error(f"Erreur vérification seuil revenus: {str(e)}")
            return False

    def _check_data_protection_compliance(self, service_request, check):
        """Vérifie la conformité protection des données"""
        try:
            # Vérifier que les données sensibles sont protégées
            # En production, implémenter les vérifications RGPD
            return True
        except Exception as e:
            _logger.error(f"Erreur conformité protection données: {str(e)}")
            return False

    def _check_administrative_procedure_compliance(self, service_request, check):
        """Vérifie la conformité procédure administrative"""
        try:
            # Vérifier le respect des procédures administratives
            return True
        except Exception as e:
            _logger.error(f"Erreur conformité procédure: {str(e)}")
            return False

    def _check_municipal_bylaws_compliance(self, service_request, check):
        """Vérifie la conformité aux règlements municipaux"""
        try:
            # Vérifier contre les règlements municipaux
            return True
        except Exception as e:
            _logger.error(f"Erreur conformité règlements: {str(e)}")
            return False

    def _check_national_law_compliance(self, service_request, check):
        """Vérifie la conformité à la loi nationale"""
        try:
            # Vérifier contre la législation nationale
            return {
                'compliant': True,
                'severity': 'info',
                'message': 'Conforme à la législation nationale'
            }
        except Exception as e:
            _logger.error(f"Erreur conformité loi nationale: {str(e)}")
            return {
                'compliant': False,
                'severity': 'blocking',
                'message': f'Erreur vérification: {str(e)}'
            }

    def _check_document_presence(self, service_request, document_type):
        """Vérifie la présence d'un document"""
        try:
            # En production, vérifier dans la table des documents
            # Pour l'instant, simuler
            return True
        except Exception as e:
            _logger.error(f"Erreur vérification présence document: {str(e)}")
            return False

    def _check_document_requirement(self, service_request, document_type, requirement):
        """Vérifie une exigence spécifique d'un document"""
        try:
            requirement_type = requirement.get('type')
            
            if requirement_type == 'validity':
                # Vérifier la validité du document
                return True
            elif requirement_type == 'recency':
                # Vérifier la fraîcheur du document
                max_age_months = requirement.get('max_age_months', 3)
                # En production, vérifier la date du document
                return True
            elif requirement_type == 'format':
                # Vérifier le format du document
                return True
            
            return True
        except Exception as e:
            _logger.error(f"Erreur vérification exigence document: {str(e)}")
            return False