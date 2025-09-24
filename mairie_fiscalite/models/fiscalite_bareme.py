# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import date


class FiscaliteBareme(models.Model):
    """Modèle pour la gestion des barèmes fiscaux"""
    
    _name = 'fiscalite.bareme'
    _description = 'Barème Fiscal'
    _order = 'type_taxe_id, date_debut desc'
    _rec_name = 'display_name'
    
    # Relations
    type_taxe_id = fields.Many2one(
        'fiscalite.type.taxe',
        string='Type de Taxe',
        required=True,
        ondelete='cascade',
        help="Type de taxe concerné par ce barème"
    )
    
    # Identification
    name = fields.Char(
        string='Nom du Barème',
        required=True,
        help="Nom descriptif du barème"
    )
    
    display_name = fields.Char(
        string='Nom Complet',
        compute='_compute_display_name',
        store=True,
        help="Nom complet pour l'affichage"
    )
    
    # Période de validité
    date_debut = fields.Date(
        string='Date de Début',
        required=True,
        default=fields.Date.today,
        help="Date d'entrée en vigueur du barème"
    )
    
    date_fin = fields.Date(
        string='Date de Fin',
        help="Date de fin de validité (laisser vide pour illimité)"
    )
    
    # Tarification de base
    montant_fixe = fields.Float(
        string='Montant Fixe (FCFA)',
        default=0.0,
        help="Montant fixe pour les taxes à montant unique"
    )
    
    taux_pourcentage = fields.Float(
        string='Taux (%)',
        default=0.0,
        help="Taux en pourcentage pour les calculs proportionnels"
    )
    
    montant_par_m2 = fields.Float(
        string='Montant par m² (FCFA)',
        default=0.0,
        help="Montant par mètre carré pour les taxes basées sur la surface"
    )
    
    # Zones géographiques d'application
    zone_ids = fields.Many2many(
        'fiscalite.zone',
        'fiscalite_bareme_zone_rel',
        'bareme_id',
        'zone_id',
        string='Zones d\'Application',
        help="Zones géographiques où ce barème s'applique"
    )
    
    # Configuration avancée
    base_minimum = fields.Float(
        string='Base Minimum',
        default=0.0,
        help="Base minimum pour l'application du barème"
    )
    
    base_maximum = fields.Float(
        string='Base Maximum',
        default=0.0,
        help="Base maximum pour l'application du barème (0 = illimité)"
    )
    
    montant_minimum = fields.Float(
        string='Montant Minimum (FCFA)',
        default=0.0,
        help="Montant minimum de la taxe"
    )
    
    montant_maximum = fields.Float(
        string='Montant Maximum (FCFA)',
        default=0.0,
        help="Montant maximum de la taxe (0 = illimité)"
    )
    
    # Tranches pour calculs progressifs
    tranche_ids = fields.One2many(
        'fiscalite.bareme.tranche',
        'bareme_id',
        string='Tranches',
        help="Tranches pour les calculs progressifs"
    )
    
    # Abattements et exonérations
    abattement_fixe = fields.Float(
        string='Abattement Fixe (FCFA)',
        default=0.0,
        help="Montant d'abattement fixe à déduire"
    )
    
    abattement_pourcentage = fields.Float(
        string='Abattement (%)',
        default=0.0,
        help="Pourcentage d'abattement à appliquer"
    )
    
    # Statut et validation
    active = fields.Boolean(
        string='Actif',
        default=True,
        help="Décocher pour archiver le barème"
    )
    
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('valide', 'Validé'),
        ('archive', 'Archivé')
    ], string='État', default='brouillon',
       help="État du barème")
    
    # Informations de suivi
    date_creation = fields.Datetime(
        string='Date de Création',
        default=fields.Datetime.now,
        readonly=True
    )
    
    user_creation_id = fields.Many2one(
        'res.users',
        string='Créé par',
        default=lambda self: self.env.user,
        readonly=True
    )
    
    date_validation = fields.Datetime(
        string='Date de Validation',
        readonly=True
    )
    
    user_validation_id = fields.Many2one(
        'res.users',
        string='Validé par',
        readonly=True
    )
    
    # Notes et commentaires
    notes = fields.Text(
        string='Notes',
        help="Notes et commentaires sur le barème"
    )
    
    # Champs calculés
    est_actuel = fields.Boolean(
        string='Barème Actuel',
        compute='_compute_est_actuel',
        help="Indique si ce barème est actuellement en vigueur"
    )
    
    duree_validite = fields.Integer(
        string='Durée de Validité (jours)',
        compute='_compute_duree_validite',
        help="Durée de validité en jours"
    )
    
    nb_avis_utilises = fields.Integer(
        string='Nombre d\'Avis Utilisés',
        compute='_compute_statistiques',
        help="Nombre d'avis d'imposition utilisant ce barème"
    )
    
    # Contraintes
    _sql_constraints = [
        ('date_coherence', 'CHECK(date_fin IS NULL OR date_fin >= date_debut)', 
         'La date de fin doit être postérieure à la date de début !'),
        ('montant_positif', 'CHECK(montant_fixe >= 0 AND montant_par_m2 >= 0)', 
         'Les montants doivent être positifs !'),
        ('taux_valide', 'CHECK(taux_pourcentage >= 0 AND taux_pourcentage <= 100)', 
         'Le taux doit être entre 0 et 100% !'),
        ('base_coherence', 'CHECK(base_maximum = 0 OR base_maximum >= base_minimum)', 
         'La base maximum doit être supérieure à la base minimum !'),
        ('montant_coherence', 'CHECK(montant_maximum = 0 OR montant_maximum >= montant_minimum)', 
         'Le montant maximum doit être supérieur au montant minimum !'),
    ]
    
    @api.depends('name', 'type_taxe_id.name', 'date_debut', 'date_fin')
    def _compute_display_name(self):
        """Calcule le nom d'affichage complet"""
        for record in self:
            if record.type_taxe_id and record.name:
                name = f"{record.type_taxe_id.name} - {record.name}"
                if record.date_debut:
                    name += f" ({record.date_debut.strftime('%d/%m/%Y')})"
                if record.date_fin:
                    name += f" - {record.date_fin.strftime('%d/%m/%Y')}"
                record.display_name = name
            else:
                record.display_name = record.name or ''
    
    @api.depends('date_debut', 'date_fin', 'active', 'state')
    def _compute_est_actuel(self):
        """Détermine si le barème est actuellement en vigueur"""
        today = fields.Date.today()
        for record in self:
            record.est_actuel = (
                record.active and 
                record.state == 'valide' and
                record.date_debut <= today and
                (not record.date_fin or record.date_fin >= today)
            )
    
    @api.depends('date_debut', 'date_fin')
    def _compute_duree_validite(self):
        """Calcule la durée de validité en jours"""
        for record in self:
            if record.date_debut and record.date_fin:
                delta = record.date_fin - record.date_debut
                record.duree_validite = delta.days
            else:
                record.duree_validite = 0
    
    def _compute_statistiques(self):
        """Calcule les statistiques d'utilisation du barème"""
        for record in self:
            # Compter les avis d'imposition utilisant ce barème
            avis_count = self.env['fiscalite.avis.imposition'].search_count([
                ('type_taxe_id', '=', record.type_taxe_id.id),
                ('date_emission', '>=', record.date_debut),
                ('date_emission', '<=', record.date_fin or fields.Date.today())
            ])
            record.nb_avis_utilises = avis_count
    
    @api.constrains('date_debut', 'date_fin', 'type_taxe_id', 'active', 'state')
    def _check_chevauchement_baremes(self):
        """Vérifie qu'il n'y a pas de chevauchement entre barèmes actifs"""
        for record in self:
            if record.active and record.state == 'valide':
                # Rechercher les autres barèmes actifs pour le même type de taxe
                domain = [
                    ('type_taxe_id', '=', record.type_taxe_id.id),
                    ('active', '=', True),
                    ('state', '=', 'valide'),
                    ('id', '!=', record.id)
                ]
                
                autres_baremes = self.search(domain)
                
                for autre in autres_baremes:
                    # Vérifier le chevauchement des périodes
                    if self._periodes_se_chevauchent(record, autre):
                        raise ValidationError(_(
                            "Chevauchement de période détecté avec le barème '%s'. "
                            "Deux barèmes actifs ne peuvent pas avoir des périodes qui se chevauchent."
                        ) % autre.display_name)
    
    def _periodes_se_chevauchent(self, bareme1, bareme2):
        """Vérifie si deux barèmes ont des périodes qui se chevauchent"""
        # Période 1
        debut1 = bareme1.date_debut
        fin1 = bareme1.date_fin or date.max
        
        # Période 2
        debut2 = bareme2.date_debut
        fin2 = bareme2.date_fin or date.max
        
        # Vérification du chevauchement
        return not (fin1 < debut2 or fin2 < debut1)
    
    def action_valider(self):
        """Valide le barème"""
        for record in self:
            if record.state != 'brouillon':
                raise ValidationError(_("Seuls les barèmes en brouillon peuvent être validés."))
            
            record.write({
                'state': 'valide',
                'date_validation': fields.Datetime.now(),
                'user_validation_id': self.env.user.id
            })
    
    def action_archiver(self):
        """Archive le barème"""
        for record in self:
            record.write({
                'state': 'archive',
                'active': False
            })
    
    def action_dupliquer(self):
        """Duplique le barème pour une nouvelle période"""
        self.ensure_one()
        
        # Calculer la nouvelle date de début
        if self.date_fin:
            nouvelle_date_debut = self.date_fin + fields.Date.from_string('0001-01-01')
        else:
            nouvelle_date_debut = fields.Date.today()
        
        # Créer la copie
        nouveau_bareme = self.copy({
            'name': f"{self.name} (Copie)",
            'date_debut': nouvelle_date_debut,
            'date_fin': False,
            'state': 'brouillon',
            'date_validation': False,
            'user_validation_id': False,
        })
        
        return {
            'name': _('Nouveau Barème'),
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.bareme',
            'res_id': nouveau_bareme.id,
            'view_mode': 'form',
            'target': 'current',
        }
    
    def calculer_montant(self, base_calcul=0, surface=0, valeur_locative=0, zone_id=False, **kwargs):
        """
        Calcule le montant selon ce barème
        
        Args:
            base_calcul (float): Base de calcul
            surface (float): Surface en m²
            valeur_locative (float): Valeur locative
            zone_id (int): ID de la zone géographique
            **kwargs: Autres paramètres
            
        Returns:
            float: Montant calculé
        """
        self.ensure_one()
        
        # Vérifier si le barème s'applique à la zone
        if zone_id and self.zone_ids:
            if zone_id not in self.zone_ids.ids:
                return 0.0
        
        # Vérifier les limites de base
        if self.base_minimum > 0 and base_calcul < self.base_minimum:
            return 0.0
        
        if self.base_maximum > 0 and base_calcul > self.base_maximum:
            base_calcul = self.base_maximum
        
        # Calcul selon le mode du type de taxe
        mode_calcul = self.type_taxe_id.mode_calcul
        montant = 0.0
        
        if mode_calcul == 'fixe':
            montant = self.montant_fixe
        
        elif mode_calcul == 'pourcentage':
            montant = (base_calcul * self.taux_pourcentage) / 100
        
        elif mode_calcul == 'surface':
            montant = surface * self.montant_par_m2
        
        elif mode_calcul == 'valeur_locative':
            montant = (valeur_locative * self.taux_pourcentage) / 100
        
        elif mode_calcul == 'tranche':
            montant = self._calculer_par_tranches(base_calcul)
        
        # Appliquer les abattements
        if self.abattement_fixe > 0:
            montant -= self.abattement_fixe
        
        if self.abattement_pourcentage > 0:
            montant -= (montant * self.abattement_pourcentage) / 100
        
        # Appliquer les limites de montant
        if self.montant_minimum > 0:
            montant = max(montant, self.montant_minimum)
        
        if self.montant_maximum > 0:
            montant = min(montant, self.montant_maximum)
        
        return max(montant, 0.0)
    
    def _calculer_par_tranches(self, base_calcul):
        """Calcule le montant par tranches progressives"""
        montant = 0.0
        base_restante = base_calcul
        
        for tranche in self.tranche_ids.sorted('seuil_min'):
            if base_restante <= 0:
                break
            
            # Calculer la portion applicable à cette tranche
            if base_calcul > tranche.seuil_min:
                if tranche.seuil_max and tranche.seuil_max > tranche.seuil_min:
                    tranche_applicable = min(base_restante, tranche.seuil_max - tranche.seuil_min)
                else:
                    tranche_applicable = base_restante
                
                montant += tranche_applicable * tranche.taux / 100
                base_restante -= tranche_applicable
        
        return montant


