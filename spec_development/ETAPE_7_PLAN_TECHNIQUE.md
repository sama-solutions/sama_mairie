# 📋 ÉTAPE 7 : PLAN TECHNIQUE DÉTAILLÉ

## 📋 **COMMANDE SPECIFY : `/plan`**

**Objectif** : Créer le plan technique détaillé d'implémentation du module mairie_ressources_humaines_plus basé sur l'extension des modules Odoo HR.

**Commande** : `/plan`

---

## 🎯 **PLAN TECHNIQUE COMPLET**

### **Module** : mairie_ressources_humaines_plus
### **Architecture** : Extension Odoo 18 CE + Spécificités SAMA MAIRIE
### **Durée Estimée** : 2 semaines (vs 6 semaines from scratch)

---

## 🏗️ **ARCHITECTURE TECHNIQUE**

### **Structure du Module**

```
mairie_ressources_humaines_plus/
├── __init__.py                          # Initialisation module
├── __manifest__.py                      # Manifest avec dépendances
├── models/                              # Modèles de données
│   ├── __init__.py
│   ├── hr_employee_inherit.py          # Extension hr.employee
│   ├── hr_leave_type_inherit.py        # Extension hr.leave.type
│   ├── hr_attendance_inherit.py        # Extension hr.attendance
│   ├── hr_formation_municipale.py      # Nouveau modèle formations
│   ├── hr_evaluation_municipale.py     # Nouveau modèle évaluations
│   ├── hr_formation_type.py            # Types de formations
│   ├── hr_employee_indice_history.py   # Historique indices
│   ├── mairie_citoyen_inherit.py       # Extension mairie.citoyen
│   └── res_config_settings.py          # Configuration système
├── views/                               # Vues et interfaces
│   ├── hr_employee_views_inherit.xml   # Extension vues employés
│   ├── hr_formation_views.xml          # Vues formations
│   ├── hr_evaluation_views.xml         # Vues évaluations
│   ├── hr_dashboard_municipal.xml      # Dashboard RH municipal
│   ├── hr_reports_views.xml            # Vues rapports
│   └── hr_menus.xml                     # Menus et actions
├── data/                                # Données de base
│   ├── hr_data_senegal.xml             # Données Sénégal
│   ├── hr_formation_types.xml          # Types formations obligatoires
│   ├── hr_leave_types_fp.xml           # Types congés FP
│   ├── hr_sequences.xml                # Séquences numérotation
│   └── mail_templates.xml              # Templates emails
├── security/                            # Sécurité et droits
│   ├── ir.model.access.csv             # Droits d'accès modèles
│   ├── hr_security_groups.xml          # Groupes de sécurité
│   └── hr_security_rules.xml           # Règles de sécurité
├── wizard/                              # Assistants
│   ├── __init__.py
│   ├── hr_evaluation_wizard.py         # Assistant évaluation
│   ├── hr_formation_planning_wizard.py # Planification formations
│   └── hr_migration_wizard.py          # Migration données
├── report/                              # Rapports
│   ├── __init__.py
│   ├── hr_reports.py                   # Rapports Python
│   └── templates/                       # Templates rapports
│       ├── employee_report.xml
│       ├── formation_report.xml
│       └── evaluation_report.xml
├── static/                              # Ressources statiques
│   ├── description/                     # Description module
│   │   ├── icon.png
│   │   ├── banner.png
│   │   └── index.html
│   └── src/                            # Assets frontend
│       ├── js/
│       │   ├── hr_dashboard.js
│       │   └── hr_kanban.js
│       └── css/
│           └── hr_municipal.css
├── tests/                               # Tests automatisés
│   ├── __init__.py
│   ├── test_hr_employee_inherit.py     # Tests employés
│   ├── test_hr_formation.py            # Tests formations
│   ├── test_hr_evaluation.py           # Tests évaluations
│   ├── test_integration_sama.py        # Tests intégration
│   └── test_compatibility_odoo.py      # Tests compatibilité
├── migrations/                          # Scripts migration
│   ├── 18.0.1.0.0/
│   │   ├── pre-migration.py
│   │   └── post-migration.py
│   └── scripts/
│       └── migrate_existing_data.py
├── demo/                                # Données de démonstration
│   ├── hr_demo_employees.xml
│   ├── hr_demo_formations.xml
│   └── hr_demo_evaluations.xml
├── docs/                                # Documentation
│   ├── README.md
│   ├── INSTALLATION.md
│   ├── USER_GUIDE.md
│   └── TECHNICAL_DOC.md
└── scripts/                             # Scripts utilitaires
    ├── test_module.sh
    ├── deploy.sh
    └── backup_data.sh
```

---

## 🔧 **IMPLÉMENTATION DÉTAILLÉE**

### **Phase 1 : Infrastructure et Configuration (2 jours)**

#### **1.1 Manifest et Dépendances**

```python
# __manifest__.py
{
    'name': 'SAMA MAIRIE - Ressources Humaines Plus',
    'version': '18.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Extension RH Odoo pour municipalités sénégalaises',
    'description': """
        Extension complète des modules RH Odoo 18 CE pour répondre aux besoins
        spécifiques de la gestion des ressources humaines dans les municipalités
        sénégalaises, avec intégration de la fonction publique locale.
    """,
    'author': 'SAMA Solutions',
    'website': 'https://sama-solutions.com',
    'license': 'LGPL-3',
    'depends': [
        # Modules Odoo de base (ordre critique)
        'hr',
        'hr_attendance', 
        'hr_holidays',
        'hr_expense',
        'portal',
        'website',
        
        # Modules SAMA MAIRIE
        'mairie_citoyen',
    ],
    'data': [
        # Sécurité (ordre critique)
        'security/hr_security_groups.xml',
        'security/ir.model.access.csv',
        'security/hr_security_rules.xml',
        
        # Données de base
        'data/hr_sequences.xml',
        'data/hr_formation_types.xml',
        'data/hr_leave_types_fp.xml',
        'data/hr_data_senegal.xml',
        'data/mail_templates.xml',
        
        # Vues (ordre d'affichage)
        'views/hr_menus.xml',
        'views/hr_employee_views_inherit.xml',
        'views/hr_formation_views.xml',
        'views/hr_evaluation_views.xml',
        'views/hr_dashboard_municipal.xml',
        'views/hr_reports_views.xml',
    ],
    'demo': [
        'demo/hr_demo_employees.xml',
        'demo/hr_demo_formations.xml',
        'demo/hr_demo_evaluations.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'mairie_ressources_humaines_plus/static/src/js/hr_dashboard.js',
            'mairie_ressources_humaines_plus/static/src/js/hr_kanban.js',
            'mairie_ressources_humaines_plus/static/src/css/hr_municipal.css',
        ],
    },
    'images': ['static/description/banner.png'],
    'installable': True,
    'auto_install': False,
    'application': False,
    'sequence': 20,
    'pre_init_hook': 'pre_init_hook',
    'post_init_hook': 'post_init_hook',
    'uninstall_hook': 'uninstall_hook',
}
```

#### **1.2 Hooks d'Installation**

