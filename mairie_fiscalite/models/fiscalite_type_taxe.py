# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class FiscaliteTypeTaxe(models.Model):
    """Modèle pour la gestion des types de taxes municipales"""
    
    _name = 'fiscalite.type.taxe'
    _description = 'Type de Taxe Municipale'
    _order = 'sequence, name'
    _rec_name = 'name'
    
    # Champs principaux
    name = fields.Char(
        string='Nom de la taxe',
        required=True,
        help="Nom complet de la taxe municipale"
    )
    
    code = fields.Char(
        string='Code',
        required=True,
        size=10,
        help="Code unique pour identifier la taxe"
    )
    
    sequence = fields.Integer(
        string='Séquence',
        default=10,
        help="Ordre d'affichage dans les listes"
    )
    
    active = fields.Boolean(
        string='Actif',
        default=True,
        help="Décocher pour archiver la taxe"
    )
    
    description = fields.Text(
        string='Description',
        help="Description détaillée de la taxe et de son application"
    )
    
    # Catégorisation
    categorie = fields.Selection([
        ('fonciere', 'Taxe Foncière'),
        ('urbanisme', 'Taxe d\'Urbanisme'),
        ('professionnelle', 'Taxe Professionnelle'),
        ('service', 'Taxe de Service'),
        ('autre', 'Autre')
    ], string='Catégorie', required=True, default='autre',
       help="Catégorie de la taxe selon la classification municipale")
    
    # Configuration du calcul
    mode_calcul = fields.Selection([
        ('fixe', 'Montant Fixe'),
        ('pourcentage', 'Pourcentage'),
        ('surface', 'Par Surface (m²)'),
        ('valeur_locative', 'Valeur Locative'),
        ('tranche', 'Par Tranches'),
        ('formule', 'Formule Personnalisée')
    ], string='Mode de Calcul', required=True, default='fixe',
       help="Méthode de calcul du montant de la taxe")
    
    formule_calcul = fields.Text(
        string='Formule de Calcul',
        help="Formule personnalisée pour le calcul (mode avancé)"
    )
    
    # Intégration avec le module urbanisme
    integration_urbanisme = fields.Boolean(
        string='Intégration Urbanisme',
        default=False,
        help="Cette taxe est calculée automatiquement lors des demandes d'urbanisme"
    )
    
    type_dossier_urbanisme = fields.Selection([
        ('cui', 'Certificat d\'Urbanisme d\'Information'),
        ('cuo', 'Certificat d\'Urbanisme Opérationnel'),
        ('pc_individuel', 'Permis de Construire Individuel'),
        ('pc_collectif', 'Permis de Construire Collectif'),
        ('pc_commercial', 'Permis de Construire Commercial'),
        ('autorisation_lotir', 'Autorisation de Lotir'),
        ('certificat_conformite', 'Certificat de Conformité'),
        ('declaration_prealable', 'Déclaration Préalable')
    ], string='Type Dossier Urbanisme',
       help="Type de dossier d'urbanisme concerné par cette taxe")
    
    # Périodicité
    periodicite = fields.Selection([
        ('unique', 'Paiement Unique'),
        ('annuelle', 'Annuelle'),
        ('semestrielle', 'Semestrielle'),
        ('trimestrielle', 'Trimestrielle'),
        ('mensuelle', 'Mensuelle')
    ], string='Périodicité', default='unique',
       help="Fréquence de paiement de la taxe")
    
    # Dates d'échéance
    jour_echeance = fields.Integer(
        string='Jour d\'Échéance',
        default=30,
        help="Nombre de jours après émission pour l'échéance"
    )
    
    mois_echeance = fields.Selection([
        ('1', 'Janvier'), ('2', 'Février'), ('3', 'Mars'),
        ('4', 'Avril'), ('5', 'Mai'), ('6', 'Juin'),
        ('7', 'Juillet'), ('8', 'Août'), ('9', 'Septembre'),
        ('10', 'Octobre'), ('11', 'Novembre'), ('12', 'Décembre')
    ], string='Mois d\'Échéance',
       help="Mois d'échéance pour les taxes périodiques")
    
    # Configuration des majorations
    majoration_active = fields.Boolean(
        string='Majorations Actives',
        default=True,
        help="Appliquer des majorations en cas de retard"
    )
    
    taux_majoration_1 = fields.Float(
        string='Taux Majoration 1er Retard (%)',
        default=10.0,
        help="Pourcentage de majoration après le 1er délai"
    )
    
    delai_majoration_1 = fields.Integer(
        string='Délai 1ère Majoration (jours)',
        default=30,
        help="Nombre de jours après échéance pour la 1ère majoration"
    )
    
    taux_majoration_2 = fields.Float(
        string='Taux Majoration 2ème Retard (%)',
        default=25.0,
        help="Pourcentage de majoration après le 2ème délai"
    )
    
    delai_majoration_2 = fields.Integer(
        string='Délai 2ème Majoration (jours)',
        default=90,
        help="Nombre de jours après échéance pour la 2ème majoration"
    )
    
    # Relations
    bareme_ids = fields.One2many(
        'fiscalite.bareme',
        'type_taxe_id',
        string='Barèmes',
        help="Barèmes de calcul pour cette taxe"
    )
    
    avis_imposition_ids = fields.One2many(
        'fiscalite.avis.imposition',
        'type_taxe_id',
        string='Avis d\'Imposition',
        help="Avis d'imposition émis pour cette taxe"
    )
    
    # Champs calculés
    bareme_actuel_id = fields.Many2one(
        'fiscalite.bareme',
        string='Barème Actuel',
        compute='_compute_bareme_actuel',
        help="Barème actuellement en vigueur"
    )
    
    nb_avis_emis = fields.Integer(
        string='Nombre d\'Avis Émis',
        compute='_compute_statistiques',
        help="Nombre total d'avis émis pour cette taxe"
    )
    
    montant_total_emis = fields.Float(
        string='Montant Total Émis',
        compute='_compute_statistiques',
        help="Montant total émis pour cette taxe"
    )
    
    montant_total_recouvre = fields.Float(
        string='Montant Total Recouvré',
        compute='_compute_statistiques',
        help="Montant total recouvré pour cette taxe"
    )
    
    taux_recouvrement = fields.Float(
        string='Taux de Recouvrement (%)',
        compute='_compute_statistiques',
        help="Pourcentage de recouvrement"
    )
    
    # Contraintes
    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'Le code de la taxe doit être unique !'),
        ('taux_majoration_positif', 'CHECK(taux_majoration_1 >= 0 AND taux_majoration_2 >= 0)', 
         'Les taux de majoration doivent être positifs !'),
        ('delai_majoration_positif', 'CHECK(delai_majoration_1 > 0 AND delai_majoration_2 > 0)', 
         'Les délais de majoration doivent être positifs !'),
        ('jour_echeance_valide', 'CHECK(jour_echeance > 0 AND jour_echeance <= 365)', 
         'Le jour d\'échéance doit être entre 1 et 365 !'),
    ]
    
    @api.depends('bareme_ids', 'bareme_ids.date_debut', 'bareme_ids.date_fin', 'bareme_ids.active')
    def _compute_bareme_actuel(self):
        """Calcule le barème actuellement en vigueur"""
        for record in self:
            today = fields.Date.today()
            bareme = record.bareme_ids.filtered(
                lambda b: b.active and b.date_debut <= today and (not b.date_fin or b.date_fin >= today)
            )
            record.bareme_actuel_id = bareme[0] if bareme else False
    
    @api.depends('avis_imposition_ids', 'avis_imposition_ids.state', 
                 'avis_imposition_ids.montant_total', 'avis_imposition_ids.montant_paye')
    def _compute_statistiques(self):
        """Calcule les statistiques de la taxe"""
        for record in self:
            avis_emis = record.avis_imposition_ids.filtered(lambda a: a.state in ['emis', 'paye', 'impaye'])
            
            record.nb_avis_emis = len(avis_emis)
            record.montant_total_emis = sum(avis_emis.mapped('montant_total'))
            record.montant_total_recouvre = sum(avis_emis.mapped('montant_paye'))
            
            if record.montant_total_emis > 0:
                record.taux_recouvrement = (record.montant_total_recouvre / record.montant_total_emis) * 100
            else:
                record.taux_recouvrement = 0.0
    
    @api.constrains('integration_urbanisme', 'type_dossier_urbanisme')
    def _check_integration_urbanisme(self):
        """Vérifie la cohérence de l'intégration urbanisme"""
        for record in self:
            if record.integration_urbanisme and not record.type_dossier_urbanisme:
                raise ValidationError(_("Le type de dossier d'urbanisme est obligatoire pour l'intégration."))
    
    @api.constrains('delai_majoration_1', 'delai_majoration_2')
    def _check_delais_majoration(self):
        """Vérifie que le 2ème délai est supérieur au 1er"""
        for record in self:
            if record.delai_majoration_2 <= record.delai_majoration_1:
                raise ValidationError(_("Le 2ème délai de majoration doit être supérieur au 1er."))
    
    def calculer_montant(self, base_calcul=0, surface=0, valeur_locative=0, **kwargs):
        """
        Calcule le montant de la taxe selon le mode de calcul configuré
        
        Args:
            base_calcul (float): Base de calcul générale
            surface (float): Surface en m²
            valeur_locative (float): Valeur locative
            **kwargs: Autres paramètres spécifiques
            
        Returns:
            float: Montant calculé de la taxe
        """
        self.ensure_one()
        
        if not self.bareme_actuel_id:
            raise ValidationError(_("Aucun barème actuel défini pour la taxe %s") % self.name)
        
        bareme = self.bareme_actuel_id
        
        if self.mode_calcul == 'fixe':
            return bareme.montant_fixe
        
        elif self.mode_calcul == 'pourcentage':
            return (base_calcul * bareme.taux_pourcentage) / 100
        
        elif self.mode_calcul == 'surface':
            return surface * bareme.montant_par_m2
        
        elif self.mode_calcul == 'valeur_locative':
            return (valeur_locative * bareme.taux_pourcentage) / 100
        
        elif self.mode_calcul == 'tranche':
            # Calcul par tranches progressives
            montant = 0
            base_restante = base_calcul
            
            for tranche in bareme.tranche_ids.sorted('seuil_min'):
                if base_restante <= 0:
                    break
                
                if tranche.seuil_max:
                    tranche_applicable = min(base_restante, tranche.seuil_max - tranche.seuil_min)
                else:
                    tranche_applicable = base_restante
                
                if base_calcul > tranche.seuil_min:
                    montant += tranche_applicable * tranche.taux / 100
                    base_restante -= tranche_applicable
            
            return montant
        
        elif self.mode_calcul == 'formule' and self.formule_calcul:
            # Évaluation de formule personnalisée (attention à la sécurité)
            try:
                # Variables disponibles dans la formule
                variables = {
                    'base': base_calcul,
                    'surface': surface,
                    'valeur_locative': valeur_locative,
                    'montant_fixe': bareme.montant_fixe,
                    'taux': bareme.taux_pourcentage,
                    'montant_m2': bareme.montant_par_m2,
                }
                variables.update(kwargs)
                
                # Évaluation sécurisée de la formule
                return eval(self.formule_calcul, {"__builtins__": {}}, variables)
            except Exception as e:
                raise ValidationError(_("Erreur dans la formule de calcul: %s") % str(e))
        
        return 0.0
    
    def calculer_majoration(self, montant_principal, jours_retard):
        """
        Calcule les majorations selon les délais de retard
        
        Args:
            montant_principal (float): Montant principal de la taxe
            jours_retard (int): Nombre de jours de retard
            
        Returns:
            float: Montant de la majoration
        """
        self.ensure_one()
        
        if not self.majoration_active or jours_retard <= 0:
            return 0.0
        
        if jours_retard <= self.delai_majoration_1:
            return 0.0
        elif jours_retard <= self.delai_majoration_2:
            return (montant_principal * self.taux_majoration_1) / 100
        else:
            return (montant_principal * self.taux_majoration_2) / 100
    
    def action_voir_avis_imposition(self):
        """Action pour voir les avis d'imposition de cette taxe"""
        self.ensure_one()
        return {
            'name': _('Avis d\'Imposition - %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.avis.imposition',
            'view_mode': 'tree,form,kanban',
            'domain': [('type_taxe_id', '=', self.id)],
            'context': {'default_type_taxe_id': self.id},
        }
    
    def action_voir_baremes(self):
        """Action pour voir les barèmes de cette taxe"""
        self.ensure_one()
        return {
            'name': _('Barèmes - %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.bareme',
            'view_mode': 'tree,form',
            'domain': [('type_taxe_id', '=', self.id)],
            'context': {'default_type_taxe_id': self.id},
        }