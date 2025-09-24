# -*- coding: utf-8 -*-

import json
import time
import threading
from datetime import datetime, timedelta
from collections import defaultdict, deque
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging
import requests

_logger = logging.getLogger(__name__)


class ReplicationService(models.TransientModel):
    """Service de réplication automatique inter-municipale
    
    Task 36: Service de réplication automatique
    - Réplication automatique des données entre municipalités
    - Gestion des conflits et résolution automatique
    - Monitoring et métriques de réplication
    - Récupération automatique en cas d'erreur
    - Intégration avec le système de découverte de services
    """
    
    _name = 'replication.service'
    _description = 'Service de Réplication Automatique'
    
    # ========== CONFIGURATION ==========
    
    def __init__(self, pool, cr):
        super().__init__(pool, cr)
        
        # Configuration du service de réplication
        self.replication_config = {
            'enabled': True,
            'auto_sync_interval_minutes': 15,  # Synchronisation toutes les 15 minutes
            'batch_size': 100,  # Nombre d'enregistrements par lot
            'max_retries': 3,  # Nombre maximum de tentatives
            'retry_delay_seconds': 30,  # Délai entre les tentatives
            'timeout_seconds': 300,  # Timeout de 5 minutes
            'conflict_resolution_strategy': 'latest_wins',  # Stratégie par défaut
            'enable_monitoring': True,
            'enable_metrics': True
        }
        
        # Types de données à répliquer
        self.replication_data_types = [
            'mairie.citoyen',
            'mairie.service.demande',
            'mairie.presence.communale',
            'mairie.service.type'
        ]
        
        # Stratégies de résolution de conflits
        self.conflict_strategies = {
            'latest_wins': self._resolve_conflict_latest_wins,
            'source_wins': self._resolve_conflict_source_wins,
            'manual': self._resolve_conflict_manual,
            'merge': self._resolve_conflict_merge
        }
        
        # Métriques de réplication
        self.metrics = {
            'total_replications': 0,
            'successful_replications': 0,
            'failed_replications': 0,
            'conflicts_resolved': 0,
            'data_transferred_mb': 0.0,
            'avg_replication_time_ms': 0.0,
            'last_replication': None
        }
        
        # Queue de réplication
        self.replication_queue = deque()
        self.active_replications = {}
        
        # Thread de réplication automatique
        self.auto_sync_thread = None
        self.stop_auto_sync = threading.Event()

    # ========== MÉTHODES PRINCIPALES ==========

    @api.model
    def start_auto_replication(self):
        """Démarre le service de réplication automatique"""
        if not self.replication_config['enabled']:
            _logger.info("Service de réplication désactivé")
            return False
        
        if self.auto_sync_thread and self.auto_sync_thread.is_alive():
            _logger.warning("Service de réplication déjà démarré")
            return False
        
        _logger.info("Démarrage du service de réplication automatique")
        
        # Démarrer le thread de synchronisation automatique
        self.stop_auto_sync.clear()
        self.auto_sync_thread = threading.Thread(
            target=self._auto_sync_worker,
            name="ReplicationAutoSync"
        )
        self.auto_sync_thread.daemon = True
        self.auto_sync_thread.start()
        
        return True

    @api.model
    def stop_auto_replication(self):
        """Arrête le service de réplication automatique"""
        _logger.info("Arrêt du service de réplication automatique")
        
        # Signaler l'arrêt
        self.stop_auto_sync.set()
        
        # Attendre la fin du thread
        if self.auto_sync_thread and self.auto_sync_thread.is_alive():
            self.auto_sync_thread.join(timeout=30)
        
        return True

    @api.model
    def replicate_data(self, source_municipality, target_municipality, data_type, 
                      record_ids=None, force_sync=False):
        """Réplique des données entre municipalités
        
        Args:
            source_municipality (str): Code de la municipalité source
            target_municipality (str): Code de la municipalité cible
            data_type (str): Type de données à répliquer
            record_ids (list): IDs spécifiques à répliquer (optionnel)
            force_sync (bool): Forcer la synchronisation même si pas de changements
            
        Returns:
            dict: Résultat de la réplication
        """
        replication_id = f"repl_{int(time.time())}_{source_municipality}_{target_municipality}"
        
        _logger.info(f"Début réplication {replication_id}: {data_type} de {source_municipality} vers {target_municipality}")
        
        start_time = time.time()
        
        try:
            # Vérifier les prérequis
            prereq_check = self._check_replication_prerequisites(
                source_municipality, target_municipality, data_type
            )
            if not prereq_check['valid']:
                return {
                    'success': False,
                    'replication_id': replication_id,
                    'error': prereq_check['error'],
                    'duration_ms': (time.time() - start_time) * 1000
                }
            
            # Découvrir les services de réplication
            discovery_result = self._discover_replication_services(
                source_municipality, target_municipality
            )
            if not discovery_result['success']:
                return {
                    'success': False,
                    'replication_id': replication_id,
                    'error': f"Service discovery failed: {discovery_result['error']}",
                    'duration_ms': (time.time() - start_time) * 1000
                }
            
            # Préparer les données à répliquer
            data_preparation = self._prepare_replication_data(
                source_municipality, data_type, record_ids, force_sync
            )
            if not data_preparation['success']:
                return {
                    'success': False,
                    'replication_id': replication_id,
                    'error': f"Data preparation failed: {data_preparation['error']}",
                    'duration_ms': (time.time() - start_time) * 1000
                }
            
            if not data_preparation['has_changes'] and not force_sync:
                return {
                    'success': True,
                    'replication_id': replication_id,
                    'message': 'No changes to replicate',
                    'records_processed': 0,
                    'duration_ms': (time.time() - start_time) * 1000
                }
            
            # Effectuer la réplication
            replication_result = self._perform_replication(
                replication_id,
                source_municipality,
                target_municipality,
                data_type,
                data_preparation['data'],
                discovery_result['target_service']
            )
            
            # Enregistrer les métriques
            self._update_replication_metrics(replication_result, start_time)
            
            # Créer l'audit log
            self._create_replication_audit_log(replication_id, replication_result)
            
            return replication_result
            
        except Exception as e:
            _logger.error(f"Erreur lors de la réplication {replication_id}: {str(e)}")
            
            error_result = {
                'success': False,
                'replication_id': replication_id,
                'error': str(e),
                'duration_ms': (time.time() - start_time) * 1000
            }
            
            # Enregistrer l'erreur dans les métriques
            self._update_replication_metrics(error_result, start_time)
            
            return error_result

    @api.model
    def get_replication_status(self, replication_id=None):
        """Obtient le statut des réplications
        
        Args:
            replication_id (str): ID spécifique de réplication (optionnel)
            
        Returns:
            dict: Statut des réplications
        """
        if replication_id:
            # Statut d'une réplication spécifique
            if replication_id in self.active_replications:
                return {
                    'replication_id': replication_id,
                    'status': 'active',
                    'details': self.active_replications[replication_id]
                }
            else:
                # Chercher dans les logs d'audit
                audit_log = self.env['replication.audit'].search([
                    ('audit_id', '=', replication_id)
                ], limit=1)
                
                if audit_log:
                    return {
                        'replication_id': replication_id,
                        'status': 'completed',
                        'details': {
                            'validation_status': audit_log.validation_status,
                            'records_processed': audit_log.records_processed,
                            'conflicts_resolved': audit_log.conflicts_resolved,
                            'timestamp': audit_log.timestamp.isoformat()
                        }
                    }
                else:
                    return {
                        'replication_id': replication_id,
                        'status': 'not_found',
                        'error': 'Replication not found'
                    }
        else:
            # Statut global du service
            return {
                'service_status': 'active' if self.replication_config['enabled'] else 'inactive',
                'auto_sync_running': self.auto_sync_thread and self.auto_sync_thread.is_alive(),
                'active_replications': len(self.active_replications),
                'queue_size': len(self.replication_queue),
                'metrics': self.metrics.copy(),
                'last_sync': self.metrics.get('last_replication')
            }

    @api.model
    def resolve_conflict(self, conflict_id, resolution_strategy, manual_data=None):
        """Résout un conflit de réplication
        
        Args:
            conflict_id (str): ID du conflit
            resolution_strategy (str): Stratégie de résolution
            manual_data (dict): Données manuelles si stratégie manuelle
            
        Returns:
            dict: Résultat de la résolution
        """
        try:
            # Récupérer les détails du conflit
            conflict_details = self._get_conflict_details(conflict_id)
            if not conflict_details:
                return {
                    'success': False,
                    'error': f'Conflict {conflict_id} not found'
                }
            
            # Appliquer la stratégie de résolution
            if resolution_strategy not in self.conflict_strategies:
                return {
                    'success': False,
                    'error': f'Unknown resolution strategy: {resolution_strategy}'
                }
            
            resolution_result = self.conflict_strategies[resolution_strategy](
                conflict_details, manual_data
            )
            
            if resolution_result['success']:
                # Marquer le conflit comme résolu
                self._mark_conflict_resolved(conflict_id, resolution_result)
                
                # Mettre à jour les métriques
                self.metrics['conflicts_resolved'] += 1
            
            return resolution_result
            
        except Exception as e:
            _logger.error(f"Erreur lors de la résolution du conflit {conflict_id}: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    # ========== MÉTHODES PRIVÉES ==========

    def _auto_sync_worker(self):
        """Worker pour la synchronisation automatique"""
        _logger.info("Démarrage du worker de synchronisation automatique")
        
        while not self.stop_auto_sync.is_set():
            try:
                # Attendre l'intervalle de synchronisation
                if self.stop_auto_sync.wait(self.replication_config['auto_sync_interval_minutes'] * 60):
                    break  # Arrêt demandé
                
                # Effectuer la synchronisation automatique
                self._perform_auto_sync()
                
            except Exception as e:
                _logger.error(f"Erreur dans le worker de synchronisation: {str(e)}")
                # Attendre avant de réessayer
                self.stop_auto_sync.wait(60)  # 1 minute
        
        _logger.info("Arrêt du worker de synchronisation automatique")

    def _perform_auto_sync(self):
        """Effectue une synchronisation automatique"""
        _logger.info("Début de la synchronisation automatique")
        
        try:
            # Obtenir la liste des municipalités actives
            municipalities = self._get_active_municipalities()
            
            # Synchroniser entre toutes les paires de municipalités
            for source_muni in municipalities:
                for target_muni in municipalities:
                    if source_muni != target_muni:
                        # Vérifier si une synchronisation est nécessaire
                        if self._should_sync(source_muni, target_muni):
                            # Synchroniser chaque type de données
                            for data_type in self.replication_data_types:
                                try:
                                    result = self.replicate_data(
                                        source_muni, target_muni, data_type
                                    )
                                    
                                    if result['success']:
                                        _logger.info(f"Sync réussie: {source_muni} -> {target_muni} ({data_type})")
                                    else:
                                        _logger.warning(f"Sync échouée: {source_muni} -> {target_muni} ({data_type}): {result.get('error')}")
                                        
                                except Exception as e:
                                    _logger.error(f"Erreur sync {source_muni} -> {target_muni} ({data_type}): {str(e)}")
            
            _logger.info("Synchronisation automatique terminée")
            
        except Exception as e:
            _logger.error(f"Erreur lors de la synchronisation automatique: {str(e)}")

    def _check_replication_prerequisites(self, source_municipality, target_municipality, data_type):
        """Vérifie les prérequis pour la réplication"""
        try:
            # Vérifier que les municipalités existent
            if not self._municipality_exists(source_municipality):
                return {
                    'valid': False,
                    'error': f'Source municipality {source_municipality} not found'
                }
            
            if not self._municipality_exists(target_municipality):
                return {
                    'valid': False,
                    'error': f'Target municipality {target_municipality} not found'
                }
            
            # Vérifier que le type de données est supporté
            if data_type not in self.replication_data_types:
                return {
                    'valid': False,
                    'error': f'Data type {data_type} not supported for replication'
                }
            
            # Vérifier les permissions de réplication
            if not self._has_replication_permission(source_municipality, target_municipality):
                return {
                    'valid': False,
                    'error': f'No replication permission between {source_municipality} and {target_municipality}'
                }
            
            return {'valid': True}
            
        except Exception as e:
            return {
                'valid': False,
                'error': f'Prerequisites check failed: {str(e)}'
            }

    def _discover_replication_services(self, source_municipality, target_municipality):
        """Découvre les services de réplication disponibles"""
        try:
            # Utiliser le service de découverte pour trouver les endpoints
            discovery_service = self.env['service.discovery']
            
            # Découvrir le service de réplication de la municipalité cible
            target_services = discovery_service.discover_services(
                service_type='replication',
                municipality_code=target_municipality,
                algorithm='geographic'
            )
            
            if not target_services['success'] or not target_services['services']:
                return {
                    'success': False,
                    'error': f'No replication service found for {target_municipality}'
                }
            
            # Sélectionner le meilleur service
            best_service = target_services['services'][0]  # Premier service (meilleur selon l'algorithme)
            
            return {
                'success': True,
                'target_service': best_service,
                'discovery_time_ms': target_services.get('discovery_time_ms', 0)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Service discovery failed: {str(e)}'
            }

    def _prepare_replication_data(self, source_municipality, data_type, record_ids, force_sync):
        """Prépare les données pour la réplication"""
        try:
            # Obtenir le modèle correspondant au type de données
            model = self.env[data_type]
            
            # Construire le domaine de recherche
            domain = [('municipality_code', '=', source_municipality)]
            
            if record_ids:
                domain.append(('id', 'in', record_ids))
            
            if not force_sync:
                # Seulement les enregistrements modifiés récemment
                last_sync = self._get_last_sync_time(source_municipality, data_type)
                if last_sync:
                    domain.append(('write_date', '>', last_sync))
            
            # Récupérer les enregistrements
            records = model.search(domain)
            
            if not records and not force_sync:
                return {
                    'success': True,
                    'has_changes': False,
                    'data': []
                }
            
            # Sérialiser les données
            serialized_data = []
            for record in records:
                record_data = self._serialize_record(record)
                serialized_data.append(record_data)
            
            return {
                'success': True,
                'has_changes': len(serialized_data) > 0,
                'data': {
                    'api_version': '1.2.0',
                    'municipality_code': source_municipality,
                    'data_type': data_type,
                    'records': serialized_data,
                    'timestamp': datetime.now().isoformat(),
                    'total_records': len(serialized_data)
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Data preparation failed: {str(e)}'
            }

    def _perform_replication(self, replication_id, source_municipality, target_municipality, 
                           data_type, data, target_service):
        """Effectue la réplication vers la municipalité cible"""
        try:
            # Marquer la réplication comme active
            self.active_replications[replication_id] = {
                'source': source_municipality,
                'target': target_municipality,
                'data_type': data_type,
                'start_time': time.time(),
                'status': 'in_progress'
            }
            
            # Préparer la requête de réplication
            replication_url = f"{target_service['endpoint']}/sync"
            
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self._get_auth_token(target_municipality)}',
                'X-Municipality-Code': source_municipality,
                'X-Replication-ID': replication_id
            }
            
            # Effectuer la requête de réplication
            start_time = time.time()
            
            response = requests.post(
                replication_url,
                json=data,
                headers=headers,
                timeout=self.replication_config['timeout_seconds']
            )
            
            request_time = (time.time() - start_time) * 1000
            
            # Traiter la réponse
            if response.status_code == 200:
                response_data = response.json()
                
                if response_data.get('success'):
                    result = {
                        'success': True,
                        'replication_id': replication_id,
                        'records_processed': response_data.get('records_processed', 0),
                        'records_created': response_data.get('records_created', 0),
                        'records_updated': response_data.get('records_updated', 0),
                        'conflicts_resolved': response_data.get('conflicts_resolved', 0),
                        'validation_status': response_data.get('validation_status', 'success'),
                        'request_time_ms': request_time,
                        'target_service': target_service['name']
                    }
                else:
                    result = {
                        'success': False,
                        'replication_id': replication_id,
                        'error': response_data.get('error', 'Unknown error'),
                        'request_time_ms': request_time
                    }
            else:
                result = {
                    'success': False,
                    'replication_id': replication_id,
                    'error': f'HTTP {response.status_code}: {response.text}',
                    'request_time_ms': request_time
                }
            
            # Retirer de la liste des réplications actives
            if replication_id in self.active_replications:
                del self.active_replications[replication_id]
            
            return result
            
        except requests.exceptions.Timeout:
            return {
                'success': False,
                'replication_id': replication_id,
                'error': 'Request timeout'
            }
        except requests.exceptions.ConnectionError:
            return {
                'success': False,
                'replication_id': replication_id,
                'error': 'Connection error'
            }
        except Exception as e:
            return {
                'success': False,
                'replication_id': replication_id,
                'error': str(e)
            }

    def _update_replication_metrics(self, result, start_time):
        """Met à jour les métriques de réplication"""
        try:
            self.metrics['total_replications'] += 1
            
            if result['success']:
                self.metrics['successful_replications'] += 1
                self.metrics['conflicts_resolved'] += result.get('conflicts_resolved', 0)
            else:
                self.metrics['failed_replications'] += 1
            
            # Calculer le temps de réplication
            duration_ms = result.get('duration_ms', (time.time() - start_time) * 1000)
            
            # Mettre à jour la moyenne
            total_time = self.metrics['avg_replication_time_ms'] * (self.metrics['total_replications'] - 1)
            self.metrics['avg_replication_time_ms'] = (total_time + duration_ms) / self.metrics['total_replications']
            
            # Mettre à jour la dernière réplication
            self.metrics['last_replication'] = datetime.now().isoformat()
            
        except Exception as e:
            _logger.error(f"Erreur lors de la mise à jour des métriques: {str(e)}")

    def _create_replication_audit_log(self, replication_id, result):
        """Crée un log d'audit pour la réplication"""
        try:
            audit_data = {
                'audit_id': replication_id,
                'municipality_code': result.get('source', 'unknown'),
                'api_version': '1.2.0',
                'data_type': result.get('data_type', 'unknown'),
                'records_count': result.get('records_processed', 0),
                'records_processed': result.get('records_processed', 0),
                'conflicts_resolved': result.get('conflicts_resolved', 0),
                'validation_status': 'success' if result['success'] else 'failed',
                'compatibility_status': 'compatible',
                'coherence_status': 'coherent',
                'migration_applied': False,
                'duration_ms': result.get('duration_ms', 0),
                'validation_details': json.dumps(result) if result.get('success') else None,
                'error_details': result.get('error') if not result.get('success') else None
            }
            
            self.env['replication.audit'].create(audit_data)
            
        except Exception as e:
            _logger.error(f"Erreur lors de la création du log d'audit: {str(e)}")

    # ========== MÉTHODES UTILITAIRES ==========

    def _get_active_municipalities(self):
        """Retourne la liste des municipalités actives"""
        # Simulation - à adapter selon la configuration réelle
        return ['DAKAR001', 'THIES002', 'RUFISQUE003', 'PIKINE004']

    def _should_sync(self, source_muni, target_muni):
        """Détermine si une synchronisation est nécessaire"""
        # Vérifier la dernière synchronisation
        last_sync = self._get_last_sync_time(source_muni, target_muni)
        
        if not last_sync:
            return True  # Première synchronisation
        
        # Synchroniser si plus de 15 minutes depuis la dernière sync
        sync_interval = timedelta(minutes=self.replication_config['auto_sync_interval_minutes'])
        return datetime.now() - last_sync > sync_interval

    def _get_last_sync_time(self, source_muni, target_muni=None):
        """Obtient l'heure de la dernière synchronisation"""
        try:
            domain = [('municipality_code', '=', source_muni)]
            
            if target_muni:
                # Chercher dans les logs d'audit pour cette paire
                domain.append(('validation_status', '=', 'success'))
            
            last_audit = self.env['replication.audit'].search(
                domain, 
                order='timestamp desc', 
                limit=1
            )
            
            return last_audit.timestamp if last_audit else None
            
        except Exception:
            return None

    def _municipality_exists(self, municipality_code):
        """Vérifie si une municipalité existe"""
        # Simulation - à adapter selon la configuration réelle
        active_municipalities = self._get_active_municipalities()
        return municipality_code in active_municipalities

    def _has_replication_permission(self, source_municipality, target_municipality):
        """Vérifie les permissions de réplication"""
        # Simulation - à adapter selon la configuration des permissions
        return True

    def _get_auth_token(self, target_municipality):
        """Obtient le token d'authentification pour une municipalité"""
        # Simulation - à adapter selon le système d'authentification
        return f"token_{target_municipality.lower()}_2024"

    def _serialize_record(self, record):
        """Sérialise un enregistrement pour la réplication"""
        try:
            # Obtenir les champs du modèle
            fields_to_serialize = []
            
            for field_name, field in record._fields.items():
                # Exclure certains champs système
                if field_name not in ['id', 'create_uid', 'write_uid', '__last_update']:
                    fields_to_serialize.append(field_name)
            
            # Sérialiser les données
            serialized_data = {}
            for field_name in fields_to_serialize:
                try:
                    value = getattr(record, field_name)
                    
                    # Traitement spécial selon le type de champ
                    if hasattr(value, 'isoformat'):  # datetime
                        serialized_data[field_name] = value.isoformat()
                    elif hasattr(value, 'id'):  # Many2one
                        serialized_data[field_name] = value.id
                    elif hasattr(value, 'ids'):  # Many2many/One2many
                        serialized_data[field_name] = value.ids
                    else:
                        serialized_data[field_name] = value
                        
                except Exception as e:
                    _logger.warning(f"Erreur sérialisation champ {field_name}: {str(e)}")
                    continue
            
            # Ajouter les métadonnées
            serialized_data.update({
                'original_id': record.id,
                'model': record._name,
                'last_modified': record.write_date.isoformat() if record.write_date else None
            })
            
            return serialized_data
            
        except Exception as e:
            _logger.error(f"Erreur lors de la sérialisation de l'enregistrement {record.id}: {str(e)}")
            return {}

    # ========== MÉTHODES DE RÉSOLUTION DE CONFLITS ==========

    def _get_conflict_details(self, conflict_id):
        """Récupère les détails d'un conflit"""
        # Simulation - à adapter selon le stockage des conflits
        return {
            'conflict_id': conflict_id,
            'source_data': {},
            'target_data': {},
            'conflict_type': 'data_mismatch'
        }

    def _resolve_conflict_latest_wins(self, conflict_details, manual_data=None):
        """Résolution de conflit : la version la plus récente gagne"""
        try:
            # Comparer les timestamps
            source_time = conflict_details['source_data'].get('last_modified')
            target_time = conflict_details['target_data'].get('last_modified')
            
            if source_time and target_time:
                if source_time > target_time:
                    winning_data = conflict_details['source_data']
                    resolution = 'source_wins'
                else:
                    winning_data = conflict_details['target_data']
                    resolution = 'target_wins'
            else:
                # Si pas de timestamp, prendre la source par défaut
                winning_data = conflict_details['source_data']
                resolution = 'source_wins_default'
            
            return {
                'success': True,
                'resolution': resolution,
                'winning_data': winning_data,
                'strategy': 'latest_wins'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _resolve_conflict_source_wins(self, conflict_details, manual_data=None):
        """Résolution de conflit : la source gagne toujours"""
        return {
            'success': True,
            'resolution': 'source_wins',
            'winning_data': conflict_details['source_data'],
            'strategy': 'source_wins'
        }

    def _resolve_conflict_manual(self, conflict_details, manual_data=None):
        """Résolution de conflit : données manuelles"""
        if not manual_data:
            return {
                'success': False,
                'error': 'Manual data required for manual resolution'
            }
        
        return {
            'success': True,
            'resolution': 'manual',
            'winning_data': manual_data,
            'strategy': 'manual'
        }

    def _resolve_conflict_merge(self, conflict_details, manual_data=None):
        """Résolution de conflit : fusion des données"""
        try:
            # Fusionner les données source et cible
            merged_data = conflict_details['target_data'].copy()
            
            # Ajouter les champs de la source qui ne sont pas dans la cible
            for key, value in conflict_details['source_data'].items():
                if key not in merged_data or not merged_data[key]:
                    merged_data[key] = value
            
            return {
                'success': True,
                'resolution': 'merged',
                'winning_data': merged_data,
                'strategy': 'merge'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _mark_conflict_resolved(self, conflict_id, resolution_result):
        """Marque un conflit comme résolu"""
        # Simulation - à adapter selon le stockage des conflits
        _logger.info(f"Conflit {conflict_id} résolu avec stratégie {resolution_result['strategy']}")

    # ========== MÉTHODES D'API PUBLIQUE ==========

    @api.model
    def get_replication_metrics(self):
        """Retourne les métriques de réplication"""
        return {
            'service_status': 'active' if self.replication_config['enabled'] else 'inactive',
            'metrics': self.metrics.copy(),
            'configuration': {
                'auto_sync_interval_minutes': self.replication_config['auto_sync_interval_minutes'],
                'batch_size': self.replication_config['batch_size'],
                'max_retries': self.replication_config['max_retries'],
                'conflict_resolution_strategy': self.replication_config['conflict_resolution_strategy']
            },
            'active_replications': len(self.active_replications),
            'queue_size': len(self.replication_queue)
        }

    @api.model
    def update_replication_config(self, config_updates):
        """Met à jour la configuration du service de réplication"""
        try:
            for key, value in config_updates.items():
                if key in self.replication_config:
                    self.replication_config[key] = value
                    _logger.info(f"Configuration mise à jour: {key} = {value}")
                else:
                    _logger.warning(f"Clé de configuration inconnue: {key}")
            
            return {
                'success': True,
                'updated_config': self.replication_config.copy()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    @api.model
    def force_sync_all(self):
        """Force une synchronisation complète de toutes les municipalités"""
        try:
            _logger.info("Début de la synchronisation forcée complète")
            
            municipalities = self._get_active_municipalities()
            results = []
            
            for source_muni in municipalities:
                for target_muni in municipalities:
                    if source_muni != target_muni:
                        for data_type in self.replication_data_types:
                            result = self.replicate_data(
                                source_muni, target_muni, data_type, force_sync=True
                            )
                            results.append({
                                'source': source_muni,
                                'target': target_muni,
                                'data_type': data_type,
                                'success': result['success'],
                                'records_processed': result.get('records_processed', 0)
                            })
            
            successful_syncs = [r for r in results if r['success']]
            failed_syncs = [r for r in results if not r['success']]
            
            return {
                'success': True,
                'total_syncs': len(results),
                'successful_syncs': len(successful_syncs),
                'failed_syncs': len(failed_syncs),
                'results': results
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }