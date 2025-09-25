# -*- coding: utf-8 -*-

from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError

class HrContractInheritMunicipal(models.Model):
    """Extension des contrats pour la fonction publique municipale"""
    
    _inherit = 'hr.contract'
    
    # Spécificités fonction publique
    is_contract_fp = fields.Boolean(
        string='Contrat Fonction Publique',
        default=True,
        help="Indique si c'est un contrat de fonction publique"
    )
    
    type_contrat_fp = fields.Selection([
        ('titulaire', 'Fonctionnaire Titulaire'),
        ('stagiaire', 'Fonctionnaire Stagiaire'),
        ('contractuel', 'Agent Contractuel'),
        ('vacataire', 'Vacataire'),
        ('consultant', 'Consultant'),
        ('detache', 'Fonctionnaire Détaché'),
        ('mise_disposition', 'Mise à Disposition'),
    ], string='Type Contrat FP', required=True, default='contractuel', tracking=True)
    
    statut_fp = fields.Selection([
        ('actif', 'En Activité'),
        ('stage', 'En Stage'),
        ('detachement', 'En Détachement'),
        ('disponibilite', 'En Disponibilité'),
        ('conge_longue_duree', 'Congé Longue Durée'),
        ('suspension', 'Suspendu'),
        ('retraite', 'Retraité'),
    ], string='Statut FP', default='actif', tracking=True)
    
    # Références administratives
    numero_acte_nomination = fields.Char(
        string='Numéro Acte de Nomination',
        required=True,
        tracking=True,
        help="Référence de l'acte administratif de nomination"
    )
    
    date_acte_nomination = fields.Date(
        string='Date Acte de Nomination',
        required=True,
        tracking=True
    )
    
    autorite_nomination = fields.Selection([
        ('maire', 'Maire'),
        ('prefet', 'Préfet'),
        ('gouverneur', 'Gouverneur'),
        ('ministre', 'Ministre'),
        ('president', 'Président de la République'),
    ], string='Autorité de Nomination', required=True, default='maire')
    
    numero_decision_affectation = fields.Char(
        string='Numéro Décision d\'Affectation',
        tracking=True
    )
    
    date_decision_affectation = fields.Date(
        string='Date Décision d\'Affectation',
        tracking=True
    )
    
    # Période d'essai et stage
    duree_stage_mois = fields.Integer(
        string='Durée de Stage (mois)',
        default=12,
        help="Durée du stage pour les fonctionnaires stagiaires"
    )
    
    date_fin_stage = fields.Date(
        string='Date Fin de Stage',
        compute='_compute_date_fin_stage',
        store=True,
        help="Date de fin de la période de stage"
    )
    
    stage_termine = fields.Boolean(
        string='Stage Terminé',
        compute='_compute_stage_termine',
        help="Indique si la période de stage est terminée"
    )
    
    evaluation_stage_ids = fields.One2many(
        'hr.evaluation.stage',
        'contract_id',
        string='Évaluations de Stage'
    )
    
    # Rémunération fonction publique
    indice_remuneration = fields.Integer(
        string='Indice de Rémunération',
        related='employee_id.indice_fp',
        readonly=True,
        help="Indice de rémunération selon la grille FP"
    )
    
    salaire_base_fp = fields.Float(
        string='Salaire de Base FP',
        compute='_compute_salaire_base_fp',
        store=True,
        help="Salaire de base calculé selon l'indice FP"
    )
    
    indemnite_logement = fields.Float(
        string='Indemnité de Logement',
        default=0,
        help="Indemnité de logement selon le grade"
    )
    
    indemnite_transport = fields.Float(
        string='Indemnité de Transport',
        default=0,
        help="Indemnité de transport"
    )
    
    indemnite_fonction = fields.Float(
        string='Indemnité de Fonction',
        default=0,
        help="Indemnité liée à la fonction occupée"
    )
    
    indemnite_responsabilite = fields.Float(
        string='Indemnité de Responsabilité',
        default=0,
        help="Indemnité pour les postes de responsabilité"
    )
    
    autres_indemnites = fields.Float(
        string='Autres Indemnités',
        default=0,
        help="Autres indemnités diverses"
    )
    
    salaire_brut_total = fields.Float(
        string='Salaire Brut Total',
        compute='_compute_salaire_brut_total',
        store=True,
        help="Salaire brut total incluant toutes les indemnités"
    )
    
    # Cotisations et retenues
    cotisation_retraite = fields.Float(
        string='Cotisation Retraite',
        compute='_compute_cotisations',
        store=True,
        help="Cotisation retraite (6% du salaire de base)"
    )
    
    cotisation_securite_sociale = fields.Float(
        string='Cotisation Sécurité Sociale',
        compute='_compute_cotisations',
        store=True,
        help="Cotisation sécurité sociale"
    )
    
    impot_sur_salaire = fields.Float(
        string='Impôt sur Salaire',
        compute='_compute_impot_salaire',
        store=True,
        help="Impôt sur salaire selon barème progressif"
    )
    
    autres_retenues = fields.Float(
        string='Autres Retenues',
        default=0,
        help="Autres retenues (mutuelle, syndicat, etc.)"
    )
    
    salaire_net = fields.Float(
        string='Salaire Net',
        compute='_compute_salaire_net',
        store=True,
        help="Salaire net après déduction des cotisations et impôts"
    )
    
    # Congés et droits
    conges_annuels_acquis = fields.Float(
        string='Congés Annuels Acquis',
        default=30,
        help="Nombre de jours de congés annuels acquis"
    )
    
    conges_maladie_acquis = fields.Float(
        string='Congés Maladie Acquis',
        default=180,
        help="Nombre de jours de congés maladie acquis"
    )
    
    droit_formation = fields.Boolean(
        string='Droit à la Formation',
        default=True,
        help="Droit à la formation continue"
    )
    
    # Avancements et promotions
    date_dernier_avancement = fields.Date(
        string='Date Dernier Avancement',
        help="Date du dernier avancement d'échelon"
    )
    
    date_prochain_avancement = fields.Date(
        string='Date Prochain Avancement',
        compute='_compute_date_prochain_avancement',
        store=True,
        help="Date prévisionnelle du prochain avancement"
    )
    
    eligible_avancement = fields.Boolean(
        string='Éligible Avancement',
        compute='_compute_eligible_avancement',
        help="Indique si l'agent est éligible à un avancement"
    )
    
    # Fin de contrat et retraite
    age_retraite = fields.Integer(
        string='Âge de Retraite',
        default=60,
        help="Âge légal de départ à la retraite"
    )
    
    date_retraite_prevue = fields.Date(
        string='Date Retraite Prévue',
        compute='_compute_date_retraite_prevue',
        store=True,
        help="Date prévisionnelle de départ à la retraite"
    )
    
    proche_retraite = fields.Boolean(
        string='Proche de la Retraite',
        compute='_compute_proche_retraite',
        help="Indique si l'agent est proche de la retraite (< 2 ans)"
    )
    
    # Historique et suivi
    historique_contrats_ids = fields.One2many(
        'hr.contract.historique',
        'contract_id',
        string='Historique des Contrats'
    )
    
    # Champs calculés
    anciennete_contrat = fields.Integer(
        string='Ancienneté Contrat (années)',
        compute='_compute_anciennete_contrat',
        help="Ancienneté dans le contrat actuel"
    )
    
    duree_restante_contrat = fields.Integer(
        string='Durée Restante (jours)',
        compute='_compute_duree_restante_contrat',
        help="Nombre de jours restants avant fin de contrat"
    )
    
    @api.depends('date_start', 'duree_stage_mois', 'type_contrat_fp')
    def _compute_date_fin_stage(self):
        """Calcule la date de fin de stage"""
        for record in self:
            if record.type_contrat_fp == 'stagiaire' and record.date_start:
                record.date_fin_stage = record.date_start + relativedelta(months=record.duree_stage_mois)
            else:
                record.date_fin_stage = False
    
    @api.depends('date_fin_stage')
    def _compute_stage_termine(self):
        """Détermine si le stage est terminé"""
        for record in self:
            if record.date_fin_stage:
                record.stage_termine = fields.Date.today() > record.date_fin_stage
            else:
                record.stage_termine = False
    
    @api.depends('indice_remuneration')
    def _compute_salaire_base_fp(self):
        """Calcule le salaire de base selon l'indice FP"""
        for record in self:
            if record.indice_remuneration:
                # Valeur du point d'indice (à ajuster selon la réglementation)
                valeur_point_indice = 500  # FCFA par point d'indice
                record.salaire_base_fp = record.indice_remuneration * valeur_point_indice
            else:
                record.salaire_base_fp = 0
    
    @api.depends('salaire_base_fp', 'indemnite_logement', 'indemnite_transport', 
                 'indemnite_fonction', 'indemnite_responsabilite', 'autres_indemnites')
    def _compute_salaire_brut_total(self):
        """Calcule le salaire brut total"""
        for record in self:
            record.salaire_brut_total = (
                record.salaire_base_fp +
                record.indemnite_logement +
                record.indemnite_transport +
                record.indemnite_fonction +
                record.indemnite_responsabilite +
                record.autres_indemnites
            )
    
    @api.depends('salaire_base_fp')
    def _compute_cotisations(self):
        """Calcule les cotisations obligatoires"""
        for record in self:
            # Cotisation retraite : 6% du salaire de base
            record.cotisation_retraite = record.salaire_base_fp * 0.06
            
            # Cotisation sécurité sociale : 1% du salaire de base
            record.cotisation_securite_sociale = record.salaire_base_fp * 0.01
    
    @api.depends('salaire_brut_total')
    def _compute_impot_salaire(self):
        """Calcule l'impôt sur salaire selon le barème progressif"""
        for record in self:
            salaire_imposable = record.salaire_brut_total
            
            # Barème progressif simplifié (à ajuster selon la réglementation)
            if salaire_imposable <= 50000:
                record.impot_sur_salaire = 0
            elif salaire_imposable <= 100000:
                record.impot_sur_salaire = (salaire_imposable - 50000) * 0.05
            elif salaire_imposable <= 200000:
                record.impot_sur_salaire = 2500 + (salaire_imposable - 100000) * 0.10
            elif salaire_imposable <= 500000:
                record.impot_sur_salaire = 12500 + (salaire_imposable - 200000) * 0.15
            else:
                record.impot_sur_salaire = 57500 + (salaire_imposable - 500000) * 0.20
    
    @api.depends('salaire_brut_total', 'cotisation_retraite', 'cotisation_securite_sociale', 
                 'impot_sur_salaire', 'autres_retenues')
    def _compute_salaire_net(self):
        """Calcule le salaire net"""
        for record in self:
            record.salaire_net = (
                record.salaire_brut_total -
                record.cotisation_retraite -
                record.cotisation_securite_sociale -
                record.impot_sur_salaire -
                record.autres_retenues
            )
    
    @api.depends('date_dernier_avancement', 'employee_id.categorie_fp')
    def _compute_date_prochain_avancement(self):
        """Calcule la date du prochain avancement possible"""
        for record in self:
            if record.date_dernier_avancement and record.employee_id.categorie_fp:
                # Durée entre avancements selon la catégorie
                durees_avancement = {
                    'a': 24,  # 2 ans
                    'b': 30,  # 2.5 ans
                    'c': 36,  # 3 ans
                }
                
                duree_mois = durees_avancement.get(record.employee_id.categorie_fp, 30)
                record.date_prochain_avancement = record.date_dernier_avancement + relativedelta(months=duree_mois)
            else:
                record.date_prochain_avancement = False
    
    @api.depends('date_prochain_avancement')
    def _compute_eligible_avancement(self):
        """Détermine si l'agent est éligible à un avancement"""
        for record in self:
            if record.date_prochain_avancement:
                record.eligible_avancement = fields.Date.today() >= record.date_prochain_avancement
            else:
                record.eligible_avancement = False
    
    @api.depends('employee_id.birthday', 'age_retraite')
    def _compute_date_retraite_prevue(self):
        """Calcule la date de retraite prévue"""
        for record in self:
            if record.employee_id.birthday:
                record.date_retraite_prevue = record.employee_id.birthday + relativedelta(years=record.age_retraite)
            else:
                record.date_retraite_prevue = False
    
    @api.depends('date_retraite_prevue')
    def _compute_proche_retraite(self):
        """Détermine si l'agent est proche de la retraite"""
        for record in self:
            if record.date_retraite_prevue:
                delta = record.date_retraite_prevue - fields.Date.today()
                record.proche_retraite = delta.days <= 730  # 2 ans
            else:
                record.proche_retraite = False
    
    @api.depends('date_start')
    def _compute_anciennete_contrat(self):
        """Calcule l'ancienneté dans le contrat"""
        for record in self:
            if record.date_start:
                delta = fields.Date.today() - record.date_start
                record.anciennete_contrat = delta.days // 365
            else:
                record.anciennete_contrat = 0
    
    @api.depends('date_end')
    def _compute_duree_restante_contrat(self):
        """Calcule la durée restante du contrat"""
        for record in self:
            if record.date_end:
                delta = record.date_end - fields.Date.today()
                record.duree_restante_contrat = max(0, delta.days)
            else:
                record.duree_restante_contrat = 0
    
    # Actions métier
    def action_titulariser(self):
        """Titulariser un fonctionnaire stagiaire"""
        self.ensure_one()
        
        if self.type_contrat_fp != 'stagiaire':
            raise UserError(_("Seuls les fonctionnaires stagiaires peuvent être titularisés."))
        
        if not self.stage_termine:
            raise UserError(_("La période de stage doit être terminée pour procéder à la titularisation."))
        
        # Vérifier les évaluations de stage
        evaluations_positives = self.evaluation_stage_ids.filtered(lambda e: e.resultat == 'satisfaisant')
        if not evaluations_positives:
            raise UserError(_("Au moins une évaluation de stage satisfaisante est requise."))
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Titularisation'),
            'res_model': 'hr.contract.titularisation.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_contract_id': self.id},
        }
    
    def action_renouveler_contrat(self):
        """Renouveler le contrat"""
        self.ensure_one()
        
        if self.type_contrat_fp not in ['contractuel', 'vacataire', 'consultant']:
            raise UserError(_("Seuls les contrats temporaires peuvent être renouvelés."))
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Renouvellement de Contrat'),
            'res_model': 'hr.contract.renouvellement.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_contract_id': self.id},
        }
    
    def action_modifier_statut(self):
        """Modifier le statut FP"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Modification de Statut'),
            'res_model': 'hr.contract.statut.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_contract_id': self.id},
        }
    
    @api.constrains('date_start', 'date_end')
    def _check_dates_coherentes(self):
        """Vérifie la cohérence des dates"""
        for record in self:
            if record.date_end and record.date_start and record.date_end <= record.date_start:
                raise ValidationError(_("La date de fin doit être postérieure à la date de début."))
    
    @api.constrains('type_contrat_fp', 'date_end')
    def _check_contrat_titulaire(self):
        """Vérifie que les titulaires n'ont pas de date de fin"""
        for record in self:
            if record.type_contrat_fp == 'titulaire' and record.date_end:
                raise ValidationError(_("Un fonctionnaire titulaire ne peut pas avoir de date de fin de contrat."))
    
    @api.constrains('duree_stage_mois')
    def _check_duree_stage(self):
        """Vérifie la durée de stage"""
        for record in self:
            if record.type_contrat_fp == 'stagiaire':
                if record.duree_stage_mois < 6 or record.duree_stage_mois > 24:
                    raise ValidationError(_("La durée de stage doit être comprise entre 6 et 24 mois."))
    
    @api.model
    def get_contrats_expirant(self, nb_jours=30):
        """Retourne les contrats expirant dans les prochains jours"""
        date_limite = fields.Date.today() + timedelta(days=nb_jours)
        return self.search([
            ('date_end', '<=', date_limite),
            ('date_end', '>=', fields.Date.today()),
            ('type_contrat_fp', 'in', ['contractuel', 'vacataire', 'consultant'])
        ])
    
    @api.model
    def get_agents_proches_retraite(self):
        """Retourne les agents proches de la retraite"""
        return self.search([('proche_retraite', '=', True)])


