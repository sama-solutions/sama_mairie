# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from datetime import datetime

class StMigrationLog(models.Model):
    """Modèle pour logs de migration"""
    
    _name = 'st.migration.log'
    _description = 'Log Migration Services Techniques'
    _order = 'timestamp desc'
    _rec_name = 'step_name'
    
    # ===== IDENTIFICATION =====
    step_name = fields.Char(
        'Nom Étape',
        required=True,
        help="Nom de l'étape de migration"
    )
    
    status = fields.Selection([
        ('started', 'Démarrée'),
        ('completed', 'Terminée'),
        ('failed', 'Échec'),
        ('warning', 'Avertissement')
    ], string='Statut', required=True, default='started')
    
    timestamp = fields.Datetime(
        'Timestamp',
        required=True,
        default=fields.Datetime.now
    )
    
    # ===== DÉTAILS =====
    details = fields.Text(
        'Détails',
        help="Détails de l'étape de migration"
    )
    
    error_message = fields.Text(
        'Message Erreur'
    )
    
    duration_seconds = fields.Float(
        'Durée (secondes)',
        help="Durée d'exécution de l'étape"
    )
    
    # ===== CONTEXTE =====
    user_id = fields.Many2one(
        'res.users',
        'Utilisateur',
        default=lambda self: self.env.user
    )
    
    migration_type = fields.Selection([
        ('installation', 'Installation'),
        ('upgrade', 'Mise à jour'),
        ('data_import', 'Import Données'),
        ('configuration', 'Configuration'),
        ('validation', 'Validation')
    ], string='Type Migration')
    
    # ===== MÉTHODES =====
    
    @api.model
    def log_step(self, step_name, status='started', details=None, migration_type=None):
        """Méthode utilitaire pour logger une étape"""
        return self.create({
            'step_name': step_name,
            'status': status,
            'details': details,
            'migration_type': migration_type
        })
    
    @api.model
    def get_migration_summary(self, hours=24):
        """Résumé migration dernières heures"""
        domain = [
            ('timestamp', '>=', fields.Datetime.now() - timedelta(hours=hours))
        ]
        
        logs = self.search(domain)
        
        summary = {
            'total_steps': len(logs),
            'completed': len(logs.filtered(lambda l: l.status == 'completed')),
            'failed': len(logs.filtered(lambda l: l.status == 'failed')),
            'warnings': len(logs.filtered(lambda l: l.status == 'warning')),
            'in_progress': len(logs.filtered(lambda l: l.status == 'started')),
            'success_rate': 0
        }
        
        if summary['total_steps'] > 0:
            summary['success_rate'] = (summary['completed'] / summary['total_steps']) * 100
        
        return summary


