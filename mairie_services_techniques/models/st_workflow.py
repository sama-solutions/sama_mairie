# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)

class StWorkflowManager(models.AbstractModel):
    """Gestionnaire de workflow pour les interventions techniques"""
    
    _name = 'st.workflow.manager'
    _description = 'Gestionnaire Workflow Services Techniques'
    
    # ===== DÉFINITION DES ÉTATS ET TRANSITIONS =====
    
    @api.model
    def get_workflow_states(self):
        """Retourne la définition des états du workflow"""
        return {
            'draft': {
                'name': 'Brouillon',
                'description': 'Intervention créée mais non planifiée',
                'color': '#6c757d',
                'icon': 'fa-edit',
                'sequence': 1,
                'is_initial': True,
                'is_final': False,
                'permissions': ['create', 'write', 'delete']
            },
            'planifie': {
                'name': 'Planifiée',
                'description': 'Intervention planifiée avec équipe assignée',
                'color': '#007bff',
                'icon': 'fa-calendar',
                'sequence': 2,
                'is_initial': False,
                'is_final': False,
                'permissions': ['write']
            },
            'en_cours': {
                'name': 'En Cours',
                'description': 'Intervention en cours d\'exécution',
                'color': '#fd7e14',
                'icon': 'fa-cogs',
                'sequence': 3,
                'is_initial': False,
                'is_final': False,
                'permissions': ['write']
            },
            'suspendue': {
                'name': 'Suspendue',
                'description': 'Intervention temporairement suspendue',
                'color': '#ffc107',
                'icon': 'fa-pause',
                'sequence': 4,
                'is_initial': False,
                'is_final': False,
                'permissions': ['write']
            },
            'terminee': {
                'name': 'Terminée',
                'description': 'Intervention terminée en attente de validation',
                'color': '#28a745',
                'icon': 'fa-check',
                'sequence': 5,
                'is_initial': False,
                'is_final': False,
                'permissions': ['read']
            },
            'validee': {
                'name': 'Validée',
                'description': 'Intervention validée et clôturée',
                'color': '#20c997',
                'icon': 'fa-check-double',
                'sequence': 6,
                'is_initial': False,
                'is_final': True,
                'permissions': ['read']
            },
            'annulee': {
                'name': 'Annulée',
                'description': 'Intervention annulée',
                'color': '#dc3545',
                'icon': 'fa-times',
                'sequence': 7,
                'is_initial': False,
                'is_final': True,
                'permissions': ['read']
            },
            'reportee': {
                'name': 'Reportée',
                'description': 'Intervention reportée à une date ultérieure',
                'color': '#6f42c1',
                'icon': 'fa-clock',
                'sequence': 8,
                'is_initial': False,
                'is_final': False,
                'permissions': ['write']
            }
        }
    
    @api.model
    def get_workflow_transitions(self):
        """Retourne les transitions autorisées entre états"""
        return {
            'draft': ['planifie', 'annulee'],
            'planifie': ['en_cours', 'suspendue', 'reportee', 'annulee'],
            'en_cours': ['terminee', 'suspendue', 'annulee'],
            'suspendue': ['en_cours', 'planifie', 'annulee'],
            'terminee': ['validee', 'en_cours'],  # Retour possible si problème
            'validee': [],  # État final
            'annulee': ['draft'],  # Réactivation possible
            'reportee': ['planifie', 'annulee']
        }
    
    @api.model
    def get_transition_conditions(self):
        """Retourne les conditions pour chaque transition"""
        return {
            'draft_to_planifie': {
                'required_fields': ['equipe_chef_id', 'agents_ids', 'date_planifiee'],
                'conditions': ['has_team', 'has_schedule'],
                'permissions': ['st.group_st_supervisor']
            },
            'planifie_to_en_cours': {
                'required_fields': ['equipe_chef_id', 'agents_ids'],
                'conditions': ['team_available', 'vehicle_available'],
                'permissions': ['st.group_st_agent_terrain']
            },
            'en_cours_to_terminee': {
                'required_fields': ['compte_rendu'],
                'conditions': ['has_report'],
                'permissions': ['st.group_st_agent_terrain']
            },
            'terminee_to_validee': {
                'required_fields': ['controle_qualite'],
                'conditions': ['quality_control_done'],
                'permissions': ['st.group_st_supervisor']
            }
        }
    
    # ===== MÉTHODES DE VALIDATION DES TRANSITIONS =====
    
    def validate_transition(self, intervention, new_state):
        """Valide une transition d'état"""
        current_state = intervention.state
        
        # Vérifier transition autorisée
        allowed_transitions = self.get_workflow_transitions().get(current_state, [])
        if new_state not in allowed_transitions:
            raise UserError(
                _("Transition non autorisée de '%s' vers '%s'") % (current_state, new_state)
            )
        
        # Vérifier conditions spécifiques
        transition_key = f"{current_state}_to_{new_state}"
        conditions = self.get_transition_conditions().get(transition_key, {})
        
        # Vérifier champs requis
        required_fields = conditions.get('required_fields', [])
        for field in required_fields:
            if not getattr(intervention, field, None):
                field_label = intervention._fields[field].string
                raise UserError(_("Le champ '%s' est requis pour cette transition") % field_label)
        
        # Vérifier conditions métier
        business_conditions = conditions.get('conditions', [])
        for condition in business_conditions:
            if not self._check_business_condition(intervention, condition):
                raise UserError(_("Condition métier non respectée: %s") % condition)
        
        # Vérifier permissions
        required_permissions = conditions.get('permissions', [])
        for permission in required_permissions:
            if not self.env.user.has_group(permission):
                raise UserError(_("Permissions insuffisantes pour cette transition"))
        
        return True
    
    def _check_business_condition(self, intervention, condition):
        """Vérification des conditions métier"""
        if condition == 'has_team':
            return bool(intervention.equipe_chef_id and intervention.agents_ids)
        
        elif condition == 'has_schedule':
            return bool(intervention.date_planifiee)
        
        elif condition == 'team_available':
            # Vérifier disponibilité équipe
            if not intervention.agents_ids:
                return False
            
            # Vérifier conflits planning
            conflits = self.env['st.intervention'].search([
                ('id', '!=', intervention.id),
                ('state', 'in', ['planifie', 'en_cours']),
                ('agents_ids', 'in', intervention.agents_ids.ids),
                ('date_planifiee', '<=', intervention.date_planifiee + timedelta(hours=intervention.duree_prevue_heures)),
                ('date_planifiee', '>=', intervention.date_planifiee - timedelta(hours=8))
            ])
            return len(conflits) == 0
        
        elif condition == 'vehicle_available':
            if not intervention.vehicule_id:
                return True  # Pas de véhicule requis
            
            return intervention.vehicule_id.fleet_disponibilite == 'disponible'
        
        elif condition == 'has_report':
            return bool(intervention.compte_rendu and len(intervention.compte_rendu.strip()) > 10)
        
        elif condition == 'quality_control_done':
            return intervention.controle_qualite
        
        return True
    
    # ===== MÉTHODES D'EXÉCUTION DES TRANSITIONS =====
    
    def execute_transition(self, intervention, new_state, context=None):
        """Exécute une transition avec toutes les actions associées"""
        if context is None:
            context = {}
        
        old_state = intervention.state
        
        # Validation préalable
        self.validate_transition(intervention, new_state)
        
        # Actions pré-transition
        self._execute_pre_transition_actions(intervention, old_state, new_state, context)
        
        # Changement d'état
        intervention.write({'state': new_state})
        
        # Actions post-transition
        self._execute_post_transition_actions(intervention, old_state, new_state, context)
        
        # Log de la transition
        self._log_transition(intervention, old_state, new_state, context)
        
        return True
    
    def _execute_pre_transition_actions(self, intervention, old_state, new_state, context):
        """Actions à exécuter avant la transition"""
        
        if new_state == 'planifie':
            # Réserver véhicule si nécessaire
            if intervention.vehicule_id:
                intervention._reserver_vehicule()
            
            # Notifier équipe
            intervention._notify_equipe_planification()
        
        elif new_state == 'en_cours':
            # Marquer début réel
            intervention.write({'date_debut_reelle': fields.Datetime.now()})
            
            # Mettre véhicule en mission
            if intervention.vehicule_id:
                intervention.vehicule_id.write({
                    'fleet_disponibilite': 'en_mission',
                    'fleet_mission_actuelle': intervention.name,
                    'fleet_conducteur_actuel_id': intervention.equipe_chef_id.id
                })
        
        elif new_state == 'suspendue':
            # Libérer véhicule temporairement
            if intervention.vehicule_id and intervention.vehicule_id.fleet_disponibilite == 'en_mission':
                intervention.vehicule_id.write({'fleet_disponibilite': 'disponible'})
        
        elif new_state == 'terminee':
            # Marquer fin réelle
            intervention.write({'date_fin_reelle': fields.Datetime.now()})
            
            # Libérer véhicule
            if intervention.vehicule_id:
                intervention.vehicule_id.write({
                    'fleet_disponibilite': 'disponible',
                    'fleet_mission_actuelle': False,
                    'fleet_conducteur_actuel_id': False
                })
        
        elif new_state == 'annulee':
            # Libérer toutes les ressources
            if intervention.vehicule_id:
                intervention.vehicule_id.write({
                    'fleet_disponibilite': 'disponible',
                    'fleet_mission_actuelle': False,
                    'fleet_conducteur_actuel_id': False
                })
    
    def _execute_post_transition_actions(self, intervention, old_state, new_state, context):
        """Actions à exécuter après la transition"""
        
        if new_state == 'planifie':
            # Créer activités de suivi
            intervention.activity_schedule(
                'mail.mail_activity_data_todo',
                date_deadline=intervention.date_planifiee.date(),
                summary=f"Intervention planifiée: {intervention.name}",
                user_id=intervention.equipe_chef_id.user_id.id
            )
        
        elif new_state == 'terminee':
            # Notifier citoyen si applicable
            if intervention.citoyen_demandeur_id:
                intervention._notify_citoyen_completion()
            
            # Mettre à jour statistiques
            intervention._update_performance_stats()
            
            # Programmer contrôle qualité si requis
            config = self.env['st.configuration'].get_configuration(intervention.commune_id.id)
            if config and config.controle_qualite_obligatoire:
                intervention.activity_schedule(
                    'mail.mail_activity_data_todo',
                    date_deadline=fields.Date.today() + timedelta(days=2),
                    summary=f"Contrôle qualité requis: {intervention.name}",
                    user_id=intervention.equipe_chef_id.manager_id.user_id.id if intervention.equipe_chef_id.manager_id else self.env.user.id
                )
        
        elif new_state == 'validee':
            # Marquer validation
            intervention.write({
                'date_validation': fields.Datetime.now(),
                'validateur_id': self.env.user.employee_id.id
            })
            
            # Archiver activités
            intervention.activity_ids.action_done()
        
        # Notifications selon priorité
        if intervention.priorite_municipale in ['urgente', 'critique']:
            intervention._notify_urgence()
    
    def _log_transition(self, intervention, old_state, new_state, context):
        """Enregistrer la transition dans les logs"""
        states_def = self.get_workflow_states()
        old_label = states_def.get(old_state, {}).get('name', old_state)
        new_label = states_def.get(new_state, {}).get('name', new_state)
        
        message = _("État changé de '%s' vers '%s'") % (old_label, new_label)
        
        # Ajouter contexte si fourni
        if context.get('motif'):
            message += f" - Motif: {context['motif']}"
        
        if context.get('notes'):
            message += f" - Notes: {context['notes']}"
        
        intervention.message_post(
            body=message,
            message_type='notification',
            subtype_xmlid='mail.mt_note'
        )
        
        # Log système
        _logger.info(f"Intervention {intervention.numero_intervention}: {old_state} -> {new_state}")
    
    # ===== MÉTHODES D'AUTOMATISATION =====
    
    @api.model
    def auto_transition_scheduler(self):
        """Transitions automatiques programmées (appelé par cron)"""
        transitions_effectuees = 0
        
        # Auto-démarrage interventions planifiées
        interventions_a_demarrer = self.env['st.intervention'].search([
            ('state', '=', 'planifie'),
            ('date_planifiee', '<=', fields.Datetime.now()),
            ('date_planifiee', '>=', fields.Datetime.now() - timedelta(hours=2))
        ])
        
        for intervention in interventions_a_demarrer:
            try:
                # Vérifier si équipe disponible
                if self._check_business_condition(intervention, 'team_available'):
                    self.execute_transition(intervention, 'en_cours', {
                        'motif': 'Démarrage automatique programmé',
                        'auto': True
                    })
                    transitions_effectuees += 1
            except Exception as e:
                _logger.error(f"Erreur auto-démarrage intervention {intervention.id}: {e}")
        
        # Auto-escalade interventions en retard
        interventions_retard = self.env['st.intervention'].search([
            ('state', 'in', ['planifie', 'en_cours']),
            ('priorite_municipale', '!=', 'critique'),
            ('date_planifiee', '<', fields.Datetime.now() - timedelta(hours=24))
        ])
        
        for intervention in interventions_retard:
            try:
                # Escalader priorité
                nouvelles_priorites = {
                    'routine': 'normale',
                    'normale': 'importante',
                    'importante': 'urgente',
                    'urgente': 'critique'
                }
                
                nouvelle_priorite = nouvelles_priorites.get(intervention.priorite_municipale)
                if nouvelle_priorite:
                    intervention.write({'priorite_municipale': nouvelle_priorite})
                    intervention.message_post(
                        body=f"Priorité escaladée automatiquement vers '{nouvelle_priorite}' (retard détecté)",
                        message_type='notification'
                    )
                    transitions_effectuees += 1
            except Exception as e:
                _logger.error(f"Erreur escalade intervention {intervention.id}: {e}")
        
        _logger.info(f"Transitions automatiques: {transitions_effectuees} effectuées")
        return transitions_effectuees
    
    @api.model
    def check_workflow_integrity(self):
        """Vérification intégrité du workflow"""
        issues = []
        
        # Interventions dans des états incohérents
        interventions_incoherentes = self.env['st.intervention'].search([
            ('state', '=', 'en_cours'),
            ('date_debut_reelle', '=', False)
        ])
        
        if interventions_incoherentes:
            issues.append(f"{len(interventions_incoherentes)} interventions 'en_cours' sans date de début")
        
        # Interventions terminées sans compte-rendu
        interventions_sans_cr = self.env['st.intervention'].search([
            ('state', '=', 'terminee'),
            '|',
            ('compte_rendu', '=', False),
            ('compte_rendu', '=', '')
        ])
        
        if interventions_sans_cr:
            issues.append(f"{len(interventions_sans_cr)} interventions terminées sans compte-rendu")
        
        # Véhicules en mission sans intervention active
        vehicules_orphelins = self.env['fleet.vehicle'].search([
            ('fleet_disponibilite', '=', 'en_mission')
        ])
        
        for vehicule in vehicules_orphelins:
            interventions_actives = self.env['st.intervention'].search([
                ('vehicule_id', '=', vehicule.id),
                ('state', '=', 'en_cours')
            ])
            
            if not interventions_actives:
                issues.append(f"Véhicule {vehicule.name} marqué en mission sans intervention active")
        
        return issues
    
    # ===== MÉTHODES DE REPORTING =====
    
    @api.model
    def get_workflow_statistics(self, date_debut=None, date_fin=None, commune_id=None):
        """Statistiques du workflow"""
        domain = []
        
        if date_debut:
            domain.append(('date_creation', '>=', date_debut))
        if date_fin:
            domain.append(('date_creation', '<=', date_fin))
        if commune_id:
            domain.append(('commune_id', '=', commune_id))
        
        interventions = self.env['st.intervention'].search(domain)
        
        # Répartition par état
        repartition_etats = {}
        for state_key, state_def in self.get_workflow_states().items():
            count = len(interventions.filtered(lambda i: i.state == state_key))
            repartition_etats[state_key] = {
                'name': state_def['name'],
                'count': count,
                'percentage': (count / len(interventions) * 100) if interventions else 0
            }
        
        # Temps moyen par état
        temps_moyens = {}
        for intervention in interventions:
            if intervention.date_debut_reelle and intervention.date_fin_reelle:
                duree = (intervention.date_fin_reelle - intervention.date_debut_reelle).total_seconds() / 3600
                if intervention.state not in temps_moyens:
                    temps_moyens[intervention.state] = []
                temps_moyens[intervention.state].append(duree)
        
        for state in temps_moyens:
            temps_moyens[state] = sum(temps_moyens[state]) / len(temps_moyens[state])
        
        # Taux de réussite
        interventions_reussies = interventions.filtered(lambda i: i.state == 'validee')
        taux_reussite = (len(interventions_reussies) / len(interventions) * 100) if interventions else 0
        
        return {
            'total_interventions': len(interventions),
            'repartition_etats': repartition_etats,
            'temps_moyens_heures': temps_moyens,
            'taux_reussite': taux_reussite,
            'interventions_en_retard': len(interventions.filtered(
                lambda i: i.date_planifiee < fields.Datetime.now() and i.state in ['planifie', 'en_cours']
            ))
        }


