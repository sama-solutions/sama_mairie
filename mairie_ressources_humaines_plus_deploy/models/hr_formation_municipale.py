# -*- coding: utf-8 -*-

from datetime import datetime, timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError

class HrFormationMunicipale(models.Model):
    """Gestion complète des formations municipales"""
    
    _name = 'hr.formation.municipale'
    _description = 'Formation Municipale'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_formation desc'
    _rec_name = 'name'
    
    name = fields.Char(
        string='Nom de la formation',
        required=True,
        tracking=True
    )
    
    employee_id = fields.Many2one(
        'hr.employee',
        string='Employé',
        required=True,
        ondelete='cascade',
        tracking=True
    )
    
    formation_type_id = fields.Many2one(
        'hr.formation.type',
        string='Type de formation',
        required=True
    )
    
    type_formation = fields.Selection(
        related='formation_type_id.type_formation',
        store=True,
        readonly=True
    )
    
    date_formation = fields.Date(
        string='Date de formation',
        required=True,
        default=fields.Date.today,
        tracking=True
    )
    
    date_fin_formation = fields.Date(
        string='Date de fin',
        help="Date de fin de la formation (si différente)"
    )
    
    duree_heures = fields.Float(
        string='Durée (heures)',
        required=True,
        help="Durée totale de la formation en heures"
    )
    
    duree_jours = fields.Float(
        string='Durée (jours)',
        compute='_compute_duree_jours',
        help="Durée en jours (8h = 1 jour)"
    )
    
    organisme_formateur = fields.Char(
        string='Organisme formateur',
        required=True
    )
    
    formateur_nom = fields.Char(
        string='Nom du formateur',
        help="Nom du formateur principal"
    )
    
    lieu_formation = fields.Char(
        string='Lieu de formation'
    )
    
    cout_formation = fields.Float(
        string='Coût formation',
        help="Coût total de la formation"
    )
    
    cout_par_participant = fields.Float(
        string='Coût par participant',
        help="Coût unitaire par participant"
    )
    
    nb_participants = fields.Integer(
        string='Nombre de participants',
        default=1,
        help="Nombre total de participants"
    )
    
    certificat_obtenu = fields.Boolean(
        string='Certificat obtenu',
        default=False,
        tracking=True
    )
    
    note_obtenue = fields.Float(
        string='Note obtenue (/20)',
        help="Note obtenue à l'évaluation"
    )
    
    taux_reussite = fields.Float(
        string='Taux de réussite (%)',
        help="Taux de réussite de la formation"
    )
    
    notes = fields.Text(
        string='Notes et observations'
    )
    
    objectifs = fields.Text(
        string='Objectifs de la formation'
    )
    
    competences_acquises = fields.Text(
        string='Compétences acquises'
    )
    
    state = fields.Selection([
        ('planifie', 'Planifiée'),
        ('confirmee', 'Confirmée'),
        ('en_cours', 'En cours'),
        ('termine', 'Terminée'),
        ('annule', 'Annulée'),
        ('reporte', 'Reportée'),
    ], string='État', default='planifie', tracking=True)
    
    # Pièces jointes
    certificat_ids = fields.Many2many(
        'ir.attachment',
        'formation_certificat_rel',
        'formation_id',
        'attachment_id',
        string='Certificats'
    )
    
    support_ids = fields.Many2many(
        'ir.attachment',
        'formation_support_rel',
        'formation_id',
        'attachment_id',
        string='Supports de formation'
    )
    
    evaluation_ids = fields.Many2many(
        'ir.attachment',
        'formation_evaluation_rel',
        'formation_id',
        'attachment_id',
        string='Évaluations'
    )
    
    # Champs calculés
    is_obligatoire = fields.Boolean(
        related='formation_type_id.is_obligatoire',
        store=True,
        readonly=True
    )
    
    is_en_retard = fields.Boolean(
        string='En retard',
        compute='_compute_is_en_retard',
        help="Formation planifiée en retard"
    )
    
    is_expire = fields.Boolean(
        string='Formation expirée',
        compute='_compute_is_expire',
        help="Formation à recycler selon la périodicité"
    )
    
    prochaine_formation_due = fields.Date(
        string='Prochaine formation due',
        compute='_compute_prochaine_formation_due',
        help="Date de la prochaine formation selon la périodicité"
    )
    
    duree_validite_mois = fields.Integer(
        related='formation_type_id.periodicite_mois',
        readonly=True,
        help="Durée de validité en mois"
    )
    
    # ========== MÉTHODES DE CALCUL ==========
    
    @api.depends('duree_heures')
    def _compute_duree_jours(self):
        """Calcule la durée en jours (8h = 1 jour)"""
        for record in self:
            if record.duree_heures:
                record.duree_jours = record.duree_heures / 8.0
            else:
                record.duree_jours = 0
    
    @api.depends('date_formation', 'state')
    def _compute_is_en_retard(self):
        """Détermine si la formation est en retard"""
        for record in self:
            if record.state in ['planifie', 'confirmee'] and record.date_formation:
                record.is_en_retard = record.date_formation < fields.Date.today()
            else:
                record.is_en_retard = False
    
    @api.depends('date_formation', 'state', 'formation_type_id.periodicite_mois')
    def _compute_is_expire(self):
        """Détermine si la formation est expirée (à recycler)"""
        for record in self:
            if (record.state == 'termine' and 
                record.formation_type_id.periodicite_mois > 0 and 
                record.date_formation):
                
                date_expiration = record.date_formation + timedelta(
                    days=record.formation_type_id.periodicite_mois * 30
                )
                record.is_expire = fields.Date.today() > date_expiration
            else:
                record.is_expire = False
    
    @api.depends('date_formation', 'formation_type_id.periodicite_mois', 'state')
    def _compute_prochaine_formation_due(self):
        """Calcule la date de la prochaine formation selon la périodicité"""
        for record in self:
            if (record.state == 'termine' and 
                record.formation_type_id.periodicite_mois > 0 and 
                record.date_formation):
                
                record.prochaine_formation_due = record.date_formation + timedelta(
                    days=record.formation_type_id.periodicite_mois * 30
                )
            else:
                record.prochaine_formation_due = False
    
    # ========== CONTRAINTES ==========
    
    @api.constrains('note_obtenue')
    def _check_note_obtenue(self):
        """Vérifie que la note est valide"""
        for record in self:
            if record.note_obtenue and (record.note_obtenue < 0 or record.note_obtenue > 20):
                raise ValidationError(_("La note doit être comprise entre 0 et 20."))
    
    @api.constrains('taux_reussite')
    def _check_taux_reussite(self):
        """Vérifie que le taux de réussite est valide"""
        for record in self:
            if record.taux_reussite and (record.taux_reussite < 0 or record.taux_reussite > 100):
                raise ValidationError(_("Le taux de réussite doit être compris entre 0 et 100."))
    
    @api.constrains('duree_heures')
    def _check_duree_heures(self):
        """Vérifie que la durée est positive"""
        for record in self:
            if record.duree_heures <= 0:
                raise ValidationError(_("La durée de la formation doit être positive."))
    
    @api.constrains('date_formation', 'date_fin_formation')
    def _check_dates_formation(self):
        """Vérifie la cohérence des dates"""
        for record in self:
            if record.date_fin_formation and record.date_formation:
                if record.date_fin_formation < record.date_formation:
                    raise ValidationError(_(
                        "La date de fin doit être postérieure à la date de début."
                    ))
    
    @api.constrains('cout_formation', 'cout_par_participant', 'nb_participants')
    def _check_cout_coherence(self):
        """Vérifie la cohérence des coûts"""
        for record in self:
            if (record.cout_formation and record.cout_par_participant and 
                record.nb_participants and record.nb_participants > 0):
                
                cout_calcule = record.cout_par_participant * record.nb_participants
                if abs(record.cout_formation - cout_calcule) > 0.01:  # Tolérance de 1 centime
                    raise ValidationError(_(
                        "Le coût total (%s) ne correspond pas au calcul "
                        "(coût par participant × nombre de participants = %s)."
                    ) % (record.cout_formation, cout_calcule))
    
    # ========== MÉTHODES CRUD ==========
    
    @api.model
    def create(self, vals):
        """Création avec vérifications et notifications"""
        formation = super().create(vals)
        
        # Notification à l'employé si formation obligatoire
        if formation.is_obligatoire:
            formation._notify_employee_formation_obligatoire()
        
        # Vérifier si cette formation complète les formations obligatoires
        if formation.state == 'termine' and formation.is_obligatoire:
            formation.employee_id._check_formations_obligatoires_completes()
        
        return formation
    
    def write(self, vals):
        """Mise à jour avec notifications"""
        result = super().write(vals)
        
        # Si passage à l'état terminé
        if vals.get('state') == 'termine':
            for record in self:
                record._on_formation_terminee()
        
        # Si changement de date pour formation planifiée
        if 'date_formation' in vals:
            for record in self:
                if record.state in ['planifie', 'confirmee']:
                    record._notify_date_change()
        
        return result
    
    # ========== ACTIONS WORKFLOW ==========
    
    def action_confirmer(self):
        """Confirmer la formation"""
        for record in self:
            if record.state != 'planifie':
                raise UserError(_("Seules les formations planifiées peuvent être confirmées."))
            
            record.state = 'confirmee'
            record.message_post(body=_("Formation confirmée"))
            record._notify_employee_formation_confirmee()
    
    def action_commencer(self):
        """Commencer la formation"""
        for record in self:
            if record.state not in ['planifie', 'confirmee']:
                raise UserError(_("La formation doit être planifiée ou confirmée pour commencer."))
            
            record.state = 'en_cours'
            record.message_post(body=_("Formation commencée"))
    
    def action_terminer(self):
        """Terminer la formation"""
        for record in self:
            if record.state != 'en_cours':
                raise UserError(_("Seules les formations en cours peuvent être terminées."))
            
            record.state = 'termine'
            record.message_post(body=_("Formation terminée"))
            record._on_formation_terminee()
    
    def action_annuler(self):
        """Annuler la formation"""
        for record in self:
            if record.state in ['termine']:
                raise UserError(_("Une formation terminée ne peut pas être annulée."))
            
            record.state = 'annule'
            record.message_post(body=_("Formation annulée"))
            record._notify_employee_formation_annulee()
    
    def action_reporter(self):
        """Reporter la formation"""
        for record in self:
            if record.state not in ['planifie', 'confirmee']:
                raise UserError(_("Seules les formations planifiées ou confirmées peuvent être reportées."))
            
            record.state = 'reporte'
            record.message_post(body=_("Formation reportée"))
    
    def action_replanifier(self):
        """Replanifier une formation reportée ou annulée"""
        for record in self:
            if record.state not in ['reporte', 'annule']:
                raise UserError(_("Seules les formations reportées ou annulées peuvent être replanifiées."))
            
            record.state = 'planifie'
            record.message_post(body=_("Formation replanifiée"))
    
    # ========== MÉTHODES MÉTIER ==========
    
    def _on_formation_terminee(self):
        """Actions à effectuer quand une formation est terminée"""
        self.ensure_one()
        
        # Vérifier si toutes les formations obligatoires sont faites
        if self.is_obligatoire:
            self.employee_id._check_formations_obligatoires_completes()
        
        # Planifier la prochaine formation si périodique
        if self.formation_type_id.periodicite_mois > 0:
            self._planifier_prochaine_formation()
        
        # Notification de fin de formation
        self._notify_employee_formation_terminee()
    
    def _planifier_prochaine_formation(self):
        """Planifie automatiquement la prochaine formation selon la périodicité"""
        self.ensure_one()
        
        if self.formation_type_id.periodicite_mois > 0:
            prochaine_date = self.date_formation + timedelta(
                days=self.formation_type_id.periodicite_mois * 30
            )
            
            # Créer une nouvelle formation planifiée
            self.copy({
                'date_formation': prochaine_date,
                'state': 'planifie',
                'certificat_obtenu': False,
                'note_obtenue': 0,
                'notes': _("Formation de recyclage automatiquement planifiée"),
            })
    
    def _notify_employee_formation_obligatoire(self):
        """Notifie l'employé d'une formation obligatoire"""
        self.ensure_one()
        
        self.activity_schedule(
            'mail.mail_activity_data_todo',
            user_id=self.employee_id.user_id.id if self.employee_id.user_id else False,
            summary=_("Formation obligatoire planifiée"),
            note=_("Une formation obligatoire '%s' a été planifiée pour le %s.") % (
                self.name, self.date_formation
            ),
            date_deadline=self.date_formation
        )
    
    def _notify_employee_formation_confirmee(self):
        """Notifie l'employé de la confirmation de formation"""
        self.ensure_one()
        
        if self.employee_id.user_id:
            self.message_post(
                body=_("Formation confirmée pour %s le %s") % (self.employee_id.name, self.date_formation),
                partner_ids=[self.employee_id.user_id.partner_id.id]
            )
    
    def _notify_employee_formation_terminee(self):
        """Notifie l'employé de la fin de formation"""
        self.ensure_one()
        
        message = _("Formation '%s' terminée avec succès") % self.name
        if self.certificat_obtenu:
            message += _(" - Certificat obtenu")
        if self.note_obtenue:
            message += _(" - Note : %s/20") % self.note_obtenue
        
        self.message_post(body=message)
    
    def _notify_employee_formation_annulee(self):
        """Notifie l'employé de l'annulation de formation"""
        self.ensure_one()
        
        if self.employee_id.user_id:
            self.message_post(
                body=_("Formation '%s' annulée") % self.name,
                partner_ids=[self.employee_id.user_id.partner_id.id]
            )
    
    def _notify_date_change(self):
        """Notifie l'employé du changement de date"""
        self.ensure_one()
        
        if self.employee_id.user_id:
            self.message_post(
                body=_("Date de formation modifiée : %s") % self.date_formation,
                partner_ids=[self.employee_id.user_id.partner_id.id]
            )
    
    # ========== MÉTHODES DE RECHERCHE ==========
    
    @api.model
    def get_formations_en_retard(self):
        """Retourne les formations en retard"""
        return self.search([('is_en_retard', '=', True)])
    
    @api.model
    def get_formations_a_recycler(self):
        """Retourne les formations à recycler"""
        return self.search([('is_expire', '=', True)])
    
    @api.model
    def get_formations_obligatoires_manquantes(self, employee_id):
        """Retourne les formations obligatoires manquantes pour un employé"""
        employee = self.env['hr.employee'].browse(employee_id)
        formations_requises = employee._get_formations_obligatoires_requises()
        formations_realisees = employee.formation_ids.filtered(
            lambda f: f.type_formation == 'obligatoire' and f.state == 'termine'
        ).mapped('formation_type_id')
        
        return formations_requises - formations_realisees
    
    @api.model
    def get_statistiques_formations(self, date_debut=None, date_fin=None):
        """Retourne les statistiques de formations sur une période"""
        domain = []
        if date_debut:
            domain.append(('date_formation', '>=', date_debut))
        if date_fin:
            domain.append(('date_formation', '<=', date_fin))
        
        formations = self.search(domain)
        
        return {
            'total_formations': len(formations),
            'formations_terminees': len(formations.filtered(lambda f: f.state == 'termine')),
            'formations_obligatoires': len(formations.filtered(lambda f: f.is_obligatoire)),
            'taux_reussite_moyen': sum(formations.mapped('taux_reussite')) / len(formations) if formations else 0,
            'cout_total': sum(formations.mapped('cout_formation')),
            'duree_totale_heures': sum(formations.mapped('duree_heures')),
        }
    
    # ========== ACTIONS RAPIDES ==========
    
    def action_marquer_certificat_obtenu(self):
        """Marque le certificat comme obtenu"""
        for record in self:
            record.certificat_obtenu = True
            record.message_post(body=_("Certificat marqué comme obtenu"))
    
    def action_generer_rapport_formation(self):
        """Génère un rapport de formation"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.report',
            'report_name': 'mairie_ressources_humaines_plus.rapport_formation',
            'report_type': 'qweb-pdf',
            'data': {'formation_id': self.id},
            'context': self.env.context,
        }