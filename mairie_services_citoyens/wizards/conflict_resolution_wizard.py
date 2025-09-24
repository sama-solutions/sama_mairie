# -*- coding: utf-8 -*-

import json
from datetime import datetime
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging

_logger = logging.getLogger(__name__)


class ConflictResolutionWizard(models.TransientModel):
    """Assistant pour résoudre les conflits manuellement
    
    Task 44: Outils de résolution de conflits
    - Assistant interactif pour résolution manuelle
    - Comparaison visuelle des données en conflit
    - Outils de fusion et de résolution
    - Validation et application des résolutions
    """
    
    _name = 'conflict.resolution.wizard'
    _description = 'Assistant de Résolution de Conflits'
    
    # ========== IDENTIFICATION ==========
    
    task_id = fields.Many2one(
        'conflict.resolution.task',
        string="Tâche de Résolution",
        required=True,
        ondelete='cascade',
        help="Tâche de résolution de conflit associée"
    )
    
    conflict_id = fields.Char(
        string="ID du Conflit",
        related='task_id.conflict_id',
        readonly=True
    )
    
    conflict_type = fields.Selection(
        related='task_id.conflict_type',
        readonly=True
    )
    
    # ========== DONNÉES DU CONFLIT ==========
    
    source_data_display = fields.Text(
        string="Données Source",
        compute="_compute_data_display",
        help="Données source formatées pour affichage"
    )
    
    target_data_display = fields.Text(
        string="Données Cible",
        compute="_compute_data_display",
        help="Données cible formatées pour affichage"
    )
    
    conflict_details_display = fields.Text(
        string="Détails du Conflit",
        compute="_compute_data_display",
        help="Détails du conflit formatés"
    )
    
    # ========== STRATÉGIE DE RÉSOLUTION ==========
    
    resolution_strategy = fields.Selection([
        ('source_wins', 'Conserver les Données Source'),
        ('target_wins', 'Conserver les Données Cible'),
        ('manual_merge', 'Fusion Manuelle'),
        ('custom_data', 'Données Personnalisées'),
        ('escalate', 'Escalader vers Superviseur')
    ], string="Stratégie de Résolution", required=True, default='source_wins',
       help="Stratégie à utiliser pour résoudre le conflit")
    
    # ========== DONNÉES DE RÉSOLUTION ==========
    
    merged_data = fields.Text(
        string="Données Fusionnées",
        help="Données résultant de la fusion manuelle (JSON)"
    )
    
    custom_data = fields.Text(
        string="Données Personnalisées",
        help="Données personnalisées pour la résolution (JSON)"
    )
    
    resolution_notes = fields.Text(
        string="Notes de Résolution",
        help="Notes explicatives sur la résolution choisie"
    )
    
    # ========== VALIDATION ==========
    
    validation_errors = fields.Text(
        string="Erreurs de Validation",
        readonly=True,
        help="Erreurs détectées lors de la validation"
    )
    
    is_valid = fields.Boolean(
        string="Résolution Valide",
        compute="_compute_validation",
        help="Indique si la résolution est valide"
    )
    
    # ========== PREVIEW ==========
    
    preview_data = fields.Text(
        string="Aperçu du Résultat",
        compute="_compute_preview",
        help="Aperçu des données après résolution"
    )
    
    # ========== COMPUTED FIELDS ==========
    
    @api.depends('task_id.source_data', 'task_id.target_data', 'task_id.conflict_details')
    def _compute_data_display(self):
        """Formate les données pour affichage"""
        for wizard in self:
            try:
                # Formater les données source
                if wizard.task_id.source_data:
                    source_data = json.loads(wizard.task_id.source_data)
                    wizard.source_data_display = json.dumps(source_data, indent=2, ensure_ascii=False)
                else:
                    wizard.source_data_display = "Aucune donnée source"
                
                # Formater les données cible
                if wizard.task_id.target_data:
                    target_data = json.loads(wizard.task_id.target_data)
                    wizard.target_data_display = json.dumps(target_data, indent=2, ensure_ascii=False)
                else:
                    wizard.target_data_display = "Aucune donnée cible"
                
                # Formater les détails du conflit
                if wizard.task_id.conflict_details:
                    conflict_details = json.loads(wizard.task_id.conflict_details)
                    wizard.conflict_details_display = json.dumps(conflict_details, indent=2, ensure_ascii=False)
                else:
                    wizard.conflict_details_display = "Aucun détail de conflit"
                    
            except json.JSONDecodeError as e:
                wizard.source_data_display = f"Erreur de format JSON: {str(e)}"
                wizard.target_data_display = f"Erreur de format JSON: {str(e)}"
                wizard.conflict_details_display = f"Erreur de format JSON: {str(e)}"
    
    @api.depends('resolution_strategy', 'merged_data', 'custom_data')
    def _compute_validation(self):
        """Valide la résolution choisie"""
        for wizard in self:
            validation_errors = []
            
            try:
                if wizard.resolution_strategy == 'manual_merge':
                    if not wizard.merged_data:
                        validation_errors.append("Les données fusionnées sont requises pour la fusion manuelle")
                    else:
                        try:
                            json.loads(wizard.merged_data)
                        except json.JSONDecodeError:
                            validation_errors.append("Les données fusionnées doivent être du JSON valide")
                
                elif wizard.resolution_strategy == 'custom_data':
                    if not wizard.custom_data:
                        validation_errors.append("Les données personnalisées sont requises")
                    else:
                        try:
                            json.loads(wizard.custom_data)
                        except json.JSONDecodeError:
                            validation_errors.append("Les données personnalisées doivent être du JSON valide")
                
                # Validation spécifique selon le type de conflit
                if wizard.conflict_type == 'duplicate_key':
                    validation_errors.extend(wizard._validate_duplicate_key_resolution())
                elif wizard.conflict_type == 'referential_integrity':
                    validation_errors.extend(wizard._validate_referential_integrity_resolution())
                
                wizard.validation_errors = '\n'.join(validation_errors) if validation_errors else False
                wizard.is_valid = len(validation_errors) == 0
                
            except Exception as e:
                wizard.validation_errors = f"Erreur de validation: {str(e)}"
                wizard.is_valid = False
    
    @api.depends('resolution_strategy', 'merged_data', 'custom_data', 'task_id.source_data', 'task_id.target_data')
    def _compute_preview(self):
        """Calcule l'aperçu du résultat"""
        for wizard in self:
            try:
                preview_data = wizard._get_resolution_data()
                if preview_data:
                    wizard.preview_data = json.dumps(preview_data, indent=2, ensure_ascii=False)
                else:
                    wizard.preview_data = "Aucun aperçu disponible"
            except Exception as e:
                wizard.preview_data = f"Erreur lors de la génération de l'aperçu: {str(e)}"
    
    # ========== MÉTHODES DE VALIDATION ==========
    
    def _validate_duplicate_key_resolution(self):
        """Valide la résolution pour les conflits de clé dupliquée"""
        errors = []
        
        try:
            resolution_data = self._get_resolution_data()
            if not resolution_data:
                errors.append("Impossible de déterminer les données de résolution")
                return errors
            
            # Vérifier que les champs uniques sont présents
            unique_fields = ['identifiant_unique', 'email', 'numero_cni']
            
            for field in unique_fields:
                if field in resolution_data:
                    value = resolution_data[field]
                    if value:
                        # Vérifier l'unicité en base
                        if self._check_field_uniqueness(field, value):
                            errors.append(f"La valeur '{value}' pour le champ '{field}' existe déjà")
            
        except Exception as e:
            errors.append(f"Erreur lors de la validation de clé dupliquée: {str(e)}")
        
        return errors
    
    def _validate_referential_integrity_resolution(self):
        """Valide la résolution pour les conflits d'intégrité référentielle"""
        errors = []
        
        try:
            resolution_data = self._get_resolution_data()
            if not resolution_data:
                errors.append("Impossible de déterminer les données de résolution")
                return errors
            
            # Vérifier les références
            reference_fields = {
                'citoyen_id': 'mairie.citoyen',
                'service_type_id': 'mairie.service.type'
            }
            
            for field, model in reference_fields.items():
                if field in resolution_data:
                    ref_id = resolution_data[field]
                    if ref_id and not self._check_reference_exists(model, ref_id):
                        errors.append(f"La référence {ref_id} n'existe pas dans le modèle {model}")
            
        except Exception as e:
            errors.append(f"Erreur lors de la validation d'intégrité référentielle: {str(e)}")
        
        return errors
    
    def _check_field_uniqueness(self, field_name, value):
        """Vérifie l'unicité d'un champ"""
        try:
            # Rechercher dans le modèle approprié selon le type de conflit
            model_name = 'mairie.citoyen'  # Par défaut
            
            if hasattr(self.env[model_name], field_name):
                existing = self.env[model_name].search([(field_name, '=', value)], limit=1)
                return bool(existing)
            
        except Exception:
            pass
        
        return False
    
    def _check_reference_exists(self, model_name, ref_id):
        """Vérifie qu'une référence existe"""
        try:
            if ref_id:
                record = self.env[model_name].browse(ref_id)
                return record.exists()
        except Exception:
            pass
        
        return False
    
    # ========== MÉTHODES DE RÉSOLUTION ==========
    
    def _get_resolution_data(self):
        """Retourne les données de résolution selon la stratégie choisie"""
        try:
            if self.resolution_strategy == 'source_wins':
                if self.task_id.source_data:
                    return json.loads(self.task_id.source_data)
            
            elif self.resolution_strategy == 'target_wins':
                if self.task_id.target_data:
                    return json.loads(self.task_id.target_data)
            
            elif self.resolution_strategy == 'manual_merge':
                if self.merged_data:
                    return json.loads(self.merged_data)
            
            elif self.resolution_strategy == 'custom_data':
                if self.custom_data:
                    return json.loads(self.custom_data)
            
        except json.JSONDecodeError:
            pass
        
        return None
    
    def action_auto_merge(self):
        """Effectue une fusion automatique des données"""
        self.ensure_one()
        
        try:
            source_data = json.loads(self.task_id.source_data) if self.task_id.source_data else {}
            target_data = json.loads(self.task_id.target_data) if self.task_id.target_data else {}
            
            # Fusion intelligente
            merged = target_data.copy()
            
            for key, value in source_data.items():
                if key not in merged or not merged[key]:
                    # Prendre la valeur source si la cible est vide
                    merged[key] = value
                elif key in merged and merged[key] != value:
                    # En cas de conflit, prendre la valeur la plus récente
                    if key in ['write_date', 'last_modified']:
                        if value > merged[key]:
                            merged[key] = value
                    elif isinstance(value, str) and isinstance(merged[key], str):
                        # Pour les chaînes, prendre la plus longue
                        if len(value) > len(merged[key]):
                            merged[key] = value
            
            self.merged_data = json.dumps(merged, indent=2, ensure_ascii=False)
            self.resolution_strategy = 'manual_merge'
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'message': 'Fusion automatique effectuée. Vérifiez le résultat.',
                    'type': 'success'
                }
            }
            
        except Exception as e:
            raise UserError(f"Erreur lors de la fusion automatique: {str(e)}")
    
    def action_copy_source(self):
        """Copie les données source vers les données personnalisées"""
        self.ensure_one()
        
        if self.task_id.source_data:
            self.custom_data = self.task_id.source_data
            self.resolution_strategy = 'custom_data'
        else:
            raise UserError("Aucune donnée source disponible")
    
    def action_copy_target(self):
        """Copie les données cible vers les données personnalisées"""
        self.ensure_one()
        
        if self.task_id.target_data:
            self.custom_data = self.task_id.target_data
            self.resolution_strategy = 'custom_data'
        else:
            raise UserError("Aucune donnée cible disponible")
    
    def action_validate_resolution(self):
        """Valide la résolution avant application"""
        self.ensure_one()
        
        if not self.is_valid:
            raise UserError(f"La résolution n'est pas valide:\n{self.validation_errors}")
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'message': 'Résolution validée avec succès !',
                'type': 'success'
            }
        }
    
    def action_apply_resolution(self):
        """Applique la résolution du conflit"""
        self.ensure_one()
        
        if not self.is_valid:
            raise UserError(f"Impossible d'appliquer une résolution invalide:\n{self.validation_errors}")
        
        try:
            # Préparer les données de résolution
            resolution_data = self._get_resolution_data()
            
            if not resolution_data:
                raise UserError("Aucune donnée de résolution disponible")
            
            # Appliquer la résolution via la tâche
            result = self.task_id.action_resolve_conflict(
                self.resolution_strategy,
                resolution_data,
                self.resolution_notes
            )
            
            if result['success']:
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'message': 'Conflit résolu avec succès !',
                        'type': 'success'
                    }
                }
            else:
                raise UserError(f"Erreur lors de l'application: {result['error']}")
                
        except Exception as e:
            raise UserError(f"Erreur lors de l'application de la résolution: {str(e)}")
    
    def action_escalate(self):
        """Escalade le conflit vers un superviseur"""
        self.ensure_one()
        
        try:
            self.task_id.action_escalate()
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'message': 'Conflit escaladé vers le superviseur.',
                    'type': 'info'
                }
            }
            
        except Exception as e:
            raise UserError(f"Erreur lors de l'escalade: {str(e)}")
    
    # ========== MÉTHODES D'ANALYSE ==========
    
    def action_analyze_conflict(self):
        """Analyse le conflit et propose des recommandations"""
        self.ensure_one()
        
        try:
            conflict_details = json.loads(self.task_id.conflict_details) if self.task_id.conflict_details else {}
            source_data = json.loads(self.task_id.source_data) if self.task_id.source_data else {}
            target_data = json.loads(self.task_id.target_data) if self.task_id.target_data else {}
            
            analysis = {
                'conflict_type': self.conflict_type,
                'recommendations': [],
                'risk_level': 'low',
                'affected_fields': []
            }
            
            # Analyser selon le type de conflit
            if self.conflict_type == 'data_mismatch':
                analysis.update(self._analyze_data_mismatch(source_data, target_data))
            elif self.conflict_type == 'version_conflict':
                analysis.update(self._analyze_version_conflict(source_data, target_data))
            elif self.conflict_type == 'duplicate_key':
                analysis.update(self._analyze_duplicate_key(source_data, target_data))
            
            # Afficher l'analyse
            message = f"""
Analyse du Conflit:
Type: {analysis['conflict_type']}
Niveau de Risque: {analysis['risk_level']}
Champs Affectés: {', '.join(analysis['affected_fields'])}

Recommandations:
{chr(10).join('• ' + rec for rec in analysis['recommendations'])}
            """
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'message': message,
                    'type': 'info',
                    'sticky': True
                }
            }
            
        except Exception as e:
            raise UserError(f"Erreur lors de l'analyse: {str(e)}")
    
    def _analyze_data_mismatch(self, source_data, target_data):
        """Analyse les conflits de données différentes"""
        analysis = {
            'recommendations': [],
            'risk_level': 'medium',
            'affected_fields': []
        }
        
        # Comparer les champs
        all_fields = set(source_data.keys()) | set(target_data.keys())
        
        for field in all_fields:
            source_value = source_data.get(field)
            target_value = target_data.get(field)
            
            if source_value != target_value:
                analysis['affected_fields'].append(field)
                
                # Recommandations spécifiques par champ
                if field in ['email', 'telephone']:
                    analysis['recommendations'].append(f"Vérifier la validité de {field} avant fusion")
                elif field in ['nom', 'prenom']:
                    analysis['recommendations'].append(f"Attention aux différences de casse pour {field}")
                elif field in ['date_naissance']:
                    analysis['recommendations'].append(f"Vérifier la cohérence de {field}")
        
        if len(analysis['affected_fields']) > 5:
            analysis['risk_level'] = 'high'
            analysis['recommendations'].append("Nombreux champs en conflit - révision manuelle recommandée")
        
        return analysis
    
    def _analyze_version_conflict(self, source_data, target_data):
        """Analyse les conflits de version"""
        analysis = {
            'recommendations': ['Utiliser la version la plus récente', 'Vérifier les modifications simultanées'],
            'risk_level': 'medium',
            'affected_fields': ['write_date', 'last_modified']
        }
        
        return analysis
    
    def _analyze_duplicate_key(self, source_data, target_data):
        """Analyse les conflits de clé dupliquée"""
        analysis = {
            'recommendations': ['Vérifier l\'unicité des identifiants', 'Considérer la fusion des enregistrements'],
            'risk_level': 'high',
            'affected_fields': ['identifiant_unique', 'email', 'numero_cni']
        }
        
        return analysis


