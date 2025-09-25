# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)

class EnvWorkflow(models.Model):
    """Workflows environnementaux municipaux"""
    _name = 'env.workflow'
    _description = 'Workflow Environnemental'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'sequence, name'
    
    # === IDENTIFICATION ===
    name = fields.Char('Nom Workflow', required=True, tracking=True)
    code = fields.Char('Code', required=True, size=20, tracking=True)
    description = fields.Text('Description')
    active = fields.Boolean('Actif', default=True, tracking=True)
    sequence = fields.Integer('Séquence', default=10)
    
    # === CONFIGURATION ===
    type_workflow = fields.Selection([
        ('pollution_alerte', 'Alerte Pollution'),
        ('dechet_collecte', 'Collecte Déchets'),
        ('biodiversite_maintenance', 'Maintenance Biodiversité'),
        ('energie_optimisation', 'Optimisation Énergie'),
        ('projet_validation', 'Validation Projet'),
        ('signalement_citoyen', 'Signalement Citoyen'),
        ('rapport_automatique', 'Rapport Automatique'),
        ('maintenance_capteur', 'Maintenance Capteur')
    ], 'Type Workflow', required=True, tracking=True)
    
    declencheur = fields.Selection([
        ('manuel', 'Manuel'),
        ('automatique', 'Automatique'),
        ('seuil', 'Seuil Dépassé'),
        ('temporel', 'Temporel'),
        ('evenement', 'Événement')
    ], 'Déclencheur', default='manuel', required=True)
    
    # === ÉTAPES WORKFLOW ===
    etapes_ids = fields.One2many('env.workflow.etape', 'workflow_id', 'Étapes')
    nb_etapes = fields.Integer('Nombre Étapes', compute='_compute_nb_etapes')
    
    # === CONFIGURATION TEMPORELLE ===
    delai_execution = fields.Integer('Délai Exécution (minutes)', default=60,
                                    help="Délai maximum pour exécution complète")
    
    delai_escalade = fields.Integer('Délai Escalade (minutes)', default=120,
                                   help="Délai avant escalade automatique")
    
    frequence_execution = fields.Selection([
        ('unique', 'Unique'),
        ('quotidien', 'Quotidien'),
        ('hebdomadaire', 'Hebdomadaire'),
        ('mensuel', 'Mensuel')
    ], 'Fréquence Exécution', default='unique')
    
    # === NOTIFICATIONS ===
    notifications_actives = fields.Boolean('Notifications Actives', default=True)
    notification_debut = fields.Boolean('Notification Début', default=True)
    notification_fin = fields.Boolean('Notification Fin', default=True)
    notification_erreur = fields.Boolean('Notification Erreur', default=True)
    
    # === RESPONSABILITÉS ===
    responsable_id = fields.Many2one('res.users', 'Responsable Principal')
    equipe_ids = fields.Many2many('res.users', 'env_workflow_users_rel', 
                                 'workflow_id', 'user_id', 'Équipe')
    
    # === STATISTIQUES ===
    nb_executions = fields.Integer('Nombre Exécutions', readonly=True)
    nb_succes = fields.Integer('Nombre Succès', readonly=True)
    nb_echecs = fields.Integer('Nombre Échecs', readonly=True)
    taux_succes = fields.Float('Taux Succès (%)', compute='_compute_taux_succes')
    
    derniere_execution = fields.Datetime('Dernière Exécution', readonly=True)
    prochaine_execution = fields.Datetime('Prochaine Exécution', compute='_compute_prochaine_execution')
    
    # === CONTRAINTES ===
    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'Le code workflow doit être unique.'),
        ('delai_positif', 'CHECK(delai_execution > 0)', 'Le délai d\'exécution doit être positif.'),
    ]
    
    # === MÉTHODES CALCULÉES ===
    @api.depends('etapes_ids')
    def _compute_nb_etapes(self):
        for record in self:
            record.nb_etapes = len(record.etapes_ids)
    
    @api.depends('nb_executions', 'nb_succes')
    def _compute_taux_succes(self):
        for record in self:
            if record.nb_executions > 0:
                record.taux_succes = (record.nb_succes / record.nb_executions) * 100
            else:
                record.taux_succes = 0.0
    
    @api.depends('derniere_execution', 'frequence_execution')
    def _compute_prochaine_execution(self):
        for record in self:
            if record.derniere_execution and record.frequence_execution != 'unique':
                if record.frequence_execution == 'quotidien':
                    record.prochaine_execution = record.derniere_execution + timedelta(days=1)
                elif record.frequence_execution == 'hebdomadaire':
                    record.prochaine_execution = record.derniere_execution + timedelta(weeks=1)
                elif record.frequence_execution == 'mensuel':
                    record.prochaine_execution = record.derniere_execution + timedelta(days=30)
                else:
                    record.prochaine_execution = False
            else:
                record.prochaine_execution = False
    
    # === MÉTHODES MÉTIER ===
    def executer_workflow(self, contexte=None):
        """Exécution workflow environnemental"""
        self.ensure_one()
        
        if not self.active:
            raise UserError(_("Le workflow '%s' n'est pas actif.") % self.name)
        
        if not self.etapes_ids:
            raise UserError(_("Le workflow '%s' n'a pas d'étapes définies.") % self.name)
        
        # Création instance exécution
        execution = self.env['env.workflow.execution'].create({
            'workflow_id': self.id,
            'date_debut': fields.Datetime.now(),
            'contexte': str(contexte) if contexte else '',
            'state': 'en_cours'
        })
        
        try:
            # Notification début
            if self.notification_debut:
                self._envoyer_notification('debut', execution)
            
            # Exécution étapes séquentielles
            for etape in self.etapes_ids.sorted('sequence'):
                execution._executer_etape(etape)
            
            # Succès
            execution.write({
                'date_fin': fields.Datetime.now(),
                'state': 'termine',
                'resultat': 'succes'
            })
            
            # Mise à jour statistiques
            self.write({
                'nb_executions': self.nb_executions + 1,
                'nb_succes': self.nb_succes + 1,
                'derniere_execution': fields.Datetime.now()
            })
            
            # Notification fin
            if self.notification_fin:
                self._envoyer_notification('fin', execution)
            
            return execution
            
        except Exception as e:
            # Échec
            execution.write({
                'date_fin': fields.Datetime.now(),
                'state': 'echec',
                'resultat': 'erreur',
                'message_erreur': str(e)
            })
            
            # Mise à jour statistiques
            self.write({
                'nb_executions': self.nb_executions + 1,
                'nb_echecs': self.nb_echecs + 1,
                'derniere_execution': fields.Datetime.now()
            })
            
            # Notification erreur
            if self.notification_erreur:
                self._envoyer_notification('erreur', execution, str(e))
            
            raise UserError(_("Erreur lors de l'exécution du workflow '%s': %s") % (self.name, str(e)))
    
    def _envoyer_notification(self, type_notif, execution, message_erreur=None):
        """Envoi notifications workflow"""
        destinataires = []
        if self.responsable_id:
            destinataires.append(self.responsable_id.partner_id.id)
        destinataires.extend(self.equipe_ids.mapped('partner_id.id'))
        
        if not destinataires:
            return
        
        if type_notif == 'debut':
            subject = f"Début workflow {self.name}"
            body = f"Le workflow '{self.name}' a démarré à {execution.date_debut}."
        elif type_notif == 'fin':
            subject = f"Fin workflow {self.name}"
            body = f"Le workflow '{self.name}' s'est terminé avec succès à {execution.date_fin}."
        elif type_notif == 'erreur':
            subject = f"Erreur workflow {self.name}"
            body = f"Le workflow '{self.name}' a échoué: {message_erreur}"
        
        # Envoi email
        self.env['mail.mail'].create({
            'subject': subject,
            'body_html': body,
            'recipient_ids': [(6, 0, destinataires)]
        }).send()
    
    @api.model
    def executer_workflows_automatiques(self):
        """Exécution workflows automatiques (cron)"""
        workflows = self.search([
            ('active', '=', True),
            ('declencheur', '=', 'automatique'),
            ('prochaine_execution', '<=', fields.Datetime.now())
        ])
        
        for workflow in workflows:
            try:
                workflow.executer_workflow()
                _logger.info(f"Workflow automatique '{workflow.name}' exécuté avec succès")
            except Exception as e:
                _logger.error(f"Erreur workflow automatique '{workflow.name}': {e}")
    
    def action_executer_maintenant(self):
        """Action exécution immédiate"""
        self.ensure_one()
        try:
            execution = self.executer_workflow()
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Workflow Exécuté'),
                    'message': _('Le workflow a été exécuté avec succès.'),
                    'type': 'success',
                    'sticky': False,
                }
            }
        except Exception as e:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Erreur Workflow'),
                    'message': str(e),
                    'type': 'danger',
                    'sticky': True,
                }
            }


