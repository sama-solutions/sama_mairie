# -*- coding: utf-8 -*-

import json
from datetime import datetime, timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging

_logger = logging.getLogger(__name__)


class ConflictResolutionTask(models.Model):
    """Modèle pour les tâches de résolution manuelle de conflits
    
    Task 37: Gestion des conflits - Tâches de résolution manuelle
    - Gestion des conflits nécessitant une intervention manuelle
    - Workflow de résolution avec assignation
    - Historique et audit des résolutions
    - Interface de résolution pour les utilisateurs
    """
    
    _name = 'conflict.resolution.task'
    _description = 'Tâche de Résolution de Conflit'
    _order = 'priority desc, created_date desc'
    _rec_name = 'display_name'
    
    # ========== IDENTIFICATION ==========
    
    name = fields.Char(
        string="Nom de la Tâche",
        required=True,
        help="Nom descriptif de la tâche de résolution"
    )
    
    display_name = fields.Char(
        string="Nom d'Affichage",
        compute="_compute_display_name",
        store=True
    )
    
    conflict_id = fields.Char(
        string="ID du Conflit",
        required=True,
        index=True,
        help="Identifiant unique du conflit"
    )
    
    # ========== TYPE ET PRIORITÉ ==========
    
    conflict_type = fields.Selection([
        ('data_mismatch', 'Données Différentes'),
        ('version_conflict', 'Conflit de Version'),
        ('duplicate_key', 'Clé Dupliquée'),
        ('referential_integrity', 'Intégrité Référentielle'),
        ('business_rule_violation', 'Violation Règle Métier'),
        ('schema_incompatibility', 'Incompatibilité Schéma')
    ], string="Type de Conflit", required=True, help="Type du conflit à résoudre")
    
    priority = fields.Selection([
        ('low', 'Faible'),
        ('medium', 'Moyenne'),
        ('high', 'Élevée'),
        ('critical', 'Critique')
    ], string="Priorité", default='medium', required=True, help="Priorité de résolution")
    
    # ========== DONNÉES DU CONFLIT ==========
    
    source_data = fields.Text(
        string="Données Source",
        help="Données JSON de la source"
    )
    
    target_data = fields.Text(
        string="Données Cible",
        help="Données JSON de la cible"
    )
    
    conflict_details = fields.Text(
        string="Détails du Conflit",
        help="Détails complets du conflit en JSON"
    )
    
    # ========== STATUT ET WORKFLOW ==========
    
    status = fields.Selection([
        ('pending', 'En Attente'),
        ('in_progress', 'En Cours'),
        ('resolved', 'Résolu'),
        ('cancelled', 'Annulé'),
        ('escalated', 'Escaladé')
    ], string="Statut", default='pending', required=True, help="Statut de la tâche")
    
    # ========== ASSIGNATION ==========
    
    assigned_to = fields.Many2one(
        'res.users',
        string="Assigné à",
        help="Utilisateur assigné pour résoudre le conflit"
    )
    
    assigned_date = fields.Datetime(
        string="Date d'Assignation",
        help="Date d'assignation de la tâche"
    )
    
    # ========== RÉSOLUTION ==========
    
    resolution_strategy = fields.Selection([
        ('source_wins', 'Source Gagne'),
        ('target_wins', 'Cible Gagne'),
        ('manual_merge', 'Fusion Manuelle'),
        ('custom_data', 'Données Personnalisées'),
        ('escalate', 'Escalader')
    ], string="Stratégie de Résolution", help="Stratégie choisie pour la résolution")
    
    resolution_data = fields.Text(
        string="Données de Résolution",
        help="Données JSON de la résolution"
    )
    
    resolution_notes = fields.Text(
        string="Notes de Résolution",
        help="Notes explicatives sur la résolution"
    )
    
    # ========== DATES ==========
    
    created_date = fields.Datetime(
        string="Date de Création",
        default=fields.Datetime.now,
        required=True,
        help="Date de création de la tâche"
    )
    
    due_date = fields.Datetime(
        string="Date d'Échéance",
        compute="_compute_due_date",
        store=True,
        help="Date limite de résolution"
    )
    
    resolved_date = fields.Datetime(
        string="Date de Résolution",
        help="Date de résolution du conflit"
    )
    
    resolved_by = fields.Many2one(
        'res.users',
        string="Résolu par",
        help="Utilisateur qui a résolu le conflit"
    )
    
    # ========== MÉTRIQUES ==========
    
    resolution_time_hours = fields.Float(
        string="Temps de Résolution (heures)",
        compute="_compute_resolution_time",
        store=True,
        help="Temps pris pour résoudre le conflit"
    )
    
    escalation_count = fields.Integer(
        string="Nombre d'Escalades",
        default=0,
        help="Nombre de fois que la tâche a été escaladée"
    )
    
    # ========== COMPUTED FIELDS ==========
    
    @api.depends('name', 'conflict_type', 'priority')
    def _compute_display_name(self):
        """Calcule le nom d'affichage"""
        for record in self:
            priority_icon = {
                'low': '🟢',
                'medium': '🟡',
                'high': '🟠',
                'critical': '🔴'
            }.get(record.priority, '')
            
            record.display_name = f"{priority_icon} {record.name} ({record.conflict_type})"
    
    @api.depends('created_date', 'priority')
    def _compute_due_date(self):
        """Calcule la date d'échéance selon la priorité"""
        for record in self:
            if record.created_date:
                # Délais selon la priorité
                delays = {
                    'critical': 2,   # 2 heures
                    'high': 24,      # 24 heures
                    'medium': 72,    # 3 jours
                    'low': 168       # 7 jours
                }
                
                delay_hours = delays.get(record.priority, 72)
                record.due_date = record.created_date + timedelta(hours=delay_hours)
    
    @api.depends('created_date', 'resolved_date')
    def _compute_resolution_time(self):
        """Calcule le temps de résolution"""
        for record in self:
            if record.created_date and record.resolved_date:
                delta = record.resolved_date - record.created_date
                record.resolution_time_hours = delta.total_seconds() / 3600
            else:
                record.resolution_time_hours = 0.0
    
    # ========== CONSTRAINTS ==========
    
    @api.constrains('resolution_data')
    def _check_resolution_data(self):
        """Vérifie que les données de résolution sont du JSON valide"""
        for record in self:
            if record.resolution_data:
                try:
                    json.loads(record.resolution_data)
                except json.JSONDecodeError:
                    raise ValidationError("Les données de résolution doivent être du JSON valide")
    
    # ========== CRUD OVERRIDES ==========
    
    @api.model_create_multi
    def create(self, vals_list):
        """Override create pour initialiser l'assignation"""
        for vals in vals_list:
            # Auto-assignation si pas d'assigné
            if not vals.get('assigned_to'):
                vals['assigned_to'] = self._get_auto_assignee(vals.get('conflict_type'))
                vals['assigned_date'] = fields.Datetime.now()
        
        return super().create(vals_list)
    
    def write(self, vals):
        """Override write pour gérer les changements de statut"""
        # Si changement d'assignation
        if 'assigned_to' in vals:
            vals['assigned_date'] = fields.Datetime.now()
        
        # Si résolution
        if vals.get('status') == 'resolved' and not self.resolved_date:
            vals['resolved_date'] = fields.Datetime.now()
            vals['resolved_by'] = self.env.user.id
        
        return super().write(vals)
    
    # ========== MÉTHODES D'ACTION ==========
    
    def action_assign_to_me(self):
        """Assigne la tâche à l'utilisateur actuel"""
        self.ensure_one()
        
        if self.status not in ['pending', 'in_progress']:
            raise UserError("Cette tâche ne peut plus être assignée")
        
        self.write({
            'assigned_to': self.env.user.id,
            'status': 'in_progress'
        })
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'message': 'Tâche assignée avec succès',
                'type': 'success'
            }
        }
    
    def action_start_resolution(self):
        """Démarre la résolution du conflit"""
        self.ensure_one()
        
        if self.status != 'pending':
            raise UserError("Cette tâche n'est pas en attente")
        
        if not self.assigned_to:
            # Auto-assignation
            self.assigned_to = self.env.user
        
        self.status = 'in_progress'
        
        # Ouvrir l'assistant de résolution
        return {
            'type': 'ir.actions.act_window',
            'name': 'Résoudre le Conflit',
            'res_model': 'conflict.resolution.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_task_id': self.id,
                'default_conflict_type': self.conflict_type,
                'default_source_data': self.source_data,
                'default_target_data': self.target_data
            }
        }
    
    def action_escalate(self):
        """Escalade la tâche"""
        self.ensure_one()
        
        if self.status == 'resolved':
            raise UserError("Cette tâche est déjà résolue")
        
        # Trouver le superviseur
        supervisor = self._get_supervisor()
        
        self.write({
            'status': 'escalated',
            'assigned_to': supervisor.id if supervisor else self.assigned_to.id,
            'escalation_count': self.escalation_count + 1
        })
        
        # Créer une notification
        self._create_escalation_notification(supervisor)
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'message': f'Tâche escaladée vers {supervisor.name if supervisor else "le superviseur"}',
                'type': 'warning'
            }
        }
    
    def action_resolve_conflict(self, resolution_strategy, resolution_data, notes=None):
        """Résout le conflit avec les données fournies
        
        Args:
            resolution_strategy (str): Stratégie de résolution
            resolution_data (dict): Données de résolution
            notes (str): Notes explicatives
            
        Returns:
            dict: Résultat de la résolution
        """
        self.ensure_one()
        
        if self.status == 'resolved':
            raise UserError("Cette tâche est déjà résolue")
        
        try:
            # Valider les données de résolution
            validation_result = self._validate_resolution(resolution_strategy, resolution_data)
            if not validation_result['valid']:
                raise ValidationError(validation_result['error'])
            
            # Appliquer la résolution
            application_result = self._apply_resolution(resolution_strategy, resolution_data)
            
            if application_result['success']:
                # Mettre à jour la tâche
                self.write({
                    'status': 'resolved',
                    'resolution_strategy': resolution_strategy,
                    'resolution_data': json.dumps(resolution_data),
                    'resolution_notes': notes or ''
                })
                
                # Créer un log d'audit
                self._create_resolution_audit_log(resolution_strategy, resolution_data)
                
                return {
                    'success': True,
                    'message': 'Conflit résolu avec succès'
                }
            else:
                return {
                    'success': False,
                    'error': application_result['error']
                }
                
        except Exception as e:
            _logger.error(f"Erreur lors de la résolution du conflit {self.conflict_id}: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def action_cancel(self):
        """Annule la tâche de résolution"""
        self.ensure_one()
        
        if self.status == 'resolved':
            raise UserError("Cette tâche est déjà résolue")
        
        self.status = 'cancelled'
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'message': 'Tâche annulée',
                'type': 'info'
            }
        }
    
    # ========== MÉTHODES UTILITAIRES ==========
    
    def _get_auto_assignee(self, conflict_type):
        """Retourne l'assigné automatique selon le type de conflit"""
        # Règles d'assignation par type de conflit
        assignment_rules = {
            'data_mismatch': 'data_manager',
            'version_conflict': 'data_manager',
            'duplicate_key': 'data_admin',
            'referential_integrity': 'system_admin',
            'business_rule_violation': 'business_analyst',
            'schema_incompatibility': 'system_admin'
        }
        
        role = assignment_rules.get(conflict_type, 'data_manager')
        
        # Chercher un utilisateur avec ce rôle
        # Simulation - à adapter selon la gestion des rôles
        users = self.env['res.users'].search([('active', '=', True)], limit=1)
        return users.id if users else self.env.user.id
    
    def _get_supervisor(self):
        """Retourne le superviseur pour l'escalade"""
        # Simulation - à adapter selon la hiérarchie
        if self.assigned_to and self.assigned_to.parent_id:
            return self.assigned_to.parent_id
        else:
            # Chercher un administrateur
            admin_group = self.env.ref('base.group_system', raise_if_not_found=False)
            if admin_group:
                admins = admin_group.users
                if admins:
                    return admins[0]
        
        return self.env.user
    
    def _validate_resolution(self, strategy, data):
        """Valide une résolution"""
        try:
            if not strategy:
                return {
                    'valid': False,
                    'error': 'Stratégie de résolution requise'
                }
            
            if strategy not in ['source_wins', 'target_wins', 'manual_merge', 'custom_data', 'escalate']:
                return {
                    'valid': False,
                    'error': 'Stratégie de résolution invalide'
                }
            
            if strategy == 'custom_data' and not data:
                return {
                    'valid': False,
                    'error': 'Données personnalisées requises pour cette stratégie'
                }
            
            return {'valid': True}
            
        except Exception as e:
            return {
                'valid': False,
                'error': str(e)
            }
    
    def _apply_resolution(self, strategy, data):
        """Applique une résolution"""
        try:
            # Obtenir les données source et cible
            source_data = json.loads(self.source_data) if self.source_data else {}
            target_data = json.loads(self.target_data) if self.target_data else {}
            
            # Appliquer la stratégie
            if strategy == 'source_wins':
                winning_data = source_data
            elif strategy == 'target_wins':
                winning_data = target_data
            elif strategy == 'manual_merge':
                winning_data = self._merge_data(source_data, target_data)
            elif strategy == 'custom_data':
                winning_data = data
            else:
                return {
                    'success': False,
                    'error': f'Stratégie non implémentée: {strategy}'
                }
            
            # Simulation de l'application - à adapter selon la logique métier
            _logger.info(f"Résolution appliquée pour conflit {self.conflict_id}: {strategy}")
            
            return {
                'success': True,
                'winning_data': winning_data
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _merge_data(self, source_data, target_data):
        """Fusionne les données source et cible"""
        merged_data = target_data.copy()
        
        # Ajouter les champs de la source qui ne sont pas dans la cible
        for key, value in source_data.items():
            if key not in merged_data or not merged_data[key]:
                merged_data[key] = value
        
        return merged_data
    
    def _create_escalation_notification(self, supervisor):
        """Crée une notification d'escalade"""
        try:
            if supervisor:
                self.env['mail.message'].create({
                    'subject': f'Escalade de conflit: {self.name}',
                    'body': f'Un conflit de type {self.conflict_type} a été escaladé vers vous. '
                           f'Priorité: {self.priority}. Nombre d\'escalades: {self.escalation_count}',
                    'model': self._name,
                    'res_id': self.id,
                    'message_type': 'notification',
                    'partner_ids': [(6, 0, [supervisor.partner_id.id])]
                })
        except Exception as e:
            _logger.error(f"Erreur lors de la création de notification d'escalade: {str(e)}")
    
    def _create_resolution_audit_log(self, strategy, data):
        """Crée un log d'audit pour la résolution"""
        try:
            audit_data = {
                'name': f'Résolution conflit {self.conflict_id}',
                'conflict_task_id': self.id,
                'resolution_strategy': strategy,
                'resolution_data': json.dumps(data),
                'resolved_by': self.env.user.id,
                'resolution_date': fields.Datetime.now()
            }
            
            # Créer dans un modèle d'audit si disponible
            # self.env['conflict.resolution.audit'].create(audit_data)
            
        except Exception as e:
            _logger.error(f"Erreur lors de la création du log d'audit: {str(e)}")
    
    # ========== MÉTHODES MODÈLE ==========
    
    @api.model
    def get_pending_tasks_count(self):
        """Retourne le nombre de tâches en attente"""
        return self.search_count([('status', 'in', ['pending', 'in_progress'])])
    
    @api.model
    def get_overdue_tasks(self):
        """Retourne les tâches en retard"""
        now = fields.Datetime.now()
        return self.search([
            ('status', 'in', ['pending', 'in_progress']),
            ('due_date', '<', now)
        ])
    
    @api.model
    def get_resolution_statistics(self):
        """Retourne les statistiques de résolution"""
        total_tasks = self.search_count([])
        resolved_tasks = self.search_count([('status', '=', 'resolved')])
        pending_tasks = self.search_count([('status', 'in', ['pending', 'in_progress'])])
        overdue_tasks = len(self.get_overdue_tasks())
        
        # Temps de résolution moyen
        resolved_with_time = self.search([
            ('status', '=', 'resolved'),
            ('resolution_time_hours', '>', 0)
        ])
        
        avg_resolution_time = 0.0
        if resolved_with_time:
            avg_resolution_time = sum(resolved_with_time.mapped('resolution_time_hours')) / len(resolved_with_time)
        
        return {
            'total_tasks': total_tasks,
            'resolved_tasks': resolved_tasks,
            'pending_tasks': pending_tasks,
            'overdue_tasks': overdue_tasks,
            'resolution_rate': (resolved_tasks / total_tasks * 100) if total_tasks > 0 else 0,
            'avg_resolution_time_hours': avg_resolution_time
        }
    
    @api.model
    def auto_escalate_overdue_tasks(self):
        """Escalade automatiquement les tâches en retard"""
        overdue_tasks = self.get_overdue_tasks()
        escalated_count = 0
        
        for task in overdue_tasks:
            try:
                task.action_escalate()
                escalated_count += 1
            except Exception as e:
                _logger.error(f"Erreur lors de l'escalade automatique de la tâche {task.id}: {str(e)}")
        
        return {
            'escalated_count': escalated_count,
            'total_overdue': len(overdue_tasks)
        }