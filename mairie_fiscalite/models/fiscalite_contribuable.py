# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class FiscaliteContribuable(models.Model):
    """Modèle pour la gestion des contribuables fiscaux"""
    
    _name = 'fiscalite.contribuable'
    _description = 'Contribuable Fiscal'
    _inherits = {'res.partner': 'partner_id'}
    _order = 'numero_fiscal, name'
    _rec_name = 'display_name'
    
    # Relation avec res.partner (héritage)
    partner_id = fields.Many2one(
        'res.partner',
        string='Contact',
        required=True,
        ondelete='cascade',
        help="Contact associé au contribuable"
    )
    
    # Identification fiscale
    numero_fiscal = fields.Char(
        string='Numéro Fiscal',
        required=True,
        copy=False,
        help="Numéro fiscal unique du contribuable"
    )
    
    display_name = fields.Char(
        string='Nom Complet',
        compute='_compute_display_name',
        store=True,
        help="Nom d'affichage complet"
    )
    
    # Catégorisation
    categorie_contribuable = fields.Selection([
        ('particulier', 'Particulier'),
        ('professionnel', 'Professionnel'),
        ('collectivite', 'Collectivité'),
        ('exonere', 'Exonéré')
    ], string='Catégorie', required=True, default='particulier',
       help="Catégorie du contribuable")
    
    sous_categorie = fields.Selection([
        # Particuliers
        ('resident', 'Résident'),
        ('non_resident', 'Non-Résident'),
        ('proprietaire', 'Propriétaire'),
        ('locataire', 'Locataire'),
        # Professionnels
        ('entreprise', 'Entreprise'),
        ('artisan', 'Artisan'),
        ('commercant', 'Commerçant'),
        ('liberal', 'Profession Libérale'),
        ('agriculteur', 'Agriculteur'),
        # Collectivités
        ('association', 'Association'),
        ('ong', 'ONG'),
        ('institution', 'Institution'),
        ('etat', 'État'),
        # Exonérés
        ('diplomate', 'Diplomate'),
        ('invalide', 'Invalide de Guerre'),
        ('ancien_combattant', 'Ancien Combattant'),
        ('autre_exonere', 'Autre Exonération')
    ], string='Sous-Catégorie',
       help="Sous-catégorie détaillée du contribuable")
    
    # Informations fiscales
    date_inscription = fields.Date(
        string='Date d\'Inscription',
        default=fields.Date.today,
        required=True,
        help="Date d'inscription au fichier fiscal"
    )
    
    statut_fiscal = fields.Selection([
        ('actif', 'Actif'),
        ('inactif', 'Inactif'),
        ('suspendu', 'Suspendu'),
        ('radie', 'Radié')
    ], string='Statut Fiscal', default='actif',
       help="Statut fiscal du contribuable")
    
    # Exonérations
    exoneration_ids = fields.One2many(
        'fiscalite.exoneration',
        'contribuable_id',
        string='Exonérations',
        help="Exonérations accordées au contribuable"
    )
    
    # Propriétés et activités
    propriete_ids = fields.One2many(
        'fiscalite.propriete',
        'contribuable_id',
        string='Propriétés',
        help="Propriétés du contribuable"
    )
    
    activite_ids = fields.One2many(
        'fiscalite.activite',
        'contribuable_id',
        string='Activités Professionnelles',
        help="Activités professionnelles du contribuable"
    )
    
    # Historique fiscal
    avis_imposition_ids = fields.One2many(
        'fiscalite.avis.imposition',
        'contribuable_id',
        string='Avis d\'Imposition',
        help="Avis d'imposition émis pour ce contribuable"
    )
    
    paiement_ids = fields.One2many(
        'fiscalite.paiement',
        'contribuable_id',
        string='Paiements',
        help="Paiements effectués par le contribuable"
    )
    
    relance_ids = fields.One2many(
        'fiscalite.relance',
        'contribuable_id',
        string='Relances',
        help="Relances envoyées au contribuable"
    )
    
    # Informations de contact fiscal
    adresse_fiscale = fields.Text(
        string='Adresse Fiscale',
        help="Adresse pour les correspondances fiscales"
    )
    
    telephone_fiscal = fields.Char(
        string='Téléphone Fiscal',
        help="Numéro de téléphone pour les contacts fiscaux"
    )
    
    email_fiscal = fields.Char(
        string='Email Fiscal',
        help="Adresse email pour les notifications fiscales"
    )
    
    # Préférences de communication
    mode_notification = fields.Selection([
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('courrier', 'Courrier'),
        ('email_sms', 'Email + SMS'),
        ('tous', 'Tous les Modes')
    ], string='Mode de Notification', default='email',
       help="Mode préféré pour les notifications")
    
    accepte_email = fields.Boolean(
        string='Accepte les Emails',
        default=True,
        help="Le contribuable accepte de recevoir des emails"
    )
    
    accepte_sms = fields.Boolean(
        string='Accepte les SMS',
        default=True,
        help="Le contribuable accepte de recevoir des SMS"
    )
    
    # Calculs fiscaux
    total_du = fields.Float(
        string='Total Dû (FCFA)',
        compute='_compute_totaux',
        store=True,
        help="Montant total dû par le contribuable"
    )
    
    total_paye = fields.Float(
        string='Total Payé (FCFA)',
        compute='_compute_totaux',
        store=True,
        help="Montant total payé par le contribuable"
    )
    
    solde = fields.Float(
        string='Solde (FCFA)',
        compute='_compute_totaux',
        store=True,
        help="Solde du contribuable (positif = dû, négatif = crédit)"
    )
    
    # Statistiques
    nb_proprietes = fields.Integer(
        string='Nombre de Propriétés',
        compute='_compute_statistiques',
        help="Nombre de propriétés du contribuable"
    )
    
    nb_activites = fields.Integer(
        string='Nombre d\'Activités',
        compute='_compute_statistiques',
        help="Nombre d'activités professionnelles"
    )
    
    nb_avis_emis = fields.Integer(
        string='Nombre d\'Avis Émis',
        compute='_compute_statistiques',
        help="Nombre d'avis d'imposition émis"
    )
    
    nb_paiements = fields.Integer(
        string='Nombre de Paiements',
        compute='_compute_statistiques',
        help="Nombre de paiements effectués"
    )
    
    derniere_activite = fields.Date(
        string='Dernière Activité',
        compute='_compute_statistiques',
        help="Date de la dernière activité fiscale"
    )
    
    # Contraintes
    _sql_constraints = [
        ('numero_fiscal_unique', 'UNIQUE(numero_fiscal)', 
         'Le numéro fiscal doit être unique !'),
    ]
    
    @api.model
    def create(self, vals):
        """Génère automatiquement le numéro fiscal à la création"""
        if not vals.get('numero_fiscal'):
            vals['numero_fiscal'] = self.env['ir.sequence'].next_by_code('fiscalite.contribuable')
        return super().create(vals)
    
    @api.depends('name', 'numero_fiscal')
    def _compute_display_name(self):
        """Calcule le nom d'affichage complet"""
        for record in self:
            if record.name and record.numero_fiscal:
                record.display_name = f"[{record.numero_fiscal}] {record.name}"
            else:
                record.display_name = record.name or record.numero_fiscal or ''
    
    @api.depends('avis_imposition_ids.montant_total', 'avis_imposition_ids.montant_paye', 
                 'avis_imposition_ids.state')
    def _compute_totaux(self):
        """Calcule les totaux fiscaux du contribuable"""
        for record in self:
            avis_valides = record.avis_imposition_ids.filtered(
                lambda a: a.state in ['emis', 'paye', 'impaye', 'contentieux']
            )
            
            record.total_du = sum(avis_valides.mapped('montant_total'))
            record.total_paye = sum(avis_valides.mapped('montant_paye'))
            record.solde = record.total_du - record.total_paye
    
    @api.depends('propriete_ids', 'activite_ids', 'avis_imposition_ids', 'paiement_ids')
    def _compute_statistiques(self):
        """Calcule les statistiques du contribuable"""
        for record in self:
            record.nb_proprietes = len(record.propriete_ids)
            record.nb_activites = len(record.activite_ids)
            record.nb_avis_emis = len(record.avis_imposition_ids)
            record.nb_paiements = len(record.paiement_ids)
            
            # Dernière activité
            dates = []
            if record.avis_imposition_ids:
                dates.extend(record.avis_imposition_ids.mapped('date_emission'))
            if record.paiement_ids:
                dates.extend(record.paiement_ids.mapped('date_paiement'))
            
            record.derniere_activite = max(dates) if dates else False
    
    @api.constrains('email_fiscal')
    def _check_email_fiscal(self):
        """Valide le format de l'email fiscal"""
        for record in self:
            if record.email_fiscal:
                # Validation basique de l'email
                import re
                if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', record.email_fiscal):
                    raise ValidationError(_("Format d'email fiscal invalide."))
    
    def action_voir_avis_imposition(self):
        """Action pour voir les avis d'imposition du contribuable"""
        self.ensure_one()
        return {
            'name': _('Avis d\'Imposition - %s') % self.display_name,
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.avis.imposition',
            'view_mode': 'tree,form,kanban',
            'domain': [('contribuable_id', '=', self.id)],
            'context': {'default_contribuable_id': self.id},
        }
    
    def action_voir_paiements(self):
        """Action pour voir les paiements du contribuable"""
        self.ensure_one()
        return {
            'name': _('Paiements - %s') % self.display_name,
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.paiement',
            'view_mode': 'tree,form',
            'domain': [('contribuable_id', '=', self.id)],
            'context': {'default_contribuable_id': self.id},
        }
    
    def action_voir_proprietes(self):
        """Action pour voir les propriétés du contribuable"""
        self.ensure_one()
        return {
            'name': _('Propriétés - %s') % self.display_name,
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.propriete',
            'view_mode': 'tree,form,kanban',
            'domain': [('contribuable_id', '=', self.id)],
            'context': {'default_contribuable_id': self.id},
        }
    
    def action_voir_activites(self):
        """Action pour voir les activités du contribuable"""
        self.ensure_one()
        return {
            'name': _('Activités - %s') % self.display_name,
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.activite',
            'view_mode': 'tree,form',
            'domain': [('contribuable_id', '=', self.id)],
            'context': {'default_contribuable_id': self.id},
        }
    
    def action_emettre_avis(self):
        """Action pour émettre un nouvel avis d'imposition"""
        self.ensure_one()
        return {
            'name': _('Nouvel Avis d\'Imposition'),
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.avis.imposition',
            'view_mode': 'form',
            'context': {'default_contribuable_id': self.id},
            'target': 'new',
        }
    
    def action_enregistrer_paiement(self):
        """Action pour enregistrer un nouveau paiement"""
        self.ensure_one()
        return {
            'name': _('Nouveau Paiement'),
            'type': 'ir.actions.act_window',
            'res_model': 'fiscalite.paiement',
            'view_mode': 'form',
            'context': {'default_contribuable_id': self.id},
            'target': 'new',
        }
    
    def action_suspendre(self):
        """Suspend le contribuable"""
        for record in self:
            record.statut_fiscal = 'suspendu'
    
    def action_reactiver(self):
        """Réactive le contribuable"""
        for record in self:
            record.statut_fiscal = 'actif'
    
    def action_radier(self):
        """Radie le contribuable"""
        for record in self:
            record.statut_fiscal = 'radie'
            record.active = False
    
    def calculer_taxes_annuelles(self, annee=None):
        """
        Calcule les taxes annuelles du contribuable
        
        Args:
            annee (int): Année de calcul (par défaut année courante)
            
        Returns:
            dict: Dictionnaire des taxes par type
        """
        self.ensure_one()
        
        if not annee:
            annee = fields.Date.today().year
        
        taxes = {}
        
        # Taxes foncières sur les propriétés
        for propriete in self.propriete_ids:
            if propriete.active:
                for type_taxe in propriete.types_taxes_applicables():
                    montant = type_taxe.calculer_montant(
                        surface=propriete.surface,
                        valeur_locative=propriete.valeur_locative,
                        zone_id=propriete.zone_id.id
                    )
                    
                    if type_taxe.id not in taxes:
                        taxes[type_taxe.id] = {
                            'type_taxe': type_taxe,
                            'montant': 0.0,
                            'details': []
                        }
                    
                    taxes[type_taxe.id]['montant'] += montant
                    taxes[type_taxe.id]['details'].append({
                        'propriete': propriete,
                        'montant': montant
                    })
        
        # Taxes professionnelles sur les activités
        for activite in self.activite_ids:
            if activite.active:
                for type_taxe in activite.types_taxes_applicables():
                    montant = type_taxe.calculer_montant(
                        base_calcul=activite.chiffre_affaires,
                        surface=activite.surface_locale
                    )
                    
                    if type_taxe.id not in taxes:
                        taxes[type_taxe.id] = {
                            'type_taxe': type_taxe,
                            'montant': 0.0,
                            'details': []
                        }
                    
                    taxes[type_taxe.id]['montant'] += montant
                    taxes[type_taxe.id]['details'].append({
                        'activite': activite,
                        'montant': montant
                    })
        
        return taxes