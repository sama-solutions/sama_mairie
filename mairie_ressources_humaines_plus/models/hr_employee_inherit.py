# -*- coding: utf-8 -*-

import json
from datetime import datetime, timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError

class HrEmployeeInherit(models.Model):
    """Extension complète du modèle hr.employee pour les spécificités municipales sénégalaises"""
    
    _inherit = 'hr.employee'

    # ========== CHAMPS IDENTITÉ CIVILE SÉNÉGALAISE ==========
    
    numero_cni = fields.Char(
        string='Numéro CNI',
        size=13,
        help="Numéro de la Carte Nationale d'Identité (13 chiffres)",
        tracking=True
    )
    
    lieu_delivrance_cni = fields.Char(
        string='Lieu de délivrance CNI',
        help="Préfecture ou sous-préfecture de délivrance",
        tracking=True
    )
    
    date_delivrance_cni = fields.Date(
        string='Date de délivrance CNI',
        tracking=True
    )
    
    date_expiration_cni = fields.Date(
        string='Date d\'expiration CNI',
        tracking=True
    )
    
    # ========== CHAMPS FONCTION PUBLIQUE SÉNÉGALAISE ==========
    
    matricule_fonction_publique = fields.Char(
        string='Matricule Fonction Publique',
        size=20,
        copy=False,
        tracking=True,
        help="Matricule officiel de la fonction publique sénégalaise"
    )
    
    categorie_fp = fields.Selection([
        ('a', 'Catégorie A - Cadres supérieurs'),
        ('b', 'Catégorie B - Cadres moyens'),
        ('c', 'Catégorie C - Agents d\'exécution'),
    ], string='Catégorie Fonction Publique', tracking=True)
    
    grade_fp = fields.Char(
        string='Grade',
        tracking=True,
        help="Grade dans la fonction publique"
    )
    
    echelon_fp = fields.Integer(
        string='Échelon',
        default=1,
        tracking=True,
        help="Échelon dans le grade (1-10)"
    )
    
    indice_fp = fields.Integer(
        string='Indice de Rémunération',
        compute='_compute_indice_fp',
        store=True,
        tracking=True,
        help="Indice calculé selon la grille officielle"
    )
    
    corps_fp = fields.Selection([
        ('administratif', 'Corps Administratif'),
        ('technique', 'Corps Technique'),
        ('social', 'Corps Social'),
        ('sanitaire', 'Corps Sanitaire'),
        ('enseignant', 'Corps Enseignant'),
        ('securite', 'Corps de Sécurité'),
    ], string='Corps d\'Appartenance')
    
    date_titularisation = fields.Date(
        string='Date de Titularisation',
        tracking=True,
        help="Date d'entrée dans la fonction publique"
    )
    
    numero_decision = fields.Char(
        string='Numéro de Décision',
        tracking=True,
        help="Référence de l'acte de nomination"
    )
    
    position_speciale = fields.Selection([
        ('activite', 'En Activité'),
        ('detachement', 'Détachement'),
        ('disponibilite', 'Disponibilité'),
        ('conge_longue_duree', 'Congé Longue Durée'),
    ], string='Position', default='activite', tracking=True)
    
    # ========== INTÉGRATION SAMA MAIRIE ==========
    
    citoyen_id = fields.Many2one(
        'mairie.citoyen',
        string='Citoyen SAMA',
        ondelete='restrict',
        tracking=True,
        help="Lien avec le registre des citoyens SAMA MAIRIE"
    )
    
    identifiant_unique_sama = fields.Char(
        related='citoyen_id.identifiant_unique',
        string='Identifiant Unique SAMA',
        readonly=True,
        store=True
    )
    
    # ========== RELATIONS ==========
    
    formation_ids = fields.One2many(
        'hr.formation.municipale',
        'employee_id',
        string='Formations Municipales'
    )
    
    evaluation_ids = fields.One2many(
        'hr.evaluation.municipale',
        'employee_id',
        string='Évaluations Municipales'
    )
    
    indice_history_ids = fields.One2many(
        'hr.employee.indice.history',
        'employee_id',
        string='Historique Indices'
    )
    
    # ========== CHAMPS CALCULÉS ==========
    
    nb_formations = fields.Integer(
        string='Nombre de formations',
        compute='_compute_formations_stats',
        help="Nombre total de formations terminées"
    )
    
    nb_formations_obligatoires = fields.Integer(
        string='Formations obligatoires',
        compute='_compute_formations_stats',
        help="Nombre de formations obligatoires suivies"
    )
    
    formations_manquantes = fields.Integer(
        string='Formations manquantes',
        compute='_compute_formations_stats',
        help="Nombre de formations obligatoires manquantes"
    )
    
    formations_conformes = fields.Boolean(
        string='Formations conformes',
        compute='_compute_formations_stats',
        help="Toutes les formations obligatoires sont suivies"
    )
    
    derniere_evaluation = fields.Date(
        string='Dernière évaluation',
        compute='_compute_evaluation_stats',
        help="Date de la dernière évaluation"
    )
    
    note_derniere_evaluation = fields.Float(
        string='Note dernière évaluation',
        compute='_compute_evaluation_stats',
        help="Note de la dernière évaluation (/20)"
    )
    
    prochaine_evaluation_due = fields.Date(
        string='Prochaine évaluation due',
        compute='_compute_evaluation_stats',
        help="Date de la prochaine évaluation due"
    )
    
    evaluation_en_retard = fields.Boolean(
        string='Évaluation en retard',
        compute='_compute_evaluation_stats',
        help="Indique si l'évaluation est en retard"
    )
    
    anciennete_fp = fields.Integer(
        string='Ancienneté (années)',
        compute='_compute_anciennete_fp',
        help="Ancienneté dans la fonction publique en années"
    )
    
    anciennete_fp_mois = fields.Integer(
        string='Ancienneté (mois)',
        compute='_compute_anciennete_fp',
        help="Ancienneté dans la fonction publique en mois"
    )
    
    cni_expire = fields.Boolean(
        string='CNI expirée',
        compute='_compute_cni_expire',
        help="Indique si la CNI est expirée"
    )
    
    cni_expire_bientot = fields.Boolean(
        string='CNI expire bientôt',
        compute='_compute_cni_expire',
        help="Indique si la CNI expire dans moins de 30 jours"
    )
    
    # ========== MÉTHODES DE CALCUL ==========
    
    @api.depends('categorie_fp', 'echelon_fp', 'position_speciale')
    def _compute_indice_fp(self):
        """Calcule l'indice selon la grille officielle de la fonction publique sénégalaise"""
        for record in self:
            if record.position_speciale != 'activite':
                # Position spéciale : indice gelé ou calculé différemment
                record.indice_fp = record._get_indice_position_speciale()
            elif record.categorie_fp and record.echelon_fp:
                # Récupérer la grille depuis la configuration
                grille = record._get_grille_indices()
                category_indices = grille.get(record.categorie_fp, {})
                record.indice_fp = category_indices.get(str(record.echelon_fp), 0)
            else:
                record.indice_fp = 0
    
    @api.depends('formation_ids', 'formation_ids.state', 'formation_ids.type_formation')
    def _compute_formations_stats(self):
        """Calcule les statistiques de formation"""
        for record in self:
            formations_terminees = record.formation_ids.filtered(
                lambda f: f.state == 'termine'
            )
            formations_obligatoires = formations_terminees.filtered(
                lambda f: f.type_formation == 'obligatoire'
            )
            
            record.nb_formations = len(formations_terminees)
            record.nb_formations_obligatoires = len(formations_obligatoires)
            
            # Calculer formations manquantes
            formations_requises = record._get_formations_obligatoires_requises()
            formations_realisees_types = formations_obligatoires.mapped('formation_type_id')
            formations_manquantes = formations_requises - formations_realisees_types
            
            record.formations_manquantes = len(formations_manquantes)
            record.formations_conformes = len(formations_manquantes) == 0
    
    @api.depends('evaluation_ids', 'evaluation_ids.date_evaluation', 'evaluation_ids.note_globale', 'evaluation_ids.state')
    def _compute_evaluation_stats(self):
        """Calcule les statistiques d'évaluation"""
        for record in self:
            evaluations_validees = record.evaluation_ids.filtered(
                lambda e: e.state == 'valide'
            )
            
            if evaluations_validees:
                derniere_eval = evaluations_validees.sorted('date_evaluation', reverse=True)[0]
                record.derniere_evaluation = derniere_eval.date_evaluation
                record.note_derniere_evaluation = derniere_eval.note_globale
                
                # Prochaine évaluation (12 mois après la dernière)
                if record.derniere_evaluation:
                    prochaine_date = record.derniere_evaluation + timedelta(days=365)
                    record.prochaine_evaluation_due = prochaine_date
                    
                    # Vérifier si en retard (+ 15 jours de grâce)
                    date_limite = prochaine_date + timedelta(days=15)
                    record.evaluation_en_retard = fields.Date.today() > date_limite
                else:
                    record.prochaine_evaluation_due = False
                    record.evaluation_en_retard = False
            else:
                record.derniere_evaluation = False
                record.note_derniere_evaluation = 0
                
                # Première évaluation 6 mois après titularisation
                if record.date_titularisation:
                    premiere_eval = record.date_titularisation + timedelta(days=180)
                    record.prochaine_evaluation_due = premiere_eval
                    
                    # Vérifier si en retard pour première évaluation
                    date_limite = premiere_eval + timedelta(days=30)
                    record.evaluation_en_retard = fields.Date.today() > date_limite
                else:
                    record.prochaine_evaluation_due = False
                    record.evaluation_en_retard = False
    
    @api.depends('date_titularisation')
    def _compute_anciennete_fp(self):
        """Calcule l'ancienneté dans la fonction publique"""
        for record in self:
            if record.date_titularisation:
                today = fields.Date.today()
                delta = today - record.date_titularisation
                record.anciennete_fp = delta.days // 365
                record.anciennete_fp_mois = (delta.days % 365) // 30
            else:
                record.anciennete_fp = 0
                record.anciennete_fp_mois = 0
    
    @api.depends('date_expiration_cni')
    def _compute_cni_expire(self):
        """Vérifie si la CNI est expirée ou expire bientôt"""
        for record in self:
            if record.date_expiration_cni:
                today = fields.Date.today()
                record.cni_expire = record.date_expiration_cni < today
                
                # Alerte 30 jours avant expiration
                alerte_date = record.date_expiration_cni - timedelta(days=30)
                record.cni_expire_bientot = today >= alerte_date and not record.cni_expire
            else:
                record.cni_expire = False
                record.cni_expire_bientot = False
    
    # ========== CONTRAINTES ==========
    
    @api.constrains('matricule_fonction_publique')
    def _check_matricule_unique(self):
        """Vérifie l'unicité du matricule fonction publique"""
        for record in self:
            if record.matricule_fonction_publique:
                existing = self.search([
                    ('matricule_fonction_publique', '=', record.matricule_fonction_publique),
                    ('id', '!=', record.id),
                    ('active', '=', True)
                ])
                if existing:
                    raise ValidationError(_(
                        "Le matricule fonction publique '%s' est déjà utilisé par %s."
                    ) % (record.matricule_fonction_publique, existing.name))
    
    @api.constrains('echelon_fp')
    def _check_echelon_valid(self):
        """Vérifie que l'échelon est valide (1-10)"""
        for record in self:
            if record.echelon_fp and (record.echelon_fp < 1 or record.echelon_fp > 10):
                raise ValidationError(_("L'échelon doit être compris entre 1 et 10."))
    
    @api.constrains('numero_cni')
    def _check_cni_format(self):
        """Vérifie le format du numéro CNI sénégalais"""
        import re
        for record in self:
            if record.numero_cni:
                # Format CNI sénégalais : 13 chiffres
                if not re.match(r'^\d{13}$', record.numero_cni):
                    raise ValidationError(_(
                        "Le numéro CNI doit contenir exactement 13 chiffres."
                    ))
    
    @api.constrains('date_expiration_cni', 'date_delivrance_cni')
    def _check_dates_cni(self):
        """Vérifie la cohérence des dates CNI"""
        for record in self:
            if record.date_delivrance_cni and record.date_expiration_cni:
                if record.date_expiration_cni <= record.date_delivrance_cni:
                    raise ValidationError(_(
                        "La date d'expiration de la CNI doit être postérieure à la date de délivrance."
                    ))
    
    @api.constrains('citoyen_id')
    def _check_citoyen_unique(self):
        """Vérifie qu'un citoyen n'est lié qu'à un seul employé actif"""
        for record in self:
            if record.citoyen_id:
                existing = self.search([
                    ('citoyen_id', '=', record.citoyen_id.id),
                    ('id', '!=', record.id),
                    ('active', '=', True)
                ])
                if existing:
                    raise ValidationError(_(
                        "Le citoyen %s est déjà lié à l'employé %s."
                    ) % (record.citoyen_id.nom_complet, existing.name))
    
    @api.constrains('date_titularisation')
    def _check_date_titularisation(self):
        """Vérifie que la date de titularisation est cohérente"""
        for record in self:
            if record.date_titularisation:
                if record.date_titularisation > fields.Date.today():
                    raise ValidationError(_(
                        "La date de titularisation ne peut pas être dans le futur."
                    ))
                
                # Vérifier que la date n'est pas trop ancienne (ex: > 50 ans)
                limite_anciennete = fields.Date.today() - timedelta(days=50*365)
                if record.date_titularisation < limite_anciennete:
                    raise ValidationError(_(
                        "La date de titularisation semble trop ancienne (> 50 ans)."
                    ))
    
    # ========== MÉTHODES CRUD ==========
    
    @api.model
    def create(self, vals):
        """Génère automatiquement le matricule FP et lie au citoyen"""
        # Génération matricule FP si activée
        if (not vals.get('matricule_fonction_publique') and 
            vals.get('categorie_fp') and 
            self._is_matricule_auto_generation_active()):
            vals['matricule_fonction_publique'] = self._generate_matricule_fp(vals['categorie_fp'])
        
        # Création employé
        employee = super().create(vals)
        
        # Liaison automatique avec citoyen si activée
        if (not employee.citoyen_id and 
            employee.numero_cni and 
            self._is_sync_citoyen_auto_active()):
            employee._auto_link_citoyen()
        
        return employee
    
    def write(self, vals):
        """Synchronise avec citoyen et historise les changements"""
        # Historiser changements importants
        for record in self:
            if 'indice_fp' in vals and vals['indice_fp'] != record.indice_fp:
                record._create_indice_history(vals['indice_fp'])
            
            # Tracer les changements de catégorie/grade/échelon
            if 'categorie_fp' in vals and vals['categorie_fp'] != record.categorie_fp:
                record.message_post(
                    body=_("Changement de catégorie : %s → %s") % (
                        dict(record._fields['categorie_fp'].selection).get(record.categorie_fp, ''),
                        dict(record._fields['categorie_fp'].selection).get(vals['categorie_fp'], '')
                    )
                )
            
            if 'grade_fp' in vals and vals['grade_fp'] != record.grade_fp:
                record.message_post(
                    body=_("Changement de grade : %s → %s") % (record.grade_fp or '', vals['grade_fp'] or '')
                )
            
            if 'echelon_fp' in vals and vals['echelon_fp'] != record.echelon_fp:
                record.message_post(
                    body=_("Avancement d'échelon : %s → %s") % (record.echelon_fp, vals['echelon_fp'])
                )
        
        result = super().write(vals)
        
        # Synchronisation avec citoyen si activée
        if self._is_sync_citoyen_auto_active() and not self.env.context.get('skip_sync_citoyen'):
            for record in self:
                record._sync_with_citoyen(vals)
        
        return result
    
    # ========== MÉTHODES MÉTIER ==========
    
    def _generate_matricule_fp(self, categorie_fp):
        """Génère un matricule FP unique"""
        current_year = fields.Date.today().year
        sequence_code = f'hr.employee.matricule.fp.{categorie_fp}.{current_year}'
        
        sequence = self.env['ir.sequence'].search([('code', '=', sequence_code)])
        if not sequence:
            sequence = self.env['ir.sequence'].create({
                'name': f'Matricule FP {categorie_fp.upper()} {current_year}',
                'code': sequence_code,
                'prefix': f'FP{categorie_fp.upper()}{current_year}',
                'padding': 3,
                'number_increment': 1,
            })
        
        return sequence.next_by_id()
    
    def _auto_link_citoyen(self):
        """Liaison automatique avec un citoyen existant"""
        self.ensure_one()
        if self.numero_cni:
            citoyen = self.env['mairie.citoyen'].search([
                ('numero_cni', '=', self.numero_cni)
            ], limit=1)
            
            if citoyen:
                self.with_context(skip_sync_citoyen=True).write({'citoyen_id': citoyen.id})
                self.message_post(
                    body=_("Liaison automatique avec le citoyen %s") % citoyen.nom_complet
                )
            else:
                # Créer automatiquement le citoyen si configuré
                if self._should_create_citoyen_auto():
                    self._create_citoyen_from_employee()
    
    def _create_citoyen_from_employee(self):
        """Crée automatiquement un citoyen depuis l'employé"""
        self.ensure_one()
        citoyen_vals = {
            'nom': self.lastname or self.name.split()[-1] if self.name else '',
            'prenom': self.firstname or ' '.join(self.name.split()[:-1]) if self.name else '',
            'numero_cni': self.numero_cni,
            'telephone': self.private_phone,
            'email': self.private_email,
            'date_naissance': self.birthday,
            'lieu_naissance': self.place_of_birth,
            'genre': self.gender,
            'situation_matrimoniale': self.marital,
        }
        
        # Nettoyer les valeurs vides
        citoyen_vals = {k: v for k, v in citoyen_vals.items() if v}
        
        if citoyen_vals.get('nom') or citoyen_vals.get('prenom'):
            citoyen = self.env['mairie.citoyen'].create(citoyen_vals)
            self.with_context(skip_sync_citoyen=True).write({'citoyen_id': citoyen.id})
            
            self.message_post(
                body=_("Citoyen créé automatiquement : %s") % citoyen.identifiant_unique
            )
    
    def _sync_with_citoyen(self, vals):
        """Synchronise les données avec le citoyen lié"""
        self.ensure_one()
        if not self.citoyen_id:
            return
        
        sync_fields = {}
        field_mapping = {
            'private_phone': 'telephone',
            'private_email': 'email',
            'birthday': 'date_naissance',
            'place_of_birth': 'lieu_naissance',
            'gender': 'genre',
            'marital': 'situation_matrimoniale',
        }
        
        for employee_field, citoyen_field in field_mapping.items():
            if employee_field in vals:
                sync_fields[citoyen_field] = vals[employee_field]
        
        if sync_fields:
            self.citoyen_id.with_context(skip_sync_employee=True).write(sync_fields)
    
    def _create_indice_history(self, nouvel_indice):
        """Crée un historique de changement d'indice"""
        self.ensure_one()
        self.env['hr.employee.indice.history'].create({
            'employee_id': self.id,
            'date_changement': fields.Date.today(),
            'ancien_indice': self.indice_fp,
            'nouvel_indice': nouvel_indice,
            'motif_changement': self._determine_motif_changement(),
        })
    
    def _determine_motif_changement(self):
        """Détermine le motif du changement d'indice"""
        # Logique pour déterminer le motif basé sur le contexte
        if self.env.context.get('motif_avancement'):
            return 'avancement'
        elif self.env.context.get('motif_promotion'):
            return 'promotion'
        else:
            return 'regularisation'
    
    # ========== ACTIONS MÉTIER ==========
    
    def action_avancement_echelon(self):
        """Action pour l'avancement d'échelon"""
        self.ensure_one()
        if self.echelon_fp >= 10:
            raise UserError(_("L'employé est déjà à l'échelon maximum (10)."))
        
        if not self.categorie_fp:
            raise UserError(_("La catégorie fonction publique doit être définie."))
        
        ancien_echelon = self.echelon_fp
        ancien_indice = self.indice_fp
        
        self.with_context(motif_avancement=True).write({
            'echelon_fp': self.echelon_fp + 1
        })
        
        self.message_post(
            body=_("Avancement d'échelon : %s → %s (Indice : %s → %s)") % (
                ancien_echelon, self.echelon_fp, ancien_indice, self.indice_fp
            )
        )
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Avancement réalisé'),
                'message': _('Avancement d\'échelon de %s : %s → %s') % (
                    self.name, ancien_echelon, self.echelon_fp
                ),
                'type': 'success',
            }
        }
    
    def action_view_formations(self):
        """Action pour voir les formations"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Formations de %s') % self.name,
            'res_model': 'hr.formation.municipale',
            'view_mode': 'tree,form',
            'domain': [('employee_id', '=', self.id)],
            'context': {'default_employee_id': self.id},
        }
    
    def action_view_evaluations(self):
        """Action pour voir les évaluations"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Évaluations de %s') % self.name,
            'res_model': 'hr.evaluation.municipale',
            'view_mode': 'tree,form',
            'domain': [('employee_id', '=', self.id)],
            'context': {'default_employee_id': self.id},
        }
    
    def action_create_evaluation(self):
        """Action pour créer une nouvelle évaluation"""
        self.ensure_one()
        
        # Déterminer l'évaluateur par défaut
        evaluateur = self.parent_id or self.department_id.manager_id
        if not evaluateur:
            # Chercher un responsable RH
            evaluateur = self.env['hr.employee'].search([
                ('job_id.name', 'ilike', 'responsable'),
                ('department_id.name', 'ilike', 'ressources humaines')
            ], limit=1)
        
        context = {
            'default_employee_id': self.id,
            'default_periode_debut': fields.Date.today().replace(month=1, day=1),
            'default_periode_fin': fields.Date.today(),
        }
        
        if evaluateur:
            context['default_evaluateur_id'] = evaluateur.id
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Nouvelle évaluation - %s') % self.name,
            'res_model': 'hr.evaluation.municipale',
            'view_mode': 'form',
            'context': context,
            'target': 'current',
        }
    
    def action_view_indice_history(self):
        """Action pour voir l'historique des indices"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Historique indices - %s') % self.name,
            'res_model': 'hr.employee.indice.history',
            'view_mode': 'tree,form',
            'domain': [('employee_id', '=', self.id)],
            'context': {'default_employee_id': self.id},
        }
    
    def action_check_formations_obligatoires(self):
        """Vérifie les formations obligatoires"""
        self.ensure_one()
        formations_requises = self._get_formations_obligatoires_requises()
        formations_realisees = self.formation_ids.filtered(
            lambda f: f.type_formation == 'obligatoire' and f.state == 'termine'
        ).mapped('formation_type_id')
        
        formations_manquantes = formations_requises - formations_realisees
        
        if formations_manquantes:
            message = _("Formations obligatoires manquantes :\n%s") % '\n'.join(
                f"- {formation.name}" for formation in formations_manquantes
            )
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Formations manquantes'),
                    'message': message,
                    'type': 'warning',
                    'sticky': True,
                }
            }
        else:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Formations conformes'),
                    'message': _('Toutes les formations obligatoires sont suivies.'),
                    'type': 'success',
                }
            }
    
    # ========== MÉTHODES UTILITAIRES ==========
    
    def _get_grille_indices(self):
        """Récupère la grille d'indices depuis la configuration"""
        config_settings = self.env['res.config.settings']
        return config_settings.get_grille_indices()
    
    def _get_indice_position_speciale(self):
        """Calcule l'indice pour positions spéciales"""
        if self.position_speciale == 'detachement':
            return self.indice_fp  # Maintien de l'indice
        elif self.position_speciale == 'disponibilite':
            return 0  # Pas d'indice
        elif self.position_speciale == 'conge_longue_duree':
            return self.indice_fp  # Maintien de l'indice
        else:
            return self.indice_fp
    
    def _get_formations_obligatoires_requises(self):
        """Retourne les formations obligatoires requises"""
        return self.env['hr.formation.type'].search([
            ('is_obligatoire', '=', True),
            ('active', '=', True)
        ])
    
    def _is_matricule_auto_generation_active(self):
        """Vérifie si la génération automatique de matricule est active"""
        return self.env['ir.config_parameter'].sudo().get_param(
            'mairie_rh_plus.matricule_auto_generation', default=True
        )
    
    def _is_sync_citoyen_auto_active(self):
        """Vérifie si la synchronisation automatique avec citoyen est active"""
        return self.env['ir.config_parameter'].sudo().get_param(
            'mairie_rh_plus.sync_citoyen_auto', default=True
        )
    
    def _should_create_citoyen_auto(self):
        """Détermine s'il faut créer automatiquement un citoyen"""
        # Pour l'instant, ne pas créer automatiquement pour éviter les doublons
        # Cette logique peut être affinée selon les besoins
        return False
    
    # ========== MÉTHODES DE RECHERCHE ==========
    
    @api.model
    def search_by_matricule_fp(self, matricule):
        """Recherche un employé par matricule fonction publique"""
        return self.search([('matricule_fonction_publique', '=', matricule)])
    
    @api.model
    def search_by_cni(self, numero_cni):
        """Recherche un employé par numéro CNI"""
        return self.search([('numero_cni', '=', numero_cni)])
    
    @api.model
    def get_employees_by_category(self, categorie_fp):
        """Retourne les employés d'une catégorie donnée"""
        return self.search([('categorie_fp', '=', categorie_fp), ('active', '=', True)])
    
    @api.model
    def get_employees_evaluation_due(self):
        """Retourne les employés dont l'évaluation est due"""
        return self.search([('evaluation_en_retard', '=', True)])
    
    @api.model
    def get_employees_cni_expire(self):
        """Retourne les employés avec CNI expirée ou qui expire bientôt"""
        return self.search(['|', ('cni_expire', '=', True), ('cni_expire_bientot', '=', True)])
    
    @api.model
    def get_employees_formations_non_conformes(self):
        """Retourne les employés avec formations non conformes"""
        return self.search([('formations_conformes', '=', False)])