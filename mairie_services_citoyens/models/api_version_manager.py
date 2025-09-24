# -*- coding: utf-8 -*-

import json
import re
from datetime import datetime, timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging

_logger = logging.getLogger(__name__)


class APIVersionManager(models.Model):
    """Gestionnaire des versions d'API pour la réplication inter-municipale
    
    Task 34: Gestion des versions et compatibilité
    - Versioning sémantique des API
    - Compatibilité ascendante/descendante
    - Migration automatique des schémas
    - Gestion des dépréciations
    """
    
    _name = 'api.version.manager'
    _description = 'Gestionnaire des Versions API'
    _order = 'version_number desc'
    _rec_name = 'display_name'
    
    # ========== IDENTIFICATION ==========
    
    name = fields.Char(
        string="Nom de la Version",
        required=True,
        help="Nom descriptif de la version"
    )
    
    version_number = fields.Char(
        string="Numéro de Version",
        required=True,
        index=True,
        help="Version sémantique (ex: 1.2.3)"
    )
    
    display_name = fields.Char(
        string="Nom d'Affichage",
        compute="_compute_display_name",
        store=True
    )
    
    # ========== VERSIONING ==========
    
    major_version = fields.Integer(
        string="Version Majeure",
        compute="_compute_version_parts",
        store=True,
        help="Numéro de version majeure"
    )
    
    minor_version = fields.Integer(
        string="Version Mineure",
        compute="_compute_version_parts",
        store=True,
        help="Numéro de version mineure"
    )
    
    patch_version = fields.Integer(
        string="Version Patch",
        compute="_compute_version_parts",
        store=True,
        help="Numéro de version patch"
    )
    
    pre_release = fields.Char(
        string="Pré-release",
        compute="_compute_version_parts",
        store=True,
        help="Identifiant de pré-release (alpha, beta, rc)"
    )
    
    # ========== STATUT ==========
    
    status = fields.Selection([
        ('development', 'Développement'),
        ('testing', 'Test'),
        ('stable', 'Stable'),
        ('deprecated', 'Dépréciée'),
        ('obsolete', 'Obsolète')
    ], string="Statut", default='development', required=True)
    
    is_current = fields.Boolean(
        string="Version Actuelle",
        default=False,
        help="Version actuellement utilisée"
    )
    
    is_supported = fields.Boolean(
        string="Supportée",
        compute="_compute_support_status",
        store=True,
        help="Version encore supportée"
    )
    
    # ========== COMPATIBILITÉ ==========
    
    backward_compatible_versions = fields.Text(
        string="Versions Compatibles Descendantes",
        help="JSON: Liste des versions compatibles descendantes"
    )
    
    forward_compatible_versions = fields.Text(
        string="Versions Compatibles Ascendantes",
        help="JSON: Liste des versions compatibles ascendantes"
    )
    
    breaking_changes = fields.Text(
        string="Changements Incompatibles",
        help="JSON: Liste des changements incompatibles"
    )
    
    migration_required_from = fields.Text(
        string="Migration Requise Depuis",
        help="JSON: Versions nécessitant une migration"
    )
    
    # ========== SCHÉMA ==========
    
    schema_definition = fields.Text(
        string="Définition du Schéma",
        help="JSON: Définition complète du schéma de données"
    )
    
    schema_changes = fields.Text(
        string="Changements de Schéma",
        help="JSON: Changements par rapport à la version précédente"
    )
    
    migration_scripts = fields.Text(
        string="Scripts de Migration",
        help="JSON: Scripts de migration automatique"
    )
    
    # ========== DATES ==========
    
    release_date = fields.Datetime(
        string="Date de Release",
        default=fields.Datetime.now,
        help="Date de publication de la version"
    )
    
    deprecation_date = fields.Datetime(
        string="Date de Dépréciation",
        help="Date à partir de laquelle la version est dépréciée"
    )
    
    end_of_life_date = fields.Datetime(
        string="Fin de Vie",
        help="Date de fin de support de la version"
    )
    
    # ========== MÉTRIQUES ==========
    
    usage_count = fields.Integer(
        string="Nombre d'Utilisations",
        default=0,
        help="Nombre de fois que cette version a été utilisée"
    )
    
    municipality_count = fields.Integer(
        string="Nombre de Municipalités",
        compute="_compute_municipality_usage",
        help="Nombre de municipalités utilisant cette version"
    )
    
    last_used = fields.Datetime(
        string="Dernière Utilisation",
        help="Dernière fois que cette version a été utilisée"
    )
    
    # ========== MÉTADONNÉES ==========
    
    description = fields.Text(
        string="Description",
        help="Description détaillée de la version"
    )
    
    changelog = fields.Text(
        string="Journal des Changements",
        help="Liste détaillée des changements"
    )
    
    documentation_url = fields.Char(
        string="URL Documentation",
        help="Lien vers la documentation de cette version"
    )
    
    created_by_id = fields.Many2one(
        'res.users',
        string="Créé par",
        default=lambda self: self.env.user,
        readonly=True
    )
    
    notes = fields.Text(
        string="Notes",
        help="Notes internes sur cette version"
    )
    
    # ========== COMPUTED FIELDS ==========
    
    @api.depends('name', 'version_number', 'status')
    def _compute_display_name(self):
        """Calcule le nom d'affichage"""
        for record in self:
            status_badge = ""
            if record.status == 'stable':
                status_badge = " ✅"
            elif record.status == 'deprecated':
                status_badge = " ⚠️"
            elif record.status == 'obsolete':
                status_badge = " ❌"
            
            record.display_name = f"{record.name} v{record.version_number}{status_badge}"
    
    @api.depends('version_number')
    def _compute_version_parts(self):
        """Décompose le numéro de version en parties"""
        for record in self:
            if record.version_number:
                parts = record._parse_version(record.version_number)
                record.major_version = parts['major']
                record.minor_version = parts['minor']
                record.patch_version = parts['patch']
                record.pre_release = parts['pre_release']
            else:
                record.major_version = 0
                record.minor_version = 0
                record.patch_version = 0
                record.pre_release = ""
    
    @api.depends('status', 'end_of_life_date')
    def _compute_support_status(self):
        """Calcule le statut de support"""
        now = fields.Datetime.now()
        for record in self:
            if record.status == 'obsolete':
                record.is_supported = False
            elif record.end_of_life_date and record.end_of_life_date < now:
                record.is_supported = False
            else:
                record.is_supported = record.status in ['development', 'testing', 'stable', 'deprecated']
    
    def _compute_municipality_usage(self):
        """Calcule le nombre de municipalités utilisant cette version"""
        for record in self:
            # Compter les municipalités utilisant cette version
            usage_logs = self.env['api.usage.log'].search([
                ('api_version', '=', record.version_number)
            ])
            record.municipality_count = len(usage_logs.mapped('municipality_code'))
    
    # ========== CONSTRAINTS ==========
    
    @api.constrains('version_number')
    def _check_version_format(self):
        """Vérifie le format de la version"""
        for record in self:
            if record.version_number and not record._is_valid_version_format(record.version_number):
                raise ValidationError(
                    _("Format de version invalide. Utilisez le format sémantique (ex: 1.2.3)")
                )
    
    @api.constrains('is_current')
    def _check_single_current_version(self):
        """Vérifie qu'il n'y a qu'une seule version actuelle"""
        for record in self:
            if record.is_current:
                other_current = self.search([
                    ('is_current', '=', True),
                    ('id', '!=', record.id)
                ])
                if other_current:
                    raise ValidationError(
                        _("Il ne peut y avoir qu'une seule version actuelle")
                    )
    
    # ========== CRUD OVERRIDES ==========
    
    @api.model_create_multi
    def create(self, vals_list):
        """Override create pour validation"""
        for vals in vals_list:
            # Générer le nom si non fourni
            if not vals.get('name') and vals.get('version_number'):
                vals['name'] = f"API Version {vals['version_number']}"
        
        return super().create(vals_list)
    
    def write(self, vals):
        """Override write pour gestion des changements"""
        # Si on marque comme version actuelle, démarquer les autres
        if vals.get('is_current'):
            self.search([('is_current', '=', True)]).write({'is_current': False})
        
        return super().write(vals)
    
    # ========== MÉTHODES PUBLIQUES ==========
    
    def check_compatibility(self, target_version, municipality_code=None):
        """Vérifie la compatibilité avec une version cible
        
        Args:
            target_version (str): Version à vérifier
            municipality_code (str): Code de la municipalité (optionnel)
            
        Returns:
            dict: Résultat de la vérification
        """
        self.ensure_one()
        
        try:
            # Trouver la version cible
            target_version_record = self.search([('version_number', '=', target_version)])
            if not target_version_record:
                return {
                    'compatible': False,
                    'error': f"Version {target_version} not found",
                    'current_version': self.version_number
                }
            
            # Vérifier la compatibilité
            compatibility_result = self._check_version_compatibility(target_version_record)
            
            # Enregistrer l'utilisation
            if municipality_code:
                self._log_version_usage(municipality_code)
            
            return compatibility_result
            
        except Exception as e:
            _logger.error(f"Compatibility check error: {str(e)}")
            return {
                'compatible': False,
                'error': f"Compatibility check failed: {str(e)}",
                'current_version': self.version_number
            }
    
    def get_migration_path(self, target_version):
        """Obtient le chemin de migration vers une version cible
        
        Args:
            target_version (str): Version cible
            
        Returns:
            dict: Chemin de migration
        """
        self.ensure_one()
        
        try:
            target_record = self.search([('version_number', '=', target_version)])
            if not target_record:
                return {
                    'success': False,
                    'error': f"Target version {target_version} not found"
                }
            
            # Calculer le chemin de migration
            migration_path = self._calculate_migration_path(target_record)
            
            return {
                'success': True,
                'source_version': self.version_number,
                'target_version': target_version,
                'migration_path': migration_path,
                'migration_required': len(migration_path) > 0,
                'estimated_duration': self._estimate_migration_duration(migration_path)
            }
            
        except Exception as e:
            _logger.error(f"Migration path calculation error: {str(e)}")
            return {
                'success': False,
                'error': f"Migration path calculation failed: {str(e)}"
            }
    
    def perform_migration(self, data, target_version):
        """Effectue la migration des données vers une version cible
        
        Args:
            data (dict): Données à migrer
            target_version (str): Version cible
            
        Returns:
            dict: Résultat de la migration
        """
        self.ensure_one()
        
        try:
            # Obtenir le chemin de migration
            migration_path_result = self.get_migration_path(target_version)
            if not migration_path_result['success']:
                return migration_path_result
            
            migration_path = migration_path_result['migration_path']
            migrated_data = data.copy()
            migration_log = []
            
            # Appliquer chaque étape de migration
            for step in migration_path:
                step_result = self._apply_migration_step(migrated_data, step)
                if not step_result['success']:
                    return {
                        'success': False,
                        'error': f"Migration step failed: {step_result['error']}",
                        'migration_log': migration_log
                    }
                
                migrated_data = step_result['data']
                migration_log.append(step_result['log'])
            
            return {
                'success': True,
                'migrated_data': migrated_data,
                'migration_log': migration_log,
                'source_version': self.version_number,
                'target_version': target_version
            }
            
        except Exception as e:
            _logger.error(f"Data migration error: {str(e)}")
            return {
                'success': False,
                'error': f"Migration failed: {str(e)}"
            }
    
    def deprecate_version(self, deprecation_date=None, end_of_life_date=None):
        """Déprécier cette version
        
        Args:
            deprecation_date (datetime): Date de dépréciation
            end_of_life_date (datetime): Date de fin de vie
        """
        self.ensure_one()
        
        self.write({
            'status': 'deprecated',
            'deprecation_date': deprecation_date or fields.Datetime.now(),
            'end_of_life_date': end_of_life_date or (fields.Datetime.now() + timedelta(days=365))
        })
        
        # Notifier les municipalités utilisant cette version
        self._notify_deprecation()
    
    def get_version_statistics(self):
        """Retourne les statistiques d'utilisation de cette version
        
        Returns:
            dict: Statistiques
        """
        self.ensure_one()
        
        return {
            'version_number': self.version_number,
            'status': self.status,
            'usage_count': self.usage_count,
            'municipality_count': self.municipality_count,
            'last_used': self.last_used.isoformat() if self.last_used else None,
            'is_supported': self.is_supported,
            'release_date': self.release_date.isoformat() if self.release_date else None,
            'deprecation_date': self.deprecation_date.isoformat() if self.deprecation_date else None,
            'end_of_life_date': self.end_of_life_date.isoformat() if self.end_of_life_date else None
        }
    
    # ========== MÉTHODES PRIVÉES ==========
    
    def _parse_version(self, version_string):
        """Parse une chaîne de version sémantique
        
        Args:
            version_string (str): Version à parser
            
        Returns:
            dict: Parties de la version
        """
        pattern = r'^(\d+)\.(\d+)\.(\d+)(?:-([a-zA-Z0-9]+))?$'
        match = re.match(pattern, version_string)
        
        if match:
            return {
                'major': int(match.group(1)),
                'minor': int(match.group(2)),
                'patch': int(match.group(3)),
                'pre_release': match.group(4) or ""
            }
        else:
            return {
                'major': 0,
                'minor': 0,
                'patch': 0,
                'pre_release': ""
            }
    
    def _is_valid_version_format(self, version):
        """Vérifie le format d'une version
        
        Args:
            version (str): Version à vérifier
            
        Returns:
            bool: True si valide
        """
        pattern = r'^\d+\.\d+\.\d+(-[a-zA-Z0-9]+)?$'
        return bool(re.match(pattern, version))
    
    def _check_version_compatibility(self, target_version_record):
        """Vérifie la compatibilité entre deux versions
        
        Args:
            target_version_record (recordset): Version cible
            
        Returns:
            dict: Résultat de compatibilité
        """
        # Compatibilité basée sur les versions majeures
        if self.major_version == target_version_record.major_version:
            # Même version majeure = compatible
            return {
                'compatible': True,
                'current_version': self.version_number,
                'target_version': target_version_record.version_number,
                'migration_required': False,
                'compatibility_level': 'full'
            }
        elif self.major_version < target_version_record.major_version:
            # Version majeure plus ancienne = migration requise
            return {
                'compatible': True,
                'current_version': self.version_number,
                'target_version': target_version_record.version_number,
                'migration_required': True,
                'compatibility_level': 'migration_required'
            }
        else:
            # Version majeure plus récente = incompatible
            return {
                'compatible': False,
                'current_version': self.version_number,
                'target_version': target_version_record.version_number,
                'error': 'Target version is older than current version',
                'compatibility_level': 'incompatible'
            }
    
    def _calculate_migration_path(self, target_version_record):
        """Calcule le chemin de migration vers une version cible
        
        Args:
            target_version_record (recordset): Version cible
            
        Returns:
            list: Étapes de migration
        """
        migration_path = []
        
        # Si même version majeure, pas de migration nécessaire
        if self.major_version == target_version_record.major_version:
            return migration_path
        
        # Trouver toutes les versions intermédiaires
        intermediate_versions = self.search([
            ('major_version', '>', self.major_version),
            ('major_version', '<=', target_version_record.major_version),
            ('status', 'in', ['stable', 'deprecated'])
        ], order='major_version, minor_version, patch_version')
        
        # Créer les étapes de migration
        for version in intermediate_versions:
            if version.migration_scripts:
                try:
                    scripts = json.loads(version.migration_scripts)
                    migration_path.append({
                        'from_version': self.version_number,
                        'to_version': version.version_number,
                        'scripts': scripts,
                        'breaking_changes': json.loads(version.breaking_changes or '[]')
                    })
                except json.JSONDecodeError:
                    pass
        
        return migration_path
    
    def _apply_migration_step(self, data, migration_step):
        """Applique une étape de migration
        
        Args:
            data (dict): Données à migrer
            migration_step (dict): Étape de migration
            
        Returns:
            dict: Résultat de l'étape
        """
        try:
            migrated_data = data.copy()
            log_entries = []
            
            # Appliquer chaque script de migration
            for script in migration_step.get('scripts', []):
                script_result = self._execute_migration_script(migrated_data, script)
                if not script_result['success']:
                    return {
                        'success': False,
                        'error': script_result['error']
                    }
                
                migrated_data = script_result['data']
                log_entries.append(script_result['log'])
            
            return {
                'success': True,
                'data': migrated_data,
                'log': {
                    'step': migration_step,
                    'entries': log_entries
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"Migration step execution failed: {str(e)}"
            }
    
    def _execute_migration_script(self, data, script):
        """Exécute un script de migration
        
        Args:
            data (dict): Données à migrer
            script (dict): Script de migration
            
        Returns:
            dict: Résultat du script
        """
        try:
            script_type = script.get('type')
            migrated_data = data.copy()
            
            if script_type == 'field_rename':
                # Renommer un champ
                old_name = script['old_name']
                new_name = script['new_name']
                
                for record in migrated_data.get('records', []):
                    if old_name in record:
                        record[new_name] = record.pop(old_name)
                
                return {
                    'success': True,
                    'data': migrated_data,
                    'log': f"Renamed field {old_name} to {new_name}"
                }
            
            elif script_type == 'field_transform':
                # Transformer un champ
                field_name = script['field_name']
                transformation = script['transformation']
                
                for record in migrated_data.get('records', []):
                    if field_name in record:
                        record[field_name] = self._apply_transformation(
                            record[field_name], 
                            transformation
                        )
                
                return {
                    'success': True,
                    'data': migrated_data,
                    'log': f"Transformed field {field_name}"
                }
            
            elif script_type == 'add_field':
                # Ajouter un champ avec valeur par défaut
                field_name = script['field_name']
                default_value = script['default_value']
                
                for record in migrated_data.get('records', []):
                    if field_name not in record:
                        record[field_name] = default_value
                
                return {
                    'success': True,
                    'data': migrated_data,
                    'log': f"Added field {field_name} with default value"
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
    
    def _apply_transformation(self, value, transformation):
        """Applique une transformation à une valeur
        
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
        else:
            return value
    
    def _estimate_migration_duration(self, migration_path):
        """Estime la durée de migration
        
        Args:
            migration_path (list): Chemin de migration
            
        Returns:
            int: Durée estimée en secondes
        """
        # Estimation basique : 1 seconde par étape + 0.1 seconde par script
        base_duration = len(migration_path)
        script_duration = sum(len(step.get('scripts', [])) for step in migration_path) * 0.1
        
        return int(base_duration + script_duration)
    
    def _log_version_usage(self, municipality_code):
        """Enregistre l'utilisation de cette version
        
        Args:
            municipality_code (str): Code de la municipalité
        """
        self.write({
            'usage_count': self.usage_count + 1,
            'last_used': fields.Datetime.now()
        })
        
        # Créer un log d'utilisation
        self.env['api.usage.log'].sudo().create({
            'api_version': self.version_number,
            'municipality_code': municipality_code,
            'timestamp': fields.Datetime.now()
        })
    
    def _notify_deprecation(self):
        """Notifie la dépréciation de cette version"""
        # Trouver toutes les municipalités utilisant cette version
        usage_logs = self.env['api.usage.log'].search([
            ('api_version', '=', self.version_number)
        ])
        
        municipalities = usage_logs.mapped('municipality_code')
        
        # Envoyer des notifications (à implémenter selon le système de notification)
        for municipality in municipalities:
            _logger.info(f"Version {self.version_number} deprecated - notify {municipality}")
    
    # ========== MÉTHODES MODÈLE ==========
    
    @api.model
    def get_current_version(self):
        """Retourne la version actuelle
        
        Returns:
            recordset: Version actuelle
        """
        current = self.search([('is_current', '=', True)], limit=1)
        if not current:
            # Si aucune version actuelle, prendre la plus récente stable
            current = self.search([('status', '=', 'stable')], order='major_version desc, minor_version desc, patch_version desc', limit=1)
        
        return current
    
    @api.model
    def get_supported_versions(self):
        """Retourne toutes les versions supportées
        
        Returns:
            recordset: Versions supportées
        """
        return self.search([('is_supported', '=', True)])
    
    @api.model
    def cleanup_old_versions(self, max_age_days=365):
        """Nettoie les anciennes versions obsolètes
        
        Args:
            max_age_days (int): Âge maximum en jours
            
        Returns:
            int: Nombre de versions supprimées
        """
        cutoff_date = fields.Datetime.now() - timedelta(days=max_age_days)
        
        old_versions = self.search([
            ('status', '=', 'obsolete'),
            ('end_of_life_date', '<', cutoff_date),
            ('usage_count', '=', 0)
        ])
        
        count = len(old_versions)
        old_versions.unlink()
        
        return count