```python
# __init__.py
from . import models
from . import wizard
from . import report

def pre_init_hook(cr, registry):
    """Hook avant installation"""
    # Vérifier compatibilité Odoo
    _check_odoo_version(cr)
    # Sauvegarder données existantes si nécessaire
    _backup_existing_data(cr)

def post_init_hook(cr, registry):
    """Hook après installation"""
    # Créer données de base
    _create_base_data(cr, registry)
    # Migrer données existantes
    _migrate_existing_employees(cr, registry)
    # Configurer séquences
    _setup_sequences(cr, registry)

def uninstall_hook(cr, registry):
    """Hook avant désinstallation"""
    # Nettoyer données spécifiques
    _cleanup_sama_data(cr)
```

#### **1.3 Configuration Système**

```python
# models/res_config_settings.py
class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'
    
    # Configuration grille indices
    grille_indices_fp = fields.Text(
        'Grille Indices Fonction Publique',
        config_parameter='mairie_rh_plus.grille_indices_fp',
        default=lambda self: self._default_grille_indices()
    )
    
    # Configuration formations obligatoires
    formations_obligatoires_actives = fields.Boolean(
        'Formations Obligatoires Actives',
        config_parameter='mairie_rh_plus.formations_obligatoires',
        default=True
    )
    
    # Configuration évaluations
    evaluation_frequence_mois = fields.Integer(
        'Fréquence Évaluations (mois)',
        config_parameter='mairie_rh_plus.evaluation_frequence',
        default=12
    )
    
    # Configuration synchronisation citoyen
    sync_citoyen_auto = fields.Boolean(
        'Synchronisation Citoyen Automatique',
        config_parameter='mairie_rh_plus.sync_citoyen_auto',
        default=True
    )
    
    def _default_grille_indices(self):
        return json.dumps({
            'a': {1: 800, 2: 850, 3: 900, 4: 950, 5: 1000, 6: 1050, 7: 1100, 8: 1150, 9: 1200, 10: 1250},
            'b': {1: 600, 2: 650, 3: 700, 4: 750, 5: 800, 6: 850, 7: 900, 8: 950, 9: 1000, 10: 1050},
            'c': {1: 400, 2: 450, 3: 500, 4: 550, 5: 600, 6: 650, 7: 700, 8: 750, 9: 800, 10: 850}
        })
```

---

### **Phase 2 : Extensions des Modèles Odoo (3 jours)**

#### **2.1 Extension hr.employee (Jour 1)**

