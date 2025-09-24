# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import logging

_logger = logging.getLogger(__name__)


class APIUsageLog(models.Model):
    """Log d'utilisation des API pour le suivi des versions
    
    Task 34: Gestion des versions et compatibilité
    - Suivi de l'utilisation des versions d'API
    - Métriques d'adoption des versions
    - Analyse des patterns d'utilisation
    """
    
    _name = 'api.usage.log'
    _description = 'Journal d\'Utilisation API'
    _order = 'timestamp desc'
    _rec_name = 'display_name'
    
    # ========== IDENTIFICATION ==========
    
    display_name = fields.Char(
        string="Nom d'Affichage",
        compute="_compute_display_name",
        store=True
    )
    
    # ========== UTILISATION ==========
    
    api_version = fields.Char(
        string="Version API",
        required=True,
        index=True,
        help="Version de l'API utilisée"
    )
    
    municipality_code = fields.Char(
        string="Code Municipalité",
        required=True,
        index=True,
        help="Code de la municipalité utilisatrice"
    )
    
    endpoint = fields.Char(
        string="Endpoint",
        help="Endpoint API appelé"
    )
    
    method = fields.Selection([
        ('GET', 'GET'),
        ('POST', 'POST'),
        ('PUT', 'PUT'),
        ('DELETE', 'DELETE'),
        ('PATCH', 'PATCH')
    ], string="Méthode HTTP", help="Méthode HTTP utilisée")
    
    # ========== TIMING ==========
    
    timestamp = fields.Datetime(
        string="Horodatage",
        required=True,
        default=fields.Datetime.now,
        index=True,
        help="Moment de l'utilisation"
    )
    
    response_time_ms = fields.Float(
        string="Temps de Réponse (ms)",
        help="Temps de réponse en millisecondes"
    )
    
    # ========== RÉSULTAT ==========
    
    status_code = fields.Integer(
        string="Code de Statut",
        help="Code de statut HTTP de la réponse"
    )
    
    success = fields.Boolean(
        string="Succès",
        compute="_compute_success",
        store=True,
        help="Appel réussi (status 2xx)"
    )
    
    error_message = fields.Text(
        string="Message d'Erreur",
        help="Message d'erreur si échec"
    )
    
    # ========== MÉTADONNÉES ==========
    
    user_agent = fields.Char(
        string="User Agent",
        help="User agent du client"
    )
    
    ip_address = fields.Char(
        string="Adresse IP",
        help="Adresse IP du client"
    )
    
    request_size_bytes = fields.Integer(
        string="Taille Requête (bytes)",
        help="Taille de la requête en bytes"
    )
    
    response_size_bytes = fields.Integer(
        string="Taille Réponse (bytes)",
        help="Taille de la réponse en bytes"
    )
    
    # ========== COMPUTED FIELDS ==========
    
    @api.depends('api_version', 'municipality_code', 'endpoint')
    def _compute_display_name(self):
        """Calcule le nom d'affichage"""
        for record in self:
            parts = [f"API v{record.api_version}"]
            if record.municipality_code:
                parts.append(record.municipality_code)
            if record.endpoint:
                parts.append(record.endpoint)
            record.display_name = " - ".join(parts)
    
    @api.depends('status_code')
    def _compute_success(self):
        """Calcule le succès basé sur le code de statut"""
        for record in self:
            record.success = 200 <= (record.status_code or 0) < 300
    
    # ========== MÉTHODES MODÈLE ==========
    
    @api.model
    def log_api_usage(self, api_version, municipality_code, endpoint=None, 
                     method=None, status_code=None, response_time_ms=None,
                     error_message=None, **kwargs):
        """Enregistre une utilisation d'API
        
        Args:
            api_version (str): Version de l'API
            municipality_code (str): Code de la municipalité
            endpoint (str): Endpoint appelé
            method (str): Méthode HTTP
            status_code (int): Code de statut
            response_time_ms (float): Temps de réponse
            error_message (str): Message d'erreur
            **kwargs: Métadonnées additionnelles
            
        Returns:
            recordset: Log créé
        """
        log_data = {
            'api_version': api_version,
            'municipality_code': municipality_code,
            'endpoint': endpoint,
            'method': method,
            'status_code': status_code,
            'response_time_ms': response_time_ms,
            'error_message': error_message,
            'user_agent': kwargs.get('user_agent'),
            'ip_address': kwargs.get('ip_address'),
            'request_size_bytes': kwargs.get('request_size_bytes'),
            'response_size_bytes': kwargs.get('response_size_bytes')
        }
        
        return self.create(log_data)
    
    @api.model
    def get_usage_statistics(self, municipality_code=None, api_version=None, 
                           date_from=None, date_to=None):
        """Retourne les statistiques d'utilisation
        
        Args:
            municipality_code (str): Code municipalité (optionnel)
            api_version (str): Version API (optionnel)
            date_from (datetime): Date de début (optionnel)
            date_to (datetime): Date de fin (optionnel)
            
        Returns:
            dict: Statistiques d'utilisation
        """
        domain = []
        
        if municipality_code:
            domain.append(('municipality_code', '=', municipality_code))
        if api_version:
            domain.append(('api_version', '=', api_version))
        if date_from:
            domain.append(('timestamp', '>=', date_from))
        if date_to:
            domain.append(('timestamp', '<=', date_to))
        
        logs = self.search(domain)
        
        if not logs:
            return {
                'total_calls': 0,
                'successful_calls': 0,
                'failed_calls': 0,
                'success_rate': 0.0,
                'average_response_time': 0.0,
                'unique_municipalities': 0,
                'api_versions': [],
                'top_endpoints': []
            }
        
        total_calls = len(logs)
        successful_calls = len(logs.filtered('success'))
        failed_calls = total_calls - successful_calls
        success_rate = (successful_calls / total_calls) * 100 if total_calls > 0 else 0.0
        
        # Temps de réponse moyen
        response_times = logs.filtered('response_time_ms').mapped('response_time_ms')
        average_response_time = sum(response_times) / len(response_times) if response_times else 0.0
        
        # Municipalités uniques
        unique_municipalities = len(logs.mapped('municipality_code'))
        
        # Versions d'API utilisées
        api_versions = list(set(logs.mapped('api_version')))
        
        # Top endpoints
        endpoint_counts = {}
        for log in logs.filtered('endpoint'):
            endpoint = log.endpoint
            endpoint_counts[endpoint] = endpoint_counts.get(endpoint, 0) + 1
        
        top_endpoints = sorted(endpoint_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            'total_calls': total_calls,
            'successful_calls': successful_calls,
            'failed_calls': failed_calls,
            'success_rate': success_rate,
            'average_response_time': average_response_time,
            'unique_municipalities': unique_municipalities,
            'api_versions': api_versions,
            'top_endpoints': top_endpoints
        }
    
    @api.model
    def cleanup_old_logs(self, max_age_days=365):
        """Nettoie les anciens logs
        
        Args:
            max_age_days (int): Âge maximum en jours
            
        Returns:
            int: Nombre de logs supprimés
        """
        from datetime import timedelta
        
        cutoff_date = fields.Datetime.now() - timedelta(days=max_age_days)
        
        old_logs = self.search([('timestamp', '<', cutoff_date)])
        count = len(old_logs)
        old_logs.unlink()
        
        return count


