# -*- coding: utf-8 -*-

from odoo import models, fields, api, _

class StInterventionExtend(models.Model):
    """Extension du modèle intervention pour les relations infrastructure urbaine"""
    
    _inherit = 'st.intervention'
    
    # ===== RELATIONS INFRASTRUCTURE URBAINE (JOUR 3) =====
    # Relations avec les nouveaux modèles d'infrastructure
    point_lumineux_id = fields.Many2one(
        'st.point.lumineux',
        'Point Lumineux',
        help="Point lumineux concerné par l'intervention"
    )
    
    zone_collecte_id = fields.Many2one(
        'st.zone.collecte',
        'Zone de Collecte',
        help="Zone de collecte concernée par l'intervention"
    )
    
    espace_vert_id = fields.Many2one(
        'st.espace.vert',
        'Espace Vert',
        help="Espace vert concerné par l'intervention"
    )
    
    panneau_signalisation_id = fields.Many2one(
        'st.panneau.signalisation',
        'Panneau Signalisation',
        help="Panneau de signalisation concerné par l'intervention"
    )
    
    # ===== MÉTHODES SPÉCIALISÉES PAR DOMAINE =====
    
    def action_creer_intervention_voirie(self, voie_id, type_probleme, description):
        """Créer intervention spécialisée voirie"""
        return self.create({
            'name': f"Intervention voirie - {type_probleme}",
            'description': description,
            'type_intervention': 'curative',
            'domaine_technique': 'voirie',
            'voie_concernee_id': voie_id,
            'priorite_municipale': 'importante' if type_probleme in ['nid_poule', 'affaissement'] else 'normale',
            'date_planifiee': fields.Datetime.now() + timedelta(days=1),
        })
    
    def action_creer_intervention_eclairage(self, point_lumineux_id, type_panne):
        """Créer intervention spécialisée éclairage"""
        point = self.env['st.point.lumineux'].browse(point_lumineux_id)
        
        return self.create({
            'name': f"Réparation éclairage - {point.designation_complete}",
            'description': f"Panne {type_panne} sur point lumineux",
            'type_intervention': 'curative',
            'domaine_technique': 'voirie',
            'sous_domaine': 'eclairage_public',
            'point_lumineux_id': point_lumineux_id,
            'commune_id': point.commune_id.id,
            'adresse_intervention': point.adresse_precise,
            'coordonnees_gps': point.coordonnees_gps,
            'priorite_municipale': 'urgente' if type_panne == 'eteint' else 'importante',
            'date_planifiee': fields.Datetime.now() + timedelta(hours=4),
        })
    
    def action_creer_intervention_dechets(self, zone_collecte_id, type_intervention_dechets):
        """Créer intervention spécialisée déchets"""
        zone = self.env['st.zone.collecte'].browse(zone_collecte_id)
        
        return self.create({
            'name': f"Intervention déchets - {zone.nom_zone}",
            'description': f"Intervention {type_intervention_dechets} zone de collecte",
            'type_intervention': 'preventive' if type_intervention_dechets == 'collecte' else 'curative',
            'domaine_technique': 'dechets',
            'zone_collecte_id': zone_collecte_id,
            'commune_id': zone.commune_id.id,
            'priorite_municipale': 'normale',
            'date_planifiee': fields.Datetime.now() + timedelta(days=1),
        })
    
    def action_creer_intervention_espaces_verts(self, espace_vert_id, type_entretien):
        """Créer intervention spécialisée espaces verts"""
        espace = self.env['st.espace.vert'].browse(espace_vert_id)
        
        return self.create({
            'name': f"Entretien espace vert - {espace.nom_espace}",
            'description': f"Entretien {type_entretien} de l'espace vert",
            'type_intervention': 'preventive',
            'domaine_technique': 'espaces_verts',
            'espace_vert_id': espace_vert_id,
            'commune_id': espace.commune_id.id,
            'adresse_intervention': espace.adresse,
            'coordonnees_gps': espace.coordonnees_gps,
            'priorite_municipale': 'normale',
            'date_planifiee': fields.Datetime.now() + timedelta(days=2),
        })
    
    def action_creer_intervention_signalisation(self, panneau_id, type_defaut):
        """Créer intervention spécialisée signalisation"""
        panneau = self.env['st.panneau.signalisation'].browse(panneau_id)
        
        return self.create({
            'name': f"Réparation signalisation - {panneau.designation_complete}",
            'description': f"Réparation {type_defaut} sur panneau de signalisation",
            'type_intervention': 'curative',
            'domaine_technique': 'signalisation',
            'panneau_signalisation_id': panneau_id,
            'commune_id': panneau.commune_id.id,
            'adresse_intervention': panneau.adresse_precise,
            'coordonnees_gps': panneau.coordonnees_gps,
            'priorite_municipale': 'importante' if type_defaut in ['illisible', 'fixation_defaillante'] else 'normale',
            'date_planifiee': fields.Datetime.now() + timedelta(days=1),
        })
    
    # ===== MÉTHODES DE RECHERCHE SPÉCIALISÉES =====
    
    @api.model
    def get_interventions_voirie_urgentes(self):
        """Interventions voirie urgentes"""
        return self.search([
            ('domaine_technique', '=', 'voirie'),
            ('priorite_municipale', 'in', ['urgente', 'critique']),
            ('state', 'in', ['draft', 'planifie', 'en_cours'])
        ])
    
    @api.model
    def get_interventions_eclairage_nuit(self):
        """Interventions éclairage pour la nuit"""
        return self.search([
            ('domaine_technique', '=', 'voirie'),
            ('sous_domaine', '=', 'eclairage_public'),
            ('state', 'in', ['draft', 'planifie']),
            ('point_lumineux_id', '!=', False)
        ])
    
    @api.model
    def get_interventions_espaces_verts_saison(self):
        """Interventions espaces verts selon saison"""
        # Logique saisonnière sénégalaise
        import datetime
        mois_actuel = datetime.datetime.now().month
        
        if 6 <= mois_actuel <= 10:  # Hivernage
            # Privilégier plantation et arrosage
            return self.search([
                ('domaine_technique', '=', 'espaces_verts'),
                ('type_intervention', 'in', ['amenagement', 'preventive']),
                ('state', 'in', ['draft', 'planifie'])
            ])
        else:  # Saison sèche
            # Privilégier entretien et taille
            return self.search([
                ('domaine_technique', '=', 'espaces_verts'),
                ('type_intervention', '=', 'preventive'),
                ('state', 'in', ['draft', 'planifie'])
            ])
    
    # ===== MÉTHODES DE CALCUL SPÉCIALISÉES =====
    
    def calculate_cout_intervention_voirie(self):
        """Calcul coût spécialisé voirie"""
        self.ensure_one()
        
        if not self.voie_concernee_id:
            return 0.0
        
        # Coûts selon type surface et état
        couts_base_m2 = {
            'asphalte': 15000,
            'beton': 20000,
            'pave': 25000,
            'laterite': 8000,
            'terre': 5000
        }
        
        cout_m2 = couts_base_m2.get(self.voie_concernee_id.type_revetement, 10000)
        
        # Estimation surface intervention (10% de la voie)
        surface_intervention = self.voie_concernee_id.surface_m2 * 0.1
        
        return surface_intervention * cout_m2
    
    def calculate_cout_intervention_eclairage(self):
        """Calcul coût spécialisé éclairage"""
        self.ensure_one()
        
        if not self.point_lumineux_id:
            return 0.0
        
        # Coûts selon type luminaire
        couts_reparation = {
            'led': 50000,
            'sodium_haute_pression': 40000,
            'sodium_basse_pression': 35000,
            'mercure': 30000,
            'halogene': 20000,
            'fluorescent': 25000,
            'solaire': 80000
        }
        
        return couts_reparation.get(self.point_lumineux_id.type_luminaire, 40000)
    
    def calculate_cout_intervention_espaces_verts(self):
        """Calcul coût spécialisé espaces verts"""
        self.ensure_one()
        
        if not self.espace_vert_id:
            return 0.0
        
        # Coût selon surface et type entretien
        cout_base_m2 = {
            'tonte': 500,
            'arrosage': 300,
            'plantation': 5000,
            'taille': 800,
            'nettoyage': 200
        }
        
        # Estimation type entretien selon description
        type_entretien = 'tonte'  # Par défaut
        if 'plantation' in self.description.lower():
            type_entretien = 'plantation'
        elif 'arrosage' in self.description.lower():
            type_entretien = 'arrosage'
        elif 'taille' in self.description.lower():
            type_entretien = 'taille'
        
        cout_m2 = cout_base_m2.get(type_entretien, 500)
        
        return self.espace_vert_id.surface_m2 * cout_m2
    
    # ===== MÉTHODES DE VALIDATION SPÉCIALISÉES =====
    
    @api.constrains('point_lumineux_id', 'domaine_technique')
    def _check_coherence_point_lumineux(self):
        """Vérifier cohérence point lumineux"""
        for intervention in self:
            if intervention.point_lumineux_id and intervention.domaine_technique != 'voirie':
                raise ValidationError(_("Un point lumineux ne peut être associé qu'à une intervention voirie."))
    
    @api.constrains('zone_collecte_id', 'domaine_technique')
    def _check_coherence_zone_collecte(self):
        """Vérifier cohérence zone collecte"""
        for intervention in self:
            if intervention.zone_collecte_id and intervention.domaine_technique != 'dechets':
                raise ValidationError(_("Une zone de collecte ne peut être associée qu'à une intervention déchets."))
    
    @api.constrains('espace_vert_id', 'domaine_technique')
    def _check_coherence_espace_vert(self):
        """Vérifier cohérence espace vert"""
        for intervention in self:
            if intervention.espace_vert_id and intervention.domaine_technique != 'espaces_verts':
                raise ValidationError(_("Un espace vert ne peut être associé qu'à une intervention espaces verts."))
    
    @api.constrains('panneau_signalisation_id', 'domaine_technique')
    def _check_coherence_panneau_signalisation(self):
        """Vérifier cohérence panneau signalisation"""
        for intervention in self:
            if intervention.panneau_signalisation_id and intervention.domaine_technique != 'signalisation':
                raise ValidationError(_("Un panneau de signalisation ne peut être associé qu'à une intervention signalisation."))