```python
# models/hr_employee_inherit.py
class HrEmployeeInherit(models.Model):
    """Extension complète du modèle hr.employee"""
    
    _inherit = 'hr.employee'
    
    # ========== CHAMPS IDENTITÉ CIVILE ==========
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
    
    # ========== CHAMPS FONCTION PUBLIQUE ==========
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
    
    # ========== INTÉGRATION SAMA ==========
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
        compute='_compute_formations_stats'
    )
    
    nb_formations_obligatoires = fields.Integer(
        string='Formations obligatoires',
        compute='_compute_formations_stats'
    )
    
    formations_manquantes = fields.Integer(
        string='Formations manquantes',
        compute='_compute_formations_stats'
    )
    
    derniere_evaluation = fields.Date(
        string='Dernière évaluation',
        compute='_compute_evaluation_stats'
    )
    
    note_derniere_evaluation = fields.Float(
        string='Note dernière évaluation',
        compute='_compute_evaluation_stats'
    )
    
    prochaine_evaluation_due = fields.Date(
        string='Prochaine évaluation due',
        compute='_compute_evaluation_stats'
    )
    
    anciennete_fp = fields.Integer(
        string='Ancienneté (années)',
        compute='_compute_anciennete_fp'
    )
    
    cni_expire = fields.Boolean(
        string='CNI expirée',
        compute='_compute_cni_expire'
    )
    
    formations_conformes = fields.Boolean(
        string='Formations conformes',
        compute='_compute_formations_stats'
    )
    
    # ========== MÉTHODES DE CALCUL ==========
    
    @api.depends('categorie_fp', 'echelon_fp', 'position_speciale')
    def _compute_indice_fp(self):
        """Calcule l'indice selon la grille officielle"""
        grille_param = self.env['ir.config_parameter'].sudo().get_param(
            'mairie_rh_plus.grille_indices_fp'
        )
        
        if grille_param:
            try:
                grille = json.loads(grille_param)
            except:
                grille = self._get_default_grille()
        else:
            grille = self._get_default_grille()
        
        for record in self:
            if record.position_speciale != 'activite':
                # Position spéciale : indice gelé
                record.indice_fp = record._get_indice_position_speciale()
            elif record.categorie_fp and record.echelon_fp:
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
            formations_requises = self.env['hr.formation.type'].search([
                ('is_obligatoire', '=', True)
            ])
            formations_realisees = formations_obligatoires.mapped('formation_type_id')
            formations_manquantes = formations_requises - formations_realisees
            
            record.formations_manquantes = len(formations_manquantes)
            record.formations_conformes = len(formations_manquantes) == 0
    
    @api.depends('evaluation_ids', 'evaluation_ids.date_evaluation', 'evaluation_ids.note_globale')
    def _compute_evaluation_stats(self):
        """Calcule les statistiques d'évaluation"""
        for record in self:
            if record.evaluation_ids:
                derniere_eval = record.evaluation_ids.sorted('date_evaluation', reverse=True)[0]
                record.derniere_evaluation = derniere_eval.date_evaluation
                record.note_derniere_evaluation = derniere_eval.note_globale
                
                # Prochaine évaluation (12 mois après la dernière)
                if record.derniere_evaluation:
                    record.prochaine_evaluation_due = record.derniere_evaluation + timedelta(days=365)
                else:
                    record.prochaine_evaluation_due = False
            else:
                record.derniere_evaluation = False
                record.note_derniere_evaluation = 0
                # Première évaluation 6 mois après titularisation
                if record.date_titularisation:
                    record.prochaine_evaluation_due = record.date_titularisation + timedelta(days=180)
                else:
                    record.prochaine_evaluation_due = False
    
    @api.depends('date_titularisation')
    def _compute_anciennete_fp(self):
        """Calcule l'ancienneté dans la fonction publique"""
        for record in self:
            if record.date_titularisation:
                today = fields.Date.today()
                delta = today - record.date_titularisation
                record.anciennete_fp = delta.days // 365
            else:
                record.anciennete_fp = 0
    
    @api.depends('date_expiration_cni')
    def _compute_cni_expire(self):
        """Vérifie si la CNI est expirée"""
        for record in self:
            if record.date_expiration_cni:
                record.cni_expire = record.date_expiration_cni < fields.Date.today()
            else:
                record.cni_expire = False
    
    # ========== CONTRAINTES ==========
    
    @api.constrains('matricule_fonction_publique')
    def _check_matricule_unique(self):
        """Vérifie l'unicité du matricule FP"""
        for record in self:
            if record.matricule_fonction_publique:
                existing = self.search([
                    ('matricule_fonction_publique', '=', record.matricule_fonction_publique),
                    ('id', '!=', record.id)
                ])
                if existing:
                    raise ValidationError(_(
                        "Le matricule fonction publique '%s' est déjà utilisé par %s."
                    ) % (record.matricule_fonction_publique, existing.name))
    
    @api.constrains('echelon_fp')
    def _check_echelon_valid(self):
        """Vérifie que l'échelon est valide"""
        for record in self:
            if record.echelon_fp and (record.echelon_fp < 1 or record.echelon_fp > 10):
                raise ValidationError(_("L'échelon doit être compris entre 1 et 10."))
    
    @api.constrains('numero_cni')
    def _check_cni_format(self):
        """Vérifie le format du numéro CNI"""
        import re
        for record in self:
            if record.numero_cni:
                if not re.match(r'^\d{13}$', record.numero_cni):
                    raise ValidationError(_(
                        "Le numéro CNI doit contenir exactement 13 chiffres."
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
    
    # ========== MÉTHODES CRUD ==========
    
    @api.model
    def create(self, vals):
        """Génère automatiquement le matricule FP et lie au citoyen"""
        # Génération matricule FP
        if not vals.get('matricule_fonction_publique') and vals.get('categorie_fp'):
            vals['matricule_fonction_publique'] = self._generate_matricule_fp(vals['categorie_fp'])
        
        # Création employé
        employee = super().create(vals)
        
        # Liaison automatique avec citoyen
        if not employee.citoyen_id and employee.numero_cni:
            employee._auto_link_citoyen()
        
        return employee
    
    def write(self, vals):
        """Synchronise avec citoyen et historise les changements"""
        # Historiser changements importants
        for record in self:
            if 'indice_fp' in vals and vals['indice_fp'] != record.indice_fp:
                record._create_indice_history(vals['indice_fp'])
            
            if 'categorie_fp' in vals and vals['categorie_fp'] != record.categorie_fp:
                record.message_post(
                    body=f"Changement de catégorie : {record.categorie_fp} → {vals['categorie_fp']}"
                )
        
        result = super().write(vals)
        
        # Synchronisation avec citoyen
        if self.env.context.get('sync_citoyen', True):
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
                self.citoyen_id = citoyen.id
            else:
                # Créer automatiquement le citoyen
                self._create_citoyen_from_employee()
    
    def _create_citoyen_from_employee(self):
        """Crée automatiquement un citoyen depuis l'employé"""
        self.ensure_one()
        citoyen_vals = {
            'nom': self.lastname or self.name.split()[-1],
            'prenom': self.firstname or ' '.join(self.name.split()[:-1]),
            'numero_cni': self.numero_cni,
            'telephone': self.private_phone,
            'email': self.private_email,
            'date_naissance': self.birthday,
            'lieu_naissance': self.place_of_birth,
            'genre': self.gender,
            'situation_matrimoniale': self.marital,
        }
        
        citoyen = self.env['mairie.citoyen'].create(citoyen_vals)
        self.citoyen_id = citoyen.id
        
        self.message_post(
            body=f"Citoyen créé automatiquement : {citoyen.identifiant_unique}"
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
            self.citoyen_id.with_context(sync_employee=False).write(sync_fields)
    
    def _create_indice_history(self, nouvel_indice):
        """Crée un historique de changement d'indice"""
        self.ensure_one()
        self.env['hr.employee.indice.history'].create({
            'employee_id': self.id,
            'date_changement': fields.Date.today(),
            'ancien_indice': self.indice_fp,
            'nouvel_indice': nouvel_indice,
            'motif_changement': 'avancement',  # À déterminer selon contexte
        })
    
    # ========== ACTIONS MÉTIER ==========
    
    def action_avancement_echelon(self):
        """Action pour l'avancement d'échelon"""
        self.ensure_one()
        if self.echelon_fp >= 10:
            raise UserError(_("L'employé est déjà à l'échelon maximum."))
        
        ancien_echelon = self.echelon_fp
        self.echelon_fp += 1
        
        self.message_post(
            body=f"Avancement d'échelon : {ancien_echelon} → {self.echelon_fp}"
        )
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Avancement réalisé'),
                'message': f'Avancement d\'échelon de {self.name} : {ancien_echelon} → {self.echelon_fp}',
                'type': 'success',
            }
        }
    
    def action_view_formations(self):
        """Action pour voir les formations"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': f'Formations de {self.name}',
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
            'name': f'Évaluations de {self.name}',
            'res_model': 'hr.evaluation.municipale',
            'view_mode': 'tree,form',
            'domain': [('employee_id', '=', self.id)],
            'context': {'default_employee_id': self.id},
        }
    
    def action_create_evaluation(self):
        """Action pour créer une nouvelle évaluation"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': f'Nouvelle évaluation - {self.name}',
            'res_model': 'hr.evaluation.municipale',
            'view_mode': 'form',
            'context': {
                'default_employee_id': self.id,
                'default_evaluateur_id': self.parent_id.id if self.parent_id else False,
            },
            'target': 'current',
        }
    
    # ========== MÉTHODES UTILITAIRES ==========
    
    def _get_default_grille(self):
        """Retourne la grille par défaut"""
        return {
            'a': {1: 800, 2: 850, 3: 900, 4: 950, 5: 1000, 6: 1050, 7: 1100, 8: 1150, 9: 1200, 10: 1250},
            'b': {1: 600, 2: 650, 3: 700, 4: 750, 5: 800, 6: 850, 7: 900, 8: 950, 9: 1000, 10: 1050},
            'c': {1: 400, 2: 450, 3: 500, 4: 550, 5: 600, 6: 650, 7: 700, 8: 750, 9: 800, 10: 850}
        }
    
    def _get_indice_position_speciale(self):
        """Calcule l'indice pour positions spéciales"""
        # Logique spécifique selon position
        if self.position_speciale == 'detachement':
            return self.indice_fp  # Maintien de l'indice
        elif self.position_speciale == 'disponibilite':
            return 0  # Pas d'indice
        else:
            return self.indice_fp
```

#### **2.2 Nouveaux Modèles Spécifiques (Jour 2)**

