# -*- coding: utf-8 -*-

from odoo import models, fields, api, _


class ResConfigSettings(models.TransientModel):
    """Configuration des paramètres fiscaux"""
    
    _inherit = 'res.config.settings'
    
    # Paramètres généraux
    fiscalite_active = fields.Boolean(
        string='Module Fiscalité Actif',
        default=True,
        config_parameter='mairie_fiscalite.fiscalite_active',
        help="Active ou désactive le module de fiscalité"
    )
    
    # Paramètres de calcul
    fiscalite_taux_majoration_defaut = fields.Float(
        string='Taux de Majoration par Défaut (%)',
        default=10.0,
        config_parameter='mairie_fiscalite.taux_majoration_defaut',
        help="Taux de majoration par défaut pour les retards"
    )
    
    fiscalite_delai_majoration_defaut = fields.Integer(
        string='Délai de Majoration par Défaut (jours)',
        default=30,
        config_parameter='mairie_fiscalite.delai_majoration_defaut',
        help="Délai par défaut avant application des majorations"
    )
    
    fiscalite_delai_echeance_defaut = fields.Integer(
        string='Délai d\'Échéance par Défaut (jours)',
        default=30,
        config_parameter='mairie_fiscalite.delai_echeance_defaut',
        help="Délai par défaut pour le paiement des taxes"
    )
    
    # Paramètres de notification
    fiscalite_notification_email = fields.Boolean(
        string='Notifications par Email',
        default=True,
        config_parameter='mairie_fiscalite.notification_email',
        help="Envoyer des notifications par email"
    )
    
    fiscalite_notification_sms = fields.Boolean(
        string='Notifications par SMS',
        default=False,
        config_parameter='mairie_fiscalite.notification_sms',
        help="Envoyer des notifications par SMS"
    )
    
    fiscalite_email_expediteur = fields.Char(
        string='Email Expéditeur',
        config_parameter='mairie_fiscalite.email_expediteur',
        help="Adresse email expéditrice pour les notifications"
    )
    
    # Paramètres de relance
    fiscalite_relance_automatique = fields.Boolean(
        string='Relances Automatiques',
        default=True,
        config_parameter='mairie_fiscalite.relance_automatique',
        help="Activer les relances automatiques"
    )
    
    fiscalite_delai_premiere_relance = fields.Integer(
        string='Délai 1ère Relance (jours)',
        default=7,
        config_parameter='mairie_fiscalite.delai_premiere_relance',
        help="Délai après échéance pour la première relance"
    )
    
    fiscalite_delai_deuxieme_relance = fields.Integer(
        string='Délai 2ème Relance (jours)',
        default=15,
        config_parameter='mairie_fiscalite.delai_deuxieme_relance',
        help="Délai après première relance pour la deuxième"
    )
    
    fiscalite_delai_mise_demeure = fields.Integer(
        string='Délai Mise en Demeure (jours)',
        default=30,
        config_parameter='mairie_fiscalite.delai_mise_demeure',
        help="Délai après deuxième relance pour la mise en demeure"
    )
    
    # Paramètres d'intégration
    fiscalite_integration_urbanisme = fields.Boolean(
        string='Intégration avec Urbanisme',
        default=True,
        config_parameter='mairie_fiscalite.integration_urbanisme',
        help="Activer l'intégration avec le module urbanisme"
    )
    
    fiscalite_calcul_automatique_urbanisme = fields.Boolean(
        string='Calcul Automatique Taxes Urbanisme',
        default=True,
        config_parameter='mairie_fiscalite.calcul_automatique_urbanisme',
        help="Calculer automatiquement les taxes lors des demandes d'urbanisme"
    )
    
    # Paramètres de reporting
    fiscalite_rapport_automatique = fields.Boolean(
        string='Rapports Automatiques',
        default=False,
        config_parameter='mairie_fiscalite.rapport_automatique',
        help="Générer automatiquement les rapports périodiques"
    )
    
    fiscalite_frequence_rapport = fields.Selection([
        ('quotidien', 'Quotidien'),
        ('hebdomadaire', 'Hebdomadaire'),
        ('mensuel', 'Mensuel'),
        ('trimestriel', 'Trimestriel')
    ], string='Fréquence des Rapports',
       default='mensuel',
       config_parameter='mairie_fiscalite.frequence_rapport',
       help="Fréquence de génération des rapports automatiques")
    
    # Paramètres de sécurité
    fiscalite_validation_paiement = fields.Boolean(
        string='Validation Obligatoire des Paiements',
        default=True,
        config_parameter='mairie_fiscalite.validation_paiement',
        help="Exiger une validation pour les paiements"
    )
    
    fiscalite_montant_max_caissier = fields.Float(
        string='Montant Maximum Caissier (FCFA)',
        default=100000.0,
        config_parameter='mairie_fiscalite.montant_max_caissier',
        help="Montant maximum qu'un caissier peut encaisser sans validation"
    )
    
    # Paramètres de sauvegarde
    fiscalite_sauvegarde_automatique = fields.Boolean(
        string='Sauvegarde Automatique',
        default=True,
        config_parameter='mairie_fiscalite.sauvegarde_automatique',
        help="Effectuer des sauvegardes automatiques des données fiscales"
    )
    
    fiscalite_frequence_sauvegarde = fields.Selection([
        ('quotidien', 'Quotidien'),
        ('hebdomadaire', 'Hebdomadaire'),
        ('mensuel', 'Mensuel')
    ], string='Fréquence de Sauvegarde',
       default='quotidien',
       config_parameter='mairie_fiscalite.frequence_sauvegarde',
       help="Fréquence des sauvegardes automatiques")
    
    # Informations de la municipalité
    municipalite_nom = fields.Char(
        string='Nom de la Municipalité',
        config_parameter='mairie_fiscalite.municipalite_nom',
        help="Nom officiel de la municipalité"
    )
    
    municipalite_adresse = fields.Text(
        string='Adresse de la Municipalité',
        config_parameter='mairie_fiscalite.municipalite_adresse',
        help="Adresse complète de la municipalité"
    )
    
    municipalite_telephone = fields.Char(
        string='Téléphone de la Municipalité',
        config_parameter='mairie_fiscalite.municipalite_telephone',
        help="Numéro de téléphone de la municipalité"
    )
    
    municipalite_email = fields.Char(
        string='Email de la Municipalité',
        config_parameter='mairie_fiscalite.municipalite_email',
        help="Adresse email de la municipalité"
    )
    
    # Logo et en-têtes
    municipalite_logo = fields.Binary(
        string='Logo de la Municipalité',
        config_parameter='mairie_fiscalite.municipalite_logo',
        help="Logo officiel pour les documents"
    )
    
    # Paramètres avancés
    fiscalite_debug_mode = fields.Boolean(
        string='Mode Debug',
        default=False,
        config_parameter='mairie_fiscalite.debug_mode',
        help="Activer le mode debug pour les développeurs"
    )
    
    fiscalite_log_level = fields.Selection([
        ('error', 'Erreurs Seulement'),
        ('warning', 'Avertissements'),
        ('info', 'Informations'),
        ('debug', 'Debug Complet')
    ], string='Niveau de Log',
       default='info',
       config_parameter='mairie_fiscalite.log_level',
       help="Niveau de détail des logs")
    
    @api.model
    def get_values(self):
        """Récupère les valeurs de configuration"""
        res = super().get_values()
        
        # Ajouter les valeurs spécifiques au module fiscalité
        params = self.env['ir.config_parameter'].sudo()
        
        res.update({
            'fiscalite_active': params.get_param('mairie_fiscalite.fiscalite_active', True),
            'fiscalite_taux_majoration_defaut': float(params.get_param('mairie_fiscalite.taux_majoration_defaut', 10.0)),
            'fiscalite_delai_majoration_defaut': int(params.get_param('mairie_fiscalite.delai_majoration_defaut', 30)),
            'fiscalite_delai_echeance_defaut': int(params.get_param('mairie_fiscalite.delai_echeance_defaut', 30)),
            'fiscalite_notification_email': params.get_param('mairie_fiscalite.notification_email', True),
            'fiscalite_notification_sms': params.get_param('mairie_fiscalite.notification_sms', False),
            'fiscalite_email_expediteur': params.get_param('mairie_fiscalite.email_expediteur', ''),
            'fiscalite_relance_automatique': params.get_param('mairie_fiscalite.relance_automatique', True),
            'fiscalite_delai_premiere_relance': int(params.get_param('mairie_fiscalite.delai_premiere_relance', 7)),
            'fiscalite_delai_deuxieme_relance': int(params.get_param('mairie_fiscalite.delai_deuxieme_relance', 15)),
            'fiscalite_delai_mise_demeure': int(params.get_param('mairie_fiscalite.delai_mise_demeure', 30)),
            'fiscalite_integration_urbanisme': params.get_param('mairie_fiscalite.integration_urbanisme', True),
            'fiscalite_calcul_automatique_urbanisme': params.get_param('mairie_fiscalite.calcul_automatique_urbanisme', True),
            'fiscalite_rapport_automatique': params.get_param('mairie_fiscalite.rapport_automatique', False),
            'fiscalite_frequence_rapport': params.get_param('mairie_fiscalite.frequence_rapport', 'mensuel'),
            'fiscalite_validation_paiement': params.get_param('mairie_fiscalite.validation_paiement', True),
            'fiscalite_montant_max_caissier': float(params.get_param('mairie_fiscalite.montant_max_caissier', 100000.0)),
            'fiscalite_sauvegarde_automatique': params.get_param('mairie_fiscalite.sauvegarde_automatique', True),
            'fiscalite_frequence_sauvegarde': params.get_param('mairie_fiscalite.frequence_sauvegarde', 'quotidien'),
            'municipalite_nom': params.get_param('mairie_fiscalite.municipalite_nom', ''),
            'municipalite_adresse': params.get_param('mairie_fiscalite.municipalite_adresse', ''),
            'municipalite_telephone': params.get_param('mairie_fiscalite.municipalite_telephone', ''),
            'municipalite_email': params.get_param('mairie_fiscalite.municipalite_email', ''),
            'municipalite_logo': params.get_param('mairie_fiscalite.municipalite_logo', ''),
            'fiscalite_debug_mode': params.get_param('mairie_fiscalite.debug_mode', False),
            'fiscalite_log_level': params.get_param('mairie_fiscalite.log_level', 'info'),
        })
        
        return res
    
    def set_values(self):
        """Sauvegarde les valeurs de configuration"""
        super().set_values()
        
        params = self.env['ir.config_parameter'].sudo()
        
        # Sauvegarder les paramètres spécifiques
        params.set_param('mairie_fiscalite.fiscalite_active', self.fiscalite_active)
        params.set_param('mairie_fiscalite.taux_majoration_defaut', self.fiscalite_taux_majoration_defaut)
        params.set_param('mairie_fiscalite.delai_majoration_defaut', self.fiscalite_delai_majoration_defaut)
        params.set_param('mairie_fiscalite.delai_echeance_defaut', self.fiscalite_delai_echeance_defaut)
        params.set_param('mairie_fiscalite.notification_email', self.fiscalite_notification_email)
        params.set_param('mairie_fiscalite.notification_sms', self.fiscalite_notification_sms)
        params.set_param('mairie_fiscalite.email_expediteur', self.fiscalite_email_expediteur or '')
        params.set_param('mairie_fiscalite.relance_automatique', self.fiscalite_relance_automatique)
        params.set_param('mairie_fiscalite.delai_premiere_relance', self.fiscalite_delai_premiere_relance)
        params.set_param('mairie_fiscalite.delai_deuxieme_relance', self.fiscalite_delai_deuxieme_relance)
        params.set_param('mairie_fiscalite.delai_mise_demeure', self.fiscalite_delai_mise_demeure)
        params.set_param('mairie_fiscalite.integration_urbanisme', self.fiscalite_integration_urbanisme)
        params.set_param('mairie_fiscalite.calcul_automatique_urbanisme', self.fiscalite_calcul_automatique_urbanisme)
        params.set_param('mairie_fiscalite.rapport_automatique', self.fiscalite_rapport_automatique)
        params.set_param('mairie_fiscalite.frequence_rapport', self.fiscalite_frequence_rapport)
        params.set_param('mairie_fiscalite.validation_paiement', self.fiscalite_validation_paiement)
        params.set_param('mairie_fiscalite.montant_max_caissier', self.fiscalite_montant_max_caissier)
        params.set_param('mairie_fiscalite.sauvegarde_automatique', self.fiscalite_sauvegarde_automatique)
        params.set_param('mairie_fiscalite.frequence_sauvegarde', self.fiscalite_frequence_sauvegarde)
        params.set_param('mairie_fiscalite.municipalite_nom', self.municipalite_nom or '')
        params.set_param('mairie_fiscalite.municipalite_adresse', self.municipalite_adresse or '')
        params.set_param('mairie_fiscalite.municipalite_telephone', self.municipalite_telephone or '')
        params.set_param('mairie_fiscalite.municipalite_email', self.municipalite_email or '')
        params.set_param('mairie_fiscalite.municipalite_logo', self.municipalite_logo or '')
        params.set_param('mairie_fiscalite.debug_mode', self.fiscalite_debug_mode)
        params.set_param('mairie_fiscalite.log_level', self.fiscalite_log_level)
    
    def action_test_notification_email(self):
        """Test l'envoi de notification par email"""
        self.ensure_one()
        
        if not self.fiscalite_email_expediteur:
            raise ValidationError(_("Veuillez configurer l'email expéditeur."))
        
        # Envoyer un email de test
        template = self.env.ref('mairie_fiscalite.email_template_test', raise_if_not_found=False)
        if template:
            template.send_mail(self.env.user.id, force_send=True)
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Test Réussi'),
                    'message': _('Email de test envoyé avec succès.'),
                    'type': 'success',
                }
            }
        else:
            raise ValidationError(_("Template d'email de test non trouvé."))
    
    def action_reinitialiser_parametres(self):
        """Remet les paramètres aux valeurs par défaut"""
        self.ensure_one()
        
        # Remettre aux valeurs par défaut
        self.update({
            'fiscalite_taux_majoration_defaut': 10.0,
            'fiscalite_delai_majoration_defaut': 30,
            'fiscalite_delai_echeance_defaut': 30,
            'fiscalite_notification_email': True,
            'fiscalite_notification_sms': False,
            'fiscalite_relance_automatique': True,
            'fiscalite_delai_premiere_relance': 7,
            'fiscalite_delai_deuxieme_relance': 15,
            'fiscalite_delai_mise_demeure': 30,
            'fiscalite_integration_urbanisme': True,
            'fiscalite_calcul_automatique_urbanisme': True,
            'fiscalite_rapport_automatique': False,
            'fiscalite_frequence_rapport': 'mensuel',
            'fiscalite_validation_paiement': True,
            'fiscalite_montant_max_caissier': 100000.0,
            'fiscalite_sauvegarde_automatique': True,
            'fiscalite_frequence_sauvegarde': 'quotidien',
            'fiscalite_debug_mode': False,
            'fiscalite_log_level': 'info',
        })
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Paramètres Réinitialisés'),
                'message': _('Les paramètres ont été remis aux valeurs par défaut.'),
                'type': 'success',
            }
        }