class FiscaliteBaremeTranche(models.Model):
    """Modèle pour les tranches de barème fiscal"""
    
    _name = 'fiscalite.bareme.tranche'
    _description = 'Tranche de Barème Fiscal'
    _order = 'bareme_id, seuil_min'
    
    # Relations
    bareme_id = fields.Many2one(
        'fiscalite.bareme',
        string='Barème',
        required=True,
        ondelete='cascade'
    )
    
    # Configuration de la tranche
    name = fields.Char(
        string='Nom de la Tranche',
        required=True,
        help="Nom descriptif de la tranche"
    )
    
    seuil_min = fields.Float(
        string='Seuil Minimum',
        required=True,
        help="Valeur minimum pour cette tranche"
    )
    
    seuil_max = fields.Float(
        string='Seuil Maximum',
        help="Valeur maximum pour cette tranche (laisser vide pour illimité)"
    )
    
    taux = fields.Float(
        string='Taux (%)',
        required=True,
        help="Taux applicable à cette tranche"
    )
    
    montant_fixe = fields.Float(
        string='Montant Fixe (FCFA)',
        default=0.0,
        help="Montant fixe à ajouter pour cette tranche"
    )
    
    # Contraintes
    _sql_constraints = [
        ('seuil_coherence', 'CHECK(seuil_max IS NULL OR seuil_max > seuil_min)', 
         'Le seuil maximum doit être supérieur au seuil minimum !'),
        ('taux_positif', 'CHECK(taux >= 0)', 'Le taux doit être positif !'),
        ('montant_positif', 'CHECK(montant_fixe >= 0)', 'Le montant fixe doit être positif !'),
    ]