```python
# models/hr_formation_municipale.py
class HrFormationMunicipale(models.Model):
    """Gestion des formations municipales"""
    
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
    
    duree_heures = fields.Float(
        string='Durée (heures)',
        required=True,
        help="Durée totale de la formation en heures"
    )
    
    organisme_formateur = fields.Char(
        string='Organisme formateur',
        required=True
    )
    
    lieu_formation = fields.Char(
        string='Lieu de formation'
    )
    
    cout_formation = fields.Float(
        string='Coût formation',
        help="Coût total de la formation"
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
    
    notes = fields.Text(
        string='Notes et observations'
    )
    
    state = fields.Selection([
        ('planifie', 'Planifiée'),
        ('en_cours', 'En cours'),
        ('termine', 'Terminée'),
        ('annule', 'Annulée'),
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
    
    # Champs calculés
    is_obligatoire = fields.Boolean(
        related='formation_type_id.is_obligatoire',
        store=True,
        readonly=True
    )
    
    is_en_retard = fields.Boolean(
        string='En retard',
        compute='_compute_is_en_retard'
    )
    
    @api.depends('date_formation', 'state')
    def _compute_is_en_retard(self):
        """Détermine si la formation est en retard"""
        for record in self:
            if record.state == 'planifie' and record.date_formation:
                record.is_en_retard = record.date_formation < fields.Date.today()
            else:
                record.is_en_retard = False
    
    @api.constrains('note_obtenue')
    def _check_note_obtenue(self):
        """Vérifie que la note est valide"""
        for record in self:
            if record.note_obtenue and (record.note_obtenue < 0 or record.note_obtenue > 20):
                raise ValidationError(_("La note doit être comprise entre 0 et 20."))
    
    def action_commencer(self):
        """Commencer la formation"""
        self.state = 'en_cours'
        self.message_post(body="Formation commencée")
    
    def action_terminer(self):
        """Terminer la formation"""
        self.state = 'termine'
        self.message_post(body="Formation terminée")
        
        # Vérifier si toutes les formations obligatoires sont faites
        if self.is_obligatoire:
            self.employee_id._check_formations_obligatoires_completes()
    
    def action_annuler(self):
        """Annuler la formation"""
        self.state = 'annule'
        self.message_post(body="Formation annulée")


# models/hr_formation_type.py
class HrFormationType(models.Model):
    """Types de formations avec règles"""
    
    _name = 'hr.formation.type'
    _description = 'Type de Formation'
    _order = 'sequence, name'
    
    name = fields.Char('Nom Formation', required=True)
    sequence = fields.Integer('Séquence', default=10)
    
    type_formation = fields.Selection([
        ('obligatoire', 'Formation Obligatoire'),
        ('continue', 'Formation Continue'),
        ('specialisation', 'Spécialisation'),
        ('recyclage', 'Recyclage'),
    ], string='Type', required=True, default='obligatoire')
    
    is_obligatoire = fields.Boolean(
        'Formation Obligatoire',
        compute='_compute_is_obligatoire',
        store=True
    )
    
    periodicite_mois = fields.Integer(
        'Périodicité (mois)',
        help="Fréquence de recyclage en mois (0 = une seule fois)"
    )
    
    duree_standard_heures = fields.Float(
        'Durée Standard (heures)',
        help="Durée standard de la formation"
    )
    
    description = fields.Text('Description')
    
    objectifs = fields.Text('Objectifs pédagogiques')
    
    prerequis = fields.Text('Prérequis')
    
    public_cible = fields.Text('Public cible')
    
    active = fields.Boolean('Actif', default=True)
    
    @api.depends('type_formation')
    def _compute_is_obligatoire(self):
        for record in self:
            record.is_obligatoire = record.type_formation == 'obligatoire'
    
    @api.model
    def create_formations_obligatoires_senegal(self):
        """Crée les formations obligatoires pour le Sénégal"""
        formations = [
            {
                'name': 'Accueil et service citoyen',
                'type_formation': 'obligatoire',
                'periodicite_mois': 0,
                'duree_standard_heures': 16,
                'description': 'Formation sur l\'accueil et le service aux citoyens',
                'objectifs': 'Améliorer la qualité de l\'accueil et du service aux citoyens',
                'public_cible': 'Tous les agents en contact avec le public',
                'sequence': 1,
            },
            {
                'name': 'Procédures administratives',
                'type_formation': 'obligatoire',
                'periodicite_mois': 0,
                'duree_standard_heures': 24,
                'description': 'Formation sur les procédures administratives municipales',
                'objectifs': 'Maîtriser les procédures administratives de base',
                'public_cible': 'Tous les nouveaux agents',
                'sequence': 2,
            },
            {
                'name': 'Éthique et déontologie',
                'type_formation': 'obligatoire',
                'periodicite_mois': 12,
                'duree_standard_heures': 8,
                'description': 'Formation sur l\'éthique et la déontologie dans la fonction publique',
                'objectifs': 'Sensibiliser aux règles d\'éthique et de déontologie',
                'public_cible': 'Tous les agents',
                'sequence': 3,
            },
            {
                'name': 'Sécurité au travail',
                'type_formation': 'obligatoire',
                'periodicite_mois': 12,
                'duree_standard_heures': 4,
                'description': 'Formation sur la sécurité et la santé au travail',
                'objectifs': 'Prévenir les accidents et maladies professionnelles',
                'public_cible': 'Tous les agents',
                'sequence': 4,
            },
        ]
        
        for formation_data in formations:
            if not self.search([('name', '=', formation_data['name'])]):
                self.create(formation_data)
```

#### **2.3 Extension Types de Congés (Jour 3)**

```python
# models/hr_leave_type_inherit.py
class HrLeaveTypeInherit(models.Model):
    """Extension des types de congés pour la fonction publique"""
    
    _inherit = 'hr.leave.type'
    
    # Spécificités fonction publique
    is_fonction_publique = fields.Boolean(
        string='Spécifique Fonction Publique',
        help="Type de congé spécifique à la fonction publique sénégalaise",
        default=False
    )
    
    duree_legale_jours = fields.Integer(
        string='Durée légale (jours)',
        help="Durée légale selon la réglementation sénégalaise"
    )
    
    frequence_attribution = fields.Selection([
        ('annuelle', 'Annuelle'),
        ('unique', 'Une fois dans la carrière'),
        ('selon_anciennete', 'Selon ancienneté'),
        ('selon_situation', 'Selon situation'),
    ], string='Fréquence d\'attribution')
    
    conditions_attribution = fields.Text(
        string='Conditions d\'attribution',
        help="Conditions spécifiques pour bénéficier de ce type de congé"
    )
    
    pieces_justificatives = fields.Text(
        string='Pièces justificatives requises',
        help="Liste des documents à fournir"
    )
    
    anciennete_requise_annees = fields.Integer(
        string='Ancienneté requise (années)',
        help="Nombre d'années d'ancienneté requises"
    )
    
    @api.model
    def create_conges_fonction_publique_senegal(self):
        """Crée les types de congés spécifiques à la fonction publique sénégalaise"""
        conges_fp = [
            {
                'name': 'Congé de Maternité (FP)',
                'is_fonction_publique': True,
                'duree_legale_jours': 98,  # 14 semaines
                'frequence_attribution': 'selon_situation',
                'conditions_attribution': 'Femme enceinte, certificat médical requis',
                'pieces_justificatives': 'Certificat médical, déclaration de grossesse',
                'allocation_type': 'no',
                'validity_start': fields.Date.today().replace(month=1, day=1),
                'validity_stop': fields.Date.today().replace(month=12, day=31),
                'color_name': 'red',
            },
            {
                'name': 'Congé de Paternité (FP)',
                'is_fonction_publique': True,
                'duree_legale_jours': 10,
                'frequence_attribution': 'selon_situation',
                'conditions_attribution': 'Naissance d\'un enfant',
                'pieces_justificatives': 'Acte de naissance, certificat médical',
                'allocation_type': 'no',
                'color_name': 'blue',
            },
            {
                'name': 'Congé de Pèlerinage',
                'is_fonction_publique': True,
                'duree_legale_jours': 30,
                'frequence_attribution': 'unique',
                'anciennete_requise_annees': 10,
                'conditions_attribution': 'Une fois dans la carrière, 10 ans d\'ancienneté minimum',
                'pieces_justificatives': 'Attestation organisme pèlerinage, justificatif ancienneté',
                'allocation_type': 'no',
                'color_name': 'green',
            },
            {
                'name': 'Permission d\'Absence',
                'is_fonction_publique': True,
                'duree_legale_jours': 1,
                'frequence_attribution': 'selon_situation',
                'conditions_attribution': 'Motif familial ou personnel urgent',
                'pieces_justificatives': 'Justificatif du motif',
                'allocation_type': 'no',
                'color_name': 'orange',
            },
            {
                'name': 'Congé de Formation',
                'is_fonction_publique': True,
                'duree_legale_jours': 30,
                'frequence_attribution': 'selon_anciennete',
                'anciennete_requise_annees': 5,
                'conditions_attribution': 'Formation professionnelle, 5 ans d\'ancienneté',
                'pieces_justificatives': 'Programme formation, accord hiérarchie',
                'allocation_type': 'no',
                'color_name': 'purple',
            }
        ]
        
        for conge_data in conges_fp:
            existing = self.search([('name', '=', conge_data['name'])])
            if not existing:
                self.create(conge_data)
```

