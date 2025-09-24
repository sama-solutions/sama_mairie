# -*- coding: utf-8 -*-

import json
import hashlib
from datetime import datetime, timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging

_logger = logging.getLogger(__name__)


class ConflictResolutionService(models.TransientModel):
    """Service de gestion et résolution des conflits de réplication
    
    Task 37: Gestion des conflits
    - Détection automatique des conflits de données
    - Résolution automatique et manuelle des conflits
    - Stratégies de résolution configurables
    - Audit et traçabilité des résolutions
    - Interface de gestion des conflits
    """
    
    _name = 'conflict.resolution.service'
    _description = 'Service de Résolution des Conflits'
    
    def __init__(self, pool, cr):
        super().__init__(pool, cr)
        
        # Types de conflits supportés
        self.conflict_types = {
            'data_mismatch': {
                'name': 'Données Différentes',
                'description': 'Les données diffèrent entre source et cible',
                'auto_resolvable': True,
                'priority': 'medium'
            },
            'version_conflict': {
                'name': 'Conflit de Version',
                'description': 'Versions différentes du même enregistrement',
                'auto_resolvable': True,
                'priority': 'high'
            },
            'duplicate_key': {
                'name': 'Clé Dupliquée',
                'description': 'Identifiant unique déjà existant',
                'auto_resolvable': False,
                'priority': 'critical'
            },
            'referential_integrity': {
                'name': 'Intégrité Référentielle',
                'description': 'Violation des contraintes référentielles',
                'auto_resolvable': False,
                'priority': 'high'
            },
            'business_rule_violation': {
                'name': 'Violation Règle Métier',
                'description': 'Violation des règles métier',
                'auto_resolvable': False,
                'priority': 'high'
            },
            'schema_incompatibility': {
                'name': 'Incompatibilité Schéma',
                'description': 'Schémas de données incompatibles',
                'auto_resolvable': False,
                'priority': 'critical'
            }
        }
        
        # Stratégies de résolution automatique
        self.auto_resolution_strategies = {
            'latest_timestamp': self._resolve_by_latest_timestamp,
            'source_priority': self._resolve_by_source_priority,
            'target_priority': self._resolve_by_target_priority,
            'field_merge': self._resolve_by_field_merge,
            'custom_rules': self._resolve_by_custom_rules,
            'user_preference': self._resolve_by_user_preference
        }
        
        # Configuration des stratégies par type de conflit
        self.conflict_strategy_mapping = {
            'data_mismatch': 'latest_timestamp',
            'version_conflict': 'latest_timestamp',
            'duplicate_key': 'manual',  # Toujours manuel
            'referential_integrity': 'manual',  # Toujours manuel
            'business_rule_violation': 'custom_rules',
            'schema_incompatibility': 'manual'  # Toujours manuel
        }
        
        # Métriques de résolution de conflits
        self.conflict_metrics = {
            'total_conflicts': 0,
            'auto_resolved': 0,
            'manual_resolved': 0,
            'pending_resolution': 0,
            'resolution_success_rate': 0.0,
            'avg_resolution_time_minutes': 0.0
        }

    # ========== DÉTECTION DE CONFLITS ==========

    @api.model
    def detect_conflicts(self, source_data, target_data, data_type):
        """Détecte les conflits entre données source et cible
        
        Args:
            source_data (dict): Données de la source
            target_data (dict): Données de la cible
            data_type (str): Type de données
            
        Returns:
            list: Liste des conflits détectés
        """
        conflicts = []
        
        try:
            # Vérifier les conflits de données
            data_conflicts = self._detect_data_conflicts(source_data, target_data)
            conflicts.extend(data_conflicts)
            
            # Vérifier les conflits de version
            version_conflicts = self._detect_version_conflicts(source_data, target_data)
            conflicts.extend(version_conflicts)
            
            # Vérifier les conflits de clés dupliquées
            duplicate_conflicts = self._detect_duplicate_key_conflicts(source_data, target_data)
            conflicts.extend(duplicate_conflicts)
            
            # Vérifier l'intégrité référentielle
            integrity_conflicts = self._detect_referential_integrity_conflicts(source_data, target_data, data_type)
            conflicts.extend(integrity_conflicts)
            
            # Vérifier les règles métier
            business_conflicts = self._detect_business_rule_conflicts(source_data, target_data, data_type)
            conflicts.extend(business_conflicts)
            
            # Vérifier la compatibilité des schémas
            schema_conflicts = self._detect_schema_conflicts(source_data, target_data)
            conflicts.extend(schema_conflicts)
            
            # Enrichir les conflits avec des métadonnées
            for conflict in conflicts:
                conflict.update({
                    'detection_time': datetime.now().isoformat(),
                    'data_type': data_type,
                    'conflict_id': self._generate_conflict_id(conflict),
                    'auto_resolvable': self.conflict_types[conflict['type']]['auto_resolvable'],
                    'priority': self.conflict_types[conflict['type']]['priority']
                })
            
            return conflicts
            
        except Exception as e:
            _logger.error(f"Erreur lors de la détection de conflits: {str(e)}")
            return []

    def _detect_data_conflicts(self, source_data, target_data):
        """Détecte les conflits de données"""
        conflicts = []
        
        # Comparer les champs communs
        common_fields = set(source_data.keys()) & set(target_data.keys())
        
        for field in common_fields:
            source_value = source_data.get(field)
            target_value = target_data.get(field)
            
            # Ignorer les champs système
            if field in ['id', 'create_date', 'write_date', 'create_uid', 'write_uid']:
                continue
            
            # Comparer les valeurs
            if source_value != target_value:
                conflicts.append({
                    'type': 'data_mismatch',
                    'field': field,
                    'source_value': source_value,
                    'target_value': target_value,
                    'description': f'Valeurs différentes pour le champ {field}'
                })
        
        return conflicts

    def _detect_version_conflicts(self, source_data, target_data):
        """Détecte les conflits de version"""
        conflicts = []
        
        source_version = source_data.get('write_date') or source_data.get('last_modified')
        target_version = target_data.get('write_date') or target_data.get('last_modified')
        
        if source_version and target_version:
            try:
                # Convertir en datetime si nécessaire
                if isinstance(source_version, str):
                    source_dt = datetime.fromisoformat(source_version.replace('Z', '+00:00'))
                else:
                    source_dt = source_version
                
                if isinstance(target_version, str):
                    target_dt = datetime.fromisoformat(target_version.replace('Z', '+00:00'))
                else:
                    target_dt = target_version
                
                # Vérifier si les versions sont en conflit (modifiées simultanément)
                time_diff = abs((source_dt - target_dt).total_seconds())
                
                if time_diff < 60:  # Modifiées dans la même minute
                    conflicts.append({
                        'type': 'version_conflict',
                        'source_version': source_version,
                        'target_version': target_version,
                        'time_difference_seconds': time_diff,
                        'description': 'Modifications simultanées détectées'
                    })
                    
            except Exception as e:
                _logger.warning(f"Erreur lors de la comparaison des versions: {str(e)}")
        
        return conflicts

    def _detect_duplicate_key_conflicts(self, source_data, target_data):
        """Détecte les conflits de clés dupliquées"""
        conflicts = []
        
        # Vérifier les identifiants uniques
        unique_fields = ['identifiant_unique', 'email', 'numero_cni']
        
        for field in unique_fields:
            if field in source_data and field in target_data:
                source_value = source_data[field]
                target_value = target_data[field]
                
                if source_value and target_value and source_value == target_value:
                    # Même valeur pour un champ unique - potentiel doublon
                    if source_data.get('id') != target_data.get('id'):
                        conflicts.append({
                            'type': 'duplicate_key',
                            'field': field,
                            'duplicate_value': source_value,
                            'description': f'Valeur dupliquée pour le champ unique {field}'
                        })
        
        return conflicts

    def _detect_referential_integrity_conflicts(self, source_data, target_data, data_type):
        """Détecte les conflits d'intégrité référentielle"""
        conflicts = []
        
        try:
            # Définir les relations selon le type de données
            relations = self._get_referential_relations(data_type)
            
            for relation in relations:
                field_name = relation['field']
                target_model = relation['model']
                
                # Vérifier la source
                if field_name in source_data:
                    source_ref_id = source_data[field_name]
                    if source_ref_id and not self._reference_exists(target_model, source_ref_id):
                        conflicts.append({
                            'type': 'referential_integrity',
                            'field': field_name,
                            'reference_id': source_ref_id,
                            'target_model': target_model,
                            'description': f'Référence inexistante dans {target_model}'
                        })
                
                # Vérifier la cible
                if field_name in target_data:
                    target_ref_id = target_data[field_name]
                    if target_ref_id and not self._reference_exists(target_model, target_ref_id):
                        conflicts.append({
                            'type': 'referential_integrity',
                            'field': field_name,
                            'reference_id': target_ref_id,
                            'target_model': target_model,
                            'description': f'Référence inexistante dans {target_model}'
                        })
        
        except Exception as e:
            _logger.warning(f"Erreur lors de la vérification de l'intégrité référentielle: {str(e)}")
        
        return conflicts

    def _detect_business_rule_conflicts(self, source_data, target_data, data_type):
        """Détecte les conflits de règles métier"""
        conflicts = []
        
        try:
            # Obtenir les règles métier pour ce type de données
            business_rules = self._get_business_rules(data_type)
            
            for rule in business_rules:
                # Vérifier la règle sur les données source
                source_violation = self._check_business_rule(rule, source_data)
                if source_violation:
                    conflicts.append({
                        'type': 'business_rule_violation',
                        'rule_name': rule['name'],
                        'rule_description': rule['description'],
                        'violation_details': source_violation,
                        'data_source': 'source',
                        'description': f'Violation de la règle métier: {rule["name"]}'
                    })
                
                # Vérifier la règle sur les données cible
                target_violation = self._check_business_rule(rule, target_data)
                if target_violation:
                    conflicts.append({
                        'type': 'business_rule_violation',
                        'rule_name': rule['name'],
                        'rule_description': rule['description'],
                        'violation_details': target_violation,
                        'data_source': 'target',
                        'description': f'Violation de la règle métier: {rule["name"]}'
                    })
        
        except Exception as e:
            _logger.warning(f"Erreur lors de la vérification des règles métier: {str(e)}")
        
        return conflicts

    def _detect_schema_conflicts(self, source_data, target_data):
        """Détecte les conflits de schéma"""
        conflicts = []
        
        # Vérifier les champs manquants
        source_fields = set(source_data.keys())
        target_fields = set(target_data.keys())
        
        missing_in_target = source_fields - target_fields
        missing_in_source = target_fields - source_fields
        
        if missing_in_target:
            conflicts.append({
                'type': 'schema_incompatibility',
                'missing_fields': list(missing_in_target),
                'location': 'target',
                'description': f'Champs manquants dans la cible: {", ".join(missing_in_target)}'
            })
        
        if missing_in_source:
            conflicts.append({
                'type': 'schema_incompatibility',
                'missing_fields': list(missing_in_source),
                'location': 'source',
                'description': f'Champs manquants dans la source: {", ".join(missing_in_source)}'
            })
        
        return conflicts

    # ========== RÉSOLUTION AUTOMATIQUE ==========

    @api.model
    def resolve_conflicts_automatically(self, conflicts):
        """Résout automatiquement les conflits possibles
        
        Args:
            conflicts (list): Liste des conflits à résoudre
            
        Returns:
            dict: Résultats de la résolution automatique
        """
        auto_resolved = []
        manual_required = []
        resolution_errors = []
        
        for conflict in conflicts:
            try:
                if conflict.get('auto_resolvable', False):
                    # Obtenir la stratégie de résolution
                    strategy = self.conflict_strategy_mapping.get(conflict['type'], 'manual')
                    
                    if strategy != 'manual' and strategy in self.auto_resolution_strategies:
                        # Tenter la résolution automatique
                        resolution_result = self.auto_resolution_strategies[strategy](conflict)
                        
                        if resolution_result['success']:
                            conflict['resolution'] = resolution_result
                            conflict['resolved_automatically'] = True
                            conflict['resolution_time'] = datetime.now().isoformat()
                            auto_resolved.append(conflict)
                        else:
                            conflict['resolution_error'] = resolution_result.get('error')
                            manual_required.append(conflict)
                    else:
                        manual_required.append(conflict)
                else:
                    manual_required.append(conflict)
                    
            except Exception as e:
                error_msg = f"Erreur lors de la résolution automatique: {str(e)}"
                conflict['resolution_error'] = error_msg
                resolution_errors.append(conflict)
                _logger.error(f"Erreur résolution conflit {conflict.get('conflict_id')}: {error_msg}")
        
        # Mettre à jour les métriques
        self._update_conflict_metrics(auto_resolved, manual_required, resolution_errors)
        
        return {
            'auto_resolved': auto_resolved,
            'manual_required': manual_required,
            'resolution_errors': resolution_errors,
            'total_conflicts': len(conflicts),
            'auto_resolution_rate': len(auto_resolved) / len(conflicts) if conflicts else 0
        }

    def _resolve_by_latest_timestamp(self, conflict):
        """Résolution par timestamp le plus récent"""
        try:
            source_time = conflict.get('source_version')
            target_time = conflict.get('target_version')
            
            if source_time and target_time:
                # Convertir en datetime pour comparaison
                if isinstance(source_time, str):
                    source_dt = datetime.fromisoformat(source_time.replace('Z', '+00:00'))
                else:
                    source_dt = source_time
                
                if isinstance(target_time, str):
                    target_dt = datetime.fromisoformat(target_time.replace('Z', '+00:00'))
                else:
                    target_dt = target_time
                
                if source_dt > target_dt:
                    winner = 'source'
                    winning_value = conflict.get('source_value')
                else:
                    winner = 'target'
                    winning_value = conflict.get('target_value')
                
                return {
                    'success': True,
                    'strategy': 'latest_timestamp',
                    'winner': winner,
                    'winning_value': winning_value,
                    'reason': f'Version {winner} plus récente'
                }
            else:
                # Pas de timestamp, utiliser la source par défaut
                return {
                    'success': True,
                    'strategy': 'latest_timestamp',
                    'winner': 'source',
                    'winning_value': conflict.get('source_value'),
                    'reason': 'Pas de timestamp, source par défaut'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _resolve_by_source_priority(self, conflict):
        """Résolution en donnant priorité à la source"""
        return {
            'success': True,
            'strategy': 'source_priority',
            'winner': 'source',
            'winning_value': conflict.get('source_value'),
            'reason': 'Priorité donnée à la source'
        }

    def _resolve_by_target_priority(self, conflict):
        """Résolution en donnant priorité à la cible"""
        return {
            'success': True,
            'strategy': 'target_priority',
            'winner': 'target',
            'winning_value': conflict.get('target_value'),
            'reason': 'Priorité donnée à la cible'
        }

    def _resolve_by_field_merge(self, conflict):
        """Résolution par fusion des champs"""
        try:
            source_value = conflict.get('source_value')
            target_value = conflict.get('target_value')
            
            # Stratégie de fusion selon le type de données
            if isinstance(source_value, str) and isinstance(target_value, str):
                # Pour les chaînes, prendre la plus longue
                if len(source_value) >= len(target_value):
                    merged_value = source_value
                    winner = 'source'
                else:
                    merged_value = target_value
                    winner = 'target'
            elif isinstance(source_value, (int, float)) and isinstance(target_value, (int, float)):
                # Pour les nombres, prendre le plus grand
                if source_value >= target_value:
                    merged_value = source_value
                    winner = 'source'
                else:
                    merged_value = target_value
                    winner = 'target'
            elif isinstance(source_value, list) and isinstance(target_value, list):
                # Pour les listes, fusionner et dédupliquer
                merged_value = list(set(source_value + target_value))
                winner = 'merged'
            else:
                # Type non supporté pour la fusion, prendre la source
                merged_value = source_value
                winner = 'source'
            
            return {
                'success': True,
                'strategy': 'field_merge',
                'winner': winner,
                'winning_value': merged_value,
                'reason': f'Fusion de champs: {winner}'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _resolve_by_custom_rules(self, conflict):
        """Résolution par règles personnalisées"""
        try:
            # Obtenir les règles personnalisées pour ce type de conflit
            custom_rules = self._get_custom_resolution_rules(conflict['type'])
            
            for rule in custom_rules:
                if self._rule_applies(rule, conflict):
                    return self._apply_custom_rule(rule, conflict)
            
            # Aucune règle personnalisée applicable, utiliser la stratégie par défaut
            return self._resolve_by_latest_timestamp(conflict)
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _resolve_by_user_preference(self, conflict):
        """Résolution selon les préférences utilisateur"""
        try:
            # Obtenir les préférences utilisateur pour ce type de conflit
            user_preferences = self._get_user_preferences(conflict['type'])
            
            if user_preferences:
                preferred_strategy = user_preferences.get('strategy', 'latest_timestamp')
                
                if preferred_strategy in self.auto_resolution_strategies:
                    return self.auto_resolution_strategies[preferred_strategy](conflict)
            
            # Pas de préférence, utiliser la stratégie par défaut
            return self._resolve_by_latest_timestamp(conflict)
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    # ========== RÉSOLUTION MANUELLE ==========

    @api.model
    def create_manual_resolution_task(self, conflict):
        """Crée une tâche de résolution manuelle
        
        Args:
            conflict (dict): Conflit nécessitant une résolution manuelle
            
        Returns:
            dict: Tâche de résolution créée
        """
        try:
            task_data = {
                'name': f"Résolution conflit: {conflict.get('description', 'Conflit de données')}",
                'conflict_id': conflict['conflict_id'],
                'conflict_type': conflict['type'],
                'priority': conflict.get('priority', 'medium'),
                'source_data': json.dumps(conflict.get('source_data', {})),
                'target_data': json.dumps(conflict.get('target_data', {})),
                'conflict_details': json.dumps(conflict),
                'status': 'pending',
                'created_date': datetime.now(),
                'assigned_to': self._get_conflict_resolver(conflict['type'])
            }
            
            # Créer la tâche dans le modèle approprié
            task = self.env['conflict.resolution.task'].create(task_data)
            
            # Envoyer une notification
            self._send_conflict_notification(task)
            
            return {
                'success': True,
                'task_id': task.id,
                'task_name': task.name,
                'assigned_to': task.assigned_to.name if task.assigned_to else None
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    @api.model
    def resolve_manual_conflict(self, task_id, resolution_data):
        """Résout manuellement un conflit
        
        Args:
            task_id (int): ID de la tâche de résolution
            resolution_data (dict): Données de résolution
            
        Returns:
            dict: Résultat de la résolution
        """
        try:
            task = self.env['conflict.resolution.task'].browse(task_id)
            
            if not task.exists():
                return {
                    'success': False,
                    'error': f'Task {task_id} not found'
                }
            
            if task.status != 'pending':
                return {
                    'success': False,
                    'error': f'Task {task_id} is not pending (status: {task.status})'
                }
            
            # Valider les données de résolution
            validation_result = self._validate_resolution_data(task, resolution_data)
            if not validation_result['valid']:
                return {
                    'success': False,
                    'error': validation_result['error']
                }
            
            # Appliquer la résolution
            application_result = self._apply_manual_resolution(task, resolution_data)
            
            if application_result['success']:
                # Mettre à jour la tâche
                task.write({
                    'status': 'resolved',
                    'resolution_data': json.dumps(resolution_data),
                    'resolved_date': datetime.now(),
                    'resolved_by': self.env.user.id
                })
                
                # Mettre à jour les métriques
                self.conflict_metrics['manual_resolved'] += 1
                
                return {
                    'success': True,
                    'task_id': task_id,
                    'resolution_applied': application_result['resolution_applied']
                }
            else:
                return {
                    'success': False,
                    'error': application_result['error']
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    # ========== MÉTHODES UTILITAIRES ==========

    def _generate_conflict_id(self, conflict):
        """Génère un ID unique pour un conflit"""
        conflict_string = f"{conflict['type']}_{conflict.get('field', 'unknown')}_{datetime.now().isoformat()}"
        return hashlib.md5(conflict_string.encode()).hexdigest()[:16]

    def _get_referential_relations(self, data_type):
        """Retourne les relations référentielles pour un type de données"""
        relations_map = {
            'mairie.citoyen': [],
            'mairie.service.demande': [
                {'field': 'citoyen_id', 'model': 'mairie.citoyen'},
                {'field': 'service_type_id', 'model': 'mairie.service.type'}
            ],
            'mairie.presence.communale': [
                {'field': 'citoyen_id', 'model': 'mairie.citoyen'}
            ]
        }
        
        return relations_map.get(data_type, [])

    def _reference_exists(self, model_name, ref_id):
        """Vérifie si une référence existe"""
        try:
            if not ref_id:
                return True  # Référence vide est valide
            
            model = self.env[model_name]
            record = model.browse(ref_id)
            return record.exists()
            
        except Exception:
            return False

    def _get_business_rules(self, data_type):
        """Retourne les règles métier pour un type de données"""
        rules_map = {
            'mairie.citoyen': [
                {
                    'name': 'identifiant_unique_format',
                    'description': 'Format de l\'identifiant unique',
                    'rule': lambda data: self._check_identifiant_format(data.get('identifiant_unique'))
                }
            ],
            'mairie.service.demande': [
                {
                    'name': 'max_demandes_actives',
                    'description': 'Maximum 5 demandes actives par citoyen',
                    'rule': lambda data: self._check_max_active_requests(data.get('citoyen_id'))
                }
            ]
        }
        
        return rules_map.get(data_type, [])

    def _check_business_rule(self, rule, data):
        """Vérifie une règle métier"""
        try:
            if rule['rule'](data):
                return None  # Règle respectée
            else:
                return f"Violation de la règle: {rule['description']}"
        except Exception as e:
            return f"Erreur lors de la vérification: {str(e)}"

    def _check_identifiant_format(self, identifiant):
        """Vérifie le format de l'identifiant unique"""
        if not identifiant:
            return False
        
        import re
        pattern = r'^SN[0-9]{3}[A-Z]{3}[0-9]{4}$'
        return bool(re.match(pattern, identifiant))

    def _check_max_active_requests(self, citoyen_id):
        """Vérifie le nombre maximum de demandes actives"""
        if not citoyen_id:
            return True
        
        try:
            active_count = self.env['mairie.service.demande'].search_count([
                ('citoyen_id', '=', citoyen_id),
                ('status', 'in', ['draft', 'submitted', 'in_progress'])
            ])
            
            return active_count <= 5
            
        except Exception:
            return True  # En cas d'erreur, considérer comme valide

    def _update_conflict_metrics(self, auto_resolved, manual_required, resolution_errors):
        """Met à jour les métriques de résolution de conflits"""
        total_conflicts = len(auto_resolved) + len(manual_required) + len(resolution_errors)
        
        self.conflict_metrics['total_conflicts'] += total_conflicts
        self.conflict_metrics['auto_resolved'] += len(auto_resolved)
        self.conflict_metrics['pending_resolution'] += len(manual_required)
        
        # Calculer le taux de succès
        if self.conflict_metrics['total_conflicts'] > 0:
            resolved_count = self.conflict_metrics['auto_resolved'] + self.conflict_metrics['manual_resolved']
            self.conflict_metrics['resolution_success_rate'] = resolved_count / self.conflict_metrics['total_conflicts']

    def _get_custom_resolution_rules(self, conflict_type):
        """Retourne les règles personnalisées pour un type de conflit"""
        # Simulation - à adapter selon la configuration
        return []

    def _rule_applies(self, rule, conflict):
        """Vérifie si une règle s'applique à un conflit"""
        # Simulation - à adapter selon la logique des règles
        return False

    def _apply_custom_rule(self, rule, conflict):
        """Applique une règle personnalisée"""
        # Simulation - à adapter selon la logique des règles
        return {
            'success': True,
            'strategy': 'custom_rule',
            'winner': 'source',
            'winning_value': conflict.get('source_value'),
            'reason': f'Règle personnalisée: {rule.get("name")}'
        }

    def _get_user_preferences(self, conflict_type):
        """Retourne les préférences utilisateur pour un type de conflit"""
        # Simulation - à adapter selon le stockage des préférences
        return {
            'strategy': 'latest_timestamp'
        }

    def _get_conflict_resolver(self, conflict_type):
        """Retourne l'utilisateur assigné pour résoudre un type de conflit"""
        # Simulation - à adapter selon la configuration des assignations
        return self.env.user

    def _send_conflict_notification(self, task):
        """Envoie une notification pour un conflit nécessitant une résolution manuelle"""
        try:
            # Créer une notification dans Odoo
            self.env['mail.message'].create({
                'subject': f'Conflit de réplication nécessitant une résolution manuelle',
                'body': f'Un conflit de type {task.conflict_type} nécessite votre attention. Tâche: {task.name}',
                'model': 'conflict.resolution.task',
                'res_id': task.id,
                'message_type': 'notification',
                'partner_ids': [(6, 0, [task.assigned_to.partner_id.id])] if task.assigned_to else []
            })
            
        except Exception as e:
            _logger.error(f"Erreur lors de l'envoi de notification: {str(e)}")

    def _validate_resolution_data(self, task, resolution_data):
        """Valide les données de résolution manuelle"""
        try:
            # Vérifications de base
            if not resolution_data:
                return {
                    'valid': False,
                    'error': 'Resolution data is required'
                }
            
            if 'resolution_strategy' not in resolution_data:
                return {
                    'valid': False,
                    'error': 'Resolution strategy is required'
                }
            
            if 'winning_data' not in resolution_data:
                return {
                    'valid': False,
                    'error': 'Winning data is required'
                }
            
            return {'valid': True}
            
        except Exception as e:
            return {
                'valid': False,
                'error': str(e)
            }

    def _apply_manual_resolution(self, task, resolution_data):
        """Applique une résolution manuelle"""
        try:
            # Simulation de l'application de la résolution
            # À adapter selon la logique métier
            
            return {
                'success': True,
                'resolution_applied': resolution_data['winning_data']
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    # ========== API PUBLIQUE ==========

    @api.model
    def get_conflict_statistics(self):
        """Retourne les statistiques de résolution de conflits"""
        return {
            'metrics': self.conflict_metrics.copy(),
            'conflict_types': self.conflict_types,
            'auto_resolution_strategies': list(self.auto_resolution_strategies.keys()),
            'strategy_mapping': self.conflict_strategy_mapping
        }

    @api.model
    def update_conflict_strategy(self, conflict_type, strategy):
        """Met à jour la stratégie de résolution pour un type de conflit"""
        if conflict_type in self.conflict_types and strategy in self.auto_resolution_strategies:
            self.conflict_strategy_mapping[conflict_type] = strategy
            return {
                'success': True,
                'updated_mapping': self.conflict_strategy_mapping
            }
        else:
            return {
                'success': False,
                'error': 'Invalid conflict type or strategy'
            }