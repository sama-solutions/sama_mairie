# -*- coding: utf-8 -*-

import json
from datetime import datetime, timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import logging

_logger = logging.getLogger(__name__)


class ReplicationAudit(models.Model):
    """Modèle de journal d'audit pour les réplications inter-municipales
    
    Task 38: Journal de réplication
    - Audit trail complet de toutes les réplications
    - Traçabilité des données et des opérations
    - Métriques et statistiques de réplication
    - Conformité et reporting
    """
    
    _name = 'replication.audit'
    _description = 'Journal d\'Audit de Réplication'
    _order = 'timestamp desc'
    _rec_name = 'display_name'
    
    # ========== IDENTIFICATION ==========
    
    audit_id = fields.Char(
        string="ID d'Audit",
        required=True,
        index=True,
        help="Identifiant unique de l'audit de réplication"
    )
    
    display_name = fields.Char(
        string="Nom d'Affichage",
        compute="_compute_display_name",
        store=True
    )
    
    # ========== INFORMATIONS DE RÉPLICATION ==========
    
    municipality_code = fields.Char(
        string="Code Municipalité",
        required=True,
        index=True,
        help="Code de la municipalité source"
    )
    
    target_municipality = fields.Char(
        string="Municipalité Cible",
        index=True,
        help="Code de la municipalité cible"
    )
    
    api_version = fields.Char(
        string="Version API",
        required=True,
        default='1.2.0',
        help="Version de l'API utilisée"
    )
    
    data_type = fields.Selection([
        ('mairie.citoyen', 'Citoyen'),
        ('mairie.service.demande', 'Demande de Service'),
        ('mairie.presence.communale', 'Présence Communale'),
        ('mairie.service.type', 'Type de Service'),
        ('all', 'Tous les Types')
    ], string="Type de Données", required=True, help="Type de données répliquées")
    
    # ========== MÉTRIQUES DE RÉPLICATION ==========
    
    records_count = fields.Integer(
        string="Nombre d'Enregistrements",
        default=0,
        help="Nombre total d'enregistrements dans la réplication"
    )
    
    records_processed = fields.Integer(
        string="Enregistrements Traités",
        default=0,
        help="Nombre d'enregistrements traités avec succès"
    )
    
    records_created = fields.Integer(
        string="Enregistrements Créés",
        default=0,
        help="Nombre de nouveaux enregistrements créés"
    )
    
    records_updated = fields.Integer(
        string="Enregistrements Mis à Jour",
        default=0,
        help="Nombre d'enregistrements mis à jour"
    )
    
    records_failed = fields.Integer(
        string="Enregistrements Échoués",
        default=0,
        help="Nombre d'enregistrements en échec"
    )
    
    conflicts_detected = fields.Integer(
        string="Conflits Détectés",
        default=0,
        help="Nombre de conflits détectés"
    )
    
    conflicts_resolved = fields.Integer(
        string="Conflits Résolus",
        default=0,
        help="Nombre de conflits résolus automatiquement"
    )
    
    # ========== STATUTS ==========
    
    validation_status = fields.Selection([
        ('success', 'Succès'),
        ('warning', 'Avertissement'),
        ('error', 'Erreur'),
        ('failed', 'Échec')
    ], string="Statut de Validation", default='success', required=True, help="Statut de la validation")
    
    compatibility_status = fields.Selection([
        ('compatible', 'Compatible'),
        ('migration_required', 'Migration Requise'),
        ('incompatible', 'Incompatible')
    ], string="Statut de Compatibilité", default='compatible', required=True, help="Statut de compatibilité")
    
    coherence_status = fields.Selection([
        ('coherent', 'Cohérent'),
        ('conflicts_resolved', 'Conflits Résolus'),
        ('conflicts_pending', 'Conflits en Attente'),
        ('incoherent', 'Incohérent')
    ], string="Statut de Cohérence", default='coherent', required=True, help="Statut de cohérence des données")
    
    migration_applied = fields.Boolean(
        string="Migration Appliquée",
        default=False,
        help="Indique si une migration a été appliquée"
    )
    
    # ========== PERFORMANCE ==========
    
    duration_ms = fields.Float(
        string="Durée (ms)",
        default=0.0,
        help="Durée de la réplication en millisecondes"
    )
    
    throughput_records_per_second = fields.Float(
        string="Débit (enreg/s)",
        compute="_compute_throughput",
        store=True,
        help="Débit en enregistrements par seconde"
    )
    
    data_size_mb = fields.Float(
        string="Taille des Données (MB)",
        default=0.0,
        help="Taille des données répliquées en mégaoctets"
    )
    
    # ========== DÉTAILS TECHNIQUES ==========
    
    validation_details = fields.Text(
        string="Détails de Validation",
        help="Détails JSON de la validation"
    )
    
    error_details = fields.Text(
        string="Détails d'Erreur",
        help="Détails des erreurs rencontrées"
    )
    
    migration_details = fields.Text(
        string="Détails de Migration",
        help="Détails JSON de la migration appliquée"
    )
    
    conflict_details = fields.Text(
        string="Détails des Conflits",
        help="Détails JSON des conflits détectés et résolus"
    )
    
    # ========== MÉTADONNÉES ==========
    
    timestamp = fields.Datetime(
        string="Horodatage",
        default=fields.Datetime.now,
        required=True,
        index=True,
        help="Horodatage de la réplication"
    )
    
    user_id = fields.Many2one(
        'res.users',
        string="Utilisateur",
        default=lambda self: self.env.user,
        help="Utilisateur ayant initié la réplication"
    )
    
    source_ip = fields.Char(
        string="IP Source",
        help="Adresse IP source de la réplication"
    )
    
    user_agent = fields.Char(
        string="User Agent",
        help="User agent du client de réplication"
    )
    
    # ========== CHECKSUM ET INTÉGRITÉ ==========
    
    data_checksum = fields.Char(
        string="Checksum des Données",
        help="Checksum SHA-256 des données répliquées"
    )
    
    integrity_verified = fields.Boolean(
        string="Intégrité Vérifiée",
        default=False,
        help="Indique si l'intégrité des données a été vérifiée"
    )
    
    # ========== COMPUTED FIELDS ==========
    
    @api.depends('audit_id', 'municipality_code', 'data_type', 'validation_status')
    def _compute_display_name(self):
        """Calcule le nom d'affichage"""
        for record in self:
            status_icon = {
                'success': '✅',
                'warning': '⚠️',
                'error': '❌',
                'failed': '💥'
            }.get(record.validation_status, '')
            
            record.display_name = f"{status_icon} {record.municipality_code} → {record.target_municipality or 'ALL'} ({record.data_type})"
    
    @api.depends('records_processed', 'duration_ms')
    def _compute_throughput(self):
        """Calcule le débit en enregistrements par seconde"""
        for record in self:
            if record.duration_ms > 0 and record.records_processed > 0:
                duration_seconds = record.duration_ms / 1000
                record.throughput_records_per_second = record.records_processed / duration_seconds
            else:
                record.throughput_records_per_second = 0.0
    
    # ========== CONSTRAINTS ==========
    
    @api.constrains('validation_details', 'error_details', 'migration_details', 'conflict_details')
    def _check_json_fields(self):
        """Vérifie que les champs JSON sont valides"""
        json_fields = ['validation_details', 'error_details', 'migration_details', 'conflict_details']
        
        for record in self:
            for field_name in json_fields:
                field_value = getattr(record, field_name)
                if field_value:
                    try:
                        json.loads(field_value)
                    except json.JSONDecodeError:
                        raise ValidationError(f"Le champ {field_name} doit contenir du JSON valide")
    
    @api.constrains('records_processed', 'records_count')
    def _check_records_consistency(self):
        """Vérifie la cohérence des compteurs d'enregistrements"""
        for record in self:
            if record.records_processed > record.records_count:
                raise ValidationError("Le nombre d'enregistrements traités ne peut pas dépasser le nombre total")
    
    # ========== MÉTHODES D'ANALYSE ==========
    
    @api.model
    def get_replication_statistics(self, municipality_code=None, date_from=None, date_to=None):
        """Retourne les statistiques de réplication
        
        Args:
            municipality_code (str): Code de municipalité (optionnel)
            date_from (datetime): Date de début (optionnel)
            date_to (datetime): Date de fin (optionnel)
            
        Returns:
            dict: Statistiques de réplication
        """
        domain = []
        
        if municipality_code:
            domain.append(('municipality_code', '=', municipality_code))
        
        if date_from:
            domain.append(('timestamp', '>=', date_from))
        
        if date_to:
            domain.append(('timestamp', '<=', date_to))
        
        records = self.search(domain)
        
        if not records:
            return {
                'total_replications': 0,
                'successful_replications': 0,
                'failed_replications': 0,
                'success_rate': 0.0,
                'total_records_processed': 0,
                'total_conflicts_resolved': 0,
                'avg_duration_ms': 0.0,
                'avg_throughput': 0.0
            }
        
        # Calculer les statistiques
        total_replications = len(records)
        successful_replications = len(records.filtered(lambda r: r.validation_status == 'success'))
        failed_replications = total_replications - successful_replications
        success_rate = (successful_replications / total_replications) * 100
        
        total_records_processed = sum(records.mapped('records_processed'))
        total_conflicts_resolved = sum(records.mapped('conflicts_resolved'))
        
        durations = records.mapped('duration_ms')
        avg_duration_ms = sum(durations) / len(durations) if durations else 0.0
        
        throughputs = records.mapped('throughput_records_per_second')
        avg_throughput = sum(throughputs) / len(throughputs) if throughputs else 0.0
        
        return {
            'total_replications': total_replications,
            'successful_replications': successful_replications,
            'failed_replications': failed_replications,
            'success_rate': success_rate,
            'total_records_processed': total_records_processed,
            'total_conflicts_resolved': total_conflicts_resolved,
            'avg_duration_ms': avg_duration_ms,
            'avg_throughput': avg_throughput,
            'period_start': date_from.isoformat() if date_from else None,
            'period_end': date_to.isoformat() if date_to else None
        }
    
    @api.model
    def get_performance_trends(self, municipality_code=None, days=30):
        """Retourne les tendances de performance
        
        Args:
            municipality_code (str): Code de municipalité (optionnel)
            days (int): Nombre de jours à analyser
            
        Returns:
            dict: Tendances de performance
        """
        date_from = fields.Datetime.now() - timedelta(days=days)
        
        domain = [('timestamp', '>=', date_from)]
        if municipality_code:
            domain.append(('municipality_code', '=', municipality_code))
        
        records = self.search(domain, order='timestamp asc')
        
        # Grouper par jour
        daily_stats = {}
        
        for record in records:
            day_key = record.timestamp.date().isoformat()
            
            if day_key not in daily_stats:
                daily_stats[day_key] = {
                    'replications': 0,
                    'successful': 0,
                    'records_processed': 0,
                    'total_duration_ms': 0.0,
                    'conflicts_resolved': 0
                }
            
            stats = daily_stats[day_key]
            stats['replications'] += 1
            if record.validation_status == 'success':
                stats['successful'] += 1
            stats['records_processed'] += record.records_processed
            stats['total_duration_ms'] += record.duration_ms
            stats['conflicts_resolved'] += record.conflicts_resolved
        
        # Calculer les métriques dérivées
        for day_key, stats in daily_stats.items():
            stats['success_rate'] = (stats['successful'] / stats['replications']) * 100 if stats['replications'] > 0 else 0
            stats['avg_duration_ms'] = stats['total_duration_ms'] / stats['replications'] if stats['replications'] > 0 else 0
            stats['avg_throughput'] = stats['records_processed'] / (stats['total_duration_ms'] / 1000) if stats['total_duration_ms'] > 0 else 0
        
        return {
            'period_days': days,
            'daily_statistics': daily_stats,
            'total_days_with_data': len(daily_stats)
        }
    
    @api.model
    def get_error_analysis(self, municipality_code=None, days=7):
        """Analyse les erreurs de réplication
        
        Args:
            municipality_code (str): Code de municipalité (optionnel)
            days (int): Nombre de jours à analyser
            
        Returns:
            dict: Analyse des erreurs
        """
        date_from = fields.Datetime.now() - timedelta(days=days)
        
        domain = [
            ('timestamp', '>=', date_from),
            ('validation_status', 'in', ['error', 'failed'])
        ]
        
        if municipality_code:
            domain.append(('municipality_code', '=', municipality_code))
        
        error_records = self.search(domain)
        
        # Analyser les types d'erreurs
        error_types = {}
        error_municipalities = {}
        error_data_types = {}
        
        for record in error_records:
            # Analyser les détails d'erreur
            if record.error_details:
                try:
                    error_data = json.loads(record.error_details)
                    error_type = error_data.get('error_type', 'unknown')
                    
                    if error_type not in error_types:
                        error_types[error_type] = 0
                    error_types[error_type] += 1
                    
                except json.JSONDecodeError:
                    if 'parse_error' not in error_types:
                        error_types['parse_error'] = 0
                    error_types['parse_error'] += 1
            
            # Analyser par municipalité
            muni = record.municipality_code
            if muni not in error_municipalities:
                error_municipalities[muni] = 0
            error_municipalities[muni] += 1
            
            # Analyser par type de données
            data_type = record.data_type
            if data_type not in error_data_types:
                error_data_types[data_type] = 0
            error_data_types[data_type] += 1
        
        return {
            'total_errors': len(error_records),
            'error_types': error_types,
            'error_by_municipality': error_municipalities,
            'error_by_data_type': error_data_types,
            'period_days': days
        }
    
    @api.model
    def get_compliance_report(self, municipality_code=None, date_from=None, date_to=None):
        """Génère un rapport de conformité
        
        Args:
            municipality_code (str): Code de municipalité (optionnel)
            date_from (datetime): Date de début (optionnel)
            date_to (datetime): Date de fin (optionnel)
            
        Returns:
            dict: Rapport de conformité
        """
        domain = []
        
        if municipality_code:
            domain.append(('municipality_code', '=', municipality_code))
        
        if date_from:
            domain.append(('timestamp', '>=', date_from))
        
        if date_to:
            domain.append(('timestamp', '<=', date_to))
        
        all_records = self.search(domain)
        
        # Métriques de conformité
        total_replications = len(all_records)
        integrity_verified_count = len(all_records.filtered('integrity_verified'))
        migration_applied_count = len(all_records.filtered('migration_applied'))
        
        # Statuts de validation
        validation_stats = {}
        for status in ['success', 'warning', 'error', 'failed']:
            validation_stats[status] = len(all_records.filtered(lambda r: r.validation_status == status))
        
        # Statuts de compatibilité
        compatibility_stats = {}
        for status in ['compatible', 'migration_required', 'incompatible']:
            compatibility_stats[status] = len(all_records.filtered(lambda r: r.compatibility_status == status))
        
        # Statuts de cohérence
        coherence_stats = {}
        for status in ['coherent', 'conflicts_resolved', 'conflicts_pending', 'incoherent']:
            coherence_stats[status] = len(all_records.filtered(lambda r: r.coherence_status == status))
        
        # Calcul des scores de conformité
        integrity_score = (integrity_verified_count / total_replications * 100) if total_replications > 0 else 0
        success_score = (validation_stats.get('success', 0) / total_replications * 100) if total_replications > 0 else 0
        compatibility_score = (compatibility_stats.get('compatible', 0) / total_replications * 100) if total_replications > 0 else 0
        coherence_score = (coherence_stats.get('coherent', 0) / total_replications * 100) if total_replications > 0 else 0
        
        overall_compliance_score = (integrity_score + success_score + compatibility_score + coherence_score) / 4
        
        return {
            'total_replications': total_replications,
            'integrity_verified_count': integrity_verified_count,
            'migration_applied_count': migration_applied_count,
            'validation_statistics': validation_stats,
            'compatibility_statistics': compatibility_stats,
            'coherence_statistics': coherence_stats,
            'compliance_scores': {
                'integrity_score': integrity_score,
                'success_score': success_score,
                'compatibility_score': compatibility_score,
                'coherence_score': coherence_score,
                'overall_compliance_score': overall_compliance_score
            },
            'period_start': date_from.isoformat() if date_from else None,
            'period_end': date_to.isoformat() if date_to else None,
            'report_generated': fields.Datetime.now().isoformat()
        }
    
    # ========== MÉTHODES D'EXPORT ==========
    
    @api.model
    def export_audit_data(self, format='json', municipality_code=None, date_from=None, date_to=None):
        """Exporte les données d'audit
        
        Args:
            format (str): Format d'export ('json', 'csv', 'xml')
            municipality_code (str): Code de municipalité (optionnel)
            date_from (datetime): Date de début (optionnel)
            date_to (datetime): Date de fin (optionnel)
            
        Returns:
            dict: Données d'export
        """
        domain = []
        
        if municipality_code:
            domain.append(('municipality_code', '=', municipality_code))
        
        if date_from:
            domain.append(('timestamp', '>=', date_from))
        
        if date_to:
            domain.append(('timestamp', '<=', date_to))
        
        records = self.search(domain)
        
        if format == 'json':
            return self._export_json(records)
        elif format == 'csv':
            return self._export_csv(records)
        elif format == 'xml':
            return self._export_xml(records)
        else:
            raise ValidationError(f"Format d'export non supporté: {format}")
    
    def _export_json(self, records):
        """Exporte en format JSON"""
        export_data = []
        
        for record in records:
            record_data = {
                'audit_id': record.audit_id,
                'municipality_code': record.municipality_code,
                'target_municipality': record.target_municipality,
                'api_version': record.api_version,
                'data_type': record.data_type,
                'records_processed': record.records_processed,
                'validation_status': record.validation_status,
                'compatibility_status': record.compatibility_status,
                'coherence_status': record.coherence_status,
                'duration_ms': record.duration_ms,
                'timestamp': record.timestamp.isoformat(),
                'integrity_verified': record.integrity_verified
            }
            export_data.append(record_data)
        
        return {
            'format': 'json',
            'data': export_data,
            'count': len(export_data)
        }
    
    def _export_csv(self, records):
        """Exporte en format CSV"""
        import csv
        import io
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # En-têtes
        headers = [
            'audit_id', 'municipality_code', 'target_municipality', 'api_version',
            'data_type', 'records_processed', 'validation_status', 'duration_ms',
            'timestamp', 'integrity_verified'
        ]
        writer.writerow(headers)
        
        # Données
        for record in records:
            row = [
                record.audit_id,
                record.municipality_code,
                record.target_municipality or '',
                record.api_version,
                record.data_type,
                record.records_processed,
                record.validation_status,
                record.duration_ms,
                record.timestamp.isoformat(),
                record.integrity_verified
            ]
            writer.writerow(row)
        
        return {
            'format': 'csv',
            'data': output.getvalue(),
            'count': len(records)
        }
    
    def _export_xml(self, records):
        """Exporte en format XML"""
        from xml.etree.ElementTree import Element, SubElement, tostring
        
        root = Element('replication_audit')
        root.set('count', str(len(records)))
        root.set('exported_at', fields.Datetime.now().isoformat())
        
        for record in records:
            audit_elem = SubElement(root, 'audit')
            
            fields_to_export = [
                'audit_id', 'municipality_code', 'target_municipality', 'api_version',
                'data_type', 'records_processed', 'validation_status', 'duration_ms',
                'integrity_verified'
            ]
            
            for field_name in fields_to_export:
                field_elem = SubElement(audit_elem, field_name)
                field_value = getattr(record, field_name)
                field_elem.text = str(field_value) if field_value is not None else ''
            
            # Timestamp spécial
            timestamp_elem = SubElement(audit_elem, 'timestamp')
            timestamp_elem.text = record.timestamp.isoformat()
        
        return {
            'format': 'xml',
            'data': tostring(root, encoding='unicode'),
            'count': len(records)
        }
    
    # ========== MÉTHODES DE NETTOYAGE ==========
    
    @api.model
    def cleanup_old_audits(self, days_to_keep=90):
        """Nettoie les anciens audits
        
        Args:
            days_to_keep (int): Nombre de jours à conserver
            
        Returns:
            dict: Résultat du nettoyage
        """
        cutoff_date = fields.Datetime.now() - timedelta(days=days_to_keep)
        
        old_audits = self.search([('timestamp', '<', cutoff_date)])
        deleted_count = len(old_audits)
        
        old_audits.unlink()
        
        return {
            'deleted_count': deleted_count,
            'cutoff_date': cutoff_date.isoformat(),
            'days_kept': days_to_keep
        }
    
    @api.model
    def archive_old_audits(self, days_to_archive=30):
        """Archive les anciens audits
        
        Args:
            days_to_archive (int): Nombre de jours avant archivage
            
        Returns:
            dict: Résultat de l'archivage
        """
        cutoff_date = fields.Datetime.now() - timedelta(days=days_to_archive)
        
        audits_to_archive = self.search([
            ('timestamp', '<', cutoff_date),
            ('active', '=', True)
        ])
        
        archived_count = len(audits_to_archive)
        audits_to_archive.write({'active': False})
        
        return {
            'archived_count': archived_count,
            'cutoff_date': cutoff_date.isoformat(),
            'days_to_archive': days_to_archive
        }