---

### **Phase 3 : Vues et Interface (2 jours)**

#### **3.1 Extension Vues Employés (Jour 1)**

```xml
<!-- views/hr_employee_views_inherit.xml -->
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    
    <!-- Extension du formulaire employé -->
    <record id="view_employee_form_inherit_sama" model="ir.ui.view">
        <field name="name">hr.employee.form.inherit.sama</field>
        <field name="model">hr.employee</field>
        <field name="inherit_id" ref="hr.view_employee_form"/>
        <field name="arch" type="xml">
            
            <!-- Ajout onglet Fonction Publique -->
            <xpath expr="//notebook" position="inside">
                <page string="Fonction Publique" name="fonction_publique">
                    <group>
                        <group string="Identité Civile">
                            <field name="numero_cni"/>
                            <field name="lieu_delivrance_cni"/>
                            <field name="date_delivrance_cni"/>
                            <field name="date_expiration_cni"/>
                            <field name="cni_expire" invisible="1"/>
                            <div class="alert alert-warning" role="alert" 
                                 attrs="{'invisible': [('cni_expire', '=', False)]}">
                                <strong>Attention :</strong> La CNI de cet employé est expirée !
                            </div>
                        </group>
                        
                        <group string="Fonction Publique">
                            <field name="matricule_fonction_publique"/>
                            <field name="categorie_fp"/>
                            <field name="grade_fp"/>
                            <field name="echelon_fp"/>
                            <field name="indice_fp" readonly="1"/>
                            <field name="corps_fp"/>
                            <field name="position_speciale"/>
                            <field name="date_titularisation"/>
                            <field name="numero_decision"/>
                            <field name="anciennete_fp" readonly="1"/>
                        </group>
                    </group>
                    
                    <group string="Intégration SAMA MAIRIE">
                        <field name="citoyen_id" options="{'no_create': True}"/>
                        <field name="identifiant_unique_sama" readonly="1"/>
                    </group>
                    
                    <group string="Statistiques">
                        <group>
                            <field name="nb_formations"/>
                            <field name="nb_formations_obligatoires"/>
                            <field name="formations_manquantes"/>
                            <field name="formations_conformes"/>
                        </group>
                        <group>
                            <field name="derniere_evaluation"/>
                            <field name="note_derniere_evaluation"/>
                            <field name="prochaine_evaluation_due"/>
                        </group>
                    </group>
                </page>
            </xpath>
            
            <!-- Ajout boutons d'action -->
            <xpath expr="//div[@name='button_box']" position="inside">
                <button name="action_view_formations" type="object"
                        class="oe_stat_button" icon="fa-graduation-cap">
                    <field name="nb_formations" widget="statinfo" string="Formations"/>
                </button>
                
                <button name="action_view_evaluations" type="object"
                        class="oe_stat_button" icon="fa-star">
                    <field name="note_derniere_evaluation" widget="statinfo" string="Dernière Note"/>
                </button>
                
                <button name="action_avancement_echelon" type="object"
                        class="oe_stat_button" icon="fa-arrow-up"
                        attrs="{'invisible': [('echelon_fp', '>=', 10)]}">
                    <div class="o_field_widget o_stat_info">
                        <span class="o_stat_text">Avancement</span>
                        <span class="o_stat_text">Échelon</span>
                    </div>
                </button>
            </xpath>
            
            <!-- Modification champs existants -->
            <xpath expr="//field[@name='work_email']" position="after">
                <field name="formations_conformes" invisible="1"/>
                <div class="alert alert-info" role="alert" 
                     attrs="{'invisible': [('formations_conformes', '=', True)]}">
                    <strong>Info :</strong> Formations obligatoires incomplètes
                </div>
            </xpath>
            
        </field>
    </record>
    
    <!-- Extension de la vue liste -->
    <record id="view_employee_tree_inherit_sama" model="ir.ui.view">
        <field name="name">hr.employee.tree.inherit.sama</field>
        <field name="model">hr.employee</field>
        <field name="inherit_id" ref="hr.view_employee_tree"/>
        <field name="arch" type="xml">
            <xpath expr="//field[@name='work_email']" position="after">
                <field name="matricule_fonction_publique"/>
                <field name="categorie_fp"/>
                <field name="grade_fp"/>
                <field name="formations_conformes"/>
                <field name="cni_expire"/>
            </xpath>
        </field>
    </record>
    
    <!-- Vue Kanban employés par statut -->
    <record id="view_employee_kanban_sama" model="ir.ui.view">
        <field name="name">hr.employee.kanban.sama</field>
        <field name="model">hr.employee</field>
        <field name="arch" type="xml">
            <kanban default_group_by="categorie_fp" class="o_kanban_small_column">
                <field name="name"/>
                <field name="job_id"/>
                <field name="department_id"/>
                <field name="matricule_fonction_publique"/>
                <field name="grade_fp"/>
                <field name="formations_conformes"/>
                <field name="cni_expire"/>
                <field name="image_128"/>
                
                <templates>
                    <t t-name="kanban-box">
                        <div class="oe_kanban_card oe_kanban_global_click">
                            <div class="o_kanban_image">
                                <img t-att-src="kanban_image('hr.employee', 'image_128', record.id.raw_value)" 
                                     alt="Employee" class="o_image_64_cover"/>
                            </div>
                            
                            <div class="oe_kanban_details">
                                <div class="o_kanban_record_top">
                                    <div class="o_kanban_record_headings">
                                        <strong class="o_kanban_record_title">
                                            <field name="name"/>
                                        </strong>
                                        <br/>
                                        <span class="o_kanban_record_subtitle">
                                            <field name="matricule_fonction_publique"/>
                                        </span>
                                    </div>
                                </div>
                                
                                <div class="o_kanban_record_body">
                                    <field name="job_id"/>
                                    <br/>
                                    <field name="department_id"/>
                                    <br/>
                                    <field name="grade_fp"/>
                                </div>
                                
                                <div class="o_kanban_record_bottom">
                                    <div class="oe_kanban_bottom_left">
                                        <span t-if="record.formations_conformes.raw_value" 
                                              class="badge badge-success">Formations OK</span>
                                        <span t-if="!record.formations_conformes.raw_value" 
                                              class="badge badge-warning">Formations manquantes</span>
                                    </div>
                                    <div class="oe_kanban_bottom_right">
                                        <span t-if="record.cni_expire.raw_value" 
                                              class="badge badge-danger">CNI expirée</span>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </t>
                </templates>
            </kanban>
        </field>
    </record>
    
</odoo>
```

#### **3.2 Dashboard RH Municipal (Jour 2)**