class StWorkflowIntervention(models.Model):
    """Extension du modèle intervention pour le workflow"""
    
    _inherit = 'st.intervention'
    
    # ===== MÉTHODES DE WORKFLOW =====
    
    def action_workflow_transition(self, new_state, motif=None, notes=None):
        """Méthode générique pour les transitions de workflow"""
        self.ensure_one()
        
        workflow_manager = self.env['st.workflow.manager']
        context = {
            'motif': motif,
            'notes': notes,
            'user_id': self.env.user.id
        }
        
        return workflow_manager.execute_transition(self, new_state, context)
    
    def action_planifier_workflow(self):
        """Action planifier avec workflow"""
        return self.action_workflow_transition('planifie', 'Planification intervention')
    
    def action_commencer_workflow(self):
        """Action commencer avec workflow"""
        return self.action_workflow_transition('en_cours', 'Début intervention')
    
    def action_terminer_workflow(self):
        """Action terminer avec workflow"""
        return self.action_workflow_transition('terminee', 'Fin intervention')
    
    def action_valider_workflow(self):
        """Action valider avec workflow"""
        return self.action_workflow_transition('validee', 'Validation intervention')
    
    def action_suspendre_workflow(self, motif):
        """Action suspendre avec workflow"""
        return self.action_workflow_transition('suspendue', motif)
    
    def action_annuler_workflow(self, motif):
        """Action annuler avec workflow"""
        return self.action_workflow_transition('annulee', motif)
    
    def action_reporter_workflow(self, nouvelle_date, motif):
        """Action reporter avec workflow"""
        self.write({'date_report': nouvelle_date})
        return self.action_workflow_transition('reportee', motif)
    
    # ===== MÉTHODES D'INFORMATION WORKFLOW =====
    
    def get_available_transitions(self):
        """Retourne les transitions disponibles pour cette intervention"""
        workflow_manager = self.env['st.workflow.manager']
        transitions = workflow_manager.get_workflow_transitions()
        
        available = []
        current_transitions = transitions.get(self.state, [])
        
        for target_state in current_transitions:
            try:
                workflow_manager.validate_transition(self, target_state)
                states_def = workflow_manager.get_workflow_states()
                available.append({
                    'state': target_state,
                    'name': states_def[target_state]['name'],
                    'description': states_def[target_state]['description'],
                    'color': states_def[target_state]['color'],
                    'icon': states_def[target_state]['icon']
                })
            except:
                # Transition non autorisée
                continue
        
        return available
    
    def get_workflow_history(self):
        """Retourne l'historique des transitions"""
        messages = self.message_ids.filtered(
            lambda m: 'État changé' in (m.body or '') and m.message_type == 'notification'
        ).sorted('date')
        
        history = []
        for message in messages:
            history.append({
                'date': message.date,
                'user': message.author_id.name,
                'transition': message.body,
                'message_id': message.id
            })
        
        return history
    
    def get_workflow_progress(self):
        """Retourne le pourcentage de progression dans le workflow"""
        workflow_manager = self.env['st.workflow.manager']
        states_def = workflow_manager.get_workflow_states()
        
        current_sequence = states_def.get(self.state, {}).get('sequence', 0)
        max_sequence = max(state['sequence'] for state in states_def.values() if not state['is_final'])
        
        if max_sequence > 0:
            progress = (current_sequence / max_sequence) * 100
            return min(100, max(0, progress))
        
        return 0