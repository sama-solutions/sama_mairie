# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class WizardCreationActe(models.TransientModel):
    """Wizard de création guidée d'actes d'état civil"""
    _name = 'wizard.creation.acte'
    _description = 'Assistant de création d\'acte d\'état civil'

    # Étape du wizard
    step = fields.Selection([
        ('type', 'Type d\'acte'),
        ('registre', 'Sélection du registre'),
        ('personne', 'Personne principale'),
        ('details', 'Détails de l\'acte'),
        ('validation', 'Validation'),
        ('termine', 'Terminé')
    ], string='Étape', default='type', required=True)

    # Type d'acte
    type_acte = fields.Selection([
        ('naissance', 'Naissance'),
        ('mariage', 'Mariage'),
        ('deces', 'Décès')
    ], string='Type d\'acte', required=True)

    # Registre
    registre_id = fields.Many2one('etat_civil.registre', string='Registre')
    registres_disponibles = fields.Many2many('etat_civil.registre', string='Registres disponibles')

    # Personne principale
    personne_principale_id = fields.Many2one('res.partner', string='Personne principale')
    creer_nouvelle_personne = fields.Boolean(string='Créer une nouvelle personne')
    nom_personne = fields.Char(string='Nom')
    prenoms_personne = fields.Char(string='Prénoms')
    date_naissance_personne = fields.Date(string='Date de naissance')
    lieu_naissance_personne = fields.Char(string='Lieu de naissance')

    # Déclarant
    declarant_id = fields.Many2one('res.partner', string='Déclarant', required=True)
    qualite_declarant = fields.Selection([
        ('pere', 'Père'),
        ('mere', 'Mère'),
        ('epoux', 'Époux'),
        ('epouse', 'Épouse'),
        ('enfant', 'Enfant'),
        ('parent', 'Parent'),
        ('medecin', 'Médecin'),
        ('autorite', 'Autorité compétente'),
        ('autre', 'Autre')
    ], string='Qualité du déclarant')

    # Détails de l'acte
    date_acte = fields.Date(string='Date de l\'acte', required=True, default=fields.Date.today)
    lieu_acte = fields.Char(string='Lieu de l\'acte', required=True)
    date_declaration = fields.Date(string='Date de déclaration', default=fields.Date.today)

    # Spécifique naissance
    sexe_enfant = fields.Selection([('M', 'Masculin'), ('F', 'Féminin')], string='Sexe de l\'enfant')
    pere_id = fields.Many2one('res.partner', string='Père')
    mere_id = fields.Many2one('res.partner', string='Mère')
    poids_naissance = fields.Float(string='Poids (kg)')
    taille_naissance = fields.Float(string='Taille (cm)')

    # Spécifique mariage
    epoux_id = fields.Many2one('res.partner', string='Époux')
    epouse_id = fields.Many2one('res.partner', string='Épouse')
    regime_matrimonial = fields.Selection([
        ('communaute', 'Communauté de biens'),
        ('separation', 'Séparation de biens'),
        ('participation', 'Participation aux acquêts')
    ], string='Régime matrimonial')

    # Spécifique décès
    defunt_id = fields.Many2one('res.partner', string='Défunt')
    cause_deces = fields.Text(string='Cause du décès')
    lieu_sepulture = fields.Char(string='Lieu de sépulture')

    # Résultat
    acte_cree_id = fields.Many2one('etat_civil.acte', string='Acte créé', readonly=True)
    message_resultat = fields.Text(string='Message', readonly=True)

    @api.onchange('type_acte')
    def _onchange_type_acte(self):
        """Filtrer les registres selon le type d'acte"""
        if self.type_acte:
            registres = self.env['etat_civil.registre'].search([
                ('type_acte', '=', self.type_acte),
                ('state', '=', 'ouvert'),
                ('annee', '=', datetime.now().year)
            ])
            self.registres_disponibles = registres
            if len(registres) == 1:
                self.registre_id = registres[0]

    @api.onchange('date_acte')
    def _onchange_date_acte(self):
        """Valider la date de l'acte"""
        if self.date_acte and self.date_acte > fields.Date.today():
            raise ValidationError(_("La date de l'acte ne peut pas être dans le futur."))

    def action_suivant(self):
        """Passer à l'étape suivante"""
        if self.step == 'type':
            if not self.type_acte:
                raise UserError(_("Veuillez sélectionner un type d'acte."))
            self.step = 'registre'
            
        elif self.step == 'registre':
            if not self.registre_id:
                raise UserError(_("Veuillez sélectionner un registre."))
            self.step = 'personne'
            
        elif self.step == 'personne':
            if not self.personne_principale_id and not self.creer_nouvelle_personne:
                raise UserError(_("Veuillez sélectionner une personne ou cocher 'Créer une nouvelle personne'."))
            if self.creer_nouvelle_personne and not (self.nom_personne and self.prenoms_personne):
                raise UserError(_("Veuillez renseigner le nom et les prénoms."))
            self.step = 'details'
            
        elif self.step == 'details':
            self._valider_details()
            self.step = 'validation'
            
        elif self.step == 'validation':
            self._creer_acte()
            self.step = 'termine'

        return self._recharger_wizard()

    def action_precedent(self):
        """Revenir à l'étape précédente"""
        if self.step == 'registre':
            self.step = 'type'
        elif self.step == 'personne':
            self.step = 'registre'
        elif self.step == 'details':
            self.step = 'personne'
        elif self.step == 'validation':
            self.step = 'details'

        return self._recharger_wizard()

    def _valider_details(self):
        """Valider les détails selon le type d'acte"""
        if not self.date_acte or not self.lieu_acte:
            raise UserError(_("Veuillez renseigner la date et le lieu de l'acte."))

        if self.type_acte == 'naissance':
            if not self.sexe_enfant:
                raise UserError(_("Veuillez renseigner le sexe de l'enfant."))
            if not self.mere_id:
                raise UserError(_("La mère est obligatoire pour un acte de naissance."))
                
        elif self.type_acte == 'mariage':
            if not self.epoux_id or not self.epouse_id:
                raise UserError(_("L'époux et l'épouse sont obligatoires."))
            if not self.regime_matrimonial:
                raise UserError(_("Veuillez sélectionner un régime matrimonial."))
                
        elif self.type_acte == 'deces':
            if not self.defunt_id:
                raise UserError(_("Veuillez renseigner le défunt."))

    def _creer_acte(self):
        """Créer l'acte d'état civil"""
        try:
            # Créer la personne principale si nécessaire
            if self.creer_nouvelle_personne:
                personne = self.env['res.partner'].create({
                    'name': f"{self.prenoms_personne} {self.nom_personne}",
                    'is_company': False,
                    'birthdate': self.date_naissance_personne,
                    'birthplace': self.lieu_naissance_personne
                })
                self.personne_principale_id = personne

            # Créer l'acte principal
            acte_vals = {
                'type_acte': self.type_acte,
                'personne_principale_id': self.personne_principale_id.id,
                'declarant_id': self.declarant_id.id,
                'date_acte': self.date_acte,
                'lieu_acte': self.lieu_acte,
                'date_declaration': self.date_declaration,
                'registre_id': self.registre_id.id,
                'officier_id': self.env.user.id
            }

            acte = self.env['etat_civil.acte'].create(acte_vals)
            self.acte_cree_id = acte

            # Créer les détails spécifiques
            if self.type_acte == 'naissance':
                self._creer_details_naissance(acte)
            elif self.type_acte == 'mariage':
                self._creer_details_mariage(acte)
            elif self.type_acte == 'deces':
                self._creer_details_deces(acte)

            self.message_resultat = f"L'acte {acte.name} a été créé avec succès."
            
        except Exception as e:
            _logger.error(f"Erreur lors de la création de l'acte: {e}")
            raise UserError(f"Erreur lors de la création de l'acte: {e}")

    def _creer_details_naissance(self, acte):
        """Créer les détails de naissance"""
        naissance_vals = {
            'acte_id': acte.id,
            'nom_enfant': self.nom_personne or self.personne_principale_id.name.split()[-1],
            'prenoms_enfant': self.prenoms_personne or ' '.join(self.personne_principale_id.name.split()[:-1]),
            'sexe': self.sexe_enfant,
            'date_naissance': self.date_acte,
            'lieu_naissance': self.lieu_acte,
            'pere_id': self.pere_id.id if self.pere_id else False,
            'mere_id': self.mere_id.id,
            'declarant_id': self.declarant_id.id,
            'qualite_declarant': self.qualite_declarant,
            'poids_naissance': self.poids_naissance,
            'taille_naissance': self.taille_naissance
        }
        self.env['etat_civil.naissance'].create(naissance_vals)

    def _creer_details_mariage(self, acte):
        """Créer les détails de mariage"""
        mariage_vals = {
            'acte_id': acte.id,
            'epoux_id': self.epoux_id.id,
            'epouse_id': self.epouse_id.id,
            'date_mariage': self.date_acte,
            'lieu_mariage': self.lieu_acte,
            'regime_matrimonial': self.regime_matrimonial
        }
        self.env['etat_civil.mariage'].create(mariage_vals)

    def _creer_details_deces(self, acte):
        """Créer les détails de décès"""
        deces_vals = {
            'acte_id': acte.id,
            'defunt_id': self.defunt_id.id,
            'date_deces': self.date_acte,
            'lieu_deces': self.lieu_acte,
            'declarant_id': self.declarant_id.id,
            'qualite_declarant': self.qualite_declarant,
            'cause_deces': self.cause_deces,
            'lieu_sepulture': self.lieu_sepulture
        }
        self.env['etat_civil.deces'].create(deces_vals)

    def _recharger_wizard(self):
        """Recharger le wizard"""
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'wizard.creation.acte',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
            'context': self.env.context
        }

    def action_voir_acte(self):
        """Voir l'acte créé"""
        if not self.acte_cree_id:
            raise UserError(_("Aucun acte n'a été créé."))

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'etat_civil.acte',
            'res_id': self.acte_cree_id.id,
            'view_mode': 'form',
            'target': 'current'
        }

    def action_nouveau_acte(self):
        """Créer un nouvel acte"""
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'wizard.creation.acte',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_step': 'type'}
        }