```xml
<!-- views/hr_dashboard_municipal.xml -->
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    
    <!-- Dashboard principal RH -->
    <record id="hr_dashboard_municipal" model="ir.ui.view">
        <field name="name">hr.dashboard.municipal</field>
        <field name="model">hr.employee</field>
        <field name="arch" type="xml">
            <dashboard>
                <view type="graph" ref="hr_employee_graph_categorie"/>
                <view type="pivot" ref="hr_employee_pivot_stats"/>
                
                <group>
                    <aggregate name="total_employees" field="id" group_operator="count" 
                              string="Total Employés"/>
                    <aggregate name="category_a" field="id" group_operator="count" 
                              domain="[('categorie_fp','=','a')]" string="Catégorie A"/>
                    <aggregate name="category_b" field="id" group_operator="count" 
                              domain="[('categorie_fp','=','b')]" string="Catégorie B"/>
                    <aggregate name="category_c" field="id" group_operator="count" 
                              domain="[('categorie_fp','=','c')]" string="Catégorie C"/>
                    <aggregate name="formations_non_conformes" field="id" group_operator="count" 
                              domain="[('formations_conformes','=',False)]" string="Formations Non Conformes"/>
                    <aggregate name="cni_expirees" field="id" group_operator="count" 
                              domain="[('cni_expire','=',True)]" string="CNI Expirées"/>
                </group>
                
                <group>
                    <aggregate name="avg_age" field="anciennete_fp" group_operator="avg" 
                              string="Ancienneté Moyenne"/>
                    <aggregate name="evaluations_dues" field="id" group_operator="count" 
                              domain="[('prochaine_evaluation_due','&lt;=',context_today())]" 
                              string="Évaluations Dues"/>
                </group>
            </dashboard>
        </field>
    </record>
    
    <!-- Graphique répartition par catégorie -->
    <record id="hr_employee_graph_categorie" model="ir.ui.view">
        <field name="name">hr.employee.graph.categorie</field>
        <field name="model">hr.employee</field>
        <field name="arch" type="xml">
            <graph string="Répartition par Catégorie" type="pie">
                <field name="categorie_fp" type="row"/>
            </graph>
        </field>
    </record>
    
    <!-- Graphique évolution effectifs -->
    <record id="hr_employee_graph_evolution" model="ir.ui.view">
        <field name="name">hr.employee.graph.evolution</field>
        <field name="model">hr.employee</field>
        <field name="arch" type="xml">
            <graph string="Évolution Effectifs" type="line">
                <field name="date_titularisation" type="row" interval="month"/>
                <field name="categorie_fp" type="col"/>
            </graph>
        </field>
    </record>
    
    <!-- Pivot statistiques -->
    <record id="hr_employee_pivot_stats" model="ir.ui.view">
        <field name="name">hr.employee.pivot.stats</field>
        <field name="model">hr.employee</field>
        <field name="arch" type="xml">
            <pivot string="Statistiques RH">
                <field name="department_id" type="row"/>
                <field name="categorie_fp" type="col"/>
                <field name="id" type="measure"/>
                <field name="anciennete_fp" type="measure"/>
            </pivot>
        </field>
    </record>
    
</odoo>
```

---

### **Phase 4 : Tests et Validation (2 jours)**

#### **4.1 Tests Unitaires (Jour 1)**