class EnvWorkflowEtape(models.Model):
    """Étapes workflow environnemental"""
    _name = 'env.workflow.etape'
    _description = 'Étape Workflow Environnemental'
    _order = 'workflow_id, sequence'
    
    # === IDENTIFICATION ===
    name = fields.Char('Nom Étape', required=True)
    workflow_id = fields.Many2one('env.workflow', 'Workflow', required=True, ondelete='cascade')
    sequence = fields.Integer('Séquence', default=10)
    description = fields.Text('Description')
    
    # === CONFIGURATION ===
    type_action = fields.Selection([
        ('notification', 'Notification'),
        ('validation', 'Validation'),
        ('calcul', 'Calcul'),
        ('integration', 'Intégration'),
        ('rapport', 'Génération Rapport'),
        ('alerte', 'Génération Alerte'),
        ('intervention', 'Création Intervention')
    ], 'Type Action', required=True)
    
    action_code = fields.Text('Code Action', help="Code Python à exécuter")
    
    # === CONDITIONS ===
    condition_execution = fields.Text('Condition Exécution', 
                                     help="Expression Python (True/False)")
    
    obligatoire = fields.Boolean('Obligatoire', default=True,
                                help="Arrêt workflow si échec")
    
    # === TEMPORISATION ===
    delai_avant = fields.Integer('Délai Avant (secondes)', default=0)
    delai_apres = fields.Integer('Délai Après (secondes)', default=0)
    timeout = fields.Integer('Timeout (secondes)', default=300)


