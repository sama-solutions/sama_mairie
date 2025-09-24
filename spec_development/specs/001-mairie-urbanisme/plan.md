# Plan Technique: Module MAIRIE URBANISME

## Architecture Technique

### Plateforme Cible
- **Odoo 18 Community Edition**
- **Python 3.11+**
- **PostgreSQL 13+**
- **Framework Frontend**: Owl.js
- **Port de développement**: 8084

### Dépendances Autorisées
```python
'depends': [
    'base',
    'mail',
    'contacts',
    'portal',
    'website',  # Pour l'interface publique
]
```

## Structure du Module

### Arborescence Complète
```
mairie_urbanisme/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── urbanisme_dossier.py
│   ├── urbanisme_autorisation.py
│   ├── urbanisme_document.py
│   ├── urbanisme_inspection.py
│   ├── urbanisme_lotissement.py
│   ├── urbanisme_infraction.py
│   └── res_config_settings.py
├── views/
│   ├── urbanisme_dossier_views.xml
│   ├── urbanisme_autorisation_views.xml
│   ├── urbanisme_document_views.xml
│   ├── urbanisme_inspection_views.xml
│   ├── urbanisme_lotissement_views.xml
│   ├── urbanisme_infraction_views.xml
│   ├── urbanisme_dashboard.xml
│   ├── urbanisme_reports.xml
│   └── urbanisme_menus.xml
├── security/
│   ├── ir.model.access.csv
│   ├── urbanisme_security.xml
│   └── urbanisme_groups.xml
├── data/
│   ├── urbanisme_data.xml
│   ├── urbanisme_sequence.xml
│   ├── urbanisme_workflow.xml
│   └── mail_templates.xml
├── wizard/
│   ├── __init__.py
│   ├── urbanisme_rapport_wizard.py
│   └── urbanisme_import_wizard.py
├── report/
│   ├── __init__.py
│   ├── urbanisme_reports.py
│   └── templates/
│       ├── autorisation_template.xml
│       ├── certificat_template.xml
│       └── inspection_template.xml
├── static/
│   ├── description/
│   │   ├── icon.png
│   │   └── index.html
│   ├── src/
│   │   ├── js/
│   │   │   ├── urbanisme_dashboard.js
│   │   │   └── urbanisme_kanban.js
│   │   └── css/
│   │       └── urbanisme_style.css
│   └── img/
├── tests/
│   ├── __init__.py
│   ├── test_urbanisme_dossier.py
│   ├── test_urbanisme_autorisation.py
│   └── test_urbanisme_workflow.py
├── start_test.sh
└── README.md
```

## Modèles de Données

### 1. UrbanismeDossier (urbanisme.dossier)
```python
class UrbanismeDossier(models.Model):
    _name = 'urbanisme.dossier'
    _description = 'Dossier d\'Urbanisme'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'
    
    # Champs principaux
    name = fields.Char('Numéro de dossier', required=True, copy=False, readonly=True, default='/')
    type_dossier = fields.Selection([
        ('certificat_urbanisme', 'Certificat d\'Urbanisme'),
        ('permis_construire', 'Permis de Construire'),
        ('autorisation_lotir', 'Autorisation de Lotir'),
        ('declaration_prealable', 'Déclaration Préalable'),
    ], string='Type de dossier', required=True)
    
    # Demandeur (lien avec mairie_citoyen)
    demandeur_id = fields.Many2one('res.partner', string='Demandeur', required=True)
    
    # Localisation
    adresse_projet = fields.Text('Adresse du projet')
    parcelle_cadastrale = fields.Char('Référence cadastrale')
    superficie = fields.Float('Superficie (m²)')
    
    # Statut et workflow
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('soumis', 'Soumis'),
        ('en_cours', 'En cours d\'instruction'),
        ('consultation', 'En consultation'),
        ('valide', 'Validé'),
        ('refuse', 'Refusé'),
        ('archive', 'Archivé'),
    ], string='Statut', default='draft', tracking=True)
    
    # Dates importantes
    date_depot = fields.Date('Date de dépôt')
    date_limite = fields.Date('Date limite de traitement', compute='_compute_date_limite')
    date_decision = fields.Date('Date de décision')
    
    # Relations
    autorisation_ids = fields.One2many('urbanisme.autorisation', 'dossier_id', string='Autorisations')
    inspection_ids = fields.One2many('urbanisme.inspection', 'dossier_id', string='Inspections')
    
    # Pièces jointes
    piece_jointe_ids = fields.Many2many('ir.attachment', string='Pièces jointes')
    
    # Champs calculés
    delai_traitement = fields.Integer('Délai de traitement (jours)', compute='_compute_delai_traitement')
    en_retard = fields.Boolean('En retard', compute='_compute_en_retard')
```

