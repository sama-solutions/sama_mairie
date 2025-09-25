# -*- coding: utf-8 -*-

from datetime import datetime, timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError

class HrMissionMunicipale(models.Model):
    """Gestion des missions et déplacements municipaux"""
    
    _name = 'hr.mission.municipale'
    _description = 'Mission Municipale'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_debut desc'
    _rec_name = 'name'
    
    name = fields.Char(
        string='Référence Mission',
        required=True,
        copy=False,
        readonly=True,
        default='/',
        tracking=True
    )
    
    employee_id = fields.Many2one(
        'hr.employee',
        string='Agent en Mission',
        required=True,
        tracking=True
    )
    
    type_mission = fields.Selection([
        ('service', 'Mission de Service'),
        ('formation', 'Mission de Formation'),
        ('representation', 'Mission de Représentation'),
        ('inspection', 'Mission d\'Inspection'),
        ('expertise', 'Mission d\'Expertise'),
        ('coordination', 'Mission de Coordination'),
        ('autre', 'Autre Mission'),
    ], string='Type de Mission', required=True, tracking=True)
    
    objet_mission = fields.Text(
        string='Objet de la Mission',
        required=True,
        tracking=True,
        help="Description détaillée de l'objet de la mission"
    )
    
    # Dates et durée
    date_debut = fields.Date(
        string='Date de Début',
        required=True,
        tracking=True
    )
    
    date_fin = fields.Date(
        string='Date de Fin',
        required=True,
        tracking=True
    )
    
    duree_jours = fields.Integer(
        string='Durée (jours)',
        compute='_compute_duree_jours',
        store=True
    )
    
    heure_depart = fields.Float(
        string='Heure de Départ',
        help="Heure de départ (format 24h)"
    )
    
    heure_retour = fields.Float(
        string='Heure de Retour Prévue',
        help="Heure de retour prévue (format 24h)"
    )
    
    # Lieu et destination
    lieu_mission = fields.Char(
        string='Lieu de Mission',
        required=True,
        tracking=True
    )
    
    region_mission = fields.Selection([
        ('dakar', 'Dakar'),
        ('thies', 'Thiès'),
        ('saint_louis', 'Saint-Louis'),
        ('diourbel', 'Diourbel'),
        ('louga', 'Louga'),
        ('fatick', 'Fatick'),
        ('kaolack', 'Kaolack'),
        ('kaffrine', 'Kaffrine'),
        ('tambacounda', 'Tambacounda'),
        ('kedougou', 'Kédougou'),
        ('kolda', 'Kolda'),
        ('sedhiou', 'Sédhiou'),
        ('ziguinchor', 'Ziguinchor'),
        ('matam', 'Matam'),
        ('etranger', 'Étranger'),
    ], string='Région/Pays', required=True)
    
    distance_km = fields.Float(
        string='Distance (km)',
        help="Distance aller-retour en kilomètres"
    )
    
    # Autorisation et validation
    demandeur_id = fields.Many2one(
        'hr.employee',
        string='Demandeur',
        default=lambda self: self.env.user.employee_id,
        tracking=True
    )
    
    autorite_approbation = fields.Selection([
        ('chef_service', 'Chef de Service'),
        ('directeur', 'Directeur'),
        ('secretaire_general', 'Secrétaire Général'),
        ('maire', 'Maire'),
    ], string='Autorité d\'Approbation', required=True, default='chef_service')
    
    numero_ordre_mission = fields.Char(
        string='Numéro Ordre de Mission',
        tracking=True,
        help="Numéro de l'ordre de mission officiel"
    )
    
    date_ordre_mission = fields.Date(
        string='Date Ordre de Mission',
        tracking=True
    )
    
    # Transport et logistique
    moyen_transport = fields.Selection([
        ('vehicule_service', 'Véhicule de Service'),
        ('vehicule_personnel', 'Véhicule Personnel'),
        ('transport_commun', 'Transport en Commun'),
        ('avion', 'Avion'),
        ('autre', 'Autre'),
    ], string='Moyen de Transport', required=True, default='vehicule_service')
    
    vehicule_id = fields.Many2one(
        'fleet.vehicle',
        string='Véhicule Assigné',
        help="Véhicule de service assigné à la mission"
    )
    
    chauffeur_id = fields.Many2one(
        'hr.employee',
        string='Chauffeur',
        help="Chauffeur assigné si applicable"
    )
    
    hebergement_requis = fields.Boolean(
        string='Hébergement Requis',
        default=False
    )
    
    type_hebergement = fields.Selection([
        ('hotel', 'Hôtel'),
        ('residence', 'Résidence Officielle'),
        ('famille', 'Famille d\'Accueil'),
        ('autre', 'Autre'),
    ], string='Type d\'Hébergement')
    
    # Budget et frais
    budget_previsionnel = fields.Float(
        string='Budget Prévisionnel',
        help="Budget prévisionnel total de la mission"
    )
    
    frais_transport = fields.Float(
        string='Frais de Transport',
        help="Frais de transport prévisionnels"
    )
    
    frais_hebergement = fields.Float(
        string='Frais d\'Hébergement',
        help="Frais d'hébergement prévisionnels"
    )
    
    frais_repas = fields.Float(
        string='Frais de Repas',
        help="Frais de repas prévisionnels"
    )
    
    autres_frais = fields.Float(
        string='Autres Frais',
        help="Autres frais prévisionnels"
    )
    
    budget_total = fields.Float(
        string='Budget Total',
        compute='_compute_budget_total',
        store=True
    )
    
    # Résultats et suivi
    rapport_mission = fields.Text(
        string='Rapport de Mission',
        help="Rapport détaillé de la mission"
    )
    
    objectifs_atteints = fields.Boolean(
        string='Objectifs Atteints',
        default=False
    )
    
    recommandations = fields.Text(
        string='Recommandations',
        help="Recommandations issues de la mission"
    )
    
    # Frais réels
    frais_reels_transport = fields.Float(
        string='Frais Réels Transport'
    )
    
    frais_reels_hebergement = fields.Float(
        string='Frais Réels Hébergement'
    )
    
    frais_reels_repas = fields.Float(
        string='Frais Réels Repas'
    )
    
    autres_frais_reels = fields.Float(
        string='Autres Frais Réels'
    )
    
    cout_total_reel = fields.Float(
        string='Coût Total Réel',
        compute='_compute_cout_total_reel',
        store=True
    )
    
    ecart_budget = fields.Float(
        string='Écart Budget',
        compute='_compute_ecart_budget',
        store=True,
        help="Différence entre budget prévisionnel et coût réel"
    )
    
    # Workflow
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('demande', 'Demandée'),
        ('approuve', 'Approuvée'),
        ('en_cours', 'En Cours'),
        ('termine', 'Terminée'),
        ('annule', 'Annulée'),
        ('reporte', 'Reportée'),
    ], string='État', default='draft', tracking=True)
    
    # Pièces jointes
    document_ids = fields.Many2many(
        'ir.attachment',
        'mission_document_rel',
        'mission_id',
        'attachment_id',
        string='Documents'
    )
    
    # Champs calculés
    is_mission_longue = fields.Boolean(
        string='Mission Longue',
        compute='_compute_is_mission_longue',
        help="Mission de plus de 7 jours"
    )
    
    is_mission_internationale = fields.Boolean(
        string='Mission Internationale',
        compute='_compute_is_mission_internationale'
    )
    
    en_retard = fields.Boolean(
        string='En Retard',
        compute='_compute_en_retard',
        help="Mission qui devrait être terminée"
    )
    
    @api.depends('date_debut', 'date_fin')
    def _compute_duree_jours(self):
        """Calcule la durée en jours"""
        for record in self:
            if record.date_debut and record.date_fin:
                delta = record.date_fin - record.date_debut
                record.duree_jours = delta.days + 1
            else:
                record.duree_jours = 0
    
    @api.depends('frais_transport', 'frais_hebergement', 'frais_repas', 'autres_frais')
    def _compute_budget_total(self):
        """Calcule le budget total prévisionnel"""
        for record in self:
            record.budget_total = (
                record.frais_transport +
                record.frais_hebergement +
                record.frais_repas +
                record.autres_frais
            )
    
    @api.depends('frais_reels_transport', 'frais_reels_hebergement', 'frais_reels_repas', 'autres_frais_reels')
    def _compute_cout_total_reel(self):
        """Calcule le coût total réel"""
        for record in self:
            record.cout_total_reel = (
                record.frais_reels_transport +
                record.frais_reels_hebergement +
                record.frais_reels_repas +
                record.autres_frais_reels
            )
    
    @api.depends('budget_total', 'cout_total_reel')
    def _compute_ecart_budget(self):
        """Calcule l'écart budgétaire"""
        for record in self:
            record.ecart_budget = record.cout_total_reel - record.budget_total
    
    @api.depends('duree_jours')
    def _compute_is_mission_longue(self):
        """Détermine si c'est une mission longue"""
        for record in self:
            record.is_mission_longue = record.duree_jours > 7
    
    @api.depends('region_mission')
    def _compute_is_mission_internationale(self):
        """Détermine si c'est une mission internationale"""
        for record in self:
            record.is_mission_internationale = record.region_mission == 'etranger'
    
    @api.depends('date_fin', 'state')
    def _compute_en_retard(self):
        """Détermine si la mission est en retard"""
        for record in self:
            if record.state == 'en_cours' and record.date_fin:
                record.en_retard = fields.Date.today() > record.date_fin
            else:
                record.en_retard = False
    
    @api.model
    def create(self, vals):
        """Génère automatiquement la référence"""
        if vals.get('name', '/') == '/':
            vals['name'] = self.env['ir.sequence'].next_by_code('hr.mission.municipale') or '/'
        return super().create(vals)
    
    # Actions workflow
    def action_demander(self):
        """Demander la mission"""
        for record in self:
            if record.state != 'draft':
                raise UserError(_("Seules les missions en brouillon peuvent être demandées."))
            
            record.state = 'demande'
            record.message_post(body=_("Mission demandée"))
    
    def action_approuver(self):
        """Approuver la mission"""
        for record in self:
            if record.state != 'demande':
                raise UserError(_("Seules les missions demandées peuvent être approuvées."))
            
            # Générer le numéro d'ordre de mission
            if not record.numero_ordre_mission:
                record.numero_ordre_mission = self.env['ir.sequence'].next_by_code('hr.ordre.mission') or '/'
                record.date_ordre_mission = fields.Date.today()
            
            record.state = 'approuve'
            record.message_post(body=_("Mission approuvée"))
    
    def action_commencer(self):
        """Commencer la mission"""
        for record in self:
            if record.state != 'approuve':
                raise UserError(_("Seules les missions approuvées peuvent être commencées."))
            
            record.state = 'en_cours'
            record.message_post(body=_("Mission commencée"))
    
    def action_terminer(self):
        """Terminer la mission"""
        for record in self:
            if record.state != 'en_cours':
                raise UserError(_("Seules les missions en cours peuvent être terminées."))
            
            record.state = 'termine'
            record.message_post(body=_("Mission terminée"))
    
    def action_annuler(self):
        """Annuler la mission"""
        for record in self:
            if record.state in ['termine']:
                raise UserError(_("Une mission terminée ne peut pas être annulée."))
            
            record.state = 'annule'
            record.message_post(body=_("Mission annulée"))
    
    def action_reporter(self):
        """Reporter la mission"""
        for record in self:
            if record.state not in ['demande', 'approuve']:
                raise UserError(_("Seules les missions demandées ou approuvées peuvent être reportées."))
            
            return {
                'type': 'ir.actions.act_window',
                'name': _('Reporter la Mission'),
                'res_model': 'hr.mission.report.wizard',
                'view_mode': 'form',
                'target': 'new',
                'context': {'default_mission_id': record.id},
            }
    
    def action_generer_ordre_mission(self):
        """Générer l'ordre de mission"""
        self.ensure_one()
        
        if self.state not in ['approuve', 'en_cours', 'termine']:
            raise UserError(_("La mission doit être approuvée pour générer l'ordre de mission."))
        
        return self.env.ref('mairie_ressources_humaines_plus.action_report_ordre_mission').report_action(self)
    
    def action_saisir_frais_reels(self):
        """Saisir les frais réels"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Frais Réels de Mission'),
            'res_model': 'hr.mission.frais.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_mission_id': self.id},
        }
    
    @api.constrains('date_debut', 'date_fin')
    def _check_dates_coherentes(self):
        """Vérifie la cohérence des dates"""
        for record in self:
            if record.date_fin < record.date_debut:
                raise ValidationError(_("La date de fin doit être postérieure à la date de début."))
    
    @api.constrains('duree_jours')
    def _check_duree_mission(self):
        """Vérifie la durée de la mission"""
        for record in self:
            if record.duree_jours > 365:
                raise ValidationError(_("Une mission ne peut pas dépasser 365 jours."))
    
    @api.constrains('heure_depart', 'heure_retour')
    def _check_heures_valides(self):
        """Vérifie que les heures sont valides"""
        for record in self:
            if record.heure_depart and (record.heure_depart < 0 or record.heure_depart >= 24):
                raise ValidationError(_("L'heure de départ doit être comprise entre 0 et 23:59."))
            if record.heure_retour and (record.heure_retour < 0 or record.heure_retour >= 24):
                raise ValidationError(_("L'heure de retour doit être comprise entre 0 et 23:59."))
    
    @api.model
    def get_missions_en_cours(self):
        """Retourne les missions en cours"""
        return self.search([('state', '=', 'en_cours')])
    
    @api.model
    def get_missions_en_retard(self):
        """Retourne les missions en retard"""
        return self.search([('en_retard', '=', True)])
    
    @api.model
    def get_statistiques_missions(self, date_debut=None, date_fin=None):
        """Retourne les statistiques de missions"""
        domain = []
        if date_debut:
            domain.append(('date_debut', '>=', date_debut))
        if date_fin:
            domain.append(('date_fin', '<=', date_fin))
        
        missions = self.search(domain)
        
        if missions:
            return {
                'total_missions': len(missions),
                'missions_terminees': len(missions.filtered(lambda m: m.state == 'termine')),
                'budget_total_prevu': sum(missions.mapped('budget_total')),
                'cout_total_reel': sum(missions.mapped('cout_total_reel')),
                'ecart_budgetaire_total': sum(missions.mapped('ecart_budget')),
                'duree_moyenne': sum(missions.mapped('duree_jours')) / len(missions),
                'repartition_types': {
                    type_mission: len(missions.filtered(lambda m: m.type_mission == type_mission))
                    for type_mission in ['service', 'formation', 'representation', 'inspection', 'expertise', 'coordination', 'autre']
                },
                'repartition_regions': {
                    region: len(missions.filtered(lambda m: m.region_mission == region))
                    for region in missions.mapped('region_mission')
                }
            }
        else:
            return {
                'total_missions': 0,
                'missions_terminees': 0,
                'budget_total_prevu': 0,
                'cout_total_reel': 0,
                'ecart_budgetaire_total': 0,
                'duree_moyenne': 0,
                'repartition_types': {},
                'repartition_regions': {}
            }