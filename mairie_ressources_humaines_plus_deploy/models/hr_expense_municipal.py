# -*- coding: utf-8 -*-

from datetime import datetime, timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError

class HrExpenseInheritMunicipal(models.Model):
    """Extension des notes de frais pour les spécificités municipales"""
    
    _inherit = 'hr.expense'
    
    # Spécificités municipales
    is_expense_municipal = fields.Boolean(
        string='Note de Frais Municipale',
        default=True,
        help="Indique si c'est une note de frais municipale"
    )
    
    type_mission = fields.Selection([
        ('service', 'Mission de Service'),
        ('formation', 'Mission de Formation'),
        ('representation', 'Frais de Représentation'),
        ('deplacement', 'Déplacement Professionnel'),
        ('materiel', 'Achat de Matériel'),
        ('maintenance', 'Maintenance et Réparation'),
        ('communication', 'Communication et Publicité'),
        ('autre', 'Autre'),
    ], string='Type de Mission', tracking=True)
    
    numero_ordre_mission = fields.Char(
        string='Numéro Ordre de Mission',
        help="Référence de l'ordre de mission"
    )
    
    date_ordre_mission = fields.Date(
        string='Date Ordre de Mission'
    )
    
    autorite_approbation = fields.Selection([
        ('chef_service', 'Chef de Service'),
        ('directeur', 'Directeur'),
        ('secretaire_general', 'Secrétaire Général'),
        ('maire', 'Maire'),
    ], string='Autorité d\'Approbation', required=True, default='chef_service')
    
    lieu_mission = fields.Char(
        string='Lieu de Mission',
        help="Lieu où s'est déroulée la mission"
    )
    
    objet_mission = fields.Text(
        string='Objet de la Mission',
        required=True,
        help="Description détaillée de l'objet de la mission"
    )
    
    # Spécificités comptables municipales
    imputation_budgetaire = fields.Char(
        string='Imputation Budgétaire',
        help="Code d'imputation budgétaire municipal"
    )
    
    exercice_budgetaire = fields.Integer(
        string='Exercice Budgétaire',
        default=lambda self: datetime.now().year,
        required=True
    )
    
    chapitre_budgetaire = fields.Selection([
        ('011', '011 - Charges à caractère général'),
        ('012', '012 - Charges de personnel'),
        ('014', '014 - Atténuations de produits'),
        ('65', '65 - Autres charges de gestion courante'),
        ('66', '66 - Charges financières'),
        ('67', '67 - Charges exceptionnelles'),
    ], string='Chapitre Budgétaire', required=True, default='011')
    
    article_budgetaire = fields.Char(
        string='Article Budgétaire',
        help="Article budgétaire détaillé"
    )
    
    # Contrôles et validations
    plafond_autorise = fields.Float(
        string='Plafond Autorisé',
        compute='_compute_plafond_autorise',
        help="Plafond autorisé selon le type de mission et le grade"
    )
    
    depasse_plafond = fields.Boolean(
        string='Dépasse le Plafond',
        compute='_compute_depasse_plafond',
        help="Indique si la note dépasse le plafond autorisé"
    )
    
    justification_depassement = fields.Text(
        string='Justification Dépassement',
        help="Justification en cas de dépassement du plafond"
    )
    
    # Pièces justificatives spécifiques
    facture_originale = fields.Boolean(
        string='Facture Originale Fournie',
        default=False
    )
    
    recu_paiement = fields.Boolean(
        string='Reçu de Paiement Fourni',
        default=False
    )
    
    rapport_mission = fields.Boolean(
        string='Rapport de Mission Fourni',
        default=False,
        help="Obligatoire pour les missions de service"
    )
    
    pieces_complementaires = fields.Text(
        string='Pièces Complémentaires',
        help="Liste des autres pièces justificatives fournies"
    )
    
    # Workflow municipal
    state_municipal = fields.Selection([
        ('draft', 'Brouillon'),
        ('soumis', 'Soumis'),
        ('verifie_comptable', 'Vérifié Comptable'),
        ('approuve_hierarchie', 'Approuvé Hiérarchie'),
        ('valide_ordonnateur', 'Validé Ordonnateur'),
        ('paye', 'Payé'),
        ('rejete', 'Rejeté'),
    ], string='État Municipal', default='draft', tracking=True)
    
    date_verification_comptable = fields.Date(
        string='Date Vérification Comptable',
        readonly=True
    )
    
    verificateur_comptable_id = fields.Many2one(
        'hr.employee',
        string='Vérificateur Comptable',
        readonly=True
    )
    
    date_approbation_hierarchie = fields.Date(
        string='Date Approbation Hiérarchie',
        readonly=True
    )
    
    approbateur_hierarchie_id = fields.Many2one(
        'hr.employee',
        string='Approbateur Hiérarchie',
        readonly=True
    )
    
    date_validation_ordonnateur = fields.Date(
        string='Date Validation Ordonnateur',
        readonly=True
    )
    
    ordonnateur_id = fields.Many2one(
        'hr.employee',
        string='Ordonnateur',
        readonly=True
    )
    
    # Champs calculés
    duree_traitement = fields.Integer(
        string='Durée de Traitement (jours)',
        compute='_compute_duree_traitement',
        help="Nombre de jours entre soumission et validation"
    )
    
    en_retard_traitement = fields.Boolean(
        string='Traitement en Retard',
        compute='_compute_en_retard_traitement',
        help="Indique si le traitement dépasse les délais réglementaires"
    )
    
    @api.depends('employee_id.categorie_fp', 'type_mission')
    def _compute_plafond_autorise(self):
        """Calcule le plafond autorisé selon le grade et le type de mission"""
        for record in self:
            if not record.employee_id or not record.type_mission:
                record.plafond_autorise = 0
                continue
            
            # Plafonds selon catégorie FP et type de mission (en FCFA)
            plafonds = {
                'a': {
                    'service': 50000,
                    'formation': 100000,
                    'representation': 75000,
                    'deplacement': 80000,
                    'materiel': 25000,
                    'maintenance': 30000,
                    'communication': 40000,
                    'autre': 20000,
                },
                'b': {
                    'service': 35000,
                    'formation': 75000,
                    'representation': 50000,
                    'deplacement': 60000,
                    'materiel': 20000,
                    'maintenance': 25000,
                    'communication': 30000,
                    'autre': 15000,
                },
                'c': {
                    'service': 25000,
                    'formation': 50000,
                    'representation': 30000,
                    'deplacement': 40000,
                    'materiel': 15000,
                    'maintenance': 20000,
                    'communication': 20000,
                    'autre': 10000,
                }
            }
            
            categorie = record.employee_id.categorie_fp or 'c'
            record.plafond_autorise = plafonds.get(categorie, {}).get(record.type_mission, 0)
    
    @api.depends('total_amount', 'plafond_autorise')
    def _compute_depasse_plafond(self):
        """Vérifie si la note dépasse le plafond"""
        for record in self:
            record.depasse_plafond = record.total_amount > record.plafond_autorise if record.plafond_autorise else False
    
    @api.depends('date', 'date_validation_ordonnateur')
    def _compute_duree_traitement(self):
        """Calcule la durée de traitement"""
        for record in self:
            if record.date and record.date_validation_ordonnateur:
                delta = record.date_validation_ordonnateur - record.date
                record.duree_traitement = delta.days
            else:
                record.duree_traitement = 0
    
    @api.depends('duree_traitement', 'type_mission')
    def _compute_en_retard_traitement(self):
        """Détermine si le traitement est en retard"""
        for record in self:
            # Délais réglementaires selon le type de mission
            delais_max = {
                'service': 15,
                'formation': 20,
                'representation': 10,
                'deplacement': 15,
                'materiel': 30,
                'maintenance': 20,
                'communication': 25,
                'autre': 15,
            }
            
            delai_max = delais_max.get(record.type_mission, 15)
            record.en_retard_traitement = record.duree_traitement > delai_max
    
    # Actions workflow
    def action_soumettre_municipal(self):
        """Soumettre la note de frais"""
        for record in self:
            if record.state_municipal != 'draft':
                raise UserError(_("Seules les notes en brouillon peuvent être soumises."))
            
            # Vérifications obligatoires
            record._check_pieces_justificatives()
            
            record.state_municipal = 'soumis'
            record.message_post(body=_("Note de frais soumise"))
    
    def action_verifier_comptable(self):
        """Vérification comptable"""
        for record in self:
            if record.state_municipal != 'soumis':
                raise UserError(_("Seules les notes soumises peuvent être vérifiées."))
            
            record.write({
                'state_municipal': 'verifie_comptable',
                'date_verification_comptable': fields.Date.today(),
                'verificateur_comptable_id': self.env.user.employee_id.id,
            })
            record.message_post(body=_("Note vérifiée par la comptabilité"))
    
    def action_approuver_hierarchie(self):
        """Approbation hiérarchique"""
        for record in self:
            if record.state_municipal != 'verifie_comptable':
                raise UserError(_("La note doit être vérifiée par la comptabilité d'abord."))
            
            # Vérifier dépassement de plafond
            if record.depasse_plafond and not record.justification_depassement:
                raise UserError(_("Une justification est requise pour le dépassement de plafond."))
            
            record.write({
                'state_municipal': 'approuve_hierarchie',
                'date_approbation_hierarchie': fields.Date.today(),
                'approbateur_hierarchie_id': self.env.user.employee_id.id,
            })
            record.message_post(body=_("Note approuvée par la hiérarchie"))
    
    def action_valider_ordonnateur(self):
        """Validation par l'ordonnateur"""
        for record in self:
            if record.state_municipal != 'approuve_hierarchie':
                raise UserError(_("La note doit être approuvée par la hiérarchie d'abord."))
            
            record.write({
                'state_municipal': 'valide_ordonnateur',
                'date_validation_ordonnateur': fields.Date.today(),
                'ordonnateur_id': self.env.user.employee_id.id,
            })
            record.message_post(body=_("Note validée par l'ordonnateur"))
    
    def action_marquer_paye(self):
        """Marquer comme payé"""
        for record in self:
            if record.state_municipal != 'valide_ordonnateur':
                raise UserError(_("La note doit être validée par l'ordonnateur d'abord."))
            
            record.state_municipal = 'paye'
            record.message_post(body=_("Note de frais payée"))
    
    def action_rejeter_municipal(self):
        """Rejeter la note de frais"""
        for record in self:
            if record.state_municipal in ['paye']:
                raise UserError(_("Une note payée ne peut pas être rejetée."))
            
            return {
                'type': 'ir.actions.act_window',
                'name': _('Motif de Rejet'),
                'res_model': 'hr.expense.reject.wizard',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_expense_id': record.id}
            }
    
    def _check_pieces_justificatives(self):
        """Vérifie les pièces justificatives obligatoires"""
        self.ensure_one()
        
        if self.type_mission == 'service' and not self.rapport_mission:
            raise ValidationError(_("Un rapport de mission est obligatoire pour les missions de service."))
        
        if self.total_amount > 10000 and not self.facture_originale:
            raise ValidationError(_("La facture originale est obligatoire pour les montants > 10 000 FCFA."))
        
        if not self.objet_mission:
            raise ValidationError(_("L'objet de la mission doit être précisé."))
    
    @api.constrains('exercice_budgetaire')
    def _check_exercice_budgetaire(self):
        """Vérifie l'exercice budgétaire"""
        for record in self:
            current_year = datetime.now().year
            if record.exercice_budgetaire < current_year - 1 or record.exercice_budgetaire > current_year + 1:
                raise ValidationError(_(
                    "L'exercice budgétaire doit être compris entre %s et %s."
                ) % (current_year - 1, current_year + 1))
    
    @api.constrains('total_amount', 'plafond_autorise', 'justification_depassement')
    def _check_depassement_plafond(self):
        """Vérifie la justification en cas de dépassement"""
        for record in self:
            if record.depasse_plafond and record.state_municipal not in ['draft', 'soumis']:
                if not record.justification_depassement:
                    raise ValidationError(_(
                        "Une justification est obligatoire pour valider un dépassement de plafond."
                    ))
    
    @api.model
    def get_expenses_en_retard(self):
        """Retourne les notes de frais en retard de traitement"""
        return self.search([('en_retard_traitement', '=', True)])
    
    @api.model
    def get_statistiques_expenses(self, date_debut=None, date_fin=None):
        """Retourne les statistiques de notes de frais"""
        domain = [('is_expense_municipal', '=', True)]
        if date_debut:
            domain.append(('date', '>=', date_debut))
        if date_fin:
            domain.append(('date', '<=', date_fin))
        
        expenses = self.search(domain)
        
        if expenses:
            return {
                'total_expenses': len(expenses),
                'montant_total': sum(expenses.mapped('total_amount')),
                'montant_moyen': sum(expenses.mapped('total_amount')) / len(expenses),
                'duree_traitement_moyenne': sum(expenses.mapped('duree_traitement')) / len(expenses),
                'taux_depassement_plafond': len(expenses.filtered('depasse_plafond')) / len(expenses) * 100,
                'repartition_types': {
                    type_mission: len(expenses.filtered(lambda e: e.type_mission == type_mission))
                    for type_mission in ['service', 'formation', 'representation', 'deplacement', 'materiel', 'maintenance', 'communication', 'autre']
                }
            }
        else:
            return {
                'total_expenses': 0,
                'montant_total': 0,
                'montant_moyen': 0,
                'duree_traitement_moyenne': 0,
                'taux_depassement_plafond': 0,
                'repartition_types': {}
            }


