# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)

class MaintenanceEquipmentInheritMunicipal(models.Model):
    """Extension du modèle maintenance.equipment pour les équipements municipaux"""
    
    _inherit = 'maintenance.equipment'
    _description = 'Extension Équipement pour Maintenance Municipale'
    
    # ===== CLASSIFICATION MUNICIPALE =====
    maint_is_municipal = fields.Boolean(
        'Équipement Municipal',
        default=False,
        help="Indique si cet équipement appartient à la municipalité"
    )
    
    maint_categorie_municipale = fields.Selection([
        ('voirie', 'Équipement Voirie'),
        ('eclairage', 'Éclairage Public'),
        ('batiment', 'Bâtiment Municipal'),
        ('espaces_verts', 'Espaces Verts'),
        ('assainissement', 'Assainissement'),
        ('signalisation', 'Signalisation'),
        ('vehicule', 'Véhicule Municipal'),
        ('informatique', 'Équipement Informatique'),
        ('mobilier', 'Mobilier Urbain'),
        ('securite', 'Équipement Sécurité')
    ], string='Catégorie Municipale')
    
    maint_sous_categorie = fields.Selection([
        # Voirie
        ('lampadaire', 'Lampadaire'),
        ('feu_circulation', 'Feu de Circulation'),
        ('panneau_signalisation', 'Panneau Signalisation'),
        # Espaces verts
        ('tondeuse', 'Tondeuse'),
        ('arrosage', 'Système Arrosage'),
        ('jeux_enfants', 'Jeux pour Enfants'),
        # Bâtiment
        ('climatisation', 'Climatisation'),
        ('groupe_electrogene', 'Groupe Électrogène'),
        ('ascenseur', 'Ascenseur'),
        # Assainissement
        ('pompe', 'Pompe'),
        ('station_epuration', 'Station Épuration'),
        ('fontaine', 'Fontaine Publique'),
        # Mobilier
        ('banc', 'Banc Public'),
        ('poubelle', 'Poubelle'),
        ('abri_bus', 'Abri Bus')
    ], string='Sous-Catégorie')
    
    # ===== LOCALISATION MUNICIPALE =====
    maint_commune_id = fields.Many2one(
        'mairie.commune',
        'Commune',
        help="Commune propriétaire de l'équipement"
    )
    
    maint_infrastructure_id = fields.Many2one(
        'mairie.infrastructure',
        'Infrastructure Municipale',
        help="Infrastructure municipale où se trouve l'équipement"
    )
    
    maint_zone_municipale = fields.Char(
        'Zone Municipale',
        help="Zone ou secteur municipal (ex: Centre-ville, Zone industrielle)"
    )
    
    maint_coordonnees_gps = fields.Text(
        'Coordonnées GPS',
        help="Coordonnées GPS précises de l'équipement"
    )
    
    maint_adresse_precise = fields.Char(
        'Adresse Précise',
        help="Adresse exacte de l'équipement"
    )
    
    maint_accessibilite = fields.Selection([
        ('facile', 'Accès Facile'),
        ('moyen', 'Accès Moyen'),
        ('difficile', 'Accès Difficile'),
        ('special', 'Accès Spécialisé Requis')
    ], string='Accessibilité', default='facile')
    
    # ===== SPÉCIFICITÉS CLIMATIQUES SÉNÉGALAISES =====
    maint_resistance_climatique = fields.Selection([
        ('faible', 'Faible (Intérieur Protégé)'),
        ('moyenne', 'Moyenne (Extérieur Protégé)'),
        ('forte', 'Forte (Extérieur Standard)'),
        ('renforcee', 'Renforcée (Conditions Extrêmes)')
    ], string='Résistance Climatique', default='moyenne')
    
    maint_adaptation_locale = fields.Boolean(
        'Adaptation Locale',
        default=False,
        help="Équipement adapté aux conditions locales sénégalaises"
    )
    
    maint_resistance_poussiere = fields.Boolean(
        'Résistance Poussière',
        default=False,
        help="Équipement résistant à la poussière (harmattan)"
    )
    
    maint_resistance_humidite = fields.Boolean(
        'Résistance Humidité',
        default=False,
        help="Équipement résistant à l'humidité (hivernage)"
    )
    
    maint_protection_solaire = fields.Boolean(
        'Protection Solaire',
        default=False,
        help="Protection contre les rayons UV intenses"
    )
    
    # ===== APPROVISIONNEMENT LOCAL =====
    maint_fournisseur_local = fields.Boolean(
        'Fournisseur Local Disponible',
        default=False,
        help="Fournisseur disponible localement au Sénégal"
    )
    
    maint_pieces_locales = fields.Boolean(
        'Pièces Détachées Locales',
        default=False,
        help="Pièces détachées disponibles localement"
    )
    
    maint_technicien_local = fields.Boolean(
        'Technicien Local Disponible',
        default=False,
        help="Technicien qualifié disponible localement"
    )
    
    maint_delai_approvisionnement = fields.Integer(
        'Délai Approvisionnement (jours)',
        default=30,
        help="Délai moyen d'approvisionnement en pièces détachées"
    )
    
    # ===== IMPACT SUR SERVICE PUBLIC =====
    maint_impact_service = fields.Selection([
        ('aucun', 'Aucun Impact'),
        ('faible', 'Impact Faible'),
        ('moyen', 'Impact Moyen'),
        ('fort', 'Impact Fort'),
        ('critique', 'Impact Critique')
    ], string='Impact Service Public', default='moyen')
    
    maint_citoyens_impactes = fields.Integer(
        'Nombre Citoyens Impactés',
        default=0,
        help="Estimation du nombre de citoyens affectés en cas de panne"
    )
    
    maint_services_dependants = fields.Text(
        'Services Dépendants',
        help="Services municipaux dépendants de cet équipement"
    )
    
    maint_alternative_disponible = fields.Boolean(
        'Alternative Disponible',
        default=False,
        help="Équipement de remplacement disponible"
    )
    
    # ===== COÛTS MUNICIPAUX =====
    maint_cout_acquisition = fields.Monetary(
        'Coût Acquisition Municipal',
        currency_field='currency_id',
        help="Coût d'acquisition par la municipalité"
    )
    
    maint_cout_maintenance_annuel = fields.Monetary(
        'Coût Maintenance Annuel Estimé',
        currency_field='currency_id',
        help="Coût annuel estimé de maintenance"
    )
    
    maint_budget_alloue = fields.Monetary(
        'Budget Maintenance Alloué',
        currency_field='currency_id',
        help="Budget annuel alloué pour la maintenance"
    )
    
    maint_cout_reel_annuel = fields.Monetary(
        'Coût Réel Annuel',
        compute='_compute_cout_reel_annuel',
        store=True,
        currency_field='currency_id',
        help="Coût réel de maintenance sur l'année"
    )
    
    maint_ecart_budgetaire = fields.Monetary(
        'Écart Budgétaire',
        compute='_compute_ecart_budgetaire',
        store=True,
        currency_field='currency_id'
    )
    
    # ===== PLANIFICATION MAINTENANCE =====
    maint_frequence_preventive = fields.Selection([
        ('hebdomadaire', 'Hebdomadaire'),
        ('mensuelle', 'Mensuelle'),
        ('trimestrielle', 'Trimestrielle'),
        ('semestrielle', 'Semestrielle'),
        ('annuelle', 'Annuelle')
    ], string='Fréquence Maintenance Préventive', default='trimestrielle')
    
    maint_derniere_maintenance = fields.Date(
        'Dernière Maintenance',
        compute='_compute_derniere_maintenance',
        store=True
    )
    
    maint_prochaine_maintenance = fields.Date(
        'Prochaine Maintenance Programmée',
        compute='_compute_prochaine_maintenance',
        store=True
    )
    
    maint_alerte_maintenance = fields.Boolean(
        'Alerte Maintenance',
        compute='_compute_alerte_maintenance',
        help="Alerte si maintenance due dans moins de 7 jours"
    )
    
    maint_jours_avant_maintenance = fields.Integer(
        'Jours Avant Maintenance',
        compute='_compute_jours_avant_maintenance'
    )
    
    # ===== HISTORIQUE ET STATISTIQUES =====
    maint_nb_pannes_annee = fields.Integer(
        'Nombre Pannes Année',
        compute='_compute_nb_pannes_annee',
        store=True,
        help="Nombre de pannes sur l'année en cours"
    )
    
    maint_mtbf_heures = fields.Float(
        'MTBF (heures)',
        compute='_compute_mtbf',
        store=True,
        help="Temps moyen entre pannes"
    )
    
    maint_disponibilite_pourcentage = fields.Float(
        'Disponibilité (%)',
        compute='_compute_disponibilite',
        store=True,
        help="Pourcentage de disponibilité de l'équipement"
    )
    
    maint_fiabilite_note = fields.Selection([
        ('1', 'Très Faible'),
        ('2', 'Faible'),
        ('3', 'Moyenne'),
        ('4', 'Bonne'),
        ('5', 'Excellente')
    ], string='Note Fiabilité', compute='_compute_fiabilite_note', store=True)
    
    # ===== RELATIONS =====
    maint_responsable_id = fields.Many2one(
        'hr.employee',
        'Responsable Équipement',
        domain=[('department_id.name', 'ilike', 'technique')],
        help="Agent responsable de cet équipement"
    )
    
    maint_equipe_maintenance_ids = fields.Many2many(
        'hr.employee',
        'equipment_maintenance_team_rel',
        'equipment_id',
        'employee_id',
        'Équipe Maintenance',
        domain=[('department_id.name', 'ilike', 'technique')]
    )
    
    # ===== MÉTHODES CALCULÉES =====
    @api.depends('maintenance_request_ids.cost')
    def _compute_cout_reel_annuel(self):
        """Calcul du coût réel annuel de maintenance"""
        for equipment in self:
            if equipment.maint_is_municipal:
                current_year = fields.Date.today().year
                requests = equipment.maintenance_request_ids.filtered(
                    lambda r: r.request_date and r.request_date.year == current_year and r.stage_id.done
                )
                equipment.maint_cout_reel_annuel = sum(requests.mapped('cost'))
            else:
                equipment.maint_cout_reel_annuel = 0.0
    
    @api.depends('maint_budget_alloue', 'maint_cout_reel_annuel')
    def _compute_ecart_budgetaire(self):
        """Calcul de l'écart budgétaire"""
        for equipment in self:
            equipment.maint_ecart_budgetaire = (equipment.maint_budget_alloue or 0.0) - (equipment.maint_cout_reel_annuel or 0.0)
    
    @api.depends('maintenance_request_ids.request_date')
    def _compute_derniere_maintenance(self):
        """Calcul de la date de dernière maintenance"""
        for equipment in self:
            if equipment.maintenance_request_ids:
                last_request = equipment.maintenance_request_ids.filtered(
                    lambda r: r.stage_id.done
                ).sorted('request_date', reverse=True)
                equipment.maint_derniere_maintenance = last_request[0].request_date if last_request else False
            else:
                equipment.maint_derniere_maintenance = False
    
    @api.depends('maint_derniere_maintenance', 'maint_frequence_preventive')
    def _compute_prochaine_maintenance(self):
        """Calcul de la prochaine maintenance"""
        for equipment in self:
            if equipment.maint_derniere_maintenance and equipment.maint_frequence_preventive:
                deltas = {
                    'hebdomadaire': 7,
                    'mensuelle': 30,
                    'trimestrielle': 90,
                    'semestrielle': 180,
                    'annuelle': 365
                }
                delta_days = deltas.get(equipment.maint_frequence_preventive, 90)
                equipment.maint_prochaine_maintenance = equipment.maint_derniere_maintenance + timedelta(days=delta_days)
            else:
                equipment.maint_prochaine_maintenance = False
    
    @api.depends('maint_prochaine_maintenance')
    def _compute_alerte_maintenance(self):
        """Calcul alerte maintenance"""
        today = fields.Date.today()
        for equipment in self:
            if equipment.maint_prochaine_maintenance:
                delta = equipment.maint_prochaine_maintenance - today
                equipment.maint_alerte_maintenance = delta.days <= 7
            else:
                equipment.maint_alerte_maintenance = False
    
    @api.depends('maint_prochaine_maintenance')
    def _compute_jours_avant_maintenance(self):
        """Calcul jours avant maintenance"""
        today = fields.Date.today()
        for equipment in self:
            if equipment.maint_prochaine_maintenance:
                delta = equipment.maint_prochaine_maintenance - today
                equipment.maint_jours_avant_maintenance = delta.days
            else:
                equipment.maint_jours_avant_maintenance = 0
    
    @api.depends('maintenance_request_ids.request_date')
    def _compute_nb_pannes_annee(self):
        """Calcul nombre de pannes sur l'année"""
        for equipment in self:
            current_year = fields.Date.today().year
            pannes = equipment.maintenance_request_ids.filtered(
                lambda r: r.request_date and r.request_date.year == current_year and r.maintenance_type == 'corrective'
            )
            equipment.maint_nb_pannes_annee = len(pannes)
    
    @api.depends('maint_nb_pannes_annee')
    def _compute_mtbf(self):
        """Calcul MTBF (Mean Time Between Failures)"""
        for equipment in self:
            if equipment.maint_nb_pannes_annee > 0:
                # Estimation basée sur 8760 heures par an
                equipment.maint_mtbf_heures = 8760 / equipment.maint_nb_pannes_annee
            else:
                equipment.maint_mtbf_heures = 8760  # Pas de panne = MTBF = 1 an
    
    @api.depends('maintenance_request_ids')
    def _compute_disponibilite(self):
        """Calcul pourcentage de disponibilité"""
        for equipment in self:
            current_year = fields.Date.today().year
            requests = equipment.maintenance_request_ids.filtered(
                lambda r: r.request_date and r.request_date.year == current_year
            )
            
            if requests:
                total_downtime = sum(r.duration or 0 for r in requests)
                # Estimation 8760 heures par an
                equipment.maint_disponibilite_pourcentage = max(0, (8760 - total_downtime) / 8760 * 100)
            else:
                equipment.maint_disponibilite_pourcentage = 100.0
    
    @api.depends('maint_disponibilite_pourcentage', 'maint_nb_pannes_annee')
    def _compute_fiabilite_note(self):
        """Calcul note de fiabilité"""
        for equipment in self:
            if equipment.maint_disponibilite_pourcentage >= 95 and equipment.maint_nb_pannes_annee <= 2:
                equipment.maint_fiabilite_note = '5'
            elif equipment.maint_disponibilite_pourcentage >= 90 and equipment.maint_nb_pannes_annee <= 4:
                equipment.maint_fiabilite_note = '4'
            elif equipment.maint_disponibilite_pourcentage >= 80 and equipment.maint_nb_pannes_annee <= 8:
                equipment.maint_fiabilite_note = '3'
            elif equipment.maint_disponibilite_pourcentage >= 70:
                equipment.maint_fiabilite_note = '2'
            else:
                equipment.maint_fiabilite_note = '1'
    
    # ===== MÉTHODES MÉTIER =====
    @api.model
    def get_equipements_critiques(self):
        """Retourne les équipements critiques nécessitant attention"""
        return self.search([
            ('maint_is_municipal', '=', True),
            ('maint_impact_service', 'in', ['fort', 'critique']),
            '|',
            ('maint_alerte_maintenance', '=', True),
            ('maintenance_state', 'in', ['maintenance', 'broken'])
        ])
    
    def action_planifier_maintenance_preventive(self):
        """Planifier maintenance préventive selon criticité"""
        for equipment in self:
            if equipment.maint_is_municipal:
                # Calcul délai selon impact
                if equipment.maint_impact_service == 'critique':
                    delai_jours = 7
                elif equipment.maint_impact_service == 'fort':
                    delai_jours = 15
                else:
                    delai_jours = 30
                
                # Création demande maintenance
                request_vals = {
                    'name': f"Maintenance préventive - {equipment.name}",
                    'equipment_id': equipment.id,
                    'maintenance_type': 'preventive',
                    'schedule_date': fields.Date.today() + timedelta(days=delai_jours),
                    'priority': '1' if equipment.maint_impact_service == 'critique' else '2',
                    'description': f"Maintenance préventive programmée selon fréquence {equipment.maint_frequence_preventive}",
                    'maint_source_demande': 'preventif',
                    'maint_niveau_urgence': 'critique' if equipment.maint_impact_service == 'critique' else 'normal'
                }
                
                self.env['maintenance.request'].create(request_vals)
                
                equipment.message_post(
                    body=_("Maintenance préventive planifiée pour le %s") % (fields.Date.today() + timedelta(days=delai_jours)),
                    message_type='notification'
                )
    
    def action_creer_demande_urgente(self):
        """Créer une demande de maintenance urgente"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Demande Maintenance Urgente'),
            'res_model': 'maintenance.request',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_equipment_id': self.id,
                'default_maintenance_type': 'corrective',
                'default_priority': '1',
                'default_maint_niveau_urgence': 'urgente',
                'default_maint_source_demande': 'urgence',
                'default_name': f"Urgence - {self.name}",
            }
        }
    
    def action_voir_historique_maintenance(self):
        """Voir l'historique de maintenance"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.act_window',
            'name': _('Historique Maintenance - %s') % self.name,
            'res_model': 'maintenance.request',
            'view_mode': 'tree,form',
            'domain': [('equipment_id', '=', self.id)],
            'context': {'default_equipment_id': self.id}
        }
    
    def action_generer_rapport_equipement(self):
        """Générer rapport détaillé de l'équipement"""
        self.ensure_one()
        
        return {
            'type': 'ir.actions.report',
            'report_name': 'mairie_services_techniques.report_equipment_municipal',
            'report_type': 'qweb-pdf',
            'data': {'equipment_id': self.id},
            'context': self.env.context,
        }
    
    # ===== MÉTHODES AUTOMATIQUES =====
    @api.model
    def schedule_preventive_maintenance(self):
        """Méthode appelée par cron pour planifier maintenance préventive"""
        equipements_a_maintenir = self.search([
            ('maint_is_municipal', '=', True),
            ('maint_alerte_maintenance', '=', True),
            ('maintenance_state', '!=', 'broken')
        ])
        
        for equipment in equipements_a_maintenir:
            # Vérifier qu'il n'y a pas déjà une demande en cours
            demande_existante = self.env['maintenance.request'].search([
                ('equipment_id', '=', equipment.id),
                ('stage_id.done', '=', False),
                ('maintenance_type', '=', 'preventive')
            ])
            
            if not demande_existante:
                equipment.action_planifier_maintenance_preventive()
        
        _logger.info(f"Maintenance préventive planifiée pour {len(equipements_a_maintenir)} équipements")
    
    # ===== CONTRAINTES =====
    @api.constrains('maint_cout_acquisition', 'maint_budget_alloue')
    def _check_couts_positifs(self):
        """Vérifier que les coûts sont positifs"""
        for equipment in self:
            if equipment.maint_is_municipal:
                if equipment.maint_cout_acquisition and equipment.maint_cout_acquisition < 0:
                    raise ValidationError(_("Le coût d'acquisition doit être positif."))
                if equipment.maint_budget_alloue and equipment.maint_budget_alloue < 0:
                    raise ValidationError(_("Le budget alloué doit être positif."))
    
    @api.constrains('maint_citoyens_impactes')
    def _check_citoyens_impactes(self):
        """Vérifier cohérence nombre citoyens impactés"""
        for equipment in self:
            if equipment.maint_citoyens_impactes < 0:
                raise ValidationError(_("Le nombre de citoyens impactés ne peut pas être négatif."))