### 2. UrbanismeAutorisation (urbanisme.autorisation)
```python
class UrbanismeAutorisation(models.Model):
    _name = 'urbanisme.autorisation'
    _description = 'Autorisation d\'Urbanisme'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    name = fields.Char('Numéro d\'autorisation', required=True, copy=False, readonly=True, default='/')
    dossier_id = fields.Many2one('urbanisme.dossier', string='Dossier', required=True, ondelete='cascade')
    
    type_autorisation = fields.Selection([
        ('cui', 'Certificat d\'Urbanisme d\'Information'),
        ('cuo', 'Certificat d\'Urbanisme Opérationnel'),
        ('pc_individuel', 'Permis de Construire Individuel'),
        ('pc_collectif', 'Permis de Construire Collectif'),
        ('autorisation_lotir', 'Autorisation de Lotir'),
        ('declaration_prealable', 'Déclaration Préalable'),
    ], string='Type d\'autorisation', required=True)
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('en_cours', 'En cours'),
        ('accorde', 'Accordé'),
        ('refuse', 'Refusé'),
        ('perime', 'Périmé'),
    ], string='Statut', default='draft', tracking=True)
    
    date_delivrance = fields.Date('Date de délivrance')
    date_expiration = fields.Date('Date d\'expiration')
    
    # Détails techniques
    surface_plancher = fields.Float('Surface de plancher (m²)')
    hauteur_max = fields.Float('Hauteur maximale (m)')
    nombre_logements = fields.Integer('Nombre de logements')
    
    # Taxes et redevances
    taxe_amenagement = fields.Float('Taxe d\'aménagement')
    redevance_archeologie = fields.Float('Redevance d\'archéologie préventive')
    
    # Documents générés
    arrete_ids = fields.Many2many('ir.attachment', string='Arrêtés')
```

### 3. UrbanismeInspection (urbanisme.inspection)
```python
class UrbanismeInspection(models.Model):
    _name = 'urbanisme.inspection'
    _description = 'Inspection d\'Urbanisme'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    name = fields.Char('Référence inspection', required=True, copy=False, readonly=True, default='/')
    dossier_id = fields.Many2one('urbanisme.dossier', string='Dossier', required=True)
    
    type_inspection = fields.Selection([
        ('ouverture_chantier', 'Ouverture de chantier'),
        ('controle_conformite', 'Contrôle de conformité'),
        ('achevement_travaux', 'Achèvement des travaux'),
        ('controle_routine', 'Contrôle de routine'),
        ('suite_plainte', 'Suite à plainte'),
    ], string='Type d\'inspection', required=True)
    
    date_prevue = fields.Datetime('Date prévue')
    date_realisee = fields.Datetime('Date réalisée')
    inspecteur_id = fields.Many2one('res.users', string='Inspecteur')
    
    # Résultats
    conforme = fields.Boolean('Conforme')
    observations = fields.Text('Observations')
    mesures_correctives = fields.Text('Mesures correctives')
    
    # Photos et documents
    photo_ids = fields.Many2many('ir.attachment', string='Photos')
    rapport_id = fields.Many2one('ir.attachment', string='Rapport d\'inspection')
    
    # Suivi
    infraction_ids = fields.One2many('urbanisme.infraction', 'inspection_id', string='Infractions')
```

## Vues et Interface

### 1. Vues Kanban Obligatoires

#### Dossiers par Statut
```xml
<record id="view_urbanisme_dossier_kanban" model="ir.ui.view">
    <field name="name">urbanisme.dossier.kanban</field>
    <field name="model">urbanisme.dossier</field>
    <field name="arch" type="xml">
        <kanban default_group_by="state" class="o_kanban_small_column">
            <field name="name"/>
            <field name="demandeur_id"/>
            <field name="type_dossier"/>
            <field name="date_depot"/>
            <field name="en_retard"/>
            <templates>
                <t t-name="kanban-box">
                    <div class="oe_kanban_card oe_kanban_global_click">
                        <div class="oe_kanban_content">
                            <div class="o_kanban_record_top">
                                <div class="o_kanban_record_headings">
                                    <strong class="o_kanban_record_title">
                                        <field name="name"/>
                                    </strong>
                                </div>
                                <div class="o_kanban_record_body">
                                    <field name="demandeur_id"/>
                                    <br/>
                                    <field name="type_dossier"/>
                                </div>
                            </div>
                            <div class="o_kanban_record_bottom">
                                <div class="oe_kanban_bottom_left">
                                    <field name="date_depot"/>
                                </div>
                                <div class="oe_kanban_bottom_right">
                                    <field name="en_retard" widget="boolean_toggle"/>
                                </div>
                            </div>
                        </div>
                    </div>
                </t>
            </templates>
        </kanban>
    </field>
</record>
```