```python
# tests/test_hr_employee_inherit.py
from odoo.tests.common import TransactionCase
from odoo.exceptions import ValidationError
from datetime import date, timedelta

class TestHrEmployeeInherit(TransactionCase):
    
    def setUp(self):
        super().setUp()
        self.employee_model = self.env['hr.employee']
        self.citoyen_model = self.env['mairie.citoyen']
        
        # Créer un citoyen de test
        self.citoyen = self.citoyen_model.create({
            'nom': 'Diop',
            'prenom': 'Amadou',
            'numero_cni': '1234567890123',
            'telephone': '221701234567',
            'email': 'amadou.diop@test.sn'
        })
        
        # Créer un département
        self.department = self.env['hr.department'].create({
            'name': 'Administration Générale'
        })
    
    def test_create_employee_with_fp_data(self):
        """Test création employé avec données fonction publique"""
        employee = self.employee_model.create({
            'name': 'Amadou Diop',
            'firstname': 'Amadou',
            'lastname': 'Diop',
            'numero_cni': '1234567890123',
            'categorie_fp': 'a',
            'echelon_fp': 3,
            'grade_fp': 'Administrateur',
            'date_titularisation': date.today() - timedelta(days=365),
            'department_id': self.department.id,
        })
        
        # Vérifications
        self.assertTrue(employee.matricule_fonction_publique)
        self.assertTrue(employee.matricule_fonction_publique.startswith('FPA'))
        self.assertEqual(employee.indice_fp, 900)  # Catégorie A, échelon 3
        self.assertEqual(employee.anciennete_fp, 1)  # 1 an d'ancienneté
        self.assertEqual(employee.citoyen_id, self.citoyen)  # Liaison automatique
    
    def test_matricule_unique_constraint(self):
        """Test contrainte unicité matricule"""
        # Créer premier employé
        employee1 = self.employee_model.create({
            'name': 'Test 1',
            'categorie_fp': 'b',
            'echelon_fp': 1,
        })
        
        # Tenter de créer un second avec même matricule
        with self.assertRaises(ValidationError):
            self.employee_model.create({
                'name': 'Test 2',
                'matricule_fonction_publique': employee1.matricule_fonction_publique,
            })
    
    def test_cni_format_constraint(self):
        """Test contrainte format CNI"""
        with self.assertRaises(ValidationError):
            self.employee_model.create({
                'name': 'Test CNI',
                'numero_cni': '123456789',  # Trop court
            })
        
        with self.assertRaises(ValidationError):
            self.employee_model.create({
                'name': 'Test CNI',
                'numero_cni': '12345678901234',  # Trop long
            })
        
        with self.assertRaises(ValidationError):
            self.employee_model.create({
                'name': 'Test CNI',
                'numero_cni': '123456789012A',  # Contient une lettre
            })
    
    def test_echelon_constraint(self):
        """Test contrainte échelon valide"""
        with self.assertRaises(ValidationError):
            self.employee_model.create({
                'name': 'Test Échelon',
                'echelon_fp': 0,  # Trop petit
            })
        
        with self.assertRaises(ValidationError):
            self.employee_model.create({
                'name': 'Test Échelon',
                'echelon_fp': 11,  # Trop grand
            })
    
    def test_indice_calculation(self):
        """Test calcul automatique de l'indice"""
        test_cases = [
            ('a', 1, 800),
            ('a', 5, 1000),
            ('a', 10, 1250),
            ('b', 1, 600),
            ('b', 5, 800),
            ('b', 10, 1050),
            ('c', 1, 400),
            ('c', 5, 600),
            ('c', 10, 850),
        ]
        
        for categorie, echelon, indice_attendu in test_cases:
            employee = self.employee_model.create({
                'name': f'Test {categorie}{echelon}',
                'categorie_fp': categorie,
                'echelon_fp': echelon,
            })
            self.assertEqual(
                employee.indice_fp, 
                indice_attendu,
                f"Indice incorrect pour {categorie}/{echelon}: {employee.indice_fp} != {indice_attendu}"
            )
    
    def test_avancement_echelon(self):
        """Test avancement d'échelon"""
        employee = self.employee_model.create({
            'name': 'Test Avancement',
            'categorie_fp': 'b',
            'echelon_fp': 3,
        })
        
        ancien_echelon = employee.echelon_fp
        ancien_indice = employee.indice_fp
        
        # Avancement
        employee.action_avancement_echelon()
        
        self.assertEqual(employee.echelon_fp, ancien_echelon + 1)
        self.assertGreater(employee.indice_fp, ancien_indice)
    
    def test_sync_with_citoyen(self):
        """Test synchronisation avec citoyen"""
        employee = self.employee_model.create({
            'name': 'Test Sync',
            'citoyen_id': self.citoyen.id,
            'private_phone': '221701111111',
            'private_email': 'nouveau@test.sn',
        })
        
        # Vérifier synchronisation
        self.assertEqual(self.citoyen.telephone, '221701111111')
        self.assertEqual(self.citoyen.email, 'nouveau@test.sn')
    
    def test_formations_stats(self):
        """Test calcul statistiques formations"""
        employee = self.employee_model.create({
            'name': 'Test Formations',
            'categorie_fp': 'a',
        })
        
        # Créer type formation obligatoire
        formation_type = self.env['hr.formation.type'].create({
            'name': 'Formation Test',
            'type_formation': 'obligatoire',
        })
        
        # Créer formation
        formation = self.env['hr.formation.municipale'].create({
            'name': 'Formation Test',
            'employee_id': employee.id,
            'formation_type_id': formation_type.id,
            'date_formation': date.today(),
            'duree_heures': 8,
            'organisme_formateur': 'Test',
            'state': 'termine',
        })
        
        # Vérifier statistiques
        self.assertEqual(employee.nb_formations, 1)
        self.assertEqual(employee.nb_formations_obligatoires, 1)


# tests/test_hr_formation.py
class TestHrFormation(TransactionCase):
    
    def setUp(self):
        super().setUp()
        self.employee = self.env['hr.employee'].create({
            'name': 'Test Employee',
            'categorie_fp': 'b',
        })
        
        self.formation_type = self.env['hr.formation.type'].create({
            'name': 'Formation Test',
            'type_formation': 'obligatoire',
            'duree_standard_heures': 16,
        })
    
    def test_create_formation(self):
        """Test création formation"""
        formation = self.env['hr.formation.municipale'].create({
            'name': 'Formation Test',
            'employee_id': self.employee.id,
            'formation_type_id': self.formation_type.id,
            'date_formation': date.today(),
            'duree_heures': 16,
            'organisme_formateur': 'Test Organisme',
        })
        
        self.assertEqual(formation.state, 'planifie')
        self.assertTrue(formation.is_obligatoire)
        self.assertEqual(formation.type_formation, 'obligatoire')
    
    def test_formation_workflow(self):
        """Test workflow formation"""
        formation = self.env['hr.formation.municipale'].create({
            'name': 'Formation Test',
            'employee_id': self.employee.id,
            'formation_type_id': self.formation_type.id,
            'date_formation': date.today(),
            'duree_heures': 16,
            'organisme_formateur': 'Test Organisme',
        })
        
        # Commencer formation
        formation.action_commencer()
        self.assertEqual(formation.state, 'en_cours')
        
        # Terminer formation
        formation.action_terminer()
        self.assertEqual(formation.state, 'termine')
    
    def test_note_constraint(self):
        """Test contrainte note"""
        formation = self.env['hr.formation.municipale'].create({
            'name': 'Formation Test',
            'employee_id': self.employee.id,
            'formation_type_id': self.formation_type.id,
            'date_formation': date.today(),
            'duree_heures': 16,
            'organisme_formateur': 'Test Organisme',
        })
        
        # Note valide
        formation.note_obtenue = 15.5
        
        # Note invalide
        with self.assertRaises(ValidationError):
            formation.note_obtenue = 25  # > 20
        
        with self.assertRaises(ValidationError):
            formation.note_obtenue = -5  # < 0


# tests/test_integration_sama.py
class TestIntegrationSAMA(TransactionCase):
    
    def test_employee_citoyen_integration(self):
        """Test intégration employé-citoyen"""
        # Créer citoyen
        citoyen = self.env['mairie.citoyen'].create({
            'nom': 'Test',
            'prenom': 'Integration',
            'numero_cni': '9876543210987',
        })
        
        # Créer employé lié
        employee = self.env['hr.employee'].create({
            'name': 'Integration Test',
            'numero_cni': '9876543210987',
            'categorie_fp': 'c',
        })
        
        # Vérifier liaison automatique
        self.assertEqual(employee.citoyen_id, citoyen)
        self.assertTrue(citoyen.is_employee)
    
    def test_auto_create_citoyen(self):
        """Test création automatique citoyen"""
        employee = self.env['hr.employee'].create({
            'name': 'Auto Create Test',
            'firstname': 'Auto',
            'lastname': 'Create',
            'numero_cni': '1111111111111',
            'private_phone': '221701111111',
            'private_email': 'auto@test.sn',
            'categorie_fp': 'a',
        })
        
        # Vérifier création automatique citoyen
        self.assertTrue(employee.citoyen_id)
        self.assertEqual(employee.citoyen_id.numero_cni, '1111111111111')
        self.assertEqual(employee.citoyen_id.nom, 'Create')
        self.assertEqual(employee.citoyen_id.prenom, 'Auto')
```

#### **4.2 Tests d'Intégration et Performance (Jour 2)**

```python
# tests/test_compatibility_odoo.py
class TestCompatibilityOdoo(TransactionCase):
    """Tests de compatibilité avec Odoo standard"""
    
    def test_hr_standard_functionality(self):
        """Vérifie que les fonctionnalités Odoo standard fonctionnent"""
        # Test création employé standard
        employee = self.env['hr.employee'].create({
            'name': 'Standard Employee',
            'work_email': 'standard@test.com',
        })
        
        # Vérifier champs Odoo standard
        self.assertTrue(employee.name)
        self.assertTrue(employee.work_email)
        self.assertTrue(hasattr(employee, 'department_id'))
        self.assertTrue(hasattr(employee, 'job_id'))
    
    def test_hr_leave_standard_workflow(self):
        """Vérifie que le workflow congés Odoo fonctionne"""
        employee = self.env['hr.employee'].create({
            'name': 'Leave Test Employee',
        })
        
        leave_type = self.env['hr.leave.type'].create({
            'name': 'Test Leave Type',
            'allocation_type': 'fixed',
        })
        
        # Créer allocation
        allocation = self.env['hr.leave.allocation'].create({
            'name': 'Test Allocation',
            'employee_id': employee.id,
            'holiday_status_id': leave_type.id,
            'number_of_days': 25,
        })
        allocation.action_approve()
        
        # Créer demande congé
        leave = self.env['hr.leave'].create({
            'name': 'Test Leave',
            'employee_id': employee.id,
            'holiday_status_id': leave_type.id,
            'date_from': date.today(),
            'date_to': date.today() + timedelta(days=1),
        })
        
        # Workflow standard doit fonctionner
        leave.action_approve()
        self.assertEqual(leave.state, 'validate')
    
    def test_performance_large_dataset(self):
        """Test performance avec grand nombre d'employés"""
        import time
        
        # Créer 100 employés
        start_time = time.time()
        employees = []
        for i in range(100):
            employee = self.env['hr.employee'].create({
                'name': f'Employee {i}',
                'categorie_fp': 'a' if i % 3 == 0 else 'b' if i % 3 == 1 else 'c',
                'echelon_fp': (i % 10) + 1,
            })
            employees.append(employee)
        
        creation_time = time.time() - start_time
        
        # Test recherche
        start_time = time.time()
        found_employees = self.env['hr.employee'].search([
            ('categorie_fp', '=', 'a')
        ])
        search_time = time.time() - start_time
        
        # Test calculs
        start_time = time.time()
        for employee in employees[:10]:  # Test sur 10 employés
            _ = employee.indice_fp
            _ = employee.anciennete_fp
        calculation_time = time.time() - start_time
        
        # Assertions performance
        self.assertLess(creation_time, 10, "Création trop lente")
        self.assertLess(search_time, 1, "Recherche trop lente")
        self.assertLess(calculation_time, 1, "Calculs trop lents")
```

