# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)

class StNotifications(models.Model):
    """Gestionnaire de notifications pour les services techniques"""
    
    _name = 'st.notifications'
    _description = 'Notifications Services Techniques'
    _order = 'date_creation desc'
    
    # ===== IDENTIFICATION =====
    name = fields.Char(
        'Titre Notification',
        required=True
    )
    
    type_notification = fields.Selection([
        ('intervention_urgente', 'Intervention Urgente'),
        ('intervention_planifiee', 'Intervention Planifiée'),
        ('intervention_terminee', 'Intervention Terminée'),
        ('maintenance_due', 'Maintenance Due'),
        ('retard_intervention', 'Retard Intervention'),
        ('escalade_priorite', 'Escalade Priorité'),
        ('vehicule_panne', 'Véhicule en Panne'),
        ('budget_depasse', 'Budget Dépassé'),
        ('satisfaction_faible', 'Satisfaction Faible'),
        ('rapport_hebdomadaire', 'Rapport Hebdomadaire'),
        ('alerte_systeme', 'Alerte Système')
    ], string='Type', required=True)
    
    # ===== CONTENU =====
    message = fields.Text(
        'Message',
        required=True
    )
    
    message_html = fields.Html(
        'Message HTML',
        help="Version HTML du message pour emails"
    )
    
    priorite = fields.Selection([
        ('info', 'Information'),
        ('warning', 'Avertissement'),
        ('error', 'Erreur'),
        ('critical', 'Critique')
    ], string='Priorité', default='info', required=True)
    
    # ===== DESTINATAIRES =====
    destinataire_type = fields.Selection([
        ('user', 'Utilisateur Spécifique'),
        ('group', 'Groupe d\'Utilisateurs'),
        ('role', 'Rôle Métier'),
        ('all_st', 'Tous Services Techniques'),
        ('citoyen', 'Citoyen'),
        ('externe', 'Contact Externe')
    ], string='Type Destinataire', required=True)
    
    user_id = fields.Many2one(
        'res.users',
        'Utilisateur',
        help="Utilisateur destinataire spécifique"
    )
    
    group_id = fields.Many2one(
        'res.groups',
        'Groupe',
        help="Groupe d'utilisateurs destinataires"
    )
    
    role_metier = fields.Selection([
        ('chef_equipe', 'Chef d\'Équipe'),
        ('agent_terrain', 'Agent Terrain'),
        ('superviseur', 'Superviseur'),
        ('manager', 'Manager'),
        ('admin', 'Administrateur')
    ], string='Rôle Métier')
    
    citoyen_id = fields.Many2one(
        'mairie.citoyen',
        'Citoyen',
        help="Citoyen destinataire"
    )
    
    email_externe = fields.Char(
        'Email Externe',
        help="Adresse email externe"
    )
    
    # ===== CANAUX DE DIFFUSION =====
    canal_email = fields.Boolean(
        'Email',
        default=True,
        help="Envoyer par email"
    )
    
    canal_sms = fields.Boolean(
        'SMS',
        default=False,
        help="Envoyer par SMS"
    )
    
    canal_push = fields.Boolean(
        'Notification Push',
        default=True,
        help="Notification push mobile"
    )
    
    canal_interne = fields.Boolean(
        'Notification Interne',
        default=True,
        help="Notification dans l'interface Odoo"
    )
    
    # ===== PLANIFICATION =====
    date_creation = fields.Datetime(
        'Date Création',
        default=fields.Datetime.now,
        readonly=True
    )
    
    date_envoi_prevue = fields.Datetime(
        'Date Envoi Prévue',
        default=fields.Datetime.now,
        help="Date et heure d'envoi programmé"
    )
    
    date_envoi_reelle = fields.Datetime(
        'Date Envoi Réelle',
        readonly=True,
        help="Date et heure d'envoi effectif"
    )
    
    envoi_immediat = fields.Boolean(
        'Envoi Immédiat',
        default=True,
        help="Envoyer immédiatement"
    )
    
    # ===== ÉTAT ET SUIVI =====
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('scheduled', 'Programmée'),
        ('sending', 'En Cours d\'Envoi'),
        ('sent', 'Envoyée'),
        ('failed', 'Échec'),
        ('cancelled', 'Annulée')
    ], string='État', default='draft', tracking=True)
    
    nb_tentatives = fields.Integer(
        'Nombre Tentatives',
        default=0,
        readonly=True
    )
    
    max_tentatives = fields.Integer(
        'Maximum Tentatives',
        default=3
    )
    
    erreur_envoi = fields.Text(
        'Erreur Envoi',
        readonly=True,
        help="Détail de l'erreur en cas d'échec"
    )
    
    # ===== RELATIONS =====
    intervention_id = fields.Many2one(
        'st.intervention',
        'Intervention',
        help="Intervention liée à cette notification"
    )
    
    equipement_id = fields.Many2one(
        'maintenance.equipment',
        'Équipement',
        help="Équipement lié à cette notification"
    )
    
    vehicule_id = fields.Many2one(
        'fleet.vehicle',
        'Véhicule',
        help="Véhicule lié à cette notification"
    )
    
    commune_id = fields.Many2one(
        'mairie.commune',
        'Commune',
        help="Commune concernée"
    )
    
    # ===== CONFIGURATION =====
    template_email_id = fields.Many2one(
        'mail.template',
        'Template Email',
        help="Template email à utiliser"
    )
    
    template_sms = fields.Text(
        'Template SMS',
        help="Template pour SMS (160 caractères max)"
    )
    
    variables_contexte = fields.Text(
        'Variables Contexte',
        help="Variables JSON pour personnalisation"
    )
    
    # ===== MÉTHODES DE CRÉATION =====
    
    @api.model
    def create_notification(self, type_notif, destinataire, message, **kwargs):
        """Méthode simplifiée pour créer une notification"""
        vals = {
            'name': kwargs.get('titre', f'Notification {type_notif}'),
            'type_notification': type_notif,
            'message': message,
            'priorite': kwargs.get('priorite', 'info'),
            'intervention_id': kwargs.get('intervention_id'),
            'equipement_id': kwargs.get('equipement_id'),
            'vehicule_id': kwargs.get('vehicule_id'),
            'commune_id': kwargs.get('commune_id'),
            'envoi_immediat': kwargs.get('immediat', True)
        }
        
        # Configuration destinataire
        if isinstance(destinataire, str):
            if '@' in destinataire:
                vals.update({
                    'destinataire_type': 'externe',
                    'email_externe': destinataire
                })
            else:
                vals.update({
                    'destinataire_type': 'role',
                    'role_metier': destinataire
                })
        elif hasattr(destinataire, '_name'):
            if destinataire._name == 'res.users':
                vals.update({
                    'destinataire_type': 'user',
                    'user_id': destinataire.id
                })
            elif destinataire._name == 'mairie.citoyen':
                vals.update({
                    'destinataire_type': 'citoyen',
                    'citoyen_id': destinataire.id
                })
        
        # Configuration canaux
        vals.update({
            'canal_email': kwargs.get('email', True),
            'canal_sms': kwargs.get('sms', False),
            'canal_push': kwargs.get('push', True),
            'canal_interne': kwargs.get('interne', True)
        })
        
        notification = self.create(vals)
        
        if vals['envoi_immediat']:
            notification.action_envoyer()
        
        return notification
    
    # ===== MÉTHODES D'ENVOI =====
    
    def action_envoyer(self):
        """Envoyer la notification"""
        self.ensure_one()
        
        if self.state not in ['draft', 'scheduled', 'failed']:
            raise UserError(_("Cette notification ne peut pas être envoyée dans son état actuel"))
        
        self.write({
            'state': 'sending',
            'nb_tentatives': self.nb_tentatives + 1
        })
        
        try:
            # Récupération destinataires
            destinataires = self._get_destinataires()
            
            if not destinataires:
                raise UserError(_("Aucun destinataire trouvé"))
            
            # Envoi selon canaux
            resultats = {
                'email': {'success': 0, 'failed': 0},
                'sms': {'success': 0, 'failed': 0},
                'push': {'success': 0, 'failed': 0},
                'interne': {'success': 0, 'failed': 0}
            }
            
            for destinataire in destinataires:
                if self.canal_email:
                    resultats['email'] = self._envoyer_email(destinataire, resultats['email'])
                
                if self.canal_sms:
                    resultats['sms'] = self._envoyer_sms(destinataire, resultats['sms'])
                
                if self.canal_push:
                    resultats['push'] = self._envoyer_push(destinataire, resultats['push'])
                
                if self.canal_interne:
                    resultats['interne'] = self._envoyer_interne(destinataire, resultats['interne'])
            
            # Vérification succès global
            total_success = sum(r['success'] for r in resultats.values())
            total_failed = sum(r['failed'] for r in resultats.values())
            
            if total_success > 0:
                self.write({
                    'state': 'sent',
                    'date_envoi_reelle': fields.Datetime.now(),
                    'erreur_envoi': False
                })
                _logger.info(f"Notification {self.id} envoyée avec succès: {resultats}")
            else:
                raise Exception("Aucun envoi réussi")
                
        except Exception as e:
            error_msg = str(e)
            _logger.error(f"Erreur envoi notification {self.id}: {error_msg}")
            
            # Retry ou échec définitif
            if self.nb_tentatives < self.max_tentatives:
                self.write({
                    'state': 'scheduled',
                    'date_envoi_prevue': fields.Datetime.now() + timedelta(minutes=5),
                    'erreur_envoi': error_msg
                })
            else:
                self.write({
                    'state': 'failed',
                    'erreur_envoi': error_msg
                })
    
    def _get_destinataires(self):
        """Récupérer la liste des destinataires"""
        destinataires = []
        
        if self.destinataire_type == 'user' and self.user_id:
            destinataires.append({
                'type': 'user',
                'user': self.user_id,
                'email': self.user_id.email,
                'phone': self.user_id.partner_id.phone,
                'name': self.user_id.name
            })
        
        elif self.destinataire_type == 'group' and self.group_id:
            for user in self.group_id.users:
                destinataires.append({
                    'type': 'user',
                    'user': user,
                    'email': user.email,
                    'phone': user.partner_id.phone,
                    'name': user.name
                })
        
        elif self.destinataire_type == 'role' and self.role_metier:
            # Mapping rôles vers groupes
            role_groups = {
                'chef_equipe': 'mairie_services_techniques.group_st_supervisor',
                'agent_terrain': 'mairie_services_techniques.group_st_agent_terrain',
                'superviseur': 'mairie_services_techniques.group_st_supervisor',
                'manager': 'mairie_services_techniques.group_st_manager',
                'admin': 'mairie_services_techniques.group_st_admin'
            }
            
            group_xml_id = role_groups.get(self.role_metier)
            if group_xml_id:
                group = self.env.ref(group_xml_id, raise_if_not_found=False)
                if group:
                    for user in group.users:
                        destinataires.append({
                            'type': 'user',
                            'user': user,
                            'email': user.email,
                            'phone': user.partner_id.phone,
                            'name': user.name
                        })
        
        elif self.destinataire_type == 'all_st':
            # Tous les utilisateurs des services techniques
            st_users = self.env['res.users'].search([
                ('groups_id', 'in', [
                    self.env.ref('mairie_services_techniques.group_st_employee').id,
                    self.env.ref('mairie_services_techniques.group_st_agent_terrain').id,
                    self.env.ref('mairie_services_techniques.group_st_supervisor').id,
                    self.env.ref('mairie_services_techniques.group_st_manager').id,
                    self.env.ref('mairie_services_techniques.group_st_admin').id
                ])
            ])
            
            for user in st_users:
                destinataires.append({
                    'type': 'user',
                    'user': user,
                    'email': user.email,
                    'phone': user.partner_id.phone,
                    'name': user.name
                })
        
        elif self.destinataire_type == 'citoyen' and self.citoyen_id:
            destinataires.append({
                'type': 'citoyen',
                'citoyen': self.citoyen_id,
                'email': self.citoyen_id.email,
                'phone': self.citoyen_id.telephone,
                'name': self.citoyen_id.name
            })
        
        elif self.destinataire_type == 'externe' and self.email_externe:
            destinataires.append({
                'type': 'externe',
                'email': self.email_externe,
                'name': 'Destinataire Externe'
            })
        
        return destinataires
    
    def _envoyer_email(self, destinataire, resultats):
        """Envoi par email"""
        try:
            if not destinataire.get('email'):
                resultats['failed'] += 1
                return resultats
            
            # Utiliser template si défini
            if self.template_email_id:
                self.template_email_id.with_context(
                    notification_id=self.id,
                    destinataire=destinataire
                ).send_mail(self.id, force_send=True, email_values={
                    'email_to': destinataire['email']
                })
            else:
                # Email simple
                mail_values = {
                    'subject': self.name,
                    'body_html': self.message_html or f"<p>{self.message}</p>",
                    'email_to': destinataire['email'],
                    'email_from': self.env.company.email or 'noreply@sama-solutions.sn'
                }
                
                mail = self.env['mail.mail'].create(mail_values)
                mail.send()
            
            resultats['success'] += 1
            
        except Exception as e:
            _logger.error(f"Erreur envoi email à {destinataire.get('email')}: {e}")
            resultats['failed'] += 1
        
        return resultats
    
    def _envoyer_sms(self, destinataire, resultats):
        """Envoi par SMS"""
        try:
            if not destinataire.get('phone'):
                resultats['failed'] += 1
                return resultats
            
            # Intégration SMS (à adapter selon fournisseur)
            message_sms = self.template_sms or self.message[:160]
            
            # Simulation envoi SMS
            _logger.info(f"SMS envoyé à {destinataire['phone']}: {message_sms}")
            resultats['success'] += 1
            
        except Exception as e:
            _logger.error(f"Erreur envoi SMS à {destinataire.get('phone')}: {e}")
            resultats['failed'] += 1
        
        return resultats
    
    def _envoyer_push(self, destinataire, resultats):
        """Envoi notification push"""
        try:
            # Intégration push mobile (à adapter selon solution)
            _logger.info(f"Push envoyé à {destinataire['name']}: {self.message}")
            resultats['success'] += 1
            
        except Exception as e:
            _logger.error(f"Erreur envoi push à {destinataire['name']}: {e}")
            resultats['failed'] += 1
        
        return resultats
    
    def _envoyer_interne(self, destinataire, resultats):
        """Envoi notification interne Odoo"""
        try:
            if destinataire['type'] != 'user':
                resultats['failed'] += 1
                return resultats
            
            # Créer activité ou message
            if self.intervention_id:
                self.intervention_id.message_post(
                    body=self.message,
                    message_type='notification',
                    partner_ids=[destinataire['user'].partner_id.id]
                )
            else:
                # Notification générale
                self.env['mail.message'].create({
                    'subject': self.name,
                    'body': self.message,
                    'message_type': 'notification',
                    'partner_ids': [(4, destinataire['user'].partner_id.id)]
                })
            
            resultats['success'] += 1
            
        except Exception as e:
            _logger.error(f"Erreur notification interne à {destinataire['name']}: {e}")
            resultats['failed'] += 1
        
        return resultats
    
    # ===== MÉTHODES AUTOMATIQUES =====
    
    @api.model
    def send_pending_notifications(self):
        """Envoyer les notifications en attente (appelé par cron)"""
        notifications_pending = self.search([
            ('state', '=', 'scheduled'),
            ('date_envoi_prevue', '<=', fields.Datetime.now())
        ])
        
        for notification in notifications_pending:
            try:
                notification.action_envoyer()
            except Exception as e:
                _logger.error(f"Erreur envoi notification programmée {notification.id}: {e}")
        
        return len(notifications_pending)
    
    @api.model
    def cleanup_old_notifications(self, days=30):
        """Nettoyage anciennes notifications"""
        date_limite = fields.Datetime.now() - timedelta(days=days)
        
        old_notifications = self.search([
            ('date_creation', '<', date_limite),
            ('state', 'in', ['sent', 'failed', 'cancelled'])
        ])
        
        count = len(old_notifications)
        old_notifications.unlink()
        
        _logger.info(f"Nettoyage: {count} anciennes notifications supprimées")
        return count
    
    # ===== MÉTHODES UTILITAIRES =====
    
    @api.model
    def notify_intervention_urgente(self, intervention):
        """Notification intervention urgente"""
        return self.create_notification(
            'intervention_urgente',
            'superviseur',
            f"🚨 Intervention urgente créée: {intervention.name}\n"
            f"Priorité: {intervention.priorite_municipale}\n"
            f"Localisation: {intervention.adresse_intervention}\n"
            f"Date planifiée: {intervention.date_planifiee}",
            titre=f"Urgence - {intervention.name}",
            priorite='critical',
            intervention_id=intervention.id,
            commune_id=intervention.commune_id.id,
            immediat=True
        )
    
    @api.model
    def notify_intervention_terminee(self, intervention):
        """Notification intervention terminée"""
        if intervention.citoyen_demandeur_id:
            return self.create_notification(
                'intervention_terminee',
                intervention.citoyen_demandeur_id,
                f"✅ Votre signalement a été traité\n\n"
                f"Intervention: {intervention.name}\n"
                f"Date de fin: {intervention.date_fin_reelle}\n"
                f"Durée: {intervention.duree_reelle_heures:.1f}h\n\n"
                f"Merci de votre signalement qui contribue à améliorer nos services.",
                titre=f"Intervention terminée - {intervention.name}",
                priorite='info',
                intervention_id=intervention.id,
                email=True,
                sms=True,
                immediat=True
            )
    
    @api.model
    def notify_maintenance_due(self, equipement):
        """Notification maintenance due"""
        return self.create_notification(
            'maintenance_due',
            'chef_equipe',
            f"🔧 Maintenance requise\n\n"
            f"Équipement: {equipement.name}\n"
            f"Localisation: {equipement.maint_zone_municipale}\n"
            f"Dernière maintenance: {equipement.maint_derniere_maintenance}\n"
            f"Impact: {equipement.maint_impact_service}",
            titre=f"Maintenance due - {equipement.name}",
            priorite='warning',
            equipement_id=equipement.id,
            immediat=True
        )
    
    @api.model
    def notify_retard_intervention(self, intervention):
        """Notification retard intervention"""
        retard_heures = (fields.Datetime.now() - intervention.date_planifiee).total_seconds() / 3600
        
        return self.create_notification(
            'retard_intervention',
            'manager',
            f"⏰ Intervention en retard\n\n"
            f"Intervention: {intervention.name}\n"
            f"Retard: {retard_heures:.1f}h\n"
            f"Équipe: {intervention.equipe_chef_id.name}\n"
            f"Priorité: {intervention.priorite_municipale}",
            titre=f"Retard - {intervention.name}",
            priorite='warning',
            intervention_id=intervention.id,
            immediat=True
        )
    
    # ===== CONTRAINTES =====
    
    @api.constrains('template_sms')
    def _check_sms_length(self):
        """Vérifier longueur SMS"""
        for notif in self:
            if notif.template_sms and len(notif.template_sms) > 160:
                raise ValidationError(_("Le template SMS ne peut pas dépasser 160 caractères"))
    
    @api.constrains('max_tentatives')
    def _check_max_tentatives(self):
        """Vérifier nombre maximum de tentatives"""
        for notif in self:
            if notif.max_tentatives < 1 or notif.max_tentatives > 10:
                raise ValidationError(_("Le nombre maximum de tentatives doit être entre 1 et 10"))