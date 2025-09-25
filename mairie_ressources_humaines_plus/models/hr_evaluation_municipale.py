# -*- coding: utf-8 -*-

from datetime import datetime, timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError

class HrEvaluationMunicipale(models.Model):
    """Gestion complète des évaluations municipales"""
    
    _name = 'hr.evaluation.municipale'
    _description = 'Évaluation Municipale'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_evaluation desc'
    
    name = fields.Char(
        string='Référence évaluation',
        required=True,
        copy=False,
        readonly=True,
        default='/',
        tracking=True
    )
    
    employee_id = fields.Many2one(
        'hr.employee',
        string='Employé évalué',
        required=True,
        ondelete='cascade',
        tracking=True
    )
    
    evaluateur_id = fields.Many2one(
        'hr.employee',
        string='Évaluateur',
        required=True,
        tracking=True
    )
    
    evaluateur_backup_id = fields.Many2one(
        'hr.employee',
        string='Évaluateur de secours',
        help="Évaluateur de remplacement en cas d'absence"
    )
    
    date_evaluation = fields.Date(
        string='Date d\'évaluation',
        required=True,
        default=fields.Date.today,
        tracking=True
    )
    
    periode_debut = fields.Date(
        string='Début de période évaluée',
        required=True,
        tracking=True
    )
    
    periode_fin = fields.Date(
        string='Fin de période évaluée',
        required=True,
        tracking=True
    )
    
    type_evaluation = fields.Selection([
        ('annuelle', 'Évaluation Annuelle'),
        ('probatoire', 'Évaluation Probatoire'),
        ('exceptionnelle', 'Évaluation Exceptionnelle'),
        ('fin_detachement', 'Fin de Détachement'),
    ], string='Type d\'évaluation', default='annuelle', required=True)
    
    # ========== CRITÈRES D'ÉVALUATION FONCTION PUBLIQUE ==========
    
    competence_technique = fields.Selection([
        ('1', 'Insuffisant (1)'),
        ('2', 'Passable (2)'),
        ('3', 'Bien (3)'),
        ('4', 'Très bien (4)'),
        ('5', 'Excellent (5)'),
    ], string='Compétence technique', required=True, tracking=True)
    
    qualite_travail = fields.Selection([
        ('1', 'Insuffisant (1)'),
        ('2', 'Passable (2)'),
        ('3', 'Bien (3)'),
        ('4', 'Très bien (4)'),
        ('5', 'Excellent (5)'),
    ], string='Qualité du travail', required=True, tracking=True)
    
    ponctualite = fields.Selection([
        ('1', 'Insuffisant (1)'),
        ('2', 'Passable (2)'),
        ('3', 'Bien (3)'),
        ('4', 'Très bien (4)'),
        ('5', 'Excellent (5)'),
    ], string='Ponctualité', required=True, tracking=True)
    
    initiative = fields.Selection([
        ('1', 'Insuffisant (1)'),
        ('2', 'Passable (2)'),
        ('3', 'Bien (3)'),
        ('4', 'Très bien (4)'),
        ('5', 'Excellent (5)'),
    ], string='Esprit d\'initiative', required=True, tracking=True)
    
    relations_interpersonnelles = fields.Selection([
        ('1', 'Insuffisant (1)'),
        ('2', 'Passable (2)'),
        ('3', 'Bien (3)'),
        ('4', 'Très bien (4)'),
        ('5', 'Excellent (5)'),
    ], string='Relations interpersonnelles', tracking=True)
    
    capacite_adaptation = fields.Selection([
        ('1', 'Insuffisant (1)'),
        ('2', 'Passable (2)'),
        ('3', 'Bien (3)'),
        ('4', 'Très bien (4)'),
        ('5', 'Excellent (5)'),
    ], string='Capacité d\'adaptation', tracking=True)
    
    # ========== ÉVALUATION GLOBALE ==========
    
    note_globale = fields.Float(
        string='Note globale (/20)',
        compute='_compute_note_globale',
        store=True,
        tracking=True
    )
    
    appreciation_globale = fields.Selection([
        ('insuffisant', 'Insuffisant'),
        ('passable', 'Passable'),
        ('bien', 'Bien'),
        ('tres_bien', 'Très bien'),
        ('excellent', 'Excellent'),
    ], string='Appréciation globale', compute='_compute_appreciation_globale', store=True)
    
    # ========== COMMENTAIRES ET OBSERVATIONS ==========
    
    points_forts = fields.Text(
        string='Points forts',
        help="Points forts identifiés chez l'employé"
    )
    
    points_amelioration = fields.Text(
        string='Points d\'amélioration',
        help="Axes d'amélioration identifiés"
    )
    
    observations_evaluateur = fields.Text(
        string='Observations de l\'évaluateur'
    )
    
    observations_evalue = fields.Text(
        string='Observations de l\'évalué',
        help="Commentaires de l'employé évalué"
    )
    
    recommandations = fields.Text(
        string='Recommandations',
        help="Recommandations pour l'évolution professionnelle"
    )
    
    # ========== OBJECTIFS ==========
    
    objectifs_precedents = fields.Text(
        string='Objectifs de la période précédente',
        help="Objectifs fixés lors de la dernière évaluation"
    )
    
    atteinte_objectifs = fields.Selection([
        ('non_atteints', 'Non atteints'),
        ('partiellement_atteints', 'Partiellement atteints'),
        ('atteints', 'Atteints'),
        ('depasses', 'Dépassés'),
    ], string='Atteinte des objectifs')
    
    nouveaux_objectifs = fields.Text(
        string='Nouveaux objectifs',
        help="Objectifs fixés pour la prochaine période"
    )
    
    # ========== FORMATION ET DÉVELOPPEMENT ==========
    
    besoins_formation = fields.Text(
        string='Besoins de formation identifiés'
    )
    
    formations_proposees = fields.Text(
        string='Formations proposées'
    )
    
    plan_developpement = fields.Text(
        string='Plan de développement',
        help="Plan de développement professionnel"
    )
    
    # ========== WORKFLOW ==========
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('en_cours', 'En cours'),
        ('attente_validation_evalue', 'Attente validation employé'),
        ('attente_validation_hierarchie', 'Attente validation hiérarchie'),
        ('valide', 'Validée'),
        ('contestee', 'Contestée'),
        ('archive', 'Archivée'),
    ], string='État', default='draft', tracking=True)
    
    date_validation_evalue = fields.Date(
        string='Date validation employé',
        readonly=True
    )
    
    date_validation_hierarchie = fields.Date(
        string='Date validation hiérarchie',
        readonly=True
    )
    
    validateur_hierarchie_id = fields.Many2one(
        'hr.employee',
        string='Validateur hiérarchie',
        readonly=True
    )
    
    # ========== CONTESTATION ==========
    
    contestee = fields.Boolean(
        string='Évaluation contestée',
        default=False,
        tracking=True
    )
    
    motif_contestation = fields.Text(
        string='Motif de contestation'
    )
    
    date_contestation = fields.Date(
        string='Date de contestation'
    )
    
    resolution_contestation = fields.Text(
        string='Résolution de la contestation'
    )
    
    # ========== CHAMPS CALCULÉS ==========
    
    duree_periode_jours = fields.Integer(
        string='Durée période (jours)',
        compute='_compute_duree_periode'
    )
    
    en_retard = fields.Boolean(
        string='Évaluation en retard',
        compute='_compute_en_retard'
    )
    
    peut_etre_validee = fields.Boolean(
        string='Peut être validée',
        compute='_compute_peut_etre_validee'
    )
    
    # ========== MÉTHODES DE CALCUL ==========
    
    @api.depends('competence_technique', 'qualite_travail', 'ponctualite', 'initiative', 
                 'relations_interpersonnelles', 'capacite_adaptation')
    def _compute_note_globale(self):
        """Calcule la note globale sur 20"""
        for record in self:
            criteres_obligatoires = [
                record.competence_technique,
                record.qualite_travail,
                record.ponctualite,
                record.initiative
            ]
            
            criteres_optionnels = [
                record.relations_interpersonnelles,
                record.capacite_adaptation
            ]
            
            if all(criteres_obligatoires):
                # Calcul avec critères obligatoires (poids 80%)
                total_obligatoires = sum(int(c) for c in criteres_obligatoires)
                note_obligatoires = (total_obligatoires / 4) * 4 * 0.8  # Sur 16 points
                
                # Calcul avec critères optionnels (poids 20%)
                criteres_optionnels_valides = [c for c in criteres_optionnels if c]
                if criteres_optionnels_valides:
                    total_optionnels = sum(int(c) for c in criteres_optionnels_valides)
                    note_optionnels = (total_optionnels / len(criteres_optionnels_valides)) * 4 * 0.2  # Sur 4 points
                else:
                    note_optionnels = 0
                
                record.note_globale = note_obligatoires + note_optionnels
            else:
                record.note_globale = 0
    
    @api.depends('note_globale')
    def _compute_appreciation_globale(self):
        """Détermine l'appréciation globale selon la note"""
        for record in self:
            if record.note_globale >= 16:
                record.appreciation_globale = 'excellent'
            elif record.note_globale >= 14:
                record.appreciation_globale = 'tres_bien'
            elif record.note_globale >= 12:
                record.appreciation_globale = 'bien'
            elif record.note_globale >= 10:
                record.appreciation_globale = 'passable'
            else:
                record.appreciation_globale = 'insuffisant'
    
    @api.depends('periode_debut', 'periode_fin')
    def _compute_duree_periode(self):
        """Calcule la durée de la période évaluée"""
        for record in self:
            if record.periode_debut and record.periode_fin:
                delta = record.periode_fin - record.periode_debut
                record.duree_periode_jours = delta.days
            else:
                record.duree_periode_jours = 0
    
    @api.depends('date_evaluation', 'type_evaluation')
    def _compute_en_retard(self):
        """Détermine si l'évaluation est en retard"""
        for record in self:
            if record.type_evaluation == 'annuelle':
                # Évaluation annuelle en retard si > 13 mois depuis la dernière
                derniere_eval = record.employee_id.evaluation_ids.filtered(
                    lambda e: e.id != record.id and e.state == 'valide'
                ).sorted('date_evaluation', reverse=True)[:1]
                
                if derniere_eval:
                    limite = derniere_eval.date_evaluation + timedelta(days=395)  # 13 mois
                    record.en_retard = fields.Date.today() > limite
                else:
                    # Première évaluation en retard si > 6 mois après titularisation
                    if record.employee_id.date_titularisation:
                        limite = record.employee_id.date_titularisation + timedelta(days=210)  # 7 mois
                        record.en_retard = fields.Date.today() > limite
                    else:
                        record.en_retard = False
            else:
                record.en_retard = False
    
    @api.depends('competence_technique', 'qualite_travail', 'ponctualite', 'initiative', 'state')
    def _compute_peut_etre_validee(self):
        """Détermine si l'évaluation peut être validée"""
        for record in self:
            criteres_remplis = all([
                record.competence_technique,
                record.qualite_travail,
                record.ponctualite,
                record.initiative
            ])
            record.peut_etre_validee = criteres_remplis and record.state in ['en_cours', 'attente_validation_evalue']
    
    # ========== CONTRAINTES ==========
    
    @api.constrains('periode_debut', 'periode_fin')
    def _check_periode_coherente(self):
        """Vérifie la cohérence de la période"""
        for record in self:
            if record.periode_debut and record.periode_fin:
                if record.periode_fin <= record.periode_debut:
                    raise ValidationError(_(
                        "La fin de période doit être postérieure au début."
                    ))
                
                # Vérifier que la période n'est pas trop longue (> 18 mois)
                if (record.periode_fin - record.periode_debut).days > 550:
                    raise ValidationError(_(
                        "La période d'évaluation ne peut pas dépasser 18 mois."
                    ))
    
    @api.constrains('employee_id', 'evaluateur_id')
    def _check_evaluateur_different(self):
        """Vérifie que l'évaluateur est différent de l'évalué"""
        for record in self:
            if record.employee_id == record.evaluateur_id:
                raise ValidationError(_("Un employé ne peut pas s'auto-évaluer."))
    
    @api.constrains('employee_id', 'periode_debut', 'periode_fin')
    def _check_periode_unique(self):
        """Vérifie qu'il n'y a pas de chevauchement de périodes pour un employé"""
        for record in self:
            if record.periode_debut and record.periode_fin:
                chevauchements = self.search([
                    ('employee_id', '=', record.employee_id.id),
                    ('id', '!=', record.id),
                    ('state', '!=', 'archive'),
                    '|',
                    '&', ('periode_debut', '<=', record.periode_debut), ('periode_fin', '>=', record.periode_debut),
                    '&', ('periode_debut', '<=', record.periode_fin), ('periode_fin', '>=', record.periode_fin)
                ])
                
                if chevauchements:
                    raise ValidationError(_(
                        "La période d'évaluation chevauche avec une autre évaluation existante."
                    ))
    
    # ========== MÉTHODES CRUD ==========
    
    @api.model
    def create(self, vals):
        """Création avec génération de référence"""
        if vals.get('name', '/') == '/':
            vals['name'] = self.env['ir.sequence'].next_by_code('hr.evaluation.municipale') or '/'
        
        evaluation = super().create(vals)
        
        # Notification à l'évaluateur
        evaluation._notify_evaluateur_nouvelle_evaluation()
        
        return evaluation
    
    def write(self, vals):
        """Mise à jour avec notifications"""
        result = super().write(vals)
        
        # Notifications selon changement d'état
        if 'state' in vals:
            for record in self:
                record._handle_state_change(vals['state'])
        
        return result
    
    # ========== ACTIONS WORKFLOW ==========
    
    def action_commencer_evaluation(self):
        """Commencer l'évaluation"""
        for record in self:
            if record.state != 'draft':
                raise UserError(_("Seules les évaluations en brouillon peuvent être commencées."))
            
            record.state = 'en_cours'
            record.message_post(body=_("Évaluation commencée"))
    
    def action_soumettre_pour_validation(self):
        """Soumettre pour validation de l'employé"""
        for record in self:
            if not record.peut_etre_validee:
                raise UserError(_("L'évaluation n'est pas complète ou ne peut pas être validée."))
            
            record.state = 'attente_validation_evalue'
            record.message_post(body=_("Évaluation soumise pour validation de l'employé"))
            record._notify_employee_validation_requise()
    
    def action_valider_par_employe(self):
        """Validation par l'employé"""
        for record in self:
            if record.state != 'attente_validation_evalue':
                raise UserError(_("Cette évaluation n'est pas en attente de validation employé."))
            
            record.write({
                'state': 'attente_validation_hierarchie',
                'date_validation_evalue': fields.Date.today()
            })
            record.message_post(body=_("Évaluation validée par l'employé"))
            record._notify_hierarchie_validation_requise()
    
    def action_valider_par_hierarchie(self):
        """Validation par la hiérarchie"""
        for record in self:
            if record.state != 'attente_validation_hierarchie':
                raise UserError(_("Cette évaluation n'est pas en attente de validation hiérarchique."))
            
            record.write({
                'state': 'valide',
                'date_validation_hierarchie': fields.Date.today(),
                'validateur_hierarchie_id': self.env.user.employee_id.id
            })
            record.message_post(body=_("Évaluation validée par la hiérarchie"))
            record._on_evaluation_validee()
    
    def action_contester_evaluation(self):
        """Contester l'évaluation"""
        for record in self:
            if record.state not in ['attente_validation_evalue', 'valide']:
                raise UserError(_("Cette évaluation ne peut pas être contestée."))
            
            return {
                'type': 'ir.actions.act_window',
                'name': _('Contester l\'évaluation'),
                'res_model': 'hr.evaluation.contestation.wizard',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_evaluation_id': record.id}
            }
    
    def action_archiver(self):
        """Archiver l'évaluation"""
        for record in self:
            if record.state != 'valide':
                raise UserError(_("Seules les évaluations validées peuvent être archivées."))
            
            record.state = 'archive'
            record.message_post(body=_("Évaluation archivée"))
    
    # ========== MÉTHODES MÉTIER ==========
    
    def _handle_state_change(self, new_state):
        """Gère les changements d'état"""
        self.ensure_one()
        
        if new_state == 'valide':
            self._on_evaluation_validee()
        elif new_state == 'contestee':
            self._on_evaluation_contestee()
    
    def _on_evaluation_validee(self):
        """Actions à effectuer quand une évaluation est validée"""
        self.ensure_one()
        
        # Planifier la prochaine évaluation
        self._planifier_prochaine_evaluation()
        
        # Notification finale
        self._notify_evaluation_finalisee()
    
    def _on_evaluation_contestee(self):
        """Actions à effectuer quand une évaluation est contestée"""
        self.ensure_one()
        
        # Créer une activité pour le responsable RH
        self.activity_schedule(
            'mail.mail_activity_data_todo',
            summary=_("Contestation d'évaluation"),
            note=_("L'employé %s conteste son évaluation.") % self.employee_id.name,
            user_id=self._get_responsable_rh().user_id.id if self._get_responsable_rh() else False
        )
    
    def _planifier_prochaine_evaluation(self):
        """Planifie la prochaine évaluation"""
        self.ensure_one()
        
        if self.type_evaluation == 'annuelle':
            prochaine_date = self.periode_fin + timedelta(days=365)
            
            # Créer une nouvelle évaluation planifiée
            self.copy({
                'date_evaluation': prochaine_date,
                'periode_debut': self.periode_fin + timedelta(days=1),
                'periode_fin': prochaine_date,
                'state': 'draft',
                'competence_technique': False,
                'qualite_travail': False,
                'ponctualite': False,
                'initiative': False,
                'relations_interpersonnelles': False,
                'capacite_adaptation': False,
                'objectifs_precedents': self.nouveaux_objectifs,
            })
    
    # ========== NOTIFICATIONS ==========
    
    def _notify_evaluateur_nouvelle_evaluation(self):
        """Notifie l'évaluateur d'une nouvelle évaluation"""
        self.ensure_one()
        
        if self.evaluateur_id.user_id:
            self.activity_schedule(
                'mail.mail_activity_data_todo',
                user_id=self.evaluateur_id.user_id.id,
                summary=_("Nouvelle évaluation à réaliser"),
                note=_("Évaluation de %s à réaliser pour la période %s - %s") % (
                    self.employee_id.name, self.periode_debut, self.periode_fin
                ),
                date_deadline=self.date_evaluation
            )
    
    def _notify_employee_validation_requise(self):
        """Notifie l'employé qu'une validation est requise"""
        self.ensure_one()
        
        if self.employee_id.user_id:
            self.activity_schedule(
                'mail.mail_activity_data_todo',
                user_id=self.employee_id.user_id.id,
                summary=_("Validation d'évaluation requise"),
                note=_("Votre évaluation est prête et nécessite votre validation.")
            )
    
    def _notify_hierarchie_validation_requise(self):
        """Notifie la hiérarchie qu'une validation est requise"""
        self.ensure_one()
        
        # Notifier le manager du département
        if self.employee_id.department_id.manager_id and self.employee_id.department_id.manager_id.user_id:
            self.activity_schedule(
                'mail.mail_activity_data_todo',
                user_id=self.employee_id.department_id.manager_id.user_id.id,
                summary=_("Validation d'évaluation requise"),
                note=_("Évaluation de %s en attente de validation hiérarchique") % self.employee_id.name
            )
    
    def _notify_evaluation_finalisee(self):
        """Notifie que l'évaluation est finalisée"""
        self.ensure_one()
        
        self.message_post(
            body=_("Évaluation finalisée - Note globale : %s/20 (%s)") % (
                self.note_globale, dict(self._fields['appreciation_globale'].selection)[self.appreciation_globale]
            )
        )
    
    # ========== MÉTHODES UTILITAIRES ==========
    
    def _get_responsable_rh(self):
        """Retourne le responsable RH"""
        return self.env['hr.employee'].search([
            ('job_id.name', 'ilike', 'responsable'),
            ('department_id.name', 'ilike', 'ressources humaines')
        ], limit=1)
    
    @api.model
    def get_evaluations_en_retard(self):
        """Retourne les évaluations en retard"""
        return self.search([('en_retard', '=', True)])
    
    @api.model
    def get_evaluations_a_valider(self, user_id=None):
        """Retourne les évaluations en attente de validation"""
        domain = [('state', 'in', ['attente_validation_evalue', 'attente_validation_hierarchie'])]
        
        if user_id:
            employee = self.env['hr.employee'].search([('user_id', '=', user_id)], limit=1)
            if employee:
                domain.append('|')
                domain.append(('employee_id', '=', employee.id))
                domain.append(('evaluateur_id', '=', employee.id))
        
        return self.search(domain)
    
    @api.model
    def get_statistiques_evaluations(self, date_debut=None, date_fin=None):
        """Retourne les statistiques d'évaluations"""
        domain = [('state', '=', 'valide')]
        if date_debut:
            domain.append(('date_evaluation', '>=', date_debut))
        if date_fin:
            domain.append(('date_evaluation', '<=', date_fin))
        
        evaluations = self.search(domain)
        
        if evaluations:
            return {
                'total_evaluations': len(evaluations),
                'note_moyenne': sum(evaluations.mapped('note_globale')) / len(evaluations),
                'repartition_appreciations': {
                    appreciation: len(evaluations.filtered(lambda e: e.appreciation_globale == appreciation))
                    for appreciation in ['insuffisant', 'passable', 'bien', 'tres_bien', 'excellent']
                }
            }
        else:
            return {
                'total_evaluations': 0,
                'note_moyenne': 0,
                'repartition_appreciations': {}
            }