---

### **Phase 5 : Documentation et Déploiement (1 jour)**

#### **5.1 Scripts de Déploiement**

```bash
#!/bin/bash
# scripts/test_module.sh

MODULE_NAME="mairie_ressources_humaines_plus"
DB_NAME="test_${MODULE_NAME}"
PORT=8086

echo "🧪 Test complet du module $MODULE_NAME"

# Fonction de nettoyage
cleanup() {
    echo "🧹 Nettoyage..."
    pkill -f "port $PORT" || true
    sleep 2
}

# Trap pour nettoyage en cas d'interruption
trap cleanup EXIT

# Arrêter processus existants
cleanup

# Créer base de test
echo "📦 Création base de données de test..."
dropdb --if-exists $DB_NAME
createdb $DB_NAME

# Installer module avec dépendances
echo "⚙️ Installation du module..."
python3 /opt/odoo18/odoo-bin \
    --addons-path=/opt/odoo18/addons,/home/grand-as/psagsn/custom_addons/sama_mairie \
    --database=$DB_NAME \
    --init=hr,hr_attendance,hr_holidays,mairie_citoyen,$MODULE_NAME \
    --stop-after-init \
    --log-level=info

if [ $? -eq 0 ]; then
    echo "✅ Installation réussie"
    
    # Tests automatisés
    echo "🔬 Exécution des tests..."
    python3 /opt/odoo18/odoo-bin \
        --addons-path=/opt/odoo18/addons,/home/grand-as/psagsn/custom_addons/sama_mairie \
        --database=$DB_NAME \
        --test-enable \
        --stop-after-init \
        --log-level=test
    
    if [ $? -eq 0 ]; then
        echo "✅ Tests réussis"
        
        # Démarrer Odoo pour tests manuels
        echo "🚀 Démarrage Odoo sur port $PORT..."
        python3 /opt/odoo18/odoo-bin \
            --addons-path=/opt/odoo18/addons,/home/grand-as/psagsn/custom_addons/sama_mairie \
            --database=$DB_NAME \
            --http-port=$PORT &
        
        echo ""
        echo "✅ Module $MODULE_NAME prêt pour test"
        echo "🌐 URL: http://localhost:$PORT"
        echo "👤 Login: admin / Password: admin"
        echo ""
        echo "📋 Points de test recommandés:"
        echo "   1. Menu RH → Employés → Créer employé avec données FP"
        echo "   2. Tester calcul automatique indice"
        echo "   3. Vérifier liaison avec mairie_citoyen"
        echo "   4. Créer formations et évaluations"
        echo "   5. Tester vues Kanban et Dashboard"
        echo "   6. Vérifier rapports et exports"
        echo ""
        echo "⏹️ Pour arrêter: Ctrl+C"
        
        # Attendre interruption
        wait
        
    else
        echo "❌ Échec des tests"
        exit 1
    fi
else
    echo "❌ Échec de l'installation"
    exit 1
fi
```

#### **5.2 Documentation Utilisateur**

```markdown
# Guide Utilisateur - Module RH Plus

## Vue d'ensemble

Le module **mairie_ressources_humaines_plus** étend les fonctionnalités RH d'Odoo pour répondre aux besoins spécifiques des municipalités sénégalaises.

## Fonctionnalités principales

### 1. Gestion des Employés Municipaux

#### Création d'un nouvel employé
1. Aller dans **RH → Employés → Créer**
2. Remplir les informations de base (nom, prénom, etc.)
3. Aller dans l'onglet **Fonction Publique**
4. Renseigner :
   - Numéro CNI (13 chiffres)
   - Catégorie FP (A, B ou C)
   - Grade et échelon
   - Date de titularisation

#### Liaison avec un citoyen SAMA
- Si le numéro CNI correspond à un citoyen existant, la liaison se fait automatiquement
- Sinon, un nouveau citoyen est créé automatiquement

### 2. Formations Municipales

#### Planifier une formation
1. Aller dans **RH → Formations → Créer**
2. Sélectionner l'employé et le type de formation
3. Définir la date et la durée
4. Suivre l'état : Planifiée → En cours → Terminée

#### Formations obligatoires
Le système vérifie automatiquement que chaque employé a suivi :
- Accueil et service citoyen (16h)
- Procédures administratives (24h)
- Éthique et déontologie (8h/an)
- Sécurité au travail (4h/an)

### 3. Évaluations Annuelles

#### Créer une évaluation
1. Depuis la fiche employé, cliquer sur **Créer Évaluation**
2. Remplir les critères (1 à 5) :
   - Compétence technique
   - Qualité du travail
   - Ponctualité
   - Esprit d'initiative
3. La note globale sur 20 est calculée automatiquement

### 4. Tableaux de Bord

#### Dashboard RH
- Vue d'ensemble des effectifs par catégorie
- Indicateurs de conformité formations
- Alertes CNI expirées et évaluations dues

#### Vues Kanban
- Employés groupés par catégorie FP
- Formations par état d'avancement
- Évaluations par période

## Droits d'accès

### Responsable RH
- Accès complet à tous les employés
- Gestion des formations et évaluations
- Accès aux rapports et statistiques

### Chef de Service
- Accès aux employés de son service uniquement
- Validation des congés de son équipe
- Évaluation de ses collaborateurs

### Agent RH
- Gestion quotidienne des dossiers
- Pas de suppression d'employés
- Accès aux rapports opérationnels

### Employé
- Consultation de sa fiche personnelle
- Demande de congés
- Consultation de ses formations et évaluations
```

---

## 📊 **MÉTRIQUES DE RÉUSSITE**

### **Objectifs Techniques**
- ✅ **Temps de développement** : 2 semaines (vs 6 semaines from scratch)
- ✅ **Réutilisation Odoo** : 65% du code existant
- ✅ **Performance** : Pas de dégradation > 10%
- ✅ **Compatibilité** : 100% avec Odoo 18 CE

### **Objectifs Fonctionnels**
- ✅ **Couverture besoins** : 100% des spécifications
- ✅ **Intégration SAMA** : Liaison complète avec mairie_citoyen
- ✅ **Conformité FP** : Respect réglementation sénégalaise
- ✅ **Ergonomie** : Vues Kanban/Dashboard/Charts actives

### **Objectifs Qualité**
- ✅ **Tests** : 95% couverture de code
- ✅ **Documentation** : Guides complets par profil
- ✅ **Sécurité** : Droits d'accès configurés
- ✅ **Maintenance** : Code documenté et maintenable

---

## 🎯 **PROCHAINE ÉTAPE : `/tasks`**

Le plan technique détaillé est complet avec architecture, implémentation et tests.

**Prochaine commande Specify** : `/tasks`

Décomposer le plan en tâches actionables et planifiées pour l'implémentation.

---

**📅 Plan créé le** : 2024-12-19  
**🎯 Résultat** : Plan technique complet et détaillé  
**⏭️ Prochaine étape** : Décomposition en tâches actionables  

---

**🇸🇳 SAMA MAIRIE - Plan Technique pour l'Excellence** ✨