class MaintenanceRequestInheritMunicipal(models.Model):
    """Extension du modèle maintenance.request pour les demandes municipales"""
    
    _inherit = 'maintenance.request'
    _description = 'Extension Demande Maintenance Municipale'
    
    # ===== SOURCE ET CONTEXTE MUNICIPAL =====
    maint_source_demande = fields.Selection([
        ('citoyen', 'Signalement Citoyen'),
        ('agent', 'Agent Municipal'),
        ('inspection', 'Inspection Programmée'),
        ('preventif', 'Maintenance Préventive'),
        ('urgence', 'Urgence Détectée'),
        ('automatique', 'Détection Automatique')
    ], string='Source Demande', default='agent')
    
    # ===== SIGNALEMENT CITOYEN =====
    maint_citoyen_signalant_id = fields.Many2one(
        'mairie.citoyen',
        'Citoyen Signalant',
        help="Citoyen ayant signalé le problème"
    )
    
    maint_canal_signalement = fields.Selection([
        ('telephone', 'Téléphone'),
        ('guichet', 'Guichet Physique'),
        ('web', 'Site Web Municipal'),
        ('mobile', 'Application Mobile'),
        ('courrier', 'Courrier'),
        ('email', 'Email')
    ], string='Canal Signalement')
    
    maint_signalement_id = fields.Many2one(
        'mairie.signalement',
        'Signalement Origine',
        help="Signalement citoyen à l'origine de cette demande"
    )
    
    # ===== URGENCE MUNICIPALE SPÉCIALISÉE =====
    maint_niveau_urgence = fields.Selection([
        ('routine', 'Routine (> 1 mois)'),
        ('normal', 'Normal (1-2 semaines)'),
        ('urgent', 'Urgent (2-7 jours)'),
        ('critique', 'Critique (< 48h)'),
        ('urgence_absolue', 'Urgence Absolue (< 4h)')
    ], string='Niveau Urgence Municipal', default='normal', tracking=True)
    
    maint_delai_max_heures = fields.Integer(
        'Délai Maximum Intervention (heures)',
        compute='_compute_delai_max',
        store=True,
        help="Délai maximum selon niveau d'urgence"
    )
    
    maint_delai_ecoule = fields.Boolean(
        'Délai Écoulé',
        compute='_compute_delai_ecoule',
        help="Indique si le délai maximum est dépassé"
    )
    
    # ===== IMPACT CITOYEN =====
    maint_citoyens_concernes = fields.Integer(
        'Citoyens Concernés',
        default=0,
        help="Nombre de citoyens affectés par cette panne"
    )
    
    maint_services_impactes = fields.Text(
        'Services Municipaux Impactés',
        help="Services municipaux affectés par cette panne"
    )
    
    maint_mesures_temporaires = fields.Text(
        'Mesures Temporaires Prises',
        help="Mesures temporaires mises en place en attendant la réparation"
    )
    
    maint_impact_economique = fields.Monetary(
        'Impact Économique Estimé',
        currency_field='currency_id',
        help="Coût estimé de l'impact de la panne"
    )
    
    # ===== SUIVI TEMPOREL MUNICIPAL =====
    maint_date_signalement = fields.Datetime(
        'Date Signalement Initial',
        default=fields.Datetime.now,
        help="Date et heure du signalement initial"
    )
    
    maint_date_prise_compte = fields.Datetime(
        'Date Prise en Compte',
        help="Date et heure de prise en compte par les services"
    )
    
    maint_delai_prise_compte = fields.Float(
        'Délai Prise en Compte (heures)',
        compute='_compute_delai_prise_compte',
        store=True,
        help="Délai entre signalement et prise en compte"
    )
    
    maint_date_intervention = fields.Datetime(
        'Date Intervention',
        help="Date et heure de début d'intervention"
    )
    
    maint_delai_intervention = fields.Float(
        'Délai Intervention (heures)',
        compute='_compute_delai_intervention',
        store=True,
        help="Délai entre prise en compte et intervention"
    )
    
    # ===== COMMUNICATION CITOYEN =====
    maint_communication_citoyen = fields.Boolean(
        'Communication au Citoyen Requise',
        default=True,
        help="Indique si le citoyen doit être informé"
    )
    
    maint_message_citoyen = fields.Text(
        'Message au Citoyen',
        help="Message personnalisé pour le citoyen"
    )
    
    maint_satisfaction_finale = fields.Selection([
        ('1', 'Très Insatisfait'),
        ('2', 'Insatisfait'),
        ('3', 'Neutre'),
        ('4', 'Satisfait'),
        ('5', 'Très Satisfait')
    ], string='Satisfaction Finale Citoyen')
    
    maint_commentaire_citoyen = fields.Text(
        'Commentaire Citoyen',
        help="Commentaire du citoyen sur l'intervention"
    )
    
    # ===== ÉQUIPE ET RESSOURCES =====
    maint_equipe_assignee_ids = fields.Many2many(
        'hr.employee',
        'maintenance_request_team_rel',
        'request_id',
        'employee_id',
        'Équipe Assignée',
        domain=[('department_id.name', 'ilike', 'technique')]
    )
    
    maint_vehicule_utilise_id = fields.Many2one(
        'fleet.vehicle',
        'Véhicule Utilisé',
        domain=[('fleet_is_municipal', '=', True)]
    )
    
    maint_outils_utilises = fields.Text(
        'Outils et Matériel Utilisés',
        help="Liste des outils et matériel utilisés"
    )
    
    # ===== MÉTHODES CALCULÉES =====
    @api.depends('maint_niveau_urgence')
    def _compute_delai_max(self):
        """Calcul délai maximum selon niveau urgence"""
        delais = {
            'routine': 720,  # 30 jours
            'normal': 336,   # 14 jours
            'urgent': 168,   # 7 jours
            'critique': 48,  # 2 jours
            'urgence_absolue': 4  # 4 heures
        }
        
        for request in self:
            request.maint_delai_max_heures = delais.get(request.maint_niveau_urgence, 168)
    
    @api.depends('maint_date_signalement', 'maint_delai_max_heures')
    def _compute_delai_ecoule(self):
        """Vérifier si le délai est écoulé"""
        now = fields.Datetime.now()
        for request in self:
            if request.maint_date_signalement and request.maint_delai_max_heures:
                delai_limite = request.maint_date_signalement + timedelta(hours=request.maint_delai_max_heures)
                request.maint_delai_ecoule = now > delai_limite and not request.stage_id.done
            else:
                request.maint_delai_ecoule = False
    
    @api.depends('maint_date_signalement', 'maint_date_prise_compte')
    def _compute_delai_prise_compte(self):
        """Calcul délai de prise en compte"""
        for request in self:
            if request.maint_date_signalement and request.maint_date_prise_compte:
                delta = request.maint_date_prise_compte - request.maint_date_signalement
                request.maint_delai_prise_compte = delta.total_seconds() / 3600
            else:
                request.maint_delai_prise_compte = 0.0
    
    @api.depends('maint_date_prise_compte', 'maint_date_intervention')
    def _compute_delai_intervention(self):
        """Calcul délai d'intervention"""
        for request in self:
            if request.maint_date_prise_compte and request.maint_date_intervention:
                delta = request.maint_date_intervention - request.maint_date_prise_compte
                request.maint_delai_intervention = delta.total_seconds() / 3600
            else:
                request.maint_delai_intervention = 0.0
    
    # ===== MÉTHODES MÉTIER =====
    def action_prendre_en_compte(self):
        """Prendre en compte la demande"""
        self.ensure_one()
        
        self.write({
            'maint_date_prise_compte': fields.Datetime.now(),
            'stage_id': self.env.ref('maintenance.stage_1').id  # En cours
        })
        
        # Notification équipe si urgence
        if self.maint_niveau_urgence in ['critique', 'urgence_absolue']:
            self._notify_equipe_urgence()
        
        self.message_post(
            body=_("Demande prise en compte par les services techniques"),
            message_type='notification'
        )
    
    def action_commencer_intervention(self):
        """Commencer l'intervention"""
        self.ensure_one()
        
        if not self.maint_equipe_assignee_ids:
            raise UserError(_("Veuillez assigner une équipe avant de commencer l'intervention."))
        
        self.write({
            'maint_date_intervention': fields.Datetime.now(),
            'stage_id': self.env.ref('maintenance.stage_2').id  # En cours d'intervention
        })
        
        # Réserver véhicule si assigné
        if self.maint_vehicule_utilise_id:
            self.maint_vehicule_utilise_id.fleet_disponibilite = 'en_mission'
        
        self.message_post(
            body=_("Intervention commencée par l'équipe: %s") % ', '.join(self.maint_equipe_assignee_ids.mapped('name')),
            message_type='notification'
        )
    
    def action_terminer_intervention(self):
        """Terminer l'intervention"""
        self.ensure_one()
        
        self.write({
            'close_date': fields.Datetime.now(),
            'stage_id': self.env.ref('maintenance.stage_3').id  # Terminé
        })
        
        # Libérer véhicule
        if self.maint_vehicule_utilise_id:
            self.maint_vehicule_utilise_id.fleet_disponibilite = 'disponible'
        
        # Notification citoyen si applicable
        if self.maint_citoyen_signalant_id and self.maint_communication_citoyen:
            self.action_notifier_citoyen_resolution()
        
        self.message_post(
            body=_("Intervention terminée avec succès"),
            message_type='notification'
        )
    
    def action_notifier_citoyen_resolution(self):
        """Notifier le citoyen de la résolution"""
        self.ensure_one()
        
        if self.maint_citoyen_signalant_id and self.maint_communication_citoyen:
            template = self.env.ref('mairie_services_techniques.email_template_maintenance_terminee_citoyen', raise_if_not_found=False)
            if template:
                template.send_mail(self.id, force_send=True)
            
            # Créer notification dans mairie_citoyen si disponible
            if 'mairie.notification' in self.env:
                message = self.maint_message_citoyen or f"""
                Votre signalement concernant {self.equipment_id.name} a été traité.
                
                Date de résolution: {self.close_date}
                
                Merci de votre signalement qui contribue à améliorer nos services.
                
                Services Techniques - Mairie de {self.equipment_id.maint_commune_id.name}
                """
                
                self.env['mairie.notification'].create({
                    'citoyen_id': self.maint_citoyen_signalant_id.id,
                    'titre': f"Maintenance terminée - {self.equipment_id.name}",
                    'message': message,
                    'type_notification': 'maintenance_terminee',
                    'maintenance_request_id': self.id
                })
    
    def _notify_equipe_urgence(self):
        """Notifier l'équipe en cas d'urgence"""
        template = self.env.ref('mairie_services_techniques.email_template_maintenance_urgente', raise_if_not_found=False)
        if template:
            # Notifier tous les superviseurs
            supervisors = self.env['hr.employee'].search([
                ('user_id.groups_id', 'in', [self.env.ref('mairie_services_techniques.group_st_supervisor').id])
            ])
            
            for supervisor in supervisors:
                if supervisor.work_email:
                    template.with_context(supervisor_id=supervisor.id).send_mail(self.id, force_send=True)
    
    # ===== MÉTHODES AUTOMATIQUES =====
    @api.model
    def escalate_delayed_requests(self):
        """Escalader les demandes en retard (appelé par cron)"""
        delayed_requests = self.search([
            ('maint_delai_ecoule', '=', True),
            ('stage_id.done', '=', False)
        ])
        
        for request in delayed_requests:
            # Escalader la priorité
            if request.priority == '3':
                request.priority = '2'
            elif request.priority == '2':
                request.priority = '1'
            
            # Escalader le niveau d'urgence
            if request.maint_niveau_urgence == 'normal':
                request.maint_niveau_urgence = 'urgent'
            elif request.maint_niveau_urgence == 'urgent':
                request.maint_niveau_urgence = 'critique'
            
            # Notification escalade
            request.message_post(
                body=_("Demande escaladée automatiquement - délai dépassé"),
                message_type='notification'
            )
            
            # Notifier management
            request._notify_equipe_urgence()
        
        _logger.info(f"Escalade automatique de {len(delayed_requests)} demandes en retard")
    
    # ===== CONTRAINTES =====
    @api.constrains('maint_citoyens_concernes')
    def _check_citoyens_concernes(self):
        """Vérifier nombre citoyens concernés"""
        for request in self:
            if request.maint_citoyens_concernes < 0:
                raise ValidationError(_("Le nombre de citoyens concernés ne peut pas être négatif."))