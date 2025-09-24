# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class WizardEnvoiRelances(models.TransientModel):
    _name = 'fiscalite.wizard.envoi.relances'
    _description = 'Assistant d\'Envoi de Relances'

    # Criteres de selection
    type_selection = fields.Selection([
        ('automatique', 'Selection Automatique'),
        ('manuelle', 'Selection Manuelle'),
        ('avis_specifiques', 'Avis Specifiques'),
    ], string='Type de Selection', default='automatique', required=True)
    
    avis_imposition_ids = fields.Many2many(
        'fiscalite.avis.imposition',
        string='Avis d\'Imposition',
        help="Avis pour lesquels envoyer des relances"
    )
    
    # Criteres automatiques
    jours_retard_min = fields.Integer(
        string='Jours de Retard Minimum',
        default=30,
        help="Nombre minimum de jours de retard"
    )
    
    jours_retard_max = fields.Integer(
        string='Jours de Retard Maximum',
        default=365,
        help="Nombre maximum de jours de retard"
    )
    
    montant_minimum = fields.Monetary(
        string='Montant Minimum',
        currency_field='currency_id',
        help="Montant minimum du solde du"
    )
    
    exclure_contentieux = fields.Boolean(
        string='Exclure Contentieux',
        default=True,
        help="Exclure les avis deja en contentieux"
    )
    
    # Configuration de la relance
    type_relance = fields.Selection([
        ('amiable', 'Relance Amiable'),
        ('mise_en_demeure', 'Mise en Demeure'),
        ('contentieux', 'Contentieux'),
    ], string='Type de Relance', default='amiable', required=True)
    
    mode_envoi = fields.Selection([
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('courrier', 'Courrier'),
        ('huissier', 'Huissier'),
        ('multiple', 'Multiple (Email + SMS)'),
    ], string='Mode d\'Envoi', default='email', required=True)
    
    objet = fields.Char(
        string='Objet',
        required=True,
        help="Objet de la relance"
    )
    
    message = fields.Text(
        string='Message',
        required=True,
        help="Contenu de la relance"
    )
    
    # Options avancees
    date_relance = fields.Date(
        string='Date de Relance',
        default=fields.Date.today,
        required=True
    )
    
    delai_reponse = fields.Integer(
        string='Delai de Reponse (jours)',
        default=15,
        help="Delai accorde pour la reponse"
    )
    
    frais_relance = fields.Monetary(
        string='Frais de Relance',
        currency_field='currency_id',
        help="Frais supplementaires pour la relance"
    )
    
    frais_huissier = fields.Monetary(
        string='Frais d\'Huissier',
        currency_field='currency_id',
        help="Frais d'huissier pour contentieux"
    )
    
    # Resultats
    nb_avis_eligibles = fields.Integer(
        string='Avis Eligibles',
        readonly=True,
        compute='_compute_nb_avis_eligibles'
    )
    
    nb_relances_envoyees = fields.Integer(
        string='Relances Envoyees',
        readonly=True
    )
    
    montant_total_relance = fields.Monetary(
        string='Montant Total en Relance',
        currency_field='currency_id',
        readonly=True
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id
    )
    
    # Messages
    message_resultat = fields.Text(
        string='Resultat de l\'Envoi',
        readonly=True
    )
    
    log_envoi = fields.Text(
        string='Log d\'Envoi',
        readonly=True
    )

    @api.depends('type_selection', 'avis_imposition_ids', 'jours_retard_min', 'jours_retard_max', 'montant_minimum')
    def _compute_nb_avis_eligibles(self):
        """Calcule le nombre d'avis eligibles"""
        for wizard in self:
            domain = wizard._get_avis_domain()
            wizard.nb_avis_eligibles = self.env['fiscalite.avis.imposition'].search_count(domain)

    @api.onchange('type_relance')
    def _onchange_type_relance(self):
        """Met a jour les valeurs par defaut selon le type de relance"""
        if self.type_relance == 'amiable':
            self.objet = "Relance amiable - Regularisation de votre situation fiscale"
            self.message = """Madame, Monsieur,

Nous vous informons qu'a ce jour, votre compte fiscal presente un solde debiteur.

Nous vous invitons a bien vouloir regulariser votre situation dans les meilleurs delais.

En cas de difficulte, n'hesitez pas a nous contacter.

Cordialement,
Le Service Fiscal"""
            self.mode_envoi = 'email'
            self.delai_reponse = 15
            
        elif self.type_relance == 'mise_en_demeure':
            self.objet = "Mise en demeure - Paiement des taxes municipales"
            self.message = """Madame, Monsieur,

Malgre nos precedents rappels, votre compte fiscal presente toujours un solde debiteur.

Nous vous mettons en demeure de regulariser votre situation sous 8 jours.

A defaut, nous serons contraints d'engager une procedure de recouvrement force.

Le Service Fiscal"""
            self.mode_envoi = 'courrier'
            self.delai_reponse = 8
            
        elif self.type_relance == 'contentieux':
            self.objet = "Procedure de contentieux - Recouvrement force"
            self.message = """Madame, Monsieur,

Votre dossier fiscal a ete transmis a l'huissier pour recouvrement force.

Vous disposez d'un dernier delai pour eviter les poursuites.

L'Huissier de Justice"""
            self.mode_envoi = 'huissier'
            self.delai_reponse = 3

    def _get_avis_domain(self):
        """Construit le domaine pour filtrer les avis"""
        domain = [('state', 'in', ['emis', 'impaye'])]
        
        if self.type_selection == 'avis_specifiques':
            domain.append(('id', 'in', self.avis_imposition_ids.ids))
        else:
            # Criteres automatiques
            if self.jours_retard_min:
                date_limite = fields.Date.today() - timedelta(days=self.jours_retard_min)
                domain.append(('date_echeance', '<=', date_limite))
            
            if self.jours_retard_max:
                date_limite = fields.Date.today() - timedelta(days=self.jours_retard_max)
                domain.append(('date_echeance', '>=', date_limite))
            
            if self.montant_minimum:
                domain.append(('solde_du', '>=', self.montant_minimum))
            
            if self.exclure_contentieux:
                domain.append(('state', '!=', 'contentieux'))
        
        return domain

    def action_previsualiser_avis(self):
        """Previsualise les avis qui seront concernes"""
        self.ensure_one()
        
        domain = self._get_avis_domain()
        avis = self.env['fiscalite.avis.imposition'].search(domain)
        
        return {
            'name': _('Avis Eligibles pour Relance'),
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.avis.imposition',
            'view_mode': 'tree,form',
            'domain': [('id', 'in', avis.ids)],
            'context': {'create': False, 'edit': False},
            'target': 'new',
        }

    def action_envoyer_relances(self):
        """Envoie les relances"""
        self.ensure_one()
        
        if not self.objet or not self.message:
            raise UserError(_("Veuillez saisir l'objet et le message de la relance."))
        
        # Recuperer les avis eligibles
        domain = self._get_avis_domain()
        avis_list = self.env['fiscalite.avis.imposition'].search(domain)
        
        if not avis_list:
            raise UserError(_("Aucun avis ne correspond aux criteres selectionnes."))
        
        # Envoyer les relances
        relances_creees = []
        montant_total = 0
        log_messages = []
        
        try:
            for avis in avis_list:
                # Verifier qu'il n'y a pas deja une relance recente
                relance_recente = self.env['fiscalite.relance'].search([
                    ('avis_imposition_id', '=', avis.id),
                    ('type_relance', '=', self.type_relance),
                    ('date_relance', '>=', fields.Date.today() - timedelta(days=30))
                ], limit=1)
                
                if relance_recente:
                    log_messages.append(
                        f"Relance recente existante pour {avis.name}"
                    )
                    continue
                
                # Creer la relance
                relance_vals = {
                    'contribuable_id': avis.contribuable_id.id,
                    'avis_imposition_id': avis.id,
                    'type_relance': self.type_relance,
                    'mode_envoi': self.mode_envoi,
                    'date_relance': self.date_relance,
                    'objet': self.objet,
                    'message': self.message,
                    'delai_reponse': self.delai_reponse,
                    'frais_relance': self.frais_relance,
                    'frais_huissier': self.frais_huissier,
                }
                
                relance = self.env['fiscalite.relance'].create(relance_vals)
                
                # Envoyer la relance
                try:
                    relance.action_envoyer()
                    relances_creees.append(relance)
                    montant_total += avis.solde_du
                    
                    log_messages.append(
                        f"Relance envoyee pour {avis.name} - {avis.solde_du:,.0f} FCFA"
                    )
                    
                    # Mettre a jour l'etat de l'avis si contentieux
                    if self.type_relance == 'contentieux':
                        avis.action_contentieux()
                        
                except Exception as e:
                    log_messages.append(
                        f"Erreur envoi relance {avis.name}: {str(e)}"
                    )
                    _logger.error(f"Erreur envoi relance {avis.name}: {str(e)}")
        
        except Exception as e:
            _logger.error(f"Erreur lors de l'envoi des relances: {str(e)}")
            raise UserError(_("Erreur lors de l'envoi: %s") % str(e))
        
        # Mettre a jour les resultats
        self.nb_relances_envoyees = len(relances_creees)
        self.montant_total_relance = montant_total
        self.log_envoi = '\n'.join(log_messages)
        
        self.message_resultat = _(
            "Envoi de relances termine:\n"
            "- %d relances envoyees\n"
            "- Montant total en relance: %s FCFA\n"
            "- Type: %s"
        ) % (
            self.nb_relances_envoyees, 
            f"{montant_total:,.0f}",
            dict(self._fields['type_relance'].selection)[self.type_relance]
        )
        
        # Retourner la vue des relances creees
        if relances_creees:
            return {
                'name': _('Relances Envoyees'),
                'type': 'ir.actions.act_window',
                'res_model': 'fiscalite.relance',
                'view_mode': 'tree,form',
                'domain': [('id', 'in', [r.id for r in relances_creees])],
                'context': {'create': False},
            }
        
        return {'type': 'ir.actions.act_window_close'}

    def action_generer_modele_message(self):
        """Genere un modele de message personnalise"""
        self.ensure_one()
        
        # Variables disponibles pour personnalisation
        variables = {
            'contribuable_name': '[NOM_CONTRIBUABLE]',
            'numero_fiscal': '[NUMERO_FISCAL]',
            'montant_du': '[MONTANT_DU]',
            'date_echeance': '[DATE_ECHEANCE]',
            'jours_retard': '[JOURS_RETARD]',
            'date_limite': '[DATE_LIMITE]',
        }
        
        if self.type_relance == 'amiable':
            modele = f"""Madame, Monsieur {variables['contribuable_name']},

Nous vous informons qu'a ce jour, votre compte fiscal (N° {variables['numero_fiscal']}) 
presente un solde debiteur de {variables['montant_du']} FCFA.

Cette somme correspond a des taxes municipales dont l'echeance etait fixee au {variables['date_echeance']}, 
soit un retard de {variables['jours_retard']} jours.

Nous vous invitons a bien vouloir regulariser votre situation avant le {variables['date_limite']}.

En cas de difficulte, n'hesitez pas a nous contacter au service fiscal.

Cordialement,
Le Service Fiscal Municipal"""
        
        elif self.type_relance == 'mise_en_demeure':
            modele = f"""MISE EN DEMEURE

Madame, Monsieur {variables['contribuable_name']},

Malgre nos precedents rappels, votre compte fiscal (N° {variables['numero_fiscal']}) 
presente toujours un solde debiteur de {variables['montant_du']} FCFA.

Nous vous mettons en demeure de regulariser votre situation sous {self.delai_reponse} jours, 
soit avant le {variables['date_limite']}.

A defaut de paiement dans ce delai, nous serons contraints d'engager une procedure 
de recouvrement force avec tous les frais que cela implique.

Le Service Fiscal Municipal"""
        
        else:  # contentieux
            modele = f"""PROCEDURE DE CONTENTIEUX

Madame, Monsieur {variables['contribuable_name']},

Votre dossier fiscal (N° {variables['numero_fiscal']}) d'un montant de {variables['montant_du']} FCFA 
a ete transmis a l'huissier de justice pour recouvrement force.

Vous disposez d'un dernier delai de {self.delai_reponse} jours pour eviter les poursuites 
et les frais supplementaires.

Contact: [COORDONNEES_HUISSIER]

L'Huissier de Justice"""
        
        self.message = modele

    def action_fermer(self):
        """Ferme l'assistant"""
        return {'type': 'ir.actions.act_window_close'}