class StDataValidation(models.Model):
    """Modèle pour validation données après migration"""
    
    _name = 'st.data.validation'
    _description = 'Validation Données Migration'
    _order = 'validation_date desc'
    
    # ===== IDENTIFICATION =====
    name = fields.Char(
        'Nom Validation',
        required=True
    )
    
    validation_type = fields.Selection([
        ('data_integrity', 'Intégrité Données'),
        ('business_rules', 'Règles Métier'),
        ('performance', 'Performance'),
        ('security', 'Sécurité'),
        ('functional', 'Fonctionnel')
    ], string='Type Validation', required=True)
    
    validation_date = fields.Datetime(
        'Date Validation',
        required=True,
        default=fields.Datetime.now
    )
    
    # ===== RÉSULTATS =====
    status = fields.Selection([
        ('passed', 'Réussie'),
        ('failed', 'Échec'),
        ('warning', 'Avertissement'),
        ('skipped', 'Ignorée')
    ], string='Statut', required=True)
    
    score = fields.Float(
        'Score (%)',
        help="Score de validation en pourcentage"
    )
    
    # ===== DÉTAILS =====
    description = fields.Text(
        'Description',
        help="Description de la validation"
    )
    
    results_json = fields.Text(
        'Résultats JSON',
        help="Résultats détaillés au format JSON"
    )
    
    recommendations = fields.Text(
        'Recommandations',
        help="Recommandations suite à la validation"
    )
    
    # ===== MÉTHODES =====
    
    @api.model
    def run_data_integrity_validation(self):
        """Validation intégrité données"""
        validations = []
        
        # 1. Validation communes
        communes_validation = self._validate_communes_data()
        validations.append(communes_validation)
        
        # 2. Validation interventions
        interventions_validation = self._validate_interventions_data()
        validations.append(interventions_validation)
        
        # 3. Validation utilisateurs
        users_validation = self._validate_users_data()
        validations.append(users_validation)
        
        return validations
    
    def _validate_communes_data(self):
        """Validation données communes"""
        issues = []
        
        # Communes sans coordonnées
        communes_sans_coords = self.env['mairie.commune'].search_count([
            ('coordonnees_centre', '=', False)
        ])
        if communes_sans_coords > 0:
            issues.append(f"{communes_sans_coords} communes sans coordonnées GPS")
        
        # Communes sans contact
        communes_sans_contact = self.env['mairie.commune'].search_count([
            ('telephone', '=', False),
            ('email', '=', False)
        ])
        if communes_sans_contact > 0:
            issues.append(f"{communes_sans_contact} communes sans contact")
        
        # Score validation
        total_communes = self.env['mairie.commune'].search_count([])
        score = max(0, 100 - (len(issues) * 20))
        
        return self.create({
            'name': 'Validation Données Communes',
            'validation_type': 'data_integrity',
            'status': 'passed' if not issues else 'warning',
            'score': score,
            'description': f"Validation de {total_communes} communes",
            'results_json': json.dumps({
                'total_communes': total_communes,
                'issues': issues
            }),
            'recommendations': '\n'.join([
                '- Compléter coordonnées GPS manquantes',
                '- Ajouter informations contact communes'
            ]) if issues else 'Données communes conformes'
        })
    
    def _validate_interventions_data(self):
        """Validation données interventions"""
        issues = []
        
        # Interventions sans commune
        interventions_sans_commune = self.env['st.intervention'].search_count([
            ('commune_id', '=', False)
        ])
        if interventions_sans_commune > 0:
            issues.append(f"{interventions_sans_commune} interventions sans commune")
        
        # Interventions sans coordonnées
        interventions_sans_coords = self.env['st.intervention'].search_count([
            ('coordonnees_gps', '=', False)
        ])
        if interventions_sans_coords > 0:
            issues.append(f"{interventions_sans_coords} interventions sans géolocalisation")
        
        # Score validation
        total_interventions = self.env['st.intervention'].search_count([])
        score = max(0, 100 - (len(issues) * 15))
        
        return self.create({
            'name': 'Validation Données Interventions',
            'validation_type': 'data_integrity',
            'status': 'passed' if not issues else 'warning',
            'score': score,
            'description': f"Validation de {total_interventions} interventions",
            'results_json': json.dumps({
                'total_interventions': total_interventions,
                'issues': issues
            }),
            'recommendations': '\n'.join([
                '- Assigner commune à toutes interventions',
                '- Géolocaliser interventions manquantes'
            ]) if issues else 'Données interventions conformes'
        })
    
    def _validate_users_data(self):
        """Validation données utilisateurs"""
        issues = []
        
        # Utilisateurs sans groupes ST
        users_sans_groupes = self.env['res.users'].search([
            ('active', '=', True),
            ('groups_id', 'not in', [
                self.env.ref('mairie_services_techniques.group_st_manager').id,
                self.env.ref('mairie_services_techniques.group_st_chef_equipe').id,
                self.env.ref('mairie_services_techniques.group_st_agent_terrain').id
            ])
        ])
        
        if len(users_sans_groupes) > 5:  # Tolérance pour admin, etc.
            issues.append(f"{len(users_sans_groupes)} utilisateurs sans groupes ST")
        
        # Score validation
        total_users = self.env['res.users'].search_count([('active', '=', True)])
        score = max(0, 100 - (len(issues) * 25))
        
        return self.create({
            'name': 'Validation Données Utilisateurs',
            'validation_type': 'data_integrity',
            'status': 'passed' if not issues else 'warning',
            'score': score,
            'description': f"Validation de {total_users} utilisateurs",
            'results_json': json.dumps({
                'total_users': total_users,
                'issues': issues
            }),
            'recommendations': '\n'.join([
                '- Assigner groupes Services Techniques appropriés'
            ]) if issues else 'Données utilisateurs conformes'
        })


from datetime import timedelta
import json