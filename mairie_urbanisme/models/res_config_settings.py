# -*- coding: utf-8 -*-

from odoo import models, fields, api


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    # Délais réglementaires
    urbanisme_delai_certificat = fields.Integer(
        string='Délai certificat urbanisme (jours)',
        default=15,
        config_parameter='mairie_urbanisme.delai_certificat',
        help="Délai réglementaire pour traiter les certificats d'urbanisme"
    )
    
    urbanisme_delai_permis = fields.Integer(
        string='Délai permis de construire (jours)',
        default=60,
        config_parameter='mairie_urbanisme.delai_permis',
        help="Délai réglementaire pour traiter les permis de construire"
    )
    
    urbanisme_delai_lotissement = fields.Integer(
        string='Délai autorisation de lotir (jours)',
        default=90,
        config_parameter='mairie_urbanisme.delai_lotissement',
        help="Délai réglementaire pour traiter les autorisations de lotir"
    )
    
    # Paramètres de notification
    urbanisme_notification_retard = fields.Boolean(
        string='Notifications de retard',
        default=True,
        config_parameter='mairie_urbanisme.notification_retard',
        help="Envoyer des notifications en cas de retard"
    )
    
    urbanisme_notification_expiration = fields.Boolean(
        string='Notifications d\'expiration',
        default=True,
        config_parameter='mairie_urbanisme.notification_expiration',
        help="Envoyer des notifications avant expiration des autorisations"
    )