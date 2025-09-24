# -*- coding: utf-8 -*-

import json
from datetime import datetime, timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging

_logger = logging.getLogger(__name__)


class APISchemaManager(models.Model):
    """Gestionnaire des schémas d'API pour la réplication inter-municipale
    
    Task 34: Gestion des versions et compatibilité
    - Définition des schémas de données
    - Évolution des schémas
    - Validation des structures
    - Compatibilité entre versions
    """
    
    _name = 'api.schema.manager'
    _description = 'Gestionnaire des Schémas API'
    _order = 'version desc'
    _rec_name = 'display_name'
    
    # ========== IDENTIFICATION ==========
    
    name = fields.Char(
        string="Nom du Schéma",
        required=True,
        help="Nom descriptif du schéma"
    )
    
    schema_id = fields.Char(
        string="ID du Schéma",
        required=True,
        index=True,
        help="Identifiant unique du schéma"
    )
    
    display_name = fields.Char(
        string="Nom d'Affichage",
        compute="_compute_display_name",
        store=True
    )
    
    # ========== VERSION ==========
    
    version = fields.Char(
        string="Version",
        required=True,
        index=True,
        help="Version du schéma (semantic versioning)"
    )
    
    api_version = fields.Char(
        string="Version API",
        required=True,
        help="Version de l'API associée"
    )
    
    is_current = fields.Boolean(
        string="Schéma Actuel",
        default=False,
        help="Schéma actuellement utilisé"
    )
    
    # ========== SCHÉMA ==========
    
    schema_definition = fields.Text(
        string="Définition du Schéma",
        required=True,
        help="JSON Schema complet"
    )
    
    data_types = fields.Text(
        string="Types de Données",
        help="JSON: Liste des types de données supportés"
    )
    
    required_fields = fields.Text(
        string="Champs Obligatoires",
        help="JSON: Champs obligatoires par type de données"
    )
    
    optional_fields = fields.Text(
        string="Champs Optionnels",
        help="JSON: Champs optionnels par type de données"
    )
    
    # ========== COMPATIBILITÉ ==========
    
    compatible_versions = fields.Text(
        string="Versions Compatibles",
        help="JSON: Liste des versions compatibles"
    )
    
    breaking_changes = fields.Text(
        string="Changements Incompatibles",
        help="JSON: Liste des changements incompatibles"
    )
    
    migration_paths = fields.Text(
        string="Chemins de Migration",
        help="JSON: Chemins de migration depuis d'autres versions"
    )
    
    # ========== VALIDATION ==========
    
    validation_rules = fields.Text(
        string="Règles de Validation",
        help="JSON: Règles de validation personnalisées"
    )
    
    field_constraints = fields.Text(
        string="Contraintes de Champs",
        help="JSON: Contraintes sur les champs"
    )
    
    business_rules = fields.Text(
        string="Règles Métier",
        help="JSON: Règles métier à appliquer"
    )
    
    # ========== MÉTADONNÉES ==========
    
    description = fields.Text(
        string="Description",
        help="Description détaillée du schéma"
    )
    
    changelog = fields.Text(
        string="Journal des Changements",
        help="Changements par rapport à la version précédente"
    )
    
    created_date = fields.Datetime(
        string="Date de Création",
        default=fields.Datetime.now,
        readonly=True
    )
    
    last_updated = fields.Datetime(
        string="Dernière Mise à Jour",
        default=fields.Datetime.now
    )
    
    created_by_id = fields.Many2one(
        'res.users',
        string="Créé par",
        default=lambda self: self.env.user,
        readonly=True
    )
    
    notes = fields.Text(
        string="Notes",
        help="Notes internes sur ce schéma"
    )
    
    # ========== COMPUTED FIELDS ==========
    
    @api.depends('name', 'version', 'api_version')
    def _compute_display_name(self):
        """Calcule le nom d'affichage"""
        for record in self:
            record.display_name = f"{record.name} v{record.version} (API {record.api_version})"
    
    # ========== CONSTRAINTS ==========
    
    @api.constrains('schema_definition')
    def _check_schema_definition(self):
        """Vérifie que la définition du schéma est un JSON valide"""
        for record in self:
            if record.schema_definition:
                try:
                    json.loads(record.schema_definition)
                except json.JSONDecodeError as e:
                    raise ValidationError(f"Définition de schéma JSON invalide: {str(e)}")
    
    @api.constrains('is_current')
    def _check_single_current_schema(self):
        """Vérifie qu'il n'y a qu'un seul schéma actuel"""
        for record in self:
            if record.is_current:
                other_current = self.search([
                    ('is_current', '=', True),
                    ('id', '!=', record.id)
                ])
                if other_current:
                    raise ValidationError("Il ne peut y avoir qu'un seul schéma actuel")
    
    # ========== CRUD OVERRIDES ==========
    
    @api.model_create_multi
    def create(self, vals_list):
        """Override create pour générer l'ID de schéma"""
        for vals in vals_list:
            if not vals.get('schema_id'):
                vals['schema_id'] = self._generate_schema_id(
                    vals.get('name', ''),
                    vals.get('version', '')
                )
        
        return super().create(vals_list)
    
    def write(self, vals):
        """Override write pour gestion des changements"""
        # Si on marque comme schéma actuel, démarquer les autres
        if vals.get('is_current'):
            self.search([('is_current', '=', True)]).write({'is_current': False})
        
        # Mettre à jour la date de modification
        if any(key in vals for key in ['schema_definition', 'validation_rules', 'field_constraints']):
            vals['last_updated'] = fields.Datetime.now()
        
        return super().write(vals)
    
    # ========== MÉTHODES PUBLIQUES ==========
    
    def validate_data(self, data, data_type=None):
        """Valide des données contre ce schéma
        
        Args:
            data (dict): Données à valider
            data_type (str): Type de données spécifique (optionnel)
            
        Returns:
            dict: Résultat de la validation
        """
        self.ensure_one()
        
        try:
            schema = json.loads(self.schema_definition)
            errors = []
            warnings = []
            
            # Validation de base contre le schéma JSON
            validation_result = self._validate_against_json_schema(data, schema, data_type)
            errors.extend(validation_result.get('errors', []))
            warnings.extend(validation_result.get('warnings', []))
            
            # Validation des règles personnalisées
            if self.validation_rules:
                custom_validation = self._validate_custom_rules(data, data_type)
                errors.extend(custom_validation.get('errors', []))
                warnings.extend(custom_validation.get('warnings', []))
            
            # Validation des contraintes de champs
            if self.field_constraints:
                constraint_validation = self._validate_field_constraints(data, data_type)
                errors.extend(constraint_validation.get('errors', []))
                warnings.extend(constraint_validation.get('warnings', []))
            
            # Validation des règles métier
            if self.business_rules:
                business_validation = self._validate_business_rules(data, data_type)
                errors.extend(business_validation.get('errors', []))
                warnings.extend(business_validation.get('warnings', []))
            
            return {
                'valid': len(errors) == 0,
                'errors': errors,
                'warnings': warnings,
                'schema_version': self.version
            }
            
        except Exception as e:
            _logger.error(f"Schema validation error: {str(e)}")
            return {
                'valid': False,
                'errors': [f"Schema validation failed: {str(e)}"],
                'warnings': [],
                'schema_version': self.version
            }
    
    def get_schema_diff(self, other_schema):
        """Compare ce schéma avec un autre
        
        Args:
            other_schema (recordset): Autre schéma à comparer
            
        Returns:
            dict: Différences entre les schémas
        """
        self.ensure_one()
        other_schema.ensure_one()
        
        try:
            current_schema = json.loads(self.schema_definition)
            other_schema_def = json.loads(other_schema.schema_definition)
            
            diff = self._compute_schema_diff(current_schema, other_schema_def)
            
            return {
                'source_version': other_schema.version,
                'target_version': self.version,
                'differences': diff,
                'breaking_changes': self._identify_breaking_changes(diff),
                'migration_required': len(diff.get('removed_fields', [])) > 0 or len(diff.get('type_changes', [])) > 0
            }
            
        except Exception as e:
            _logger.error(f"Schema diff error: {str(e)}")
            return {
                'source_version': other_schema.version,
                'target_version': self.version,
                'error': f"Schema comparison failed: {str(e)}"
            }
    
    def generate_migration_script(self, source_schema):
        """Génère un script de migration depuis un schéma source
        
        Args:
            source_schema (recordset): Schéma source
            
        Returns:
            dict: Script de migration
        """
        self.ensure_one()
        source_schema.ensure_one()
        
        try:
            diff = self.get_schema_diff(source_schema)
            
            if 'error' in diff:
                return {
                    'success': False,
                    'error': diff['error']
                }
            
            migration_scripts = []
            
            # Scripts pour les champs ajoutés
            for field in diff['differences'].get('added_fields', []):
                migration_scripts.append({
                    'type': 'add_field',
                    'field_name': field['name'],
                    'field_type': field['type'],
                    'default_value': field.get('default'),
                    'description': f"Add field {field['name']}"
                })
            
            # Scripts pour les champs supprimés
            for field in diff['differences'].get('removed_fields', []):
                migration_scripts.append({
                    'type': 'remove_field',
                    'field_name': field['name'],
                    'backup_required': True,
                    'description': f"Remove field {field['name']}"
                })
            
            # Scripts pour les champs renommés
            for field in diff['differences'].get('renamed_fields', []):
                migration_scripts.append({
                    'type': 'field_rename',
                    'old_name': field['old_name'],
                    'new_name': field['new_name'],
                    'description': f"Rename field {field['old_name']} to {field['new_name']}"
                })
            
            # Scripts pour les changements de type
            for field in diff['differences'].get('type_changes', []):
                migration_scripts.append({
                    'type': 'field_transform',
                    'field_name': field['name'],
                    'old_type': field['old_type'],
                    'new_type': field['new_type'],
                    'transformation': self._get_type_transformation(field['old_type'], field['new_type']),
                    'description': f"Transform field {field['name']} from {field['old_type']} to {field['new_type']}"
                })
            
            return {
                'success': True,
                'source_version': source_schema.version,
                'target_version': self.version,
                'migration_scripts': migration_scripts,
                'breaking_changes': diff.get('breaking_changes', []),
                'estimated_duration': len(migration_scripts) * 2  # 2 secondes par script
            }
            
        except Exception as e:
            _logger.error(f"Migration script generation error: {str(e)}")
            return {
                'success': False,
                'error': f"Migration script generation failed: {str(e)}"
            }
    
    def get_supported_data_types(self):
        """Retourne les types de données supportés par ce schéma
        
        Returns:
            list: Liste des types de données
        """
        self.ensure_one()
        
        try:
            if self.data_types:
                return json.loads(self.data_types)
            else:
                # Extraire les types depuis la définition du schéma
                schema = json.loads(self.schema_definition)
                return list(schema.get('properties', {}).keys())
        except json.JSONDecodeError:
            return []
    
    def get_field_definition(self, field_name, data_type=None):
        """Retourne la définition d'un champ
        
        Args:
            field_name (str): Nom du champ
            data_type (str): Type de données (optionnel)
            
        Returns:
            dict: Définition du champ
        """
        self.ensure_one()
        
        try:
            schema = json.loads(self.schema_definition)
            
            if data_type:
                # Chercher dans un type de données spécifique
                data_type_schema = schema.get('properties', {}).get(data_type, {})
                return data_type_schema.get('properties', {}).get(field_name, {})
            else:
                # Chercher dans tous les types
                for dt_name, dt_schema in schema.get('properties', {}).items():
                    field_def = dt_schema.get('properties', {}).get(field_name)
                    if field_def:
                        return field_def
                
                return {}
                
        except json.JSONDecodeError:
            return {}
    
    # ========== MÉTHODES PRIVÉES ==========
    
    def _validate_against_json_schema(self, data, schema, data_type=None):
        """Valide contre le schéma JSON
        
        Args:
            data (dict): Données à valider
            schema (dict): Schéma JSON
            data_type (str): Type de données
            
        Returns:
            dict: Résultat de la validation
        """
        errors = []
        warnings = []
        
        try:
            # Validation basique de la structure
            if data_type and data_type in schema.get('properties', {}):
                type_schema = schema['properties'][data_type]
                
                # Vérifier les champs requis
                required_fields = type_schema.get('required', [])
                for field in required_fields:
                    if field not in data:
                        errors.append(f"Missing required field: {field}")
                
                # Vérifier les types de champs
                properties = type_schema.get('properties', {})
                for field_name, field_value in data.items():
                    if field_name in properties:
                        field_schema = properties[field_name]
                        validation_error = self._validate_field_type(field_name, field_value, field_schema)
                        if validation_error:
                            errors.append(validation_error)
            
        except Exception as e:
            errors.append(f"JSON schema validation error: {str(e)}")
        
        return {
            'errors': errors,
            'warnings': warnings
        }
    
    def _validate_field_type(self, field_name, field_value, field_schema):
        """Valide le type d'un champ
        
        Args:
            field_name (str): Nom du champ
            field_value: Valeur du champ
            field_schema (dict): Schéma du champ
            
        Returns:
            str: Message d'erreur ou None
        """
        expected_type = field_schema.get('type')
        
        if expected_type == 'string' and not isinstance(field_value, str):
            return f"Field {field_name} should be string, got {type(field_value).__name__}"
        elif expected_type == 'integer' and not isinstance(field_value, int):
            return f"Field {field_name} should be integer, got {type(field_value).__name__}"
        elif expected_type == 'number' and not isinstance(field_value, (int, float)):
            return f"Field {field_name} should be number, got {type(field_value).__name__}"
        elif expected_type == 'boolean' and not isinstance(field_value, bool):
            return f"Field {field_name} should be boolean, got {type(field_value).__name__}"
        elif expected_type == 'array' and not isinstance(field_value, list):
            return f"Field {field_name} should be array, got {type(field_value).__name__}"
        elif expected_type == 'object' and not isinstance(field_value, dict):
            return f"Field {field_name} should be object, got {type(field_value).__name__}"
        
        return None
    
    def _validate_custom_rules(self, data, data_type):
        """Valide les règles personnalisées
        
        Args:
            data (dict): Données à valider
            data_type (str): Type de données
            
        Returns:
            dict: Résultat de la validation
        """
        errors = []
        warnings = []
        
        try:
            rules = json.loads(self.validation_rules)
            
            for rule in rules:
                if rule.get('data_type') == data_type or rule.get('data_type') == 'all':
                    rule_result = self._apply_validation_rule(data, rule)
                    errors.extend(rule_result.get('errors', []))
                    warnings.extend(rule_result.get('warnings', []))
        
        except json.JSONDecodeError:
            pass
        except Exception as e:
            errors.append(f"Custom validation error: {str(e)}")
        
        return {
            'errors': errors,
            'warnings': warnings
        }
    
    def _validate_field_constraints(self, data, data_type):
        """Valide les contraintes de champs
        
        Args:
            data (dict): Données à valider
            data_type (str): Type de données
            
        Returns:
            dict: Résultat de la validation
        """
        errors = []
        warnings = []
        
        try:
            constraints = json.loads(self.field_constraints)
            
            for field_name, field_constraints in constraints.items():
                if field_name in data:
                    field_value = data[field_name]
                    
                    # Contrainte de longueur minimale
                    if 'min_length' in field_constraints:
                        if len(str(field_value)) < field_constraints['min_length']:
                            errors.append(f"Field {field_name} too short (min: {field_constraints['min_length']})")
                    
                    # Contrainte de longueur maximale
                    if 'max_length' in field_constraints:
                        if len(str(field_value)) > field_constraints['max_length']:
                            errors.append(f"Field {field_name} too long (max: {field_constraints['max_length']})")
                    
                    # Contrainte de pattern
                    if 'pattern' in field_constraints:
                        import re
                        if not re.match(field_constraints['pattern'], str(field_value)):
                            errors.append(f"Field {field_name} doesn't match pattern")
                    
                    # Contrainte de valeurs autorisées
                    if 'allowed_values' in field_constraints:
                        if field_value not in field_constraints['allowed_values']:
                            errors.append(f"Field {field_name} has invalid value: {field_value}")
        
        except json.JSONDecodeError:
            pass
        except Exception as e:
            errors.append(f"Field constraint validation error: {str(e)}")
        
        return {
            'errors': errors,
            'warnings': warnings
        }
    
    def _validate_business_rules(self, data, data_type):
        """Valide les règles métier
        
        Args:
            data (dict): Données à valider
            data_type (str): Type de données
            
        Returns:
            dict: Résultat de la validation
        """
        errors = []
        warnings = []
        
        try:
            rules = json.loads(self.business_rules)
            
            for rule in rules:
                if rule.get('data_type') == data_type or rule.get('data_type') == 'all':
                    # Exécuter la règle métier
                    rule_result = self._execute_business_rule(data, rule)
                    if not rule_result['passed']:
                        if rule.get('severity') == 'error':
                            errors.append(rule_result['message'])
                        else:
                            warnings.append(rule_result['message'])
        
        except json.JSONDecodeError:
            pass
        except Exception as e:
            errors.append(f"Business rule validation error: {str(e)}")
        
        return {
            'errors': errors,
            'warnings': warnings
        }
    
    def _apply_validation_rule(self, data, rule):
        """Applique une règle de validation
        
        Args:
            data (dict): Données
            rule (dict): Règle de validation
            
        Returns:
            dict: Résultat de la règle
        """
        errors = []
        warnings = []
        
        rule_type = rule.get('type')
        
        if rule_type == 'required_field':
            field_name = rule['field_name']
            if field_name not in data or not data[field_name]:
                errors.append(f"Required field missing: {field_name}")
        
        elif rule_type == 'conditional_required':
            condition_field = rule['condition_field']
            condition_value = rule['condition_value']
            required_field = rule['required_field']
            
            if data.get(condition_field) == condition_value:
                if required_field not in data or not data[required_field]:
                    errors.append(f"Field {required_field} required when {condition_field} = {condition_value}")
        
        return {
            'errors': errors,
            'warnings': warnings
        }
    
    def _execute_business_rule(self, data, rule):
        """Exécute une règle métier
        
        Args:
            data (dict): Données
            rule (dict): Règle métier
            
        Returns:
            dict: Résultat de la règle
        """
        try:
            rule_code = rule.get('code', '')
            rule_context = {
                'data': data,
                'passed': True,
                'message': ''
            }
            
            # Exécuter le code de la règle dans un contexte sécurisé
            exec(rule_code, {"__builtins__": {}}, rule_context)
            
            return {
                'passed': rule_context.get('passed', True),
                'message': rule_context.get('message', rule.get('description', 'Business rule failed'))
            }
            
        except Exception as e:
            return {
                'passed': False,
                'message': f"Business rule execution error: {str(e)}"
            }
    
    def _compute_schema_diff(self, schema1, schema2):
        """Calcule les différences entre deux schémas
        
        Args:
            schema1 (dict): Premier schéma
            schema2 (dict): Deuxième schéma
            
        Returns:
            dict: Différences
        """
        diff = {
            'added_fields': [],
            'removed_fields': [],
            'renamed_fields': [],
            'type_changes': [],
            'modified_fields': []
        }
        
        # Comparer les propriétés de chaque type de données
        props1 = schema1.get('properties', {})
        props2 = schema2.get('properties', {})
        
        for data_type in set(list(props1.keys()) + list(props2.keys())):
            if data_type in props1 and data_type in props2:
                type_diff = self._compare_data_type_schemas(
                    props1[data_type].get('properties', {}),
                    props2[data_type].get('properties', {})
                )
                
                for key in diff.keys():
                    diff[key].extend(type_diff.get(key, []))
        
        return diff
    
    def _compare_data_type_schemas(self, schema1_props, schema2_props):
        """Compare les propriétés de deux schémas de type de données
        
        Args:
            schema1_props (dict): Propriétés du premier schéma
            schema2_props (dict): Propriétés du deuxième schéma
            
        Returns:
            dict: Différences
        """
        diff = {
            'added_fields': [],
            'removed_fields': [],
            'type_changes': [],
            'modified_fields': []
        }
        
        # Champs ajoutés
        for field_name in schema2_props:
            if field_name not in schema1_props:
                diff['added_fields'].append({
                    'name': field_name,
                    'type': schema2_props[field_name].get('type'),
                    'default': schema2_props[field_name].get('default')
                })
        
        # Champs supprimés
        for field_name in schema1_props:
            if field_name not in schema2_props:
                diff['removed_fields'].append({
                    'name': field_name,
                    'type': schema1_props[field_name].get('type')
                })
        
        # Champs modifiés
        for field_name in schema1_props:
            if field_name in schema2_props:
                old_type = schema1_props[field_name].get('type')
                new_type = schema2_props[field_name].get('type')
                
                if old_type != new_type:
                    diff['type_changes'].append({
                        'name': field_name,
                        'old_type': old_type,
                        'new_type': new_type
                    })
        
        return diff
    
    def _identify_breaking_changes(self, diff):
        """Identifie les changements incompatibles
        
        Args:
            diff (dict): Différences entre schémas
            
        Returns:
            list: Liste des changements incompatibles
        """
        breaking_changes = []
        
        # Champs supprimés = changement incompatible
        for field in diff.get('removed_fields', []):
            breaking_changes.append({
                'type': 'field_removed',
                'field': field['name'],
                'description': f"Field {field['name']} was removed"
            })
        
        # Changements de type = potentiellement incompatible
        for field in diff.get('type_changes', []):
            if not self._is_compatible_type_change(field['old_type'], field['new_type']):
                breaking_changes.append({
                    'type': 'incompatible_type_change',
                    'field': field['name'],
                    'description': f"Field {field['name']} type changed from {field['old_type']} to {field['new_type']}"
                })
        
        return breaking_changes
    
    def _is_compatible_type_change(self, old_type, new_type):
        """Vérifie si un changement de type est compatible
        
        Args:
            old_type (str): Ancien type
            new_type (str): Nouveau type
            
        Returns:
            bool: True si compatible
        """
        # Changements compatibles
        compatible_changes = [
            ('integer', 'number'),  # int vers float
            ('string', 'text'),     # string vers text
        ]
        
        return (old_type, new_type) in compatible_changes
    
    def _get_type_transformation(self, old_type, new_type):
        """Retourne la transformation nécessaire pour un changement de type
        
        Args:
            old_type (str): Ancien type
            new_type (str): Nouveau type
            
        Returns:
            dict: Transformation
        """
        if old_type == 'integer' and new_type == 'string':
            return {
                'type': 'cast_to_string'
            }
        elif old_type == 'string' and new_type == 'integer':
            return {
                'type': 'cast_to_integer',
                'default_on_error': 0
            }
        else:
            return {
                'type': 'no_transformation'
            }
    
    def _generate_schema_id(self, name, version):
        """Génère un ID unique pour le schéma
        
        Args:
            name (str): Nom du schéma
            version (str): Version
            
        Returns:
            str: ID unique
        """
        import hashlib
        import time
        
        unique_string = f"{name}:{version}:{time.time()}"
        hash_object = hashlib.sha256(unique_string.encode())
        hash_hex = hash_object.hexdigest()[:16]
        
        return f"schema_{name.lower().replace(' ', '_')}_{hash_hex}"
    
    # ========== MÉTHODES MODÈLE ==========
    
    @api.model
    def get_current_schema(self):
        """Retourne le schéma actuel
        
        Returns:
            dict: Informations sur le schéma actuel
        """
        current = self.search([('is_current', '=', True)], limit=1)
        
        if not current:
            # Si aucun schéma actuel, prendre le plus récent
            current = self.search([], order='version desc', limit=1)
        
        if current:
            return {
                'version': current.version,
                'api_version': current.api_version,
                'schema_definition': current.schema_definition,
                'supported_versions': current.compatible_versions,
                'migration_paths': current.migration_paths,
                'last_updated': current.last_updated.isoformat() if current.last_updated else None
            }
        else:
            return {
                'version': '1.0.0',
                'api_version': '1.0.0',
                'schema_definition': '{}',
                'supported_versions': '[]',
                'migration_paths': '{}',
                'last_updated': None
            }
    
    @api.model
    def validate_data_against_current_schema(self, data, data_type=None):
        """Valide des données contre le schéma actuel
        
        Args:
            data (dict): Données à valider
            data_type (str): Type de données
            
        Returns:
            dict: Résultat de la validation
        """
        current_schema = self.search([('is_current', '=', True)], limit=1)
        
        if not current_schema:
            return {
                'valid': False,
                'errors': ['No current schema defined'],
                'warnings': []
            }
        
        return current_schema.validate_data(data, data_type)