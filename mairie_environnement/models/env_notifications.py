# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
import logging

_logger = logging.getLogger(__name__)

class EnvNotifications(models.Model):
    """Système notifications environnementales"""
    _name = 'env.notifications'
    _description = 'Notifications Environnementales'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_creation desc'
    
    # === IDENTIFICATION ===
    name = fields.Char('Titre Notification', required=True)
    commune_id = fields.Many2one('res.company', 'Commune', required=True)
    
    # === TYPE NOTIFICATION ===
    type_notification = fields.Selection([
        ('alerte_pollution', 'Alerte Pollution'),
        ('alerte_dechet', 'Alerte Déchets'),
        ('maintenance_capteur', 'Maintenance Capteur'),
        ('rapport_automatique', 'Rapport Automatique'),
        ('seuil_depasse', 'Seuil Dépassé'),
        ('info_citoyenne', 'Information Citoyenne')
    ], 'Type Notification', required=True)
    
    niveau_urgence = fields.Selection([
        ('info', 'Information'),
        ('attention', 'Attention'),
        ('alerte', 'Alerte'),
        ('urgence', 'Urgence'),
        ('critique', 'Critique')
    ], 'Niveau Urgence', default='info', required=True)
    
    # === CONTENU ===
    message = fields.Text('Message', required=True)
    message_court = fields.Char('Message Court', size=160)
    
    # === DESTINATAIRES ===
    destinataires_ids = fields.Many2many('res.users', 'env_notif_users_rel', 
                                        'notification_id', 'user_id', 'Destinataires')
    groupes_ids = fields.Many2many('res.groups', 'env_notif_groups_rel',
                                  'notification_id', 'group_id', 'Groupes Destinataires')
    
    # === CANAUX ===
    canal_email = fields.Boolean('Email', default=True)
    canal_sms = fields.Boolean('SMS', default=False)
    canal_push = fields.Boolean('Push', default=True)
    canal_interne = fields.Boolean('Notification Interne', default=True)
    
    # === STATUT ===
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('envoye', 'Envoyé'),
        ('echec', 'Échec')
    ], 'État', default='brouillon')
    
    date_creation = fields.Datetime('Date Création', default=fields.Datetime.now)
    date_envoi = fields.Datetime('Date Envoi')
    nb_destinataires = fields.Integer('Nombre Destinataires', compute='_compute_nb_destinataires')
    
    @api.depends('destinataires_ids', 'groupes_ids')
    def _compute_nb_destinataires(self):
        for record in self:
            users_groupes = record.groupes_ids.mapped('users')
            tous_users = record.destinataires_ids | users_groupes
            record.nb_destinataires = len(tous_users)
    
    def envoyer_notification(self):
        """Envoi notification multi-canal"""
        self.ensure_one()
        
        # Collecte destinataires
        users_groupes = self.groupes_ids.mapped('users')
        tous_destinataires = self.destinataires_ids | users_groupes
        
        if not tous_destinataires:
            raise UserError(_("Aucun destinataire défini."))
        
        try:
            # Envoi email
            if self.canal_email:
                self._envoyer_emails(tous_destinataires)
            
            # Envoi SMS
            if self.canal_sms:
                self._envoyer_sms(tous_destinataires)
            
            # Notification push
            if self.canal_push:
                self._envoyer_push(tous_destinataires)
            
            # Notification interne Odoo
            if self.canal_interne:
                self._envoyer_notification_interne(tous_destinataires)
            
            self.write({
                'state': 'envoye',
                'date_envoi': fields.Datetime.now()
            })
            
        except Exception as e:
            self.state = 'echec'
            _logger.error(f"Erreur envoi notification {self.id}: {e}")
            raise UserError(_("Erreur envoi notification: %s") % str(e))
    
    def _envoyer_emails(self, destinataires):
        """Envoi emails"""
        for user in destinataires.filtered('email'):
            self.env['mail.mail'].create({
                'subject': f"[SAMA ENVIRONNEMENT] {self.name}",
                'body_html': f"""
                    <h3>{self.name}</h3>
                    <p><strong>Niveau:</strong> {dict(self._fields['niveau_urgence'].selection)[self.niveau_urgence]}</p>
                    <p><strong>Type:</strong> {dict(self._fields['type_notification'].selection)[self.type_notification]}</p>
                    <div>{self.message}</div>
                    <hr>
                    <p><em>Notification automatique SAMA MAIRIE Environnement</em></p>
                """,
                'email_to': user.email
            }).send()
    
    def _envoyer_sms(self, destinataires):
        """Envoi SMS"""
        message_sms = self.message_court or self.name[:160]
        
        for user in destinataires.filtered('mobile'):
            # Implémentation SMS (à adapter selon provider)
            # self.env['sms.sms'].create({...})
            pass
    
    def _envoyer_push(self, destinataires):
        """Envoi notifications push"""
        # Implémentation push notifications
        pass
    
    def _envoyer_notification_interne(self, destinataires):
        """Envoi notification interne Odoo"""
        for user in destinataires:
            self.env['mail.message'].create({
                'subject': self.name,
                'body': self.message,
                'message_type': 'notification',
                'partner_ids': [(4, user.partner_id.id)],
                'needaction_partner_ids': [(4, user.partner_id.id)]
            })


class EnvAlerteAutomatique(models.Model):
    """Alertes automatiques environnementales"""
    _name = 'env.alerte.automatique'
    _description = 'Alerte Automatique Environnementale'
    
    name = fields.Char('Nom Alerte', required=True)
    active = fields.Boolean('Actif', default=True)
    
    # Conditions déclenchement
    type_donnee = fields.Selection([
        ('pollution', 'Pollution'),
        ('dechet', 'Déchets'),
        ('capteur', 'Capteur IoT'),
        ('energie', 'Énergie')
    ], 'Type Donnée', required=True)
    
    condition = fields.Text('Condition SQL')
    seuil_valeur = fields.Float('Seuil Valeur', digits=(10,4))
    
    # Action
    template_notification_id = fields.Many2one('env.notifications', 'Template Notification')
    
    def verifier_conditions(self):
        """Vérification conditions alerte"""
        # Implémentation vérification conditions
        pass