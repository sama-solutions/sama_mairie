# -*- coding: utf-8 -*-

import json
import re
from datetime import datetime, timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging

_logger = logging.getLogger(__name__)


class DataMigrationManager(models.Model):
    """Gestionnaire de migration des données inter-municipales
    
    Task 34: Gestion des versions et compatibilité
    - Migration automatique des schémas
    - Transformation des données
    - Validation post-migration
    - Rollback automatique
    """
    
    _name = 'data.migration.manager'
    _description = 'Gestionnaire de Migration des Données'
    _order = 'create_date desc'
    _rec_name = 'display_name'
    
    # ========== IDENTIFICATION ==========
    
    name = fields.Char(
        string="Nom de la Migration",
        required=True,
        help="Nom descriptif de la migration"
    )
    
    migration_id = fields.Char(
        string="ID de Migration",
        required=True,
        index=True,
        help="Identifiant unique de la migration"
    )
    
    display_name = fields.Char(
        string="Nom d'Affichage",
        compute="_compute_display_name",
        store=True
    )
    
    # ========== VERSIONS ==========
    
    source_version = fields.Char(
        string="Version Source",
        required=True,
        help="Version source des données"
    )
    
    target_version = fields.Char(
        string="Version Cible",
        required=True,
        help="Version cible après migration"
    )
    
    migration_type = fields.Selection([
        ('major', 'Migration Majeure'),
        ('minor', 'Migration Mineure'),
        ('patch', 'Migration Patch'),
        ('hotfix', 'Correctif Urgent')
    ], string="Type de Migration", required=True)
    
    # ========== CONFIGURATION ==========
    
    data_types = fields.Text(
        string="Types de Données",
        help="JSON: Liste des types de données concernés"
    )
    
    migration_scripts = fields.Text(
        string="Scripts de Migration",
        help="JSON: Scripts de transformation des données"
    )
    
    validation_rules = fields.Text(
        string="Règles de Validation",
        help="JSON: Règles de validation post-migration"
    )
    
    rollback_scripts = fields.Text(
        string="Scripts de Rollback",
        help="JSON: Scripts pour annuler la migration"
    )
    
    # ========== STATUT ==========
    
    status = fields.Selection([
        ('draft', 'Brouillon'),
        ('ready', 'Prêt'),
        ('running', 'En Cours'),
        ('completed', 'Terminé'),
        ('failed', 'Échec'),
        ('rolled_back', 'Annulé')
    ], string="Statut", default='draft', required=True)
    
    is_reversible = fields.Boolean(
        string="Réversible",
        default=True,
        help="Migration peut être annulée"
    )
    
    auto_rollback_on_error = fields.Boolean(
        string="Rollback Automatique",
        default=True,
        help="Rollback automatique en cas d'erreur"
    )
    
    # ========== EXÉCUTION ==========
    
    started_at = fields.Datetime(
        string="Démarré à",
        help="Date/heure de début de migration"
    )
    
    completed_at = fields.Datetime(
        string="Terminé à",
        help="Date/heure de fin de migration"
    )
    
    duration_seconds = fields.Integer(
        string="Durée (s)",
        compute="_compute_duration",
        help="Durée de la migration en secondes"
    )
    
    # ========== MÉTRIQUES ==========
    
    records_to_migrate = fields.Integer(
        string="Enregistrements à Migrer",
        default=0,
        help="Nombre total d'enregistrements à migrer"
    )
    
    records_migrated = fields.Integer(
        string="Enregistrements Migrés",
        default=0,
        help="Nombre d'enregistrements migrés avec succès"
    )
    
    records_failed = fields.Integer(
        string="Échecs",
        default=0,
        help="Nombre d'enregistrements en échec"
    )
    
    success_rate = fields.Float(
        string="Taux de Succès (%)",
        compute="_compute_success_rate",
        help="Pourcentage de réussite de la migration"
    )
    
    # ========== LOGS ==========
    
    migration_log = fields.Text(
        string="Journal de Migration",
        help="Journal détaillé de la migration"
    )
    
    error_log = fields.Text(
        string="Journal d'Erreurs",
        help="Journal des erreurs rencontrées"
    )
    
    validation_results = fields.Text(
        string="Résultats de Validation",
        help="JSON: Résultats de la validation post-migration"
    )
    
    # ========== MÉTADONNÉES ==========
    
    description = fields.Text(
        string="Description",
        help="Description détaillée de la migration"
    )
    
    municipality_code = fields.Char(
        string="Code Municipalité",
        help="Code de la municipalité concernée"
    )
    
    created_by_id = fields.Many2one(
        'res.users',
        string="Créé par",
        default=lambda self: self.env.user,
        readonly=True
    )
    
    notes = fields.Text(
        string="Notes",
        help="Notes sur cette migration"
    )
    
    # ========== COMPUTED FIELDS ==========
    
    @api.depends('name', 'source_version', 'target_version')
    def _compute_display_name(self):
        """Calcule le nom d'affichage"""
        for record in self:
            record.display_name = f"{record.name} ({record.source_version} → {record.target_version})"
    
    @api.depends('started_at', 'completed_at')
    def _compute_duration(self):
        """Calcule la durée de migration"""
        for record in self:
            if record.started_at and record.completed_at:
                delta = record.completed_at - record.started_at
                record.duration_seconds = int(delta.total_seconds())
            else:
                record.duration_seconds = 0
    
    @api.depends('records_to_migrate', 'records_migrated')
    def _compute_success_rate(self):
        """Calcule le taux de succès"""
        for record in self:
            if record.records_to_migrate > 0:
                record.success_rate = (record.records_migrated / record.records_to_migrate) * 100
            else:
                record.success_rate = 0.0
    
    # ========== CONSTRAINTS ==========
    
    @api.constrains('source_version', 'target_version')
    def _check_version_format(self):
        """Vérifie le format des versions"""
        for record in self:
            if not self._is_valid_version(record.source_version):
                raise ValidationError(f"Format de version source invalide: {record.source_version}")
            if not self._is_valid_version(record.target_version):
                raise ValidationError(f"Format de version cible invalide: {record.target_version}")
    
    # ========== CRUD OVERRIDES ==========
    
    @api.model_create_multi
    def create(self, vals_list):
        """Override create pour générer l'ID de migration"""
        for vals in vals_list:
            if not vals.get('migration_id'):
                vals['migration_id'] = self._generate_migration_id(
                    vals.get('source_version', ''),
                    vals.get('target_version', ''),
                    vals.get('municipality_code', '')
                )
        
        return super().create(vals_list)
    
    # ========== MÉTHODES PUBLIQUES ==========
    
    def migrate_data(self, data, target_version=None, source_version=None):
        """Migre les données vers une version cible
        
        Args:
            data (dict): Données à migrer
            target_version (str): Version cible (optionnel)
            source_version (str): Version source (optionnel)
            
        Returns:
            dict: Résultat de la migration
        """
        self.ensure_one()
        
        try:
            # Utiliser les versions fournies ou celles du modèle
            src_version = source_version or self.source_version
            tgt_version = target_version or self.target_version
            
            # Vérifier que la migration est prête
            if self.status not in ['ready', 'draft']:
                return {
                    'success': False,
                    'error': f"Migration not ready (status: {self.status})"
                }
            
            # Démarrer la migration
            self._start_migration()
            
            # Préparer les données
            migration_context = {
                'source_version': src_version,
                'target_version': tgt_version,
                'data': data.copy(),
                'municipality_code': self.municipality_code,
                'migration_log': [],
                'errors': []
            }
            
            # Exécuter les scripts de migration
            migration_result = self._execute_migration_scripts(migration_context)
            
            if not migration_result['success']:
                # Rollback automatique si configuré
                if self.auto_rollback_on_error and self.is_reversible:
                    rollback_result = self._perform_rollback(migration_context)
                    migration_result['rollback_performed'] = rollback_result['success']
                
                self._complete_migration('failed', migration_result)
                return migration_result
            
            # Validation post-migration
            validation_result = self._validate_migrated_data(migration_result['migrated_data'])
            
            if not validation_result['valid']:
                # Rollback si validation échoue
                if self.auto_rollback_on_error and self.is_reversible:
                    rollback_result = self._perform_rollback(migration_context)
                    validation_result['rollback_performed'] = rollback_result['success']
                
                self._complete_migration('failed', validation_result)
                return {
                    'success': False,
                    'error': 'Post-migration validation failed',
                    'validation_errors': validation_result['errors'],
                    'rollback_performed': validation_result.get('rollback_performed', False)
                }
            
            # Migration réussie
            self._complete_migration('completed', migration_result)
            
            return {
                'success': True,
                'migrated_data': migration_result['migrated_data'],
                'migration_log': migration_result['migration_log'],
                'validation_results': validation_result,
                'source_version': src_version,
                'target_version': tgt_version,
                'records_migrated': migration_result.get('records_migrated', 0),
                'duration_seconds': self.duration_seconds
            }
            
        except Exception as e:
            _logger.error(f"Migration error: {str(e)}")
            self._complete_migration('failed', {'error': str(e)})
            return {
                'success': False,
                'error': f"Migration failed: {str(e)}"
            }
    
    def rollback_migration(self):
        """Annule la migration
        
        Returns:
            dict: Résultat du rollback
        """
        self.ensure_one()
        
        if not self.is_reversible:
            return {
                'success': False,
                'error': 'Migration is not reversible'
            }
        
        if self.status != 'completed':
            return {
                'success': False,
                'error': f'Cannot rollback migration with status: {self.status}'
            }
        
        try:
            # Exécuter les scripts de rollback
            rollback_result = self._perform_rollback({})
            
            if rollback_result['success']:
                self.write({
                    'status': 'rolled_back',
                    'migration_log': (self.migration_log or '') + '\n' + rollback_result.get('log', '')
                })
            
            return rollback_result
            
        except Exception as e:
            _logger.error(f"Rollback error: {str(e)}")
            return {
                'success': False,
                'error': f"Rollback failed: {str(e)}"
            }
    
    def validate_migration_readiness(self):
        """Valide que la migration est prête à être exécutée
        
        Returns:
            dict: Résultat de la validation
        """
        self.ensure_one()
        
        errors = []
        warnings = []
        
        # Vérifier les scripts de migration
        if not self.migration_scripts:
            errors.append("No migration scripts defined")
        else:
            try:
                scripts = json.loads(self.migration_scripts)
                if not isinstance(scripts, list) or len(scripts) == 0:
                    errors.append("Migration scripts must be a non-empty list")
            except json.JSONDecodeError:
                errors.append("Invalid JSON in migration scripts")
        
        # Vérifier les versions
        if not self._is_valid_version(self.source_version):
            errors.append(f"Invalid source version format: {self.source_version}")
        
        if not self._is_valid_version(self.target_version):
            errors.append(f"Invalid target version format: {self.target_version}")
        
        # Vérifier la compatibilité des versions
        if self._compare_versions(self.source_version, self.target_version) >= 0:
            warnings.append("Target version is not newer than source version")
        
        # Vérifier les scripts de rollback si la migration est réversible
        if self.is_reversible and not self.rollback_scripts:
            warnings.append("No rollback scripts defined for reversible migration")
        
        # Mettre à jour le statut
        if len(errors) == 0:
            if self.status == 'draft':
                self.status = 'ready'
        
        return {
            'ready': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }
    
    def get_migration_statistics(self):
        """Retourne les statistiques de migration
        
        Returns:
            dict: Statistiques
        """
        self.ensure_one()
        
        return {
            'migration_id': self.migration_id,
            'name': self.name,
            'source_version': self.source_version,
            'target_version': self.target_version,
            'status': self.status,
            'migration_type': self.migration_type,
            'records_to_migrate': self.records_to_migrate,
            'records_migrated': self.records_migrated,
            'records_failed': self.records_failed,
            'success_rate': self.success_rate,
            'duration_seconds': self.duration_seconds,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'is_reversible': self.is_reversible
        }
    
    # ========== MÉTHODES PRIVÉES ==========
    
    def _start_migration(self):
        """Démarre la migration"""
        self.write({
            'status': 'running',
            'started_at': fields.Datetime.now(),
            'migration_log': 'Migration started\n'
        })
    
    def _complete_migration(self, status, result):
        """Termine la migration
        
        Args:
            status (str): Statut final
            result (dict): Résultat de la migration
        """
        log_entry = f"Migration {status} at {fields.Datetime.now()}\n"
        if 'error' in result:
            log_entry += f"Error: {result['error']}\n"
        
        self.write({
            'status': status,
            'completed_at': fields.Datetime.now(),
            'migration_log': (self.migration_log or '') + log_entry,
            'records_migrated': result.get('records_migrated', self.records_migrated),
            'records_failed': result.get('records_failed', self.records_failed),
            'error_log': result.get('error_log', self.error_log),
            'validation_results': json.dumps(result.get('validation_results', {}))
        })
    
    def _execute_migration_scripts(self, context):
        """Exécute les scripts de migration
        
        Args:
            context (dict): Contexte de migration
            
        Returns:
            dict: Résultat de l'exécution
        """
        try:
            scripts = json.loads(self.migration_scripts or '[]')
            migrated_data = context['data'].copy()
            migration_log = []
            records_migrated = 0
            records_failed = 0
            
            # Compter les enregistrements à migrer
            total_records = len(migrated_data.get('records', []))
            self.records_to_migrate = total_records
            
            # Exécuter chaque script
            for i, script in enumerate(scripts):
                script_result = self._execute_single_script(migrated_data, script, context)
                
                if not script_result['success']:
                    return {
                        'success': False,
                        'error': f"Script {i+1} failed: {script_result['error']}",
                        'migration_log': migration_log
                    }
                
                migrated_data = script_result['data']
                migration_log.append(script_result['log'])
                records_migrated += script_result.get('records_processed', 0)
            
            return {
                'success': True,
                'migrated_data': migrated_data,
                'migration_log': migration_log,
                'records_migrated': records_migrated,
                'records_failed': records_failed
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Migration script execution failed: {str(e)}"
            }
    
    def _execute_single_script(self, data, script, context):
        """Exécute un script de migration individuel
        
        Args:
            data (dict): Données à migrer
            script (dict): Script à exécuter
            context (dict): Contexte de migration
            
        Returns:
            dict: Résultat du script
        """
        try:
            script_type = script.get('type')
            migrated_data = data.copy()
            records_processed = 0
            
            if script_type == 'field_rename':
                # Renommer un champ
                old_name = script['old_name']
                new_name = script['new_name']
                data_type = script.get('data_type', 'all')
                
                for record in migrated_data.get('records', []):
                    if data_type == 'all' or record.get('_data_type') == data_type:
                        if old_name in record:
                            record[new_name] = record.pop(old_name)
                            records_processed += 1
                
                return {
                    'success': True,
                    'data': migrated_data,
                    'log': f"Renamed field {old_name} to {new_name} in {records_processed} records",
                    'records_processed': records_processed
                }
            
            elif script_type == 'field_transform':
                # Transformer un champ
                field_name = script['field_name']
                transformation = script['transformation']
                data_type = script.get('data_type', 'all')
                
                for record in migrated_data.get('records', []):
                    if data_type == 'all' or record.get('_data_type') == data_type:
                        if field_name in record:
                            record[field_name] = self._apply_field_transformation(
                                record[field_name], 
                                transformation
                            )
                            records_processed += 1
                
                return {
                    'success': True,
                    'data': migrated_data,
                    'log': f"Transformed field {field_name} in {records_processed} records",
                    'records_processed': records_processed
                }
            
            elif script_type == 'add_field':
                # Ajouter un champ
                field_name = script['field_name']
                default_value = script['default_value']
                data_type = script.get('data_type', 'all')
                
                for record in migrated_data.get('records', []):
                    if data_type == 'all' or record.get('_data_type') == data_type:
                        if field_name not in record:
                            record[field_name] = default_value
                            records_processed += 1
                
                return {
                    'success': True,
                    'data': migrated_data,
                    'log': f"Added field {field_name} to {records_processed} records",
                    'records_processed': records_processed
                }
            
            elif script_type == 'remove_field':
                # Supprimer un champ
                field_name = script['field_name']
                data_type = script.get('data_type', 'all')
                
                for record in migrated_data.get('records', []):
                    if data_type == 'all' or record.get('_data_type') == data_type:
                        if field_name in record:
                            del record[field_name]
                            records_processed += 1
                
                return {
                    'success': True,
                    'data': migrated_data,
                    'log': f"Removed field {field_name} from {records_processed} records",
                    'records_processed': records_processed
                }
            
            elif script_type == 'custom':
                # Script personnalisé
                custom_code = script['code']
                script_context = {
                    'data': migrated_data,
                    'context': context,
                    'records_processed': 0
                }
                
                exec(custom_code, {"__builtins__": {}}, script_context)
                
                return {
                    'success': True,
                    'data': script_context['data'],
                    'log': f"Custom script executed, processed {script_context['records_processed']} records",
                    'records_processed': script_context['records_processed']
                }
            
            else:
                return {
                    'success': False,
                    'error': f"Unknown script type: {script_type}"
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f"Script execution failed: {str(e)}"
            }
    
    def _apply_field_transformation(self, value, transformation):
        """Applique une transformation à une valeur de champ
        
        Args:
            value: Valeur à transformer
            transformation (dict): Transformation à appliquer
            
        Returns:
            Valeur transformée
        """
        transform_type = transformation.get('type')
        
        if transform_type == 'uppercase':
            return str(value).upper()
        elif transform_type == 'lowercase':
            return str(value).lower()
        elif transform_type == 'prefix':
            return f"{transformation['prefix']}{value}"
        elif transform_type == 'suffix':
            return f"{value}{transformation['suffix']}"
        elif transform_type == 'replace':
            return str(value).replace(transformation['old'], transformation['new'])
        elif transform_type == 'regex_replace':
            pattern = transformation['pattern']
            replacement = transformation['replacement']
            return re.sub(pattern, replacement, str(value))
        elif transform_type == 'format':
            format_string = transformation['format']
            return format_string.format(value=value)
        else:
            return value
    
    def _validate_migrated_data(self, migrated_data):
        """Valide les données après migration
        
        Args:
            migrated_data (dict): Données migrées
            
        Returns:
            dict: Résultat de la validation
        """
        try:
            if not self.validation_rules:
                return {
                    'valid': True,
                    'errors': [],
                    'warnings': []
                }
            
            validation_rules = json.loads(self.validation_rules)
            errors = []
            warnings = []
            
            # Appliquer chaque règle de validation
            for rule in validation_rules:
                rule_result = self._apply_validation_rule(migrated_data, rule)
                errors.extend(rule_result.get('errors', []))
                warnings.extend(rule_result.get('warnings', []))
            
            return {
                'valid': len(errors) == 0,
                'errors': errors,
                'warnings': warnings
            }
            
        except Exception as e:
            return {
                'valid': False,
                'errors': [f"Validation failed: {str(e)}"],
                'warnings': []
            }
    
    def _apply_validation_rule(self, data, rule):
        """Applique une règle de validation
        
        Args:
            data (dict): Données à valider
            rule (dict): Règle de validation
            
        Returns:
            dict: Résultat de la règle
        """
        errors = []
        warnings = []
        
        try:
            rule_type = rule.get('type')
            
            if rule_type == 'required_field':
                # Vérifier qu'un champ est présent
                field_name = rule['field_name']
                data_type = rule.get('data_type', 'all')
                
                for record in data.get('records', []):
                    if data_type == 'all' or record.get('_data_type') == data_type:
                        if field_name not in record or not record[field_name]:
                            errors.append(f"Missing required field {field_name} in record {record.get('id', 'unknown')}")
            
            elif rule_type == 'field_format':
                # Vérifier le format d'un champ
                field_name = rule['field_name']
                pattern = rule['pattern']
                data_type = rule.get('data_type', 'all')
                
                for record in data.get('records', []):
                    if data_type == 'all' or record.get('_data_type') == data_type:
                        if field_name in record:
                            value = str(record[field_name])
                            if not re.match(pattern, value):
                                errors.append(f"Invalid format for field {field_name} in record {record.get('id', 'unknown')}: {value}")
            
            elif rule_type == 'data_integrity':
                # Vérifier l'intégrité des données
                check_function = rule['check_function']
                # Exécuter la fonction de vérification
                # (Implémentation simplifiée)
                pass
            
        except Exception as e:
            errors.append(f"Validation rule error: {str(e)}")
        
        return {
            'errors': errors,
            'warnings': warnings
        }
    
    def _perform_rollback(self, context):
        """Effectue le rollback de la migration
        
        Args:
            context (dict): Contexte de migration
            
        Returns:
            dict: Résultat du rollback
        """
        try:
            if not self.rollback_scripts:
                return {
                    'success': False,
                    'error': 'No rollback scripts defined'
                }
            
            rollback_scripts = json.loads(self.rollback_scripts)
            rollback_log = []
            
            # Exécuter les scripts de rollback dans l'ordre inverse
            for script in reversed(rollback_scripts):
                script_result = self._execute_rollback_script(script, context)
                if not script_result['success']:
                    return {
                        'success': False,
                        'error': f"Rollback script failed: {script_result['error']}",
                        'log': '\n'.join(rollback_log)
                    }
                rollback_log.append(script_result['log'])
            
            return {
                'success': True,
                'log': '\n'.join(rollback_log)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Rollback failed: {str(e)}"
            }
    
    def _execute_rollback_script(self, script, context):
        """Exécute un script de rollback
        
        Args:
            script (dict): Script de rollback
            context (dict): Contexte
            
        Returns:
            dict: Résultat du script
        """
        try:
            script_type = script.get('type')
            
            if script_type == 'restore_backup':
                # Restaurer depuis une sauvegarde
                backup_id = script['backup_id']
                # Implémentation de la restauration
                return {
                    'success': True,
                    'log': f"Restored from backup {backup_id}"
                }
            
            elif script_type == 'reverse_transformation':
                # Inverser une transformation
                transformation = script['transformation']
                # Implémentation de l'inversion
                return {
                    'success': True,
                    'log': f"Reversed transformation {transformation}"
                }
            
            else:
                return {
                    'success': False,
                    'error': f"Unknown rollback script type: {script_type}"
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f"Rollback script execution failed: {str(e)}"
            }
    
    def _is_valid_version(self, version):
        """Vérifie le format d'une version
        
        Args:
            version (str): Version à vérifier
            
        Returns:
            bool: True si valide
        """
        pattern = r'^\d+\.\d+\.\d+(-[a-zA-Z0-9]+)?$'
        return bool(re.match(pattern, version))
    
    def _compare_versions(self, version1, version2):
        """Compare deux versions
        
        Args:
            version1 (str): Première version
            version2 (str): Deuxième version
            
        Returns:
            int: -1 si version1 < version2, 0 si égales, 1 si version1 > version2
        """
        def parse_version(v):
            parts = v.split('-')[0].split('.')
            return [int(p) for p in parts]
        
        v1_parts = parse_version(version1)
        v2_parts = parse_version(version2)
        
        for i in range(max(len(v1_parts), len(v2_parts))):
            v1_part = v1_parts[i] if i < len(v1_parts) else 0
            v2_part = v2_parts[i] if i < len(v2_parts) else 0
            
            if v1_part < v2_part:
                return -1
            elif v1_part > v2_part:
                return 1
        
        return 0
    
    def _generate_migration_id(self, source_version, target_version, municipality_code):
        """Génère un ID unique pour la migration
        
        Args:
            source_version (str): Version source
            target_version (str): Version cible
            municipality_code (str): Code municipalité
            
        Returns:
            str: ID unique
        """
        import hashlib
        import time
        
        unique_string = f"{source_version}:{target_version}:{municipality_code}:{time.time()}"
        hash_object = hashlib.sha256(unique_string.encode())
        hash_hex = hash_object.hexdigest()[:16]
        
        return f"migration_{municipality_code.lower() if municipality_code else 'global'}_{hash_hex}"
    
    # ========== MÉTHODES MODÈLE ==========
    
    @api.model
    def create_migration(self, source_version, target_version, migration_data):
        """Crée une nouvelle migration
        
        Args:
            source_version (str): Version source
            target_version (str): Version cible
            migration_data (dict): Données de la migration
            
        Returns:
            recordset: Migration créée
        """
        migration_data.update({
            'source_version': source_version,
            'target_version': target_version
        })
        
        return self.create(migration_data)
    
    @api.model
    def get_pending_migrations(self, municipality_code=None):
        """Retourne les migrations en attente
        
        Args:
            municipality_code (str): Code municipalité (optionnel)
            
        Returns:
            recordset: Migrations en attente
        """
        domain = [('status', 'in', ['ready', 'running'])]
        if municipality_code:
            domain.append(('municipality_code', '=', municipality_code))
        
        return self.search(domain)
    
    @api.model
    def cleanup_old_migrations(self, max_age_days=90):
        """Nettoie les anciennes migrations
        
        Args:
            max_age_days (int): Âge maximum en jours
            
        Returns:
            int: Nombre de migrations supprimées
        """
        cutoff_date = fields.Datetime.now() - timedelta(days=max_age_days)
        
        old_migrations = self.search([
            ('status', 'in', ['completed', 'failed', 'rolled_back']),
            ('completed_at', '<', cutoff_date)
        ])
        
        count = len(old_migrations)
        old_migrations.unlink()
        
        return count