### 2. Dashboard Principal
```xml
<record id="urbanisme_dashboard" model="ir.ui.view">
    <field name="name">urbanisme.dashboard</field>
    <field name="model">urbanisme.dossier</field>
    <field name="arch" type="xml">
        <dashboard>
            <view type="graph" ref="urbanisme_dossier_graph"/>
            <group>
                <aggregate name="total_dossiers" field="id" group_operator="count" string="Total Dossiers"/>
                <aggregate name="en_cours" field="id" group_operator="count" domain="[('state','=','en_cours')]" string="En Cours"/>
                <aggregate name="en_retard" field="id" group_operator="count" domain="[('en_retard','=',True)]" string="En Retard"/>
            </group>
        </dashboard>
    </field>
</record>
```

### 3. Graphiques d'Analyse
```xml
<record id="urbanisme_dossier_graph" model="ir.ui.view">
    <field name="name">urbanisme.dossier.graph</field>
    <field name="model">urbanisme.dossier</field>
    <field name="arch" type="xml">
        <graph string="Évolution des Dossiers" type="line">
            <field name="date_depot" type="row" interval="month"/>
            <field name="type_dossier" type="col"/>
        </graph>
    </field>
</record>
```

## Workflow et Automatisations

### 1. Séquences Automatiques
```xml
<record id="seq_urbanisme_dossier" model="ir.sequence">
    <field name="name">Dossier Urbanisme</field>
    <field name="code">urbanisme.dossier</field>
    <field name="prefix">URB</field>
    <field name="padding">5</field>
    <field name="company_id" eval="False"/>
</record>
```

### 2. Actions Automatiques
```python
@api.model
def create(self, vals):
    if vals.get('name', '/') == '/':
        vals['name'] = self.env['ir.sequence'].next_by_code('urbanisme.dossier')
    return super().create(vals)

def _compute_date_limite(self):
    for record in self:
        if record.date_depot and record.type_dossier:
            delais = {
                'certificat_urbanisme': 15,
                'permis_construire': 60,
                'autorisation_lotir': 90,
                'declaration_prealable': 30,
            }
            delai = delais.get(record.type_dossier, 30)
            record.date_limite = record.date_depot + timedelta(days=delai)
```

### 3. Notifications Email
```xml
<record id="mail_template_dossier_soumis" model="mail.template">
    <field name="name">Dossier Urbanisme Soumis</field>
    <field name="model_id" ref="model_urbanisme_dossier"/>
    <field name="subject">Accusé de réception - Dossier ${object.name}</field>
    <field name="body_html">
        <p>Bonjour ${object.demandeur_id.name},</p>
        <p>Nous accusons réception de votre dossier d'urbanisme ${object.name}.</p>
        <p>Type: ${object.type_dossier}</p>
        <p>Date limite de traitement: ${object.date_limite}</p>
    </field>
</record>
```

## Sécurité et Droits d'Accès

### 1. Groupes de Sécurité
```xml
<record id="group_urbanisme_user" model="res.groups">
    <field name="name">Urbanisme: Utilisateur</field>
    <field name="category_id" ref="base.module_category_services"/>
</record>

<record id="group_urbanisme_manager" model="res.groups">
    <field name="name">Urbanisme: Responsable</field>
    <field name="category_id" ref="base.module_category_services"/>
    <field name="implied_ids" eval="[(4, ref('group_urbanisme_user'))]"/>
</record>
```

### 2. Règles d'Accès
```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_urbanisme_dossier_user,urbanisme.dossier.user,model_urbanisme_dossier,group_urbanisme_user,1,1,1,0
access_urbanisme_dossier_manager,urbanisme.dossier.manager,model_urbanisme_dossier,group_urbanisme_manager,1,1,1,1
```

## Tests et Validation

### 1. Tests Unitaires
```python
class TestUrbanismeDossier(TransactionCase):
    
    def setUp(self):
        super().setUp()
        self.dossier_model = self.env['urbanisme.dossier']
        self.partner = self.env['res.partner'].create({
            'name': 'Test Demandeur',
            'email': 'test@example.com'
        })
    
    def test_create_dossier(self):
        dossier = self.dossier_model.create({
            'type_dossier': 'permis_construire',
            'demandeur_id': self.partner.id,
            'adresse_projet': 'Test Address',
        })
        self.assertTrue(dossier.name.startswith('URB'))
        self.assertEqual(dossier.state, 'draft')
    
    def test_compute_date_limite(self):
        dossier = self.dossier_model.create({
            'type_dossier': 'permis_construire',
            'demandeur_id': self.partner.id,
            'date_depot': fields.Date.today(),
        })
        expected_date = fields.Date.today() + timedelta(days=60)
        self.assertEqual(dossier.date_limite, expected_date)
```