class ConflictComparisonWizard(models.TransientModel):
    """Assistant de comparaison détaillée des conflits"""
    
    _name = 'conflict.comparison.wizard'
    _description = 'Comparaison Détaillée de Conflits'
    
    # ========== IDENTIFICATION ==========
    
    task_id = fields.Many2one(
        'conflict.resolution.task',
        string="Tâche de Résolution",
        required=True
    )
    
    # ========== COMPARAISON CHAMP PAR CHAMP ==========
    
    field_comparisons = fields.One2many(
        'conflict.field.comparison',
        'wizard_id',
        string="Comparaisons de Champs",
        compute="_compute_field_comparisons"
    )
    
    @api.depends('task_id.source_data', 'task_id.target_data')
    def _compute_field_comparisons(self):
        """Calcule les comparaisons champ par champ"""
        for wizard in self:
            comparisons = []
            
            try:
                source_data = json.loads(wizard.task_id.source_data) if wizard.task_id.source_data else {}
                target_data = json.loads(wizard.task_id.target_data) if wizard.task_id.target_data else {}
                
                all_fields = set(source_data.keys()) | set(target_data.keys())
                
                for field in all_fields:
                    source_value = source_data.get(field, '')
                    target_value = target_data.get(field, '')
                    
                    comparison = {
                        'field_name': field,
                        'source_value': str(source_value),
                        'target_value': str(target_value),
                        'has_conflict': source_value != target_value,
                        'recommended_action': wizard._get_field_recommendation(field, source_value, target_value)
                    }
                    
                    comparisons.append(comparison)
                
                # Créer les enregistrements de comparaison
                wizard.field_comparisons = [(5, 0, 0)]  # Supprimer les existants
                for comp in comparisons:
                    wizard.field_comparisons = [(0, 0, comp)]
                    
            except Exception as e:
                _logger.error(f"Erreur lors de la comparaison des champs: {str(e)}")
    
    def _get_field_recommendation(self, field_name, source_value, target_value):
        """Retourne une recommandation pour un champ"""
        if source_value == target_value:
            return "Aucun conflit"
        
        recommendations = {
            'email': 'Vérifier la validité et l\'unicité',
            'telephone': 'Vérifier le format et la validité',
            'nom': 'Vérifier la casse et l\'orthographe',
            'prenom': 'Vérifier la casse et l\'orthographe',
            'date_naissance': 'Vérifier la cohérence de la date',
            'identifiant_unique': 'ATTENTION: Champ unique - vérifier l\'unicité'
        }
        
        return recommendations.get(field_name, 'Examiner manuellement')


class ConflictFieldComparison(models.TransientModel):
    """Comparaison d'un champ en conflit"""
    
    _name = 'conflict.field.comparison'
    _description = 'Comparaison de Champ en Conflit'
    
    wizard_id = fields.Many2one(
        'conflict.comparison.wizard',
        string="Assistant de Comparaison",
        ondelete='cascade'
    )
    
    field_name = fields.Char(
        string="Nom du Champ",
        required=True
    )
    
    source_value = fields.Text(
        string="Valeur Source"
    )
    
    target_value = fields.Text(
        string="Valeur Cible"
    )
    
    has_conflict = fields.Boolean(
        string="En Conflit",
        default=False
    )
    
    recommended_action = fields.Char(
        string="Action Recommandée"
    )
    
    selected_value = fields.Selection([
        ('source', 'Valeur Source'),
        ('target', 'Valeur Cible'),
        ('custom', 'Valeur Personnalisée')
    ], string="Valeur Sélectionnée")
    
    custom_value = fields.Text(
        string="Valeur Personnalisée"
    )