class HrEvaluationStage(models.Model):
    """Évaluations de stage pour les fonctionnaires stagiaires"""
    
    _name = 'hr.evaluation.stage'
    _description = 'Évaluation de Stage'
    _order = 'date_evaluation desc'
    
    contract_id = fields.Many2one(
        'hr.contract',
        string='Contrat',
        required=True,
        ondelete='cascade'
    )
    
    employee_id = fields.Many2one(
        'hr.employee',
        string='Stagiaire',
        related='contract_id.employee_id',
        readonly=True
    )
    
    date_evaluation = fields.Date(
        string='Date d\'Évaluation',
        required=True,
        default=fields.Date.today
    )
    
    periode_evaluee = fields.Selection([
        ('3_mois', '3 mois'),
        ('6_mois', '6 mois'),
        ('9_mois', '9 mois'),
        ('12_mois', '12 mois (finale)'),
    ], string='Période Évaluée', required=True)
    
    evaluateur_id = fields.Many2one(
        'hr.employee',
        string='Évaluateur',
        required=True
    )
    
    # Critères d'évaluation
    adaptation_poste = fields.Selection([
        ('1', 'Insuffisant'),
        ('2', 'Passable'),
        ('3', 'Bien'),
        ('4', 'Très Bien'),
        ('5', 'Excellent'),
    ], string='Adaptation au Poste', required=True)
    
    competences_techniques = fields.Selection([
        ('1', 'Insuffisant'),
        ('2', 'Passable'),
        ('3', 'Bien'),
        ('4', 'Très Bien'),
        ('5', 'Excellent'),
    ], string='Compétences Techniques', required=True)
    
    comportement_professionnel = fields.Selection([
        ('1', 'Insuffisant'),
        ('2', 'Passable'),
        ('3', 'Bien'),
        ('4', 'Très Bien'),
        ('5', 'Excellent'),
    ], string='Comportement Professionnel', required=True)
    
    assiduite = fields.Selection([
        ('1', 'Insuffisant'),
        ('2', 'Passable'),
        ('3', 'Bien'),
        ('4', 'Très Bien'),
        ('5', 'Excellent'),
    ], string='Assiduité', required=True)
    
    note_globale = fields.Float(
        string='Note Globale (/20)',
        compute='_compute_note_globale',
        store=True
    )
    
    resultat = fields.Selection([
        ('insuffisant', 'Insuffisant'),
        ('satisfaisant', 'Satisfaisant'),
        ('tres_satisfaisant', 'Très Satisfaisant'),
    ], string='Résultat', compute='_compute_resultat', store=True)
    
    observations = fields.Text(
        string='Observations'
    )
    
    recommandations = fields.Text(
        string='Recommandations'
    )
    
    @api.depends('adaptation_poste', 'competences_techniques', 'comportement_professionnel', 'assiduite')
    def _compute_note_globale(self):
        """Calcule la note globale"""
        for record in self:
            if all([record.adaptation_poste, record.competences_techniques, 
                   record.comportement_professionnel, record.assiduite]):
                total = (int(record.adaptation_poste) + int(record.competences_techniques) + 
                        int(record.comportement_professionnel) + int(record.assiduite))
                record.note_globale = (total / 4) * 4  # Sur 20
            else:
                record.note_globale = 0
    
    @api.depends('note_globale')
    def _compute_resultat(self):
        """Détermine le résultat selon la note"""
        for record in self:
            if record.note_globale >= 16:
                record.resultat = 'tres_satisfaisant'
            elif record.note_globale >= 12:
                record.resultat = 'satisfaisant'
            else:
                record.resultat = 'insuffisant'


class HrContractHistorique(models.Model):
    """Historique des modifications de contrat"""
    
    _name = 'hr.contract.historique'
    _description = 'Historique Contrat'
    _order = 'date_modification desc'
    
    contract_id = fields.Many2one(
        'hr.contract',
        string='Contrat',
        required=True,
        ondelete='cascade'
    )
    
    date_modification = fields.Date(
        string='Date de Modification',
        required=True,
        default=fields.Date.today
    )
    
    type_modification = fields.Selection([
        ('creation', 'Création'),
        ('renouvellement', 'Renouvellement'),
        ('modification_salaire', 'Modification Salaire'),
        ('changement_statut', 'Changement Statut'),
        ('titularisation', 'Titularisation'),
        ('fin_contrat', 'Fin de Contrat'),
    ], string='Type de Modification', required=True)
    
    ancienne_valeur = fields.Text(
        string='Ancienne Valeur'
    )
    
    nouvelle_valeur = fields.Text(
        string='Nouvelle Valeur'
    )
    
    motif = fields.Text(
        string='Motif de la Modification'
    )
    
    utilisateur_id = fields.Many2one(
        'res.users',
        string='Utilisateur',
        default=lambda self: self.env.user,
        readonly=True
    )