### 2. Script de Test Automatisé
```bash
#!/bin/bash
# start_test.sh

MODULE_NAME="mairie_urbanisme"
DB_NAME="test_${MODULE_NAME}"
PORT=8084

echo "🧪 Démarrage des tests pour $MODULE_NAME"

# Arrêter les processus existants
pkill -f "port $PORT" || true

# Créer la base de test
dropdb --if-exists $DB_NAME
createdb $DB_NAME

# Installer le module
python3 /opt/odoo18/odoo-bin \
    --addons-path=/home/grand-as/psagsn/custom_addons \
    --database=$DB_NAME \
    --init=$MODULE_NAME \
    --stop-after-init \
    --test-enable \
    --log-level=test

# Démarrer en mode test
python3 /opt/odoo18/odoo-bin \
    --addons-path=/home/grand-as/psagsn/custom_addons \
    --database=$DB_NAME \
    --http-port=$PORT &

echo "✅ Tests terminés. Odoo disponible sur http://localhost:$PORT"
```

## Déploiement et Configuration

### 1. Manifest du Module
```python
{
    'name': 'SAMA MAIRIE - Urbanisme',
    'version': '18.0.1.0.0',
    'category': 'Public Administration',
    'summary': 'Gestion de l\'urbanisme municipal pour le Sénégal',
    'description': """
        Module de gestion complète de l'urbanisme municipal conforme 
        à la réglementation sénégalaise.
        
        Fonctionnalités:
        - Gestion des dossiers d'urbanisme
        - Autorisations et permis
        - Contrôles et inspections
        - Tableaux de bord et reporting
    """,
    'author': 'SAMA Solutions',
    'website': 'https://sama-solutions.com',
    'depends': [
        'base',
        'mail',
        'contacts',
        'portal',
        'website',
        'mairie_citoyen',  # Dépendance vers le socle
    ],
    'data': [
        'security/urbanisme_groups.xml',
        'security/ir.model.access.csv',
        'data/urbanisme_sequence.xml',
        'data/urbanisme_data.xml',
        'data/mail_templates.xml',
        'views/urbanisme_menus.xml',
        'views/urbanisme_dossier_views.xml',
        'views/urbanisme_autorisation_views.xml',
        'views/urbanisme_inspection_views.xml',
        'views/urbanisme_dashboard.xml',
        'report/urbanisme_reports.xml',
    ],
    'demo': [
        'demo/urbanisme_demo.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'mairie_urbanisme/static/src/js/urbanisme_dashboard.js',
            'mairie_urbanisme/static/src/css/urbanisme_style.css',
        ],
    },
    'installable': True,
    'auto_install': False,
    'application': True,
    'license': 'LGPL-3',
}
```

### 2. Configuration Initiale
```python
class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'
    
    urbanisme_delai_certificat = fields.Integer(
        'Délai certificat urbanisme (jours)',
        default=15,
        config_parameter='mairie_urbanisme.delai_certificat'
    )
    
    urbanisme_delai_permis = fields.Integer(
        'Délai permis de construire (jours)',
        default=60,
        config_parameter='mairie_urbanisme.delai_permis'
    )
```

## Performance et Optimisation

### 1. Indexation Base de Données
```python
class UrbanismeDossier(models.Model):
    _name = 'urbanisme.dossier'
    
    @api.model
    def _auto_init(self):
        super()._auto_init()
        # Index sur les champs de recherche fréquents
        self.env.cr.execute("""
            CREATE INDEX IF NOT EXISTS urbanisme_dossier_demandeur_idx 
            ON urbanisme_dossier (demandeur_id);
        """)
        self.env.cr.execute("""
            CREATE INDEX IF NOT EXISTS urbanisme_dossier_state_date_idx 
            ON urbanisme_dossier (state, date_depot);
        """)
```

### 2. Cache et Optimisations
```python
@api.depends('date_depot', 'type_dossier')
@tools.ormcache('date_depot', 'type_dossier')
def _compute_date_limite(self):
    # Calcul mis en cache pour éviter les recalculs
    pass
```

## Documentation et Formation

### 1. Documentation Utilisateur
- Manuel d'utilisation par profil
- Procédures administratives
- FAQ et cas d'usage
- Tutoriels vidéo

### 2. Formation
- Formation initiale des utilisateurs
- Sessions de mise à jour
- Support technique continu
- Hotline utilisateurs

---

*Plan technique validé pour l'implémentation du module mairie_urbanisme*