class HrExpenseSheet(models.Model):
    """Extension des feuilles de notes de frais"""
    
    _inherit = 'hr.expense.sheet'
    
    # Spécificités municipales
    is_sheet_municipal = fields.Boolean(
        string='Feuille Municipale',
        compute='_compute_is_sheet_municipal',
        store=True
    )
    
    total_plafonds_depasses = fields.Integer(
        string='Notes Dépassant Plafond',
        compute='_compute_plafonds_depasses'
    )
    
    montant_total_depassement = fields.Float(
        string='Montant Total Dépassement',
        compute='_compute_plafonds_depasses'
    )
    
    @api.depends('expense_line_ids.is_expense_municipal')
    def _compute_is_sheet_municipal(self):
        """Détermine si c'est une feuille municipale"""
        for record in self:
            record.is_sheet_municipal = any(record.expense_line_ids.mapped('is_expense_municipal'))
    
    @api.depends('expense_line_ids.depasse_plafond', 'expense_line_ids.total_amount', 'expense_line_ids.plafond_autorise')
    def _compute_plafonds_depasses(self):
        """Calcule les dépassements de plafond"""
        for record in self:
            expenses_depassees = record.expense_line_ids.filtered('depasse_plafond')
            record.total_plafonds_depasses = len(expenses_depassees)
            
            montant_depassement = 0
            for expense in expenses_depassees:
                montant_depassement += expense.total_amount - expense.plafond_autorise
            record.montant_total_depassement = montant_depassement