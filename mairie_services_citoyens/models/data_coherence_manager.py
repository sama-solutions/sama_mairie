# -*- coding: utf-8 -*-

import json
from datetime import datetime, timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging

_logger = logging.getLogger(__name__)


class DataCoherenceManager(models.Model):
    """Gestionnaire de cohérence des données inter-municipales
    
    Task 34: Gestion des versions et compatibilité
    - Contrôles de cohérence inter-municipale
    - Détection des conflits de données
    - Résolution automatique des incohérences
    - Audit de cohérence
    """
    
    _name = 'data.coherence.manager'
    _description = 'Gestionnaire de Cohérence des Données'
    _order = 'create_date desc'
    _rec_name = 'display_name'
    
    # ========== IDENTIFICATION ==========
    
    name = fields.Char(
        string="Nom du Contrôle",
        required=True,
        help="Nom descriptif du contrôle de cohérence"
    )
    
    display_name = fields.Char(
        string="Nom d'Affichage",
        compute="_compute_display_name",
        store=True
    )
    
    # ========== CONFIGURATION ==========
    
    data_type = fields.Selection([
        ('citoyen', 'Citoyen'),
        ('service_demande', 'Demande de Service'),
        ('presence_communale', 'Présence Communale'),
        ('service_type', 'Type de Service'),
        ('all', 'Tous Types')
    ], string="Type de Données", required=True, default='all')
    
    check_type = fields.Selection([
        ('uniqueness', 'Unicité'),
        ('referential_integrity', 'Intégrité Référentielle'),
        ('business_rules', 'Règles Métier'),
        ('temporal_consistency', 'Cohérence Temporelle'),
        ('cross_municipal', 'Inter-Municipal'),
        ('data_quality', 'Qualité des Données')
    ], string="Type de Contrôle", required=True)
    
    severity = fields.Selection([
        ('info', 'Information'),
        ('warning', 'Avertissement'),
        ('error', 'Erreur'),
        ('critical', 'Critique')
    ], string="Sévérité", default='warning', required=True)
    
    # ========== RÈGLES ==========
    
    rule_definition = fields.Text(
        string="Définition de la Règle",
        help="JSON: Définition complète de la règle de cohérence"
    )
    
    validation_script = fields.Text(
        string="Script de Validation",
        help="Script Python pour validation personnalisée"
    )
    
    auto_resolution_enabled = fields.Boolean(
        string="Résolution Automatique",
        default=False,
        help="Activer la résolution automatique des conflits"
    )
    
    resolution_script = fields.Text(
        string="Script de Résolution",
        help="Script Python pour résolution automatique"
    )
    
    # ========== STATUT ==========
    
    is_active = fields.Boolean(
        string="Actif",
        default=True,
        help="Contrôle actif"
    )
    
    last_execution = fields.Datetime(
        string="Dernière Exécution",
        help="Dernière fois que ce contrôle a été exécuté"
    )
    
    execution_count = fields.Integer(
        string="Nombre d'Exécutions",
        default=0,
        help="Nombre total d'exécutions"
    )
    
    # ========== MÉTRIQUES ==========
    
    total_checks = fields.Integer(
        string="Contrôles Totaux",
        default=0,
        help="Nombre total de contrôles effectués"
    )
    
    conflicts_found = fields.Integer(
        string="Conflits Trouvés",
        default=0,
        help="Nombre total de conflits détectés"
    )
    
    conflicts_resolved = fields.Integer(
        string="Conflits Résolus",
        default=0,
        help="Nombre de conflits résolus automatiquement"
    )
    
    success_rate = fields.Float(
        string="Taux de Succès (%)",
        compute="_compute_success_rate",
        help="Pourcentage de contrôles sans conflit"
    )
    
    resolution_rate = fields.Float(
        string="Taux de Résolution (%)",
        compute="_compute_resolution_rate",
        help="Pourcentage de conflits résolus automatiquement"
    )
    
    # ========== MÉTADONNÉES ==========
    
    description = fields.Text(
        string="Description",
        help="Description détaillée du contrôle"
    )
    
    created_by_id = fields.Many2one(
        'res.users',
        string="Créé par",
        default=lambda self: self.env.user,
        readonly=True
    )
    
    notes = fields.Text(
        string="Notes",
        help="Notes internes sur ce contrôle"
    )
    
    # ========== COMPUTED FIELDS ==========
    
    @api.depends('name', 'data_type', 'check_type')
    def _compute_display_name(self):
        """Calcule le nom d'affichage"""
        for record in self:
            record.display_name = f"{record.name} ({record.data_type} - {record.check_type})"
    
    @api.depends('total_checks', 'conflicts_found')
    def _compute_success_rate(self):
        """Calcule le taux de succès"""
        for record in self:
            if record.total_checks > 0:
                record.success_rate = ((record.total_checks - record.conflicts_found) / record.total_checks) * 100
            else:
                record.success_rate = 0.0
    
    @api.depends('conflicts_found', 'conflicts_resolved')
    def _compute_resolution_rate(self):
        """Calcule le taux de résolution"""
        for record in self:
            if record.conflicts_found > 0:
                record.resolution_rate = (record.conflicts_resolved / record.conflicts_found) * 100
            else:
                record.resolution_rate = 0.0
    
    # ========== MÉTHODES PUBLIQUES ==========
    
    def check_record_coherence(self, record, data_type, municipality_code):
        """Vérifie la cohérence d'un enregistrement
        
        Args:
            record (dict): Enregistrement à vérifier
            data_type (str): Type de données
            municipality_code (str): Code de la municipalité
            
        Returns:
            dict: Résultat du contrôle
        """
        self.ensure_one()
        
        if not self.is_active:
            return {
                'conflicts': [],
                'warnings': [],
                'passed': True
            }
        
        try:
            # Incrémenter les compteurs
            self.write({
                'total_checks': self.total_checks + 1,
                'execution_count': self.execution_count + 1,
                'last_execution': fields.Datetime.now()
            })
            
            conflicts = []
            warnings = []
            
            # Appliquer les contrôles selon le type
            if self.check_type == 'uniqueness':
                conflicts.extend(self._check_uniqueness(record, data_type, municipality_code))
            elif self.check_type == 'referential_integrity':
                conflicts.extend(self._check_referential_integrity(record, data_type, municipality_code))
            elif self.check_type == 'business_rules':
                conflicts.extend(self._check_business_rules(record, data_type, municipality_code))
            elif self.check_type == 'temporal_consistency':
                conflicts.extend(self._check_temporal_consistency(record, data_type, municipality_code))
            elif self.check_type == 'cross_municipal':
                conflicts.extend(self._check_cross_municipal(record, data_type, municipality_code))
            elif self.check_type == 'data_quality':
                conflicts.extend(self._check_data_quality(record, data_type, municipality_code))
            
            # Appliquer le script de validation personnalisé si défini
            if self.validation_script:
                custom_result = self._execute_validation_script(record, data_type, municipality_code)
                conflicts.extend(custom_result.get('conflicts', []))
                warnings.extend(custom_result.get('warnings', []))
            
            # Mettre à jour les métriques
            if conflicts:
                self.conflicts_found += len(conflicts)
                
                # Tentative de résolution automatique
                if self.auto_resolution_enabled:
                    resolution_result = self._attempt_auto_resolution(record, conflicts, data_type, municipality_code)
                    if resolution_result['resolved']:
                        self.conflicts_resolved += len(resolution_result['resolved_conflicts'])
                        # Retirer les conflits résolus
                        conflicts = [c for c in conflicts if c['id'] not in [r['id'] for r in resolution_result['resolved_conflicts']]]
            
            return {
                'conflicts': conflicts,
                'warnings': warnings,
                'passed': len(conflicts) == 0,
                'check_type': self.check_type,
                'severity': self.severity
            }
            
        except Exception as e:
            _logger.error(f"Coherence check error: {str(e)}")
            return {
                'conflicts': [{
                    'id': 'system_error',
                    'type': 'system_error',
                    'message': f"Coherence check failed: {str(e)}",
                    'severity': 'critical'
                }],
                'warnings': [],
                'passed': False
            }
    
    def execute_bulk_check(self, records, data_type, municipality_code):
        """Exécute un contrôle en lot sur plusieurs enregistrements
        
        Args:
            records (list): Liste d'enregistrements
            data_type (str): Type de données
            municipality_code (str): Code de la municipalité
            
        Returns:
            dict: Résultat du contrôle en lot
        """
        self.ensure_one()
        
        all_conflicts = []
        all_warnings = []
        processed_count = 0
        
        for record in records:
            result = self.check_record_coherence(record, data_type, municipality_code)
            all_conflicts.extend(result['conflicts'])
            all_warnings.extend(result['warnings'])
            processed_count += 1
        
        return {
            'conflicts': all_conflicts,
            'warnings': all_warnings,
            'processed_count': processed_count,
            'conflict_count': len(all_conflicts),
            'warning_count': len(all_warnings),
            'passed': len(all_conflicts) == 0
        }
    
    def get_coherence_statistics(self):
        """Retourne les statistiques de cohérence
        
        Returns:
            dict: Statistiques
        """
        self.ensure_one()
        
        return {
            'name': self.name,
            'data_type': self.data_type,
            'check_type': self.check_type,
            'total_checks': self.total_checks,
            'conflicts_found': self.conflicts_found,
            'conflicts_resolved': self.conflicts_resolved,
            'success_rate': self.success_rate,
            'resolution_rate': self.resolution_rate,
            'last_execution': self.last_execution.isoformat() if self.last_execution else None,
            'is_active': self.is_active
        }
    
    # ========== MÉTHODES PRIVÉES DE CONTRÔLE ==========
    
    def _check_uniqueness(self, record, data_type, municipality_code):
        """Contrôle d'unicité
        
        Args:
            record (dict): Enregistrement à vérifier
            data_type (str): Type de données
            municipality_code (str): Code de la municipalité
            
        Returns:
            list: Liste des conflits
        """
        conflicts = []
        
        try:
            if data_type == 'citoyen':
                # Vérifier l'unicité de l'identifiant unique
                identifiant = record.get('identifiant_unique')
                if identifiant:
                    existing = self.env['mairie.citoyen'].search([
                        ('identifiant_unique', '=', identifiant),
                        ('id', '!=', record.get('id', 0))
                    ])
                    if existing:
                        conflicts.append({
                            'id': 'duplicate_identifiant',
                            'type': 'uniqueness',
                            'field': 'identifiant_unique',
                            'value': identifiant,
                            'message': f"Identifiant unique déjà utilisé: {identifiant}",
                            'severity': 'error',
                            'existing_records': [{'id': r.id, 'name': r.display_name} for r in existing]
                        })
            
            elif data_type == 'service_demande':
                # Vérifier l'unicité des demandes en cours pour un citoyen/service
                citoyen_id = record.get('citoyen_id')
                service_type_id = record.get('service_type_id')
                if citoyen_id and service_type_id:
                    existing = self.env['mairie.service.demande'].search([
                        ('citoyen_id', '=', citoyen_id),
                        ('service_type_id', '=', service_type_id),
                        ('status', 'in', ['draft', 'submitted', 'in_progress']),
                        ('id', '!=', record.get('id', 0))
                    ])
                    if existing:
                        conflicts.append({
                            'id': 'duplicate_active_request',
                            'type': 'uniqueness',
                            'field': 'citoyen_service_combination',
                            'message': f"Demande active existante pour ce citoyen et ce service",
                            'severity': 'warning',
                            'existing_records': [{'id': r.id, 'name': r.display_name} for r in existing]
                        })
        
        except Exception as e:
            _logger.error(f"Uniqueness check error: {str(e)}")
            conflicts.append({
                'id': 'uniqueness_check_error',
                'type': 'system_error',
                'message': f"Erreur lors du contrôle d'unicité: {str(e)}",
                'severity': 'error'
            })
        
        return conflicts
    
    def _check_referential_integrity(self, record, data_type, municipality_code):
        """Contrôle d'intégrité référentielle
        
        Args:
            record (dict): Enregistrement à vérifier
            data_type (str): Type de données
            municipality_code (str): Code de la municipalité
            
        Returns:
            list: Liste des conflits
        """
        conflicts = []
        
        try:
            if data_type == 'service_demande':
                # Vérifier que le citoyen existe
                citoyen_id = record.get('citoyen_id')
                if citoyen_id:
                    citoyen = self.env['mairie.citoyen'].browse(citoyen_id)
                    if not citoyen.exists():
                        conflicts.append({
                            'id': 'missing_citoyen',
                            'type': 'referential_integrity',
                            'field': 'citoyen_id',
                            'value': citoyen_id,
                            'message': f"Citoyen inexistant: {citoyen_id}",
                            'severity': 'error'
                        })
                
                # Vérifier que le type de service existe
                service_type_id = record.get('service_type_id')
                if service_type_id:
                    service_type = self.env['mairie.service.type'].browse(service_type_id)
                    if not service_type.exists():
                        conflicts.append({
                            'id': 'missing_service_type',
                            'type': 'referential_integrity',
                            'field': 'service_type_id',
                            'value': service_type_id,
                            'message': f"Type de service inexistant: {service_type_id}",
                            'severity': 'error'
                        })
            
            elif data_type == 'presence_communale':
                # Vérifier que le citoyen existe
                citoyen_id = record.get('citoyen_id')
                if citoyen_id:
                    citoyen = self.env['mairie.citoyen'].browse(citoyen_id)
                    if not citoyen.exists():
                        conflicts.append({
                            'id': 'missing_citoyen_presence',
                            'type': 'referential_integrity',
                            'field': 'citoyen_id',
                            'value': citoyen_id,
                            'message': f"Citoyen inexistant pour présence: {citoyen_id}",
                            'severity': 'error'
                        })
        
        except Exception as e:
            _logger.error(f"Referential integrity check error: {str(e)}")
            conflicts.append({
                'id': 'referential_check_error',
                'type': 'system_error',
                'message': f"Erreur lors du contrôle d'intégrité: {str(e)}",
                'severity': 'error'
            })
        
        return conflicts
    
    def _check_business_rules(self, record, data_type, municipality_code):
        """Contrôle des règles métier
        
        Args:
            record (dict): Enregistrement à vérifier
            data_type (str): Type de données
            municipality_code (str): Code de la municipalité
            
        Returns:
            list: Liste des conflits
        """
        conflicts = []
        
        try:
            if data_type == 'service_demande':
                # Règle: Un citoyen ne peut pas avoir plus de 5 demandes actives
                citoyen_id = record.get('citoyen_id')
                if citoyen_id:
                    active_requests = self.env['mairie.service.demande'].search_count([
                        ('citoyen_id', '=', citoyen_id),
                        ('status', 'in', ['draft', 'submitted', 'in_progress'])
                    ])
                    if active_requests >= 5:
                        conflicts.append({
                            'id': 'too_many_active_requests',
                            'type': 'business_rules',
                            'field': 'citoyen_id',
                            'message': f"Trop de demandes actives pour ce citoyen: {active_requests}",
                            'severity': 'warning',
                            'rule': 'max_active_requests_per_citizen'
                        })
            
            elif data_type == 'presence_communale':
                # Règle: Un citoyen ne peut avoir qu'une seule résidence principale
                citoyen_id = record.get('citoyen_id')
                type_presence = record.get('type_presence')
                if citoyen_id and type_presence == 'residence':
                    existing_residence = self.env['mairie.presence.communale'].search([
                        ('citoyen_id', '=', citoyen_id),
                        ('type_presence', '=', 'residence'),
                        ('id', '!=', record.get('id', 0))
                    ])
                    if existing_residence:
                        conflicts.append({
                            'id': 'multiple_residences',
                            'type': 'business_rules',
                            'field': 'type_presence',
                            'message': f"Résidence multiple détectée pour le citoyen",
                            'severity': 'error',
                            'rule': 'single_primary_residence'
                        })
        
        except Exception as e:
            _logger.error(f"Business rules check error: {str(e)}")
            conflicts.append({
                'id': 'business_rules_check_error',
                'type': 'system_error',
                'message': f"Erreur lors du contrôle des règles métier: {str(e)}",
                'severity': 'error'
            })
        
        return conflicts
    
    def _check_temporal_consistency(self, record, data_type, municipality_code):
        """Contrôle de cohérence temporelle
        
        Args:
            record (dict): Enregistrement à vérifier
            data_type (str): Type de données
            municipality_code (str): Code de la municipalité
            
        Returns:
            list: Liste des conflits
        """
        conflicts = []
        
        try:
            # Vérifier les dates de création/modification
            created_date = record.get('create_date')
            modified_date = record.get('write_date')
            
            if created_date and modified_date:
                try:
                    created = datetime.fromisoformat(created_date.replace('Z', '+00:00'))
                    modified = datetime.fromisoformat(modified_date.replace('Z', '+00:00'))
                    
                    if modified < created:
                        conflicts.append({
                            'id': 'invalid_modification_date',
                            'type': 'temporal_consistency',
                            'field': 'write_date',
                            'message': "Date de modification antérieure à la création",
                            'severity': 'error'
                        })
                except ValueError:
                    conflicts.append({
                        'id': 'invalid_date_format',
                        'type': 'temporal_consistency',
                        'message': "Format de date invalide",
                        'severity': 'warning'
                    })
            
            # Contrôles spécifiques par type
            if data_type == 'service_demande':
                # Vérifier que la date de demande n'est pas dans le futur
                date_demande = record.get('date_demande')
                if date_demande:
                    try:
                        demande_date = datetime.fromisoformat(date_demande.replace('Z', '+00:00'))
                        now = datetime.now()
                        if demande_date > now:
                            conflicts.append({
                                'id': 'future_request_date',
                                'type': 'temporal_consistency',
                                'field': 'date_demande',
                                'message': "Date de demande dans le futur",
                                'severity': 'warning'
                            })
                    except ValueError:
                        pass
        
        except Exception as e:
            _logger.error(f"Temporal consistency check error: {str(e)}")
            conflicts.append({
                'id': 'temporal_check_error',
                'type': 'system_error',
                'message': f"Erreur lors du contrôle temporel: {str(e)}",
                'severity': 'error'
            })
        
        return conflicts
    
    def _check_cross_municipal(self, record, data_type, municipality_code):
        """Contrôle de cohérence inter-municipale
        
        Args:
            record (dict): Enregistrement à vérifier
            data_type (str): Type de données
            municipality_code (str): Code de la municipalité
            
        Returns:
            list: Liste des conflits
        """
        conflicts = []
        
        try:
            if data_type == 'citoyen':
                # Vérifier la cohérence de l'identifiant unique entre municipalités
                identifiant = record.get('identifiant_unique')
                if identifiant:
                    # Rechercher dans d'autres municipalités via l'API de réplication
                    cross_municipal_result = self._check_cross_municipal_citizen(identifiant, municipality_code)
                    if cross_municipal_result['conflicts']:
                        conflicts.extend(cross_municipal_result['conflicts'])
            
            elif data_type == 'presence_communale':
                # Vérifier la cohérence des présences entre municipalités
                citoyen_id = record.get('citoyen_id')
                if citoyen_id:
                    presence_conflicts = self._check_cross_municipal_presence(citoyen_id, municipality_code)
                    conflicts.extend(presence_conflicts)
        
        except Exception as e:
            _logger.error(f"Cross-municipal check error: {str(e)}")
            conflicts.append({
                'id': 'cross_municipal_check_error',
                'type': 'system_error',
                'message': f"Erreur lors du contrôle inter-municipal: {str(e)}",
                'severity': 'error'
            })
        
        return conflicts
    
    def _check_data_quality(self, record, data_type, municipality_code):
        """Contrôle de qualité des données
        
        Args:
            record (dict): Enregistrement à vérifier
            data_type (str): Type de données
            municipality_code (str): Code de la municipalité
            
        Returns:
            list: Liste des conflits
        """
        conflicts = []
        
        try:
            # Contrôles généraux de qualité
            for field, value in record.items():
                if isinstance(value, str):
                    # Vérifier les chaînes vides ou avec seulement des espaces
                    if value and not value.strip():
                        conflicts.append({
                            'id': f'empty_string_{field}',
                            'type': 'data_quality',
                            'field': field,
                            'message': f"Chaîne vide ou espaces uniquement: {field}",
                            'severity': 'info'
                        })
                    
                    # Vérifier les caractères suspects
                    if value and any(ord(c) < 32 for c in value if c not in '\t\n\r'):
                        conflicts.append({
                            'id': f'suspicious_characters_{field}',
                            'type': 'data_quality',
                            'field': field,
                            'message': f"Caractères suspects détectés: {field}",
                            'severity': 'warning'
                        })
            
            # Contrôles spécifiques par type
            if data_type == 'citoyen':
                # Vérifier la cohérence nom/prénom
                nom = record.get('nom', '').strip()
                prenom = record.get('prenom', '').strip()
                
                if nom and len(nom) < 2:
                    conflicts.append({
                        'id': 'short_lastname',
                        'type': 'data_quality',
                        'field': 'nom',
                        'message': "Nom trop court (moins de 2 caractères)",
                        'severity': 'warning'
                    })
                
                if prenom and len(prenom) < 2:
                    conflicts.append({
                        'id': 'short_firstname',
                        'type': 'data_quality',
                        'field': 'prenom',
                        'message': "Prénom trop court (moins de 2 caractères)",
                        'severity': 'warning'
                    })
        
        except Exception as e:
            _logger.error(f"Data quality check error: {str(e)}")
            conflicts.append({
                'id': 'data_quality_check_error',
                'type': 'system_error',
                'message': f"Erreur lors du contrôle de qualité: {str(e)}",
                'severity': 'error'
            })
        
        return conflicts
    
    def _execute_validation_script(self, record, data_type, municipality_code):
        """Exécute un script de validation personnalisé
        
        Args:
            record (dict): Enregistrement à vérifier
            data_type (str): Type de données
            municipality_code (str): Code de la municipalité
            
        Returns:
            dict: Résultat du script
        """
        try:
            # Contexte sécurisé pour l'exécution du script
            context = {
                'record': record,
                'data_type': data_type,
                'municipality_code': municipality_code,
                'conflicts': [],
                'warnings': [],
                'env': self.env
            }
            
            # Exécuter le script dans un contexte restreint
            exec(self.validation_script, {"__builtins__": {}}, context)
            
            return {
                'conflicts': context.get('conflicts', []),
                'warnings': context.get('warnings', [])
            }
            
        except Exception as e:
            _logger.error(f"Validation script execution error: {str(e)}")
            return {
                'conflicts': [{
                    'id': 'script_execution_error',
                    'type': 'system_error',
                    'message': f"Erreur d'exécution du script: {str(e)}",
                    'severity': 'error'
                }],
                'warnings': []
            }
    
    def _attempt_auto_resolution(self, record, conflicts, data_type, municipality_code):
        """Tente la résolution automatique des conflits
        
        Args:
            record (dict): Enregistrement
            conflicts (list): Liste des conflits
            data_type (str): Type de données
            municipality_code (str): Code de la municipalité
            
        Returns:
            dict: Résultat de la résolution
        """
        resolved_conflicts = []
        
        try:
            if self.resolution_script:
                # Exécuter le script de résolution
                context = {
                    'record': record,
                    'conflicts': conflicts,
                    'data_type': data_type,
                    'municipality_code': municipality_code,
                    'resolved_conflicts': [],
                    'env': self.env
                }
                
                exec(self.resolution_script, {"__builtins__": {}}, context)
                resolved_conflicts = context.get('resolved_conflicts', [])
            
            return {
                'resolved': len(resolved_conflicts) > 0,
                'resolved_conflicts': resolved_conflicts
            }
            
        except Exception as e:
            _logger.error(f"Auto-resolution error: {str(e)}")
            return {
                'resolved': False,
                'resolved_conflicts': [],
                'error': str(e)
            }
    
    def _check_cross_municipal_citizen(self, identifiant, municipality_code):
        """Vérifie la cohérence d'un citoyen entre municipalités
        
        Args:
            identifiant (str): Identifiant unique du citoyen
            municipality_code (str): Code de la municipalité
            
        Returns:
            dict: Résultat du contrôle
        """
        # Implémentation simplifiée - à étendre avec l'API de réplication
        conflicts = []
        
        try:
            # Rechercher le citoyen dans d'autres municipalités
            # (Ici on simule - dans la réalité, on utiliserait l'API de réplication)
            other_municipalities = self.env['mairie.presence.communale'].search([
                ('citoyen_id.identifiant_unique', '=', identifiant)
            ]).mapped('commune_code')
            
            other_municipalities = [m for m in other_municipalities if m != municipality_code]
            
            if len(other_municipalities) > 3:  # Seuil arbitraire
                conflicts.append({
                    'id': 'excessive_municipal_presence',
                    'type': 'cross_municipal',
                    'field': 'identifiant_unique',
                    'message': f"Présence dans trop de municipalités: {len(other_municipalities)}",
                    'severity': 'warning',
                    'municipalities': other_municipalities
                })
        
        except Exception as e:
            _logger.error(f"Cross-municipal citizen check error: {str(e)}")
        
        return {'conflicts': conflicts}
    
    def _check_cross_municipal_presence(self, citoyen_id, municipality_code):
        """Vérifie la cohérence des présences entre municipalités
        
        Args:
            citoyen_id (int): ID du citoyen
            municipality_code (str): Code de la municipalité
            
        Returns:
            list: Liste des conflits
        """
        conflicts = []
        
        try:
            # Vérifier les présences multiples de type résidence
            residences = self.env['mairie.presence.communale'].search([
                ('citoyen_id', '=', citoyen_id),
                ('type_presence', '=', 'residence')
            ])
            
            if len(residences) > 1:
                conflicts.append({
                    'id': 'multiple_residences_cross_municipal',
                    'type': 'cross_municipal',
                    'field': 'type_presence',
                    'message': f"Résidences multiples détectées: {len(residences)}",
                    'severity': 'error',
                    'municipalities': residences.mapped('commune_code')
                })
        
        except Exception as e:
            _logger.error(f"Cross-municipal presence check error: {str(e)}")
        
        return conflicts
    
    # ========== MÉTHODES MODÈLE ==========
    
    @api.model
    def get_active_checks(self, data_type=None):
        """Retourne les contrôles actifs
        
        Args:
            data_type (str): Type de données (optionnel)
            
        Returns:
            recordset: Contrôles actifs
        """
        domain = [('is_active', '=', True)]
        if data_type:
            domain.append(('data_type', 'in', [data_type, 'all']))
        
        return self.search(domain)
    
    @api.model
    def run_all_checks(self, record, data_type, municipality_code):
        """Exécute tous les contrôles actifs sur un enregistrement
        
        Args:
            record (dict): Enregistrement à vérifier
            data_type (str): Type de données
            municipality_code (str): Code de la municipalité
            
        Returns:
            dict: Résultat global
        """
        active_checks = self.get_active_checks(data_type)
        
        all_conflicts = []
        all_warnings = []
        check_results = []
        
        for check in active_checks:
            result = check.check_record_coherence(record, data_type, municipality_code)
            all_conflicts.extend(result['conflicts'])
            all_warnings.extend(result['warnings'])
            check_results.append({
                'check_name': check.name,
                'check_type': check.check_type,
                'passed': result['passed'],
                'conflicts': len(result['conflicts']),
                'warnings': len(result['warnings'])
            })
        
        return {
            'conflicts': all_conflicts,
            'warnings': all_warnings,
            'check_results': check_results,
            'total_checks': len(active_checks),
            'passed_checks': len([r for r in check_results if r['passed']]),
            'overall_passed': len(all_conflicts) == 0
        }