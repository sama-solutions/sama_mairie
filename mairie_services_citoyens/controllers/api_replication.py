# -*- coding: utf-8 -*-

import json
import hashlib
import time
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, UserError, AccessError
import logging

_logger = logging.getLogger(__name__)


class APIReplicationController(http.Controller):
    """Contrôleur API pour la réplication inter-municipale avec validation avancée
    
    Task 34: Gestion des versions et compatibilité
    - Validation des données répliquées
    - Contrôles de cohérence inter-municipale
    - Gestion des versions d'API
    - Migration automatique des schémas
    """

    # ========== ENDPOINTS DE RÉPLICATION ==========

    @http.route('/api/v1/replication/sync', type='json', auth='none', methods=['POST'], csrf=False)
    def sync_data(self, **kwargs):
        """Synchronise les données entre municipalités avec validation complète
        
        Returns:
            dict: Résultat de la synchronisation avec validation
        """
        try:
            # Authentification inter-municipale
            auth_result = self._authenticate_municipality(request.httprequest.headers)
            if not auth_result['success']:
                return {
                    'success': False,
                    'error': 'Authentication failed',
                    'code': 'AUTH_FAILED'
                }

            # Récupérer les données de synchronisation
            sync_data = request.jsonrequest
            
            # Validation des données d'entrée
            validation_result = self._validate_sync_data(sync_data)
            if not validation_result['valid']:
                return {
                    'success': False,
                    'error': 'Data validation failed',
                    'details': validation_result['errors'],
                    'code': 'VALIDATION_FAILED'
                }

            # Vérification de compatibilité des versions
            compatibility_result = self._check_version_compatibility(
                sync_data.get('api_version', '1.0.0'),
                auth_result['municipality_code']
            )
            if not compatibility_result['compatible']:
                return {
                    'success': False,
                    'error': 'Version incompatibility',
                    'details': compatibility_result,
                    'code': 'VERSION_INCOMPATIBLE'
                }

            # Migration automatique si nécessaire
            if compatibility_result.get('migration_required'):
                migration_result = self._perform_data_migration(
                    sync_data, 
                    compatibility_result['target_version']
                )
                if not migration_result['success']:
                    return {
                        'success': False,
                        'error': 'Migration failed',
                        'details': migration_result['errors'],
                        'code': 'MIGRATION_FAILED'
                    }
                sync_data = migration_result['migrated_data']

            # Contrôles de cohérence inter-municipale
            coherence_result = self._check_data_coherence(
                sync_data, 
                auth_result['municipality_code']
            )
            if not coherence_result['coherent']:
                return {
                    'success': False,
                    'error': 'Data coherence check failed',
                    'details': coherence_result['conflicts'],
                    'code': 'COHERENCE_FAILED'
                }

            # Effectuer la synchronisation
            sync_result = self._execute_synchronization(
                sync_data, 
                auth_result['municipality_code']
            )

            # Enregistrer l'audit de réplication
            self._log_replication_audit(
                auth_result['municipality_code'],
                sync_data,
                sync_result,
                validation_result,
                compatibility_result,
                coherence_result
            )

            return {
                'success': True,
                'sync_id': sync_result['sync_id'],
                'records_processed': sync_result['records_processed'],
                'conflicts_resolved': sync_result['conflicts_resolved'],
                'migration_applied': compatibility_result.get('migration_required', False),
                'api_version': compatibility_result.get('target_version', sync_data.get('api_version')),
                'timestamp': fields.Datetime.now().isoformat()
            }

        except Exception as e:
            _logger.error(f"Replication sync error: {str(e)}")
            return {
                'success': False,
                'error': 'Internal server error',
                'code': 'INTERNAL_ERROR'
            }

    @http.route('/api/v1/replication/validate', type='json', auth='none', methods=['POST'], csrf=False)
    def validate_data(self, **kwargs):
        """Valide les données avant réplication
        
        Returns:
            dict: Résultat de la validation
        """
        try:
            # Authentification
            auth_result = self._authenticate_municipality(request.httprequest.headers)
            if not auth_result['success']:
                return {
                    'success': False,
                    'error': 'Authentication failed',
                    'code': 'AUTH_FAILED'
                }

            # Récupérer les données à valider
            data_to_validate = request.jsonrequest

            # Validation complète
            validation_result = self._validate_sync_data(data_to_validate)
            
            # Vérification de compatibilité
            compatibility_result = self._check_version_compatibility(
                data_to_validate.get('api_version', '1.0.0'),
                auth_result['municipality_code']
            )

            # Contrôles de cohérence
            coherence_result = self._check_data_coherence(
                data_to_validate, 
                auth_result['municipality_code']
            )

            return {
                'success': True,
                'validation': validation_result,
                'compatibility': compatibility_result,
                'coherence': coherence_result,
                'ready_for_sync': (
                    validation_result['valid'] and 
                    compatibility_result['compatible'] and 
                    coherence_result['coherent']
                )
            }

        except Exception as e:
            _logger.error(f"Data validation error: {str(e)}")
            return {
                'success': False,
                'error': 'Validation error',
                'code': 'VALIDATION_ERROR'
            }

    @http.route('/api/v1/replication/schema', type='json', auth='none', methods=['GET'], csrf=False)
    def get_schema_version(self, **kwargs):
        """Retourne la version du schéma de données actuel
        
        Returns:
            dict: Informations sur le schéma
        """
        try:
            # Authentification
            auth_result = self._authenticate_municipality(request.httprequest.headers)
            if not auth_result['success']:
                return {
                    'success': False,
                    'error': 'Authentication failed',
                    'code': 'AUTH_FAILED'
                }

            schema_manager = request.env['api.schema.manager'].sudo()
            current_schema = schema_manager.get_current_schema()

            return {
                'success': True,
                'schema_version': current_schema['version'],
                'api_version': current_schema['api_version'],
                'supported_versions': current_schema['supported_versions'],
                'migration_paths': current_schema['migration_paths'],
                'last_updated': current_schema['last_updated']
            }

        except Exception as e:
            _logger.error(f"Schema version error: {str(e)}")
            return {
                'success': False,
                'error': 'Schema error',
                'code': 'SCHEMA_ERROR'
            }

    @http.route('/api/v1/replication/migrate', type='json', auth='none', methods=['POST'], csrf=False)
    def migrate_data(self, **kwargs):
        """Migre les données vers une nouvelle version de schéma
        
        Returns:
            dict: Résultat de la migration
        """
        try:
            # Authentification
            auth_result = self._authenticate_municipality(request.httprequest.headers)
            if not auth_result['success']:
                return {
                    'success': False,
                    'error': 'Authentication failed',
                    'code': 'AUTH_FAILED'
                }

            migration_request = request.jsonrequest
            
            # Validation de la demande de migration
            if not migration_request.get('source_version') or not migration_request.get('target_version'):
                return {
                    'success': False,
                    'error': 'Source and target versions required',
                    'code': 'MISSING_VERSIONS'
                }

            # Effectuer la migration
            migration_result = self._perform_data_migration(
                migration_request.get('data', {}),
                migration_request['target_version'],
                migration_request['source_version']
            )

            return migration_result

        except Exception as e:
            _logger.error(f"Data migration error: {str(e)}")
            return {
                'success': False,
                'error': 'Migration error',
                'code': 'MIGRATION_ERROR'
            }

    # ========== MÉTHODES PRIVÉES DE VALIDATION ==========

    def _authenticate_municipality(self, headers):
        """Authentifie une municipalité pour la réplication
        
        Args:
            headers (dict): Headers HTTP de la requête
            
        Returns:
            dict: Résultat de l'authentification
        """
        try:
            # Récupérer le certificat ou token d'authentification
            auth_header = headers.get('Authorization', '')
            municipality_code = headers.get('X-Municipality-Code', '')
            
            if not auth_header or not municipality_code:
                return {
                    'success': False,
                    'error': 'Missing authentication headers'
                }

            # Valider l'authentification via le système de sécurité
            auth_manager = request.env['mutual.auth'].sudo()
            auth_result = auth_manager.validate_municipality_auth(
                auth_header, 
                municipality_code
            )

            if auth_result['valid']:
                return {
                    'success': True,
                    'municipality_code': municipality_code,
                    'auth_level': auth_result.get('auth_level', 'basic')
                }
            else:
                return {
                    'success': False,
                    'error': 'Invalid authentication'
                }

        except Exception as e:
            _logger.error(f"Authentication error: {str(e)}")
            return {
                'success': False,
                'error': 'Authentication system error'
            }

    def _validate_sync_data(self, sync_data):
        """Valide les données de synchronisation
        
        Args:
            sync_data (dict): Données à valider
            
        Returns:
            dict: Résultat de la validation
        """
        errors = []
        warnings = []

        try:
            # Validation de la structure de base
            required_fields = ['api_version', 'municipality_code', 'data_type', 'records']
            for field in required_fields:
                if field not in sync_data:
                    errors.append(f"Missing required field: {field}")

            # Validation de la version API
            api_version = sync_data.get('api_version')
            if api_version and not self._is_valid_version_format(api_version):
                errors.append(f"Invalid API version format: {api_version}")

            # Validation des enregistrements
            records = sync_data.get('records', [])
            if not isinstance(records, list):
                errors.append("Records must be a list")
            else:
                for i, record in enumerate(records):
                    record_errors = self._validate_record(record, sync_data.get('data_type'))
                    for error in record_errors:
                        errors.append(f"Record {i}: {error}")

            # Validation de la cohérence temporelle
            timestamp = sync_data.get('timestamp')
            if timestamp:
                try:
                    sync_time = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    now = datetime.now()
                    time_diff = abs((now - sync_time).total_seconds())
                    
                    # Avertissement si les données sont trop anciennes (> 1 heure)
                    if time_diff > 3600:
                        warnings.append(f"Data is {time_diff/3600:.1f} hours old")
                        
                    # Erreur si les données sont trop anciennes (> 24 heures)
                    if time_diff > 86400:
                        errors.append(f"Data is too old: {time_diff/3600:.1f} hours")
                        
                except ValueError:
                    errors.append(f"Invalid timestamp format: {timestamp}")

            # Validation de la taille des données
            data_size = len(json.dumps(sync_data))
            max_size = 50 * 1024 * 1024  # 50 MB
            if data_size > max_size:
                errors.append(f"Data size too large: {data_size/1024/1024:.1f}MB > {max_size/1024/1024}MB")

            return {
                'valid': len(errors) == 0,
                'errors': errors,
                'warnings': warnings,
                'records_count': len(records),
                'data_size_mb': data_size / 1024 / 1024
            }

        except Exception as e:
            _logger.error(f"Data validation error: {str(e)}")
            return {
                'valid': False,
                'errors': [f"Validation system error: {str(e)}"],
                'warnings': warnings
            }

    def _validate_record(self, record, data_type):
        """Valide un enregistrement individuel
        
        Args:
            record (dict): Enregistrement à valider
            data_type (str): Type de données
            
        Returns:
            list: Liste des erreurs
        """
        errors = []

        try:
            # Validation selon le type de données
            if data_type == 'citoyen':
                errors.extend(self._validate_citoyen_record(record))
            elif data_type == 'service_demande':
                errors.extend(self._validate_service_demande_record(record))
            elif data_type == 'presence_communale':
                errors.extend(self._validate_presence_record(record))
            else:
                errors.append(f"Unknown data type: {data_type}")

            # Validations communes
            if 'id' not in record:
                errors.append("Missing record ID")
            
            if 'last_modified' in record:
                try:
                    datetime.fromisoformat(record['last_modified'].replace('Z', '+00:00'))
                except ValueError:
                    errors.append("Invalid last_modified timestamp")

        except Exception as e:
            errors.append(f"Record validation error: {str(e)}")

        return errors

    def _validate_citoyen_record(self, record):
        """Valide un enregistrement citoyen
        
        Args:
            record (dict): Enregistrement citoyen
            
        Returns:
            list: Liste des erreurs
        """
        errors = []

        # Champs requis pour un citoyen
        required_fields = ['identifiant_unique', 'nom', 'prenom']
        for field in required_fields:
            if field not in record or not record[field]:
                errors.append(f"Missing required field: {field}")

        # Validation de l'identifiant unique
        identifiant = record.get('identifiant_unique')
        if identifiant and not self._is_valid_identifiant_format(identifiant):
            errors.append(f"Invalid identifiant format: {identifiant}")

        # Validation du QR Code si présent
        qr_code = record.get('qr_code')
        if qr_code and not self._is_valid_qr_code(qr_code):
            errors.append("Invalid QR code format")

        return errors

    def _validate_service_demande_record(self, record):
        """Valide un enregistrement de demande de service
        
        Args:
            record (dict): Enregistrement de demande
            
        Returns:
            list: Liste des erreurs
        """
        errors = []

        # Champs requis pour une demande
        required_fields = ['citoyen_id', 'service_type_id', 'status']
        for field in required_fields:
            if field not in record:
                errors.append(f"Missing required field: {field}")

        # Validation du statut
        valid_statuses = ['draft', 'submitted', 'in_progress', 'completed', 'cancelled']
        if record.get('status') not in valid_statuses:
            errors.append(f"Invalid status: {record.get('status')}")

        return errors

    def _validate_presence_record(self, record):
        """Valide un enregistrement de présence communale
        
        Args:
            record (dict): Enregistrement de présence
            
        Returns:
            list: Liste des erreurs
        """
        errors = []

        # Champs requis pour une présence
        required_fields = ['citoyen_id', 'commune_code', 'type_presence']
        for field in required_fields:
            if field not in record:
                errors.append(f"Missing required field: {field}")

        # Validation du type de présence
        valid_types = ['residence', 'activite_economique', 'propriete', 'famille', 
                      'temporaire', 'etudes', 'travail', 'autre']
        if record.get('type_presence') not in valid_types:
            errors.append(f"Invalid presence type: {record.get('type_presence')}")

        return errors

    def _check_version_compatibility(self, api_version, municipality_code):
        """Vérifie la compatibilité des versions d'API
        
        Args:
            api_version (str): Version de l'API
            municipality_code (str): Code de la municipalité
            
        Returns:
            dict: Résultat de la vérification
        """
        try:
            version_manager = request.env['api.version.manager'].sudo()
            compatibility = version_manager.check_compatibility(api_version, municipality_code)
            
            return {
                'compatible': compatibility['compatible'],
                'current_version': compatibility['current_version'],
                'target_version': compatibility.get('target_version', api_version),
                'migration_required': compatibility.get('migration_required', False),
                'migration_path': compatibility.get('migration_path', []),
                'deprecation_warnings': compatibility.get('deprecation_warnings', [])
            }

        except Exception as e:
            _logger.error(f"Version compatibility check error: {str(e)}")
            return {
                'compatible': False,
                'error': f"Compatibility check failed: {str(e)}"
            }

    def _check_data_coherence(self, sync_data, municipality_code):
        """Vérifie la cohérence des données inter-municipales
        
        Args:
            sync_data (dict): Données à vérifier
            municipality_code (str): Code de la municipalité
            
        Returns:
            dict: Résultat de la vérification
        """
        conflicts = []
        warnings = []

        try:
            coherence_manager = request.env['data.coherence.manager'].sudo()
            
            # Vérifier la cohérence pour chaque enregistrement
            records = sync_data.get('records', [])
            for record in records:
                coherence_result = coherence_manager.check_record_coherence(
                    record, 
                    sync_data.get('data_type'),
                    municipality_code
                )
                
                if coherence_result['conflicts']:
                    conflicts.extend(coherence_result['conflicts'])
                
                if coherence_result['warnings']:
                    warnings.extend(coherence_result['warnings'])

            return {
                'coherent': len(conflicts) == 0,
                'conflicts': conflicts,
                'warnings': warnings,
                'records_checked': len(records)
            }

        except Exception as e:
            _logger.error(f"Data coherence check error: {str(e)}")
            return {
                'coherent': False,
                'conflicts': [f"Coherence check failed: {str(e)}"],
                'warnings': warnings
            }

    def _perform_data_migration(self, data, target_version, source_version=None):
        """Effectue la migration des données vers une nouvelle version
        
        Args:
            data (dict): Données à migrer
            target_version (str): Version cible
            source_version (str): Version source (optionnel)
            
        Returns:
            dict: Résultat de la migration
        """
        try:
            migration_manager = request.env['data.migration.manager'].sudo()
            
            migration_result = migration_manager.migrate_data(
                data, 
                target_version, 
                source_version
            )
            
            return {
                'success': migration_result['success'],
                'migrated_data': migration_result.get('migrated_data', data),
                'migration_log': migration_result.get('migration_log', []),
                'errors': migration_result.get('errors', []),
                'source_version': source_version or data.get('api_version', '1.0.0'),
                'target_version': target_version
            }

        except Exception as e:
            _logger.error(f"Data migration error: {str(e)}")
            return {
                'success': False,
                'errors': [f"Migration failed: {str(e)}"],
                'migrated_data': data
            }

    def _execute_synchronization(self, sync_data, municipality_code):
        """Exécute la synchronisation des données
        
        Args:
            sync_data (dict): Données à synchroniser
            municipality_code (str): Code de la municipalité
            
        Returns:
            dict: Résultat de la synchronisation
        """
        try:
            sync_manager = request.env['replication.sync.manager'].sudo()
            
            sync_result = sync_manager.execute_sync(sync_data, municipality_code)
            
            return {
                'sync_id': sync_result['sync_id'],
                'records_processed': sync_result['records_processed'],
                'records_created': sync_result.get('records_created', 0),
                'records_updated': sync_result.get('records_updated', 0),
                'conflicts_resolved': sync_result.get('conflicts_resolved', 0),
                'errors': sync_result.get('errors', [])
            }

        except Exception as e:
            _logger.error(f"Synchronization execution error: {str(e)}")
            return {
                'sync_id': None,
                'records_processed': 0,
                'conflicts_resolved': 0,
                'errors': [f"Sync execution failed: {str(e)}"]
            }

    def _log_replication_audit(self, municipality_code, sync_data, sync_result, 
                              validation_result, compatibility_result, coherence_result):
        """Enregistre l'audit de réplication
        
        Args:
            municipality_code (str): Code de la municipalité
            sync_data (dict): Données synchronisées
            sync_result (dict): Résultat de la synchronisation
            validation_result (dict): Résultat de la validation
            compatibility_result (dict): Résultat de compatibilité
            coherence_result (dict): Résultat de cohérence
        """
        try:
            audit_manager = request.env['replication.audit'].sudo()
            
            audit_data = {
                'municipality_code': municipality_code,
                'api_version': sync_data.get('api_version'),
                'data_type': sync_data.get('data_type'),
                'records_count': len(sync_data.get('records', [])),
                'sync_id': sync_result.get('sync_id'),
                'validation_status': 'success' if validation_result['valid'] else 'failed',
                'compatibility_status': 'compatible' if compatibility_result['compatible'] else 'incompatible',
                'coherence_status': 'coherent' if coherence_result['coherent'] else 'conflicts',
                'migration_applied': compatibility_result.get('migration_required', False),
                'records_processed': sync_result.get('records_processed', 0),
                'conflicts_resolved': sync_result.get('conflicts_resolved', 0),
                'timestamp': fields.Datetime.now()
            }
            
            audit_manager.create_audit_log(audit_data)

        except Exception as e:
            _logger.error(f"Replication audit logging error: {str(e)}")

    # ========== MÉTHODES UTILITAIRES ==========

    def _is_valid_version_format(self, version):
        """Vérifie le format d'une version (semantic versioning)
        
        Args:
            version (str): Version à vérifier
            
        Returns:
            bool: True si le format est valide
        """
        import re
        pattern = r'^\d+\.\d+\.\d+(-[a-zA-Z0-9]+)?$'
        return bool(re.match(pattern, version))

    def _is_valid_identifiant_format(self, identifiant):
        """Vérifie le format d'un identifiant unique
        
        Args:
            identifiant (str): Identifiant à vérifier
            
        Returns:
            bool: True si le format est valide
        """
        import re
        # Format: SN123ABC2024
        pattern = r'^SN\d{3}[A-Z]{3}\d{4}$'
        return bool(re.match(pattern, identifiant))

    def _is_valid_qr_code(self, qr_code):
        """Vérifie la validité d'un QR Code
        
        Args:
            qr_code (str): QR Code à vérifier
            
        Returns:
            bool: True si le QR Code est valide
        """
        try:
            # Vérifier que c'est du JSON valide
            qr_data = json.loads(qr_code)
            
            # Vérifier les champs requis
            required_fields = ['identifiant', 'commune', 'timestamp']
            return all(field in qr_data for field in required_fields)
            
        except (json.JSONDecodeError, TypeError):
            return False