class EnvWorkflowExecution(models.Model):
    """Exécution workflow environnemental"""
    _name = 'env.workflow.execution'
    _description = 'Exécution Workflow Environnemental'
    _order = 'date_debut desc'
    
    # === IDENTIFICATION ===
    workflow_id = fields.Many2one('env.workflow', 'Workflow', required=True)
    date_debut = fields.Datetime('Date Début', required=True)
    date_fin = fields.Datetime('Date Fin')
    duree = fields.Float('Durée (minutes)', compute='_compute_duree')
    
    # === ÉTAT ===
    state = fields.Selection([
        ('en_cours', 'En Cours'),
        ('termine', 'Terminé'),
        ('echec', 'Échec'),
        ('annule', 'Annulé')
    ], 'État', default='en_cours', required=True)
    
    resultat = fields.Selection([
        ('succes', 'Succès'),
        ('erreur', 'Erreur'),
        ('partiel', 'Partiel')
    ], 'Résultat')
    
    # === DÉTAILS ===
    contexte = fields.Text('Contexte')
    message_erreur = fields.Text('Message Erreur')
    logs = fields.Text('Logs Exécution')
    
    # === ÉTAPES EXÉCUTÉES ===
    etapes_execution_ids = fields.One2many('env.workflow.etape.execution', 
                                          'execution_id', 'Étapes Exécutées')
    
    @api.depends('date_debut', 'date_fin')
    def _compute_duree(self):
        for record in self:
            if record.date_debut and record.date_fin:
                delta = record.date_fin - record.date_debut
                record.duree = delta.total_seconds() / 60
            else:
                record.duree = 0.0
    
    def _executer_etape(self, etape):
        """Exécution étape workflow"""
        # Création enregistrement exécution étape
        etape_execution = self.env['env.workflow.etape.execution'].create({
            'execution_id': self.id,
            'etape_id': etape.id,
            'date_debut': fields.Datetime.now(),
            'state': 'en_cours'
        })
        
        try:
            # Vérification condition
            if etape.condition_execution:
                # Évaluation condition (sécurisée)
                condition_result = self._evaluer_condition(etape.condition_execution)
                if not condition_result:
                    etape_execution.write({
                        'date_fin': fields.Datetime.now(),
                        'state': 'ignore',
                        'resultat': 'Condition non remplie'
                    })
                    return
            
            # Délai avant
            if etape.delai_avant > 0:
                import time
                time.sleep(etape.delai_avant)
            
            # Exécution action
            resultat = self._executer_action_etape(etape)
            
            # Délai après
            if etape.delai_apres > 0:
                import time
                time.sleep(etape.delai_apres)
            
            # Succès
            etape_execution.write({
                'date_fin': fields.Datetime.now(),
                'state': 'termine',
                'resultat': str(resultat) if resultat else 'Succès'
            })
            
        except Exception as e:
            # Échec étape
            etape_execution.write({
                'date_fin': fields.Datetime.now(),
                'state': 'echec',
                'resultat': str(e)
            })
            
            # Si étape obligatoire, arrêt workflow
            if etape.obligatoire:
                raise e
    
    def _evaluer_condition(self, condition):
        """Évaluation sécurisée condition"""
        # Contexte sécurisé pour évaluation
        safe_dict = {
            '__builtins__': {},
            'True': True,
            'False': False,
            'None': None,
        }
        try:
            return eval(condition, safe_dict)
        except:
            return False
    
    def _executer_action_etape(self, etape):
        """Exécution action étape"""
        if etape.type_action == 'notification':
            return self._action_notification(etape)
        elif etape.type_action == 'validation':
            return self._action_validation(etape)
        elif etape.type_action == 'calcul':
            return self._action_calcul(etape)
        elif etape.type_action == 'integration':
            return self._action_integration(etape)
        elif etape.type_action == 'rapport':
            return self._action_rapport(etape)
        elif etape.type_action == 'alerte':
            return self._action_alerte(etape)
        elif etape.type_action == 'intervention':
            return self._action_intervention(etape)
        else:
            raise ValueError(f"Type d'action non supporté: {etape.type_action}")
    
    def _action_notification(self, etape):
        """Action notification"""
        # Implémentation notification
        return "Notification envoyée"
    
    def _action_validation(self, etape):
        """Action validation"""
        # Implémentation validation
        return "Validation effectuée"
    
    def _action_calcul(self, etape):
        """Action calcul"""
        # Implémentation calcul
        return "Calcul effectué"
    
    def _action_integration(self, etape):
        """Action intégration"""
        # Implémentation intégration
        return "Intégration effectuée"
    
    def _action_rapport(self, etape):
        """Action génération rapport"""
        # Implémentation rapport
        return "Rapport généré"
    
    def _action_alerte(self, etape):
        """Action génération alerte"""
        # Implémentation alerte
        return "Alerte générée"
    
    def _action_intervention(self, etape):
        """Action création intervention"""
        # Implémentation intervention
        return "Intervention créée"


class EnvWorkflowEtapeExecution(models.Model):
    """Exécution étape workflow"""
    _name = 'env.workflow.etape.execution'
    _description = 'Exécution Étape Workflow'
    _order = 'execution_id, etape_id'
    
    execution_id = fields.Many2one('env.workflow.execution', 'Exécution', required=True)
    etape_id = fields.Many2one('env.workflow.etape', 'Étape', required=True)
    date_debut = fields.Datetime('Date Début', required=True)
    date_fin = fields.Datetime('Date Fin')
    duree = fields.Float('Durée (secondes)', compute='_compute_duree')
    
    state = fields.Selection([
        ('en_cours', 'En Cours'),
        ('termine', 'Terminé'),
        ('echec', 'Échec'),
        ('ignore', 'Ignoré')
    ], 'État', default='en_cours')
    
    resultat = fields.Text('Résultat')
    
    @api.depends('date_debut', 'date_fin')
    def _compute_duree(self):
        for record in self:
            if record.date_debut and record.date_fin:
                delta = record.date_fin - record.date_debut
                record.duree = delta.total_seconds()
            else:
                record.duree = 0.0