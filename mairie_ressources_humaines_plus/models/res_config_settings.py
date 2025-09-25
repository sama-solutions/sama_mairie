# -*- coding: utf-8 -*-

import json
from odoo import models, fields, api

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'
    
    # Configuration grille indices
    grille_indices_fp = fields.Text(
        'Grille Indices Fonction Publique',
        config_parameter='mairie_rh_plus.grille_indices_fp',
        default=lambda self: self._default_grille_indices(),
        help="Grille officielle des indices de rémunération de la fonction publique sénégalaise"
    )
    
    # Configuration formations obligatoires
    formations_obligatoires_actives = fields.Boolean(
        'Formations Obligatoires Actives',
        config_parameter='mairie_rh_plus.formations_obligatoires',
        default=True,
        help="Active le contrôle des formations obligatoires"
    )
    
    # Configuration évaluations
    evaluation_frequence_mois = fields.Integer(
        'Fréquence Évaluations (mois)',
        config_parameter='mairie_rh_plus.evaluation_frequence',
        default=12,
        help="Fréquence des évaluations en mois"
    )
    
    # Configuration synchronisation citoyen
    sync_citoyen_auto = fields.Boolean(
        'Synchronisation Citoyen Automatique',
        config_parameter='mairie_rh_plus.sync_citoyen_auto',
        default=True,
        help="Synchronise automatiquement les données avec mairie_citoyen"
    )
    
    # Configuration matricules
    matricule_auto_generation = fields.Boolean(
        'Génération Automatique Matricules',
        config_parameter='mairie_rh_plus.matricule_auto_generation',
        default=True,
        help="Génère automatiquement les matricules fonction publique"
    )
    
    # Configuration alertes
    alerte_cni_expiration_jours = fields.Integer(
        'Alerte CNI Expiration (jours)',
        config_parameter='mairie_rh_plus.alerte_cni_expiration_jours',
        default=30,
        help="Nombre de jours avant expiration CNI pour déclencher l'alerte"
    )
    
    alerte_evaluation_retard_jours = fields.Integer(
        'Alerte Évaluation Retard (jours)',
        config_parameter='mairie_rh_plus.alerte_evaluation_retard_jours',
        default=15,
        help="Nombre de jours de retard pour déclencher l'alerte évaluation"
    )
    
    def _default_grille_indices(self):
        """Retourne la grille par défaut des indices fonction publique"""
        return json.dumps({
            'a': {
                1: 800, 2: 850, 3: 900, 4: 950, 5: 1000, 
                6: 1050, 7: 1100, 8: 1150, 9: 1200, 10: 1250
            },
            'b': {
                1: 600, 2: 650, 3: 700, 4: 750, 5: 800, 
                6: 850, 7: 900, 8: 950, 9: 1000, 10: 1050
            },
            'c': {
                1: 400, 2: 450, 3: 500, 4: 550, 5: 600, 
                6: 650, 7: 700, 8: 750, 9: 800, 10: 850
            }
        })
    
    @api.model
    def get_grille_indices(self):
        """Récupère la grille d'indices configurée"""
        grille_param = self.env['ir.config_parameter'].sudo().get_param(
            'mairie_rh_plus.grille_indices_fp'
        )
        
        if grille_param:
            try:
                return json.loads(grille_param)
            except (json.JSONDecodeError, TypeError):
                # En cas d'erreur, retourner la grille par défaut
                return json.loads(self._default_grille_indices())
        else:
            return json.loads(self._default_grille_indices())
    
    def action_reset_grille_indices(self):
        """Remet la grille d'indices par défaut"""
        self.grille_indices_fp = self._default_grille_indices()
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Grille réinitialisée',
                'message': 'La grille des indices a été remise aux valeurs par défaut.',
                'type': 'success',
            }
        }
    
    def action_validate_grille_indices(self):
        """Valide la grille d'indices saisie"""
        try:
            grille = json.loads(self.grille_indices_fp)
            
            # Vérifications de base
            required_categories = ['a', 'b', 'c']
            for cat in required_categories:
                if cat not in grille:
                    raise ValueError(f"Catégorie {cat.upper()} manquante")
                
                if not isinstance(grille[cat], dict):
                    raise ValueError(f"Catégorie {cat.upper()} doit être un dictionnaire")
                
                # Vérifier les échelons 1-10
                for echelon in range(1, 11):
                    if str(echelon) not in grille[cat] and echelon not in grille[cat]:
                        raise ValueError(f"Échelon {echelon} manquant pour catégorie {cat.upper()}")
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Grille valide',
                    'message': 'La grille des indices est valide.',
                    'type': 'success',
                }
            }
            
        except (json.JSONDecodeError, ValueError) as e:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Erreur de validation',
                    'message': f'Erreur dans la grille des indices : {str(e)}',
                    'type': 'danger',
                }
            }