class ReplicationAudit(models.Model):
    """Audit des réplications inter-municipales
    
    Task 34: Gestion des versions et compatibilité
    - Audit complet des réplications
    - Traçabilité des migrations
    - Analyse des performances
    """
    
    _name = 'replication.audit'
    _description = 'Audit de Réplication'
    _order = 'timestamp desc'
    _rec_name = 'display_name'
    
    # ========== IDENTIFICATION ==========
    
    display_name = fields.Char(
        string="Nom d'Affichage",
        compute="_compute_display_name",
        store=True
    )
    
    audit_id = fields.Char(
        string="ID d'Audit",
        required=True,
        index=True,
        help="Identifiant unique de l'audit"
    )
    
    # ========== RÉPLICATION ==========
    
    municipality_code = fields.Char(
        string="Code Municipalité",
        required=True,
        index=True,
        help="Code de la municipalité source"
    )
    
    api_version = fields.Char(
        string="Version API",
        required=True,
        help="Version de l'API utilisée"
    )
    
    data_type = fields.Char(
        string="Type de Données",
        help="Type de données répliquées"
    )
    
    sync_id = fields.Char(
        string="ID de Synchronisation",
        help="Identifiant de la synchronisation"
    )
    
    # ========== MÉTRIQUES ==========
    
    records_count = fields.Integer(
        string="Nombre d'Enregistrements",
        help="Nombre d'enregistrements traités"
    )
    
    records_processed = fields.Integer(
        string="Enregistrements Traités",
        help="Nombre d'enregistrements traités avec succès"
    )
    
    conflicts_resolved = fields.Integer(
        string="Conflits Résolus",
        help="Nombre de conflits résolus"
    )
    
    # ========== STATUTS ==========
    
    validation_status = fields.Selection([
        ('success', 'Succès'),
        ('failed', 'Échec'),
        ('warning', 'Avertissement')
    ], string="Statut Validation", help="Statut de la validation")
    
    compatibility_status = fields.Selection([
        ('compatible', 'Compatible'),
        ('incompatible', 'Incompatible'),
        ('migration_required', 'Migration Requise')
    ], string="Statut Compatibilité", help="Statut de compatibilité")
    
    coherence_status = fields.Selection([
        ('coherent', 'Cohérent'),
        ('conflicts', 'Conflits'),
        ('resolved', 'Résolu')
    ], string="Statut Cohérence", help="Statut de cohérence")
    
    migration_applied = fields.Boolean(
        string="Migration Appliquée",
        help="Migration automatique appliquée"
    )
    
    # ========== TIMING ==========
    
    timestamp = fields.Datetime(
        string="Horodatage",
        required=True,
        default=fields.Datetime.now,
        index=True,
        help="Moment de l'audit"
    )
    
    duration_ms = fields.Float(
        string="Durée (ms)",
        help="Durée de la réplication en millisecondes"
    )
    
    # ========== DÉTAILS ==========
    
    validation_details = fields.Text(
        string="Détails Validation",
        help="Détails de la validation"
    )
    
    compatibility_details = fields.Text(
        string="Détails Compatibilité",
        help="Détails de la compatibilité"
    )
    
    coherence_details = fields.Text(
        string="Détails Cohérence",
        help="Détails de la cohérence"
    )
    
    error_details = fields.Text(
        string="Détails d'Erreur",
        help="Détails des erreurs rencontrées"
    )
    
    # ========== COMPUTED FIELDS ==========
    
    @api.depends('municipality_code', 'data_type', 'sync_id')
    def _compute_display_name(self):
        """Calcule le nom d'affichage"""
        for record in self:
            parts = [record.municipality_code or 'Unknown']
            if record.data_type:
                parts.append(record.data_type)
            if record.sync_id:
                parts.append(f"({record.sync_id[:8]})")
            record.display_name = " - ".join(parts)
    
    # ========== CRUD OVERRIDES ==========
    
    @api.model_create_multi
    def create(self, vals_list):
        """Override create pour générer l'ID d'audit"""
        for vals in vals_list:
            if not vals.get('audit_id'):
                vals['audit_id'] = self._generate_audit_id(
                    vals.get('municipality_code', ''),
                    vals.get('data_type', ''),
                    vals.get('sync_id', '')
                )
        
        return super().create(vals_list)
    
    # ========== MÉTHODES PUBLIQUES ==========
    
    def create_audit_log(self, audit_data):
        """Crée un log d'audit
        
        Args:
            audit_data (dict): Données d'audit
            
        Returns:
            recordset: Audit créé
        """
        return self.create(audit_data)
    
    def get_audit_statistics(self, municipality_code=None, date_from=None, date_to=None):
        """Retourne les statistiques d'audit
        
        Args:
            municipality_code (str): Code municipalité (optionnel)
            date_from (datetime): Date de début (optionnel)
            date_to (datetime): Date de fin (optionnel)
            
        Returns:
            dict: Statistiques d'audit
        """
        domain = []
        
        if municipality_code:
            domain.append(('municipality_code', '=', municipality_code))
        if date_from:
            domain.append(('timestamp', '>=', date_from))
        if date_to:
            domain.append(('timestamp', '<=', date_to))
        
        audits = self.search(domain)
        
        if not audits:
            return {
                'total_replications': 0,
                'successful_replications': 0,
                'failed_replications': 0,
                'success_rate': 0.0,
                'average_duration': 0.0,
                'total_records_processed': 0,
                'total_conflicts_resolved': 0
            }
        
        total_replications = len(audits)
        successful_replications = len(audits.filtered(lambda a: a.validation_status == 'success'))
        failed_replications = total_replications - successful_replications
        success_rate = (successful_replications / total_replications) * 100 if total_replications > 0 else 0.0
        
        # Durée moyenne
        durations = audits.filtered('duration_ms').mapped('duration_ms')
        average_duration = sum(durations) / len(durations) if durations else 0.0
        
        # Totaux
        total_records_processed = sum(audits.mapped('records_processed'))
        total_conflicts_resolved = sum(audits.mapped('conflicts_resolved'))
        
        return {
            'total_replications': total_replications,
            'successful_replications': successful_replications,
            'failed_replications': failed_replications,
            'success_rate': success_rate,
            'average_duration': average_duration,
            'total_records_processed': total_records_processed,
            'total_conflicts_resolved': total_conflicts_resolved
        }
    
    # ========== MÉTHODES PRIVÉES ==========
    
    def _generate_audit_id(self, municipality_code, data_type, sync_id):
        """Génère un ID unique pour l'audit
        
        Args:
            municipality_code (str): Code municipalité
            data_type (str): Type de données
            sync_id (str): ID de synchronisation
            
        Returns:
            str: ID unique
        """
        import hashlib
        import time
        
        unique_string = f"{municipality_code}:{data_type}:{sync_id}:{time.time()}"
        hash_object = hashlib.sha256(unique_string.encode())
        hash_hex = hash_object.hexdigest()[:16]
        
        return f"audit_{municipality_code.lower() if municipality_code else 'unknown'}_{hash_hex}"
    
    # ========== MÉTHODES MODÈLE ==========
    
    @api.model
    def cleanup_old_audits(self, max_age_days=180):
        """Nettoie les anciens audits
        
        Args:
            max_age_days (int): Âge maximum en jours
            
        Returns:
            int: Nombre d'audits supprimés
        """
        from datetime import timedelta
        
        cutoff_date = fields.Datetime.now() - timedelta(days=max_age_days)
        
        old_audits = self.search([('timestamp', '<', cutoff_date)])
        count = len(old_audits)
        old_audits.unlink()
        
        return count