# 🏗️ ÉTAPE 4 : STRATÉGIE D'HÉRITAGE

## 📋 **COMMANDE SPECIFY : `/inherit`**

**Objectif** : Planifier la stratégie d'héritage et de surcharge pour intégrer harmonieusement les extensions avec l'écosystème Odoo et SAMA MAIRIE.

**Commande** : `/inherit hr.employee hr.leave.type maintenance.equipment fleet.vehicle`

---

## 🎯 **STRATÉGIE D'HÉRITAGE GLOBALE**

### **Principes Directeurs**

1. **Héritage Non-Destructif** : Préserver toutes les fonctionnalités Odoo existantes
2. **Extension Progressive** : Ajouter les spécificités sans modifier le comportement de base
3. **Compatibilité Garantie** : Maintenir la compatibilité avec les mises à jour Odoo
4. **Intégration SAMA** : Connexion harmonieuse avec l'écosystème SAMA existant

---

## 🏗️ **ARCHITECTURE D'HÉRITAGE**

### **Hiérarchie des Modules**

```mermaid
graph TD
    A[Modules Odoo Base] --> B[Extensions SAMA Plus]
    B --> C[Intégration SAMA Existant]
    
    A1[hr] --> B1[mairie_ressources_humaines_plus]
    A2[maintenance] --> B2[mairie_services_techniques_plus]
    A3[fleet] --> B2
    
    B1 --> C1[mairie_citoyen]
    B2 --> C1
    
    style A fill:#e1f5fe
    style B fill:#e8f5e8
    style C fill:#fff3e0
```

### **Ordre de Chargement des Modules**

```python
# Ordre critique pour éviter les conflits
LOADING_ORDER = [
    # 1. Modules Odoo de base (priorité 1)
    'hr',
    'hr_attendance', 
    'hr_holidays',
    'maintenance',
    'fleet',
    
    # 2. Modules SAMA existants (priorité 2)
    'mairie_citoyen',
    
    # 3. Extensions SAMA Plus (priorité 3)
    'mairie_ressources_humaines_plus',
    'mairie_services_techniques_plus',
]
```

---

## 🔧 **STRATÉGIE D'HÉRITAGE PAR MODÈLE**

### **1. HÉRITAGE hr.employee**

#### **🎯 Stratégie : Extension Pure**

```python
class HrEmployeeInherit(models.Model):
    """Extension non-destructive du modèle hr.employee"""
    
    _inherit = 'hr.employee'
    # ✅ Pas de _name = redéfinition
    # ✅ Préservation de tous les champs Odoo
    # ✅ Ajout uniquement des champs spécifiques SAMA
    
    # Nouveaux champs sans conflit
    matricule_fonction_publique = fields.Char(...)
    categorie_fp = fields.Selection(...)
    # ... autres champs spécifiques
    
    # Extension des méthodes existantes
    @api.model
    def create(self, vals):
        # Logique spécifique SAMA avant création
        if 'categorie_fp' in vals:
            # Génération matricule FP
            pass
        return super().create(vals)
    
    def write(self, vals):
        # Logique spécifique SAMA avant modification
        for record in self:
            if 'categorie_fp' in vals:
                # Traçage des changements
                record.message_post(...)
        return super().write(vals)
```

#### **🔍 Points de Vigilance**

| Aspect | Risque | Mitigation |
|--------|--------|------------|
| **Champs existants** | Conflit de noms | Préfixe `_fp` ou `_sama` |
| **Méthodes surchargées** | Perte fonctionnalité | Toujours appeler `super()` |
| **Contraintes** | Conflit validation | Noms uniques avec préfixe |
| **Vues** | Surcharge complexe | XPath ciblés et spécifiques |

#### **🛡️ Gestion des Conflits**

```python
# Exemple de résolution de conflit potentiel
class HrEmployeeInherit(models.Model):
    _inherit = 'hr.employee'
    
    # Si conflit avec un autre module sur 'matricule'
    matricule_fonction_publique = fields.Char(
        string='Matricule FP',
        # Éviter les conflits avec d'autres modules
        help="Matricule spécifique fonction publique sénégalaise"
    )
    
    @api.constrains('matricule_fonction_publique')
    def _check_matricule_fp_unique(self):  # Nom unique
        # Contrainte spécifique sans conflit
        pass
```

---

### **2. HÉRITAGE hr.leave.type**

#### **🎯 Stratégie : Extension Configurative**

```python
class HrLeaveTypeInherit(models.Model):
    """Extension pour les types de congés fonction publique"""
    
    _inherit = 'hr.leave.type'
    
    # Champs de configuration spécifiques
    is_fonction_publique = fields.Boolean(default=False)
    duree_legale_jours = fields.Integer()
    conditions_attribution = fields.Text()
    
    # Méthode de création des types FP
    @api.model
    def create_conges_fonction_publique(self):
        """Crée les types de congés spécifiques sans affecter les existants"""
        # Création conditionnelle pour éviter les doublons
        for conge_data in CONGES_FP_DATA:
            if not self.search([('name', '=', conge_data['name'])]):
                self.create(conge_data)
```

#### **🔍 Stratégie de Données**

```xml
<!-- Création de données sans conflit -->
<odoo>
    <data noupdate="1">
        <!-- Types de congés spécifiques FP -->
        <record id="leave_type_maternite_fp" model="hr.leave.type">
            <field name="name">Congé de Maternité (FP)</field>
            <field name="is_fonction_publique">True</field>
            <field name="duree_legale_jours">98</field>
            <!-- Pas de conflit avec les types Odoo existants -->
        </record>
    </data>
</odoo>
```

---

### **3. HÉRITAGE maintenance.equipment**

#### **🎯 Stratégie : Extension Sectorielle**

```python
class MaintenanceEquipmentInherit(models.Model):
    """Extension pour les équipements municipaux"""
    
    _inherit = 'maintenance.equipment'
    
    # Champs spécifiques municipaux
    type_municipal = fields.Selection([
        ('eclairage', 'Éclairage Public'),
        ('voirie', 'Voirie'),
        ('assainissement', 'Assainissement'),
        ('espaces_verts', 'Espaces Verts'),
    ], string='Type Municipal')
    
    # Localisation municipale
    quartier_id = fields.Many2one(
        'res.partner', 
        string='Quartier',
        domain=[('is_company', '=', False), ('category_id.name', '=', 'Quartier')]
    )
    
    coordonnees_gps = fields.Char('Coordonnées GPS')
    
    # Extension des vues sans conflit
    @api.model
    def _get_default_stage_id(self):
        """Surcharge pour stages municipaux spécifiques"""
        if self.env.context.get('municipal_equipment'):
            # Logique spécifique municipale
            return self.env.ref('mairie_services_techniques_plus.stage_municipal_nouveau').id
        return super()._get_default_stage_id()
```

#### **🗺️ Intégration Géographique**

```python
# Extension pour la géolocalisation municipale
class MaintenanceEquipmentInherit(models.Model):
    _inherit = 'maintenance.equipment'
    
    # Champs géographiques spécifiques
    zone_municipale = fields.Selection([
        ('centre', 'Centre-ville'),
        ('peripherie', 'Périphérie'),
        ('industrielle', 'Zone Industrielle'),
        ('residentielle', 'Zone Résidentielle'),
    ])
    
    def action_view_on_map(self):
        """Action pour voir l'équipement sur la carte"""
        if self.coordonnees_gps:
            # Intégration avec système cartographique
            return {
                'type': 'ir.actions.act_url',
                'url': f'https://maps.google.com/?q={self.coordonnees_gps}',
                'target': 'new'
            }
```

---

### **4. HÉRITAGE fleet.vehicle**

#### **🎯 Stratégie : Extension Minimale**

```python
class FleetVehicleInherit(models.Model):
    """Extension légère pour les véhicules municipaux"""
    
    _inherit = 'fleet.vehicle'
    
    # Classification municipale
    usage_municipal = fields.Selection([
        ('administration', 'Administration'),
        ('services_techniques', 'Services Techniques'),
        ('securite', 'Sécurité'),
        ('sante', 'Santé'),
        ('education', 'Éducation'),
    ], string='Usage Municipal')
    
    # Affectation service
    service_affecte_id = fields.Many2one(
        'hr.department',
        string='Service Affecté',
        help="Service municipal auquel le véhicule est affecté"
    )
    
    # Conducteurs autorisés
    conducteur_ids = fields.Many2many(
        'hr.employee',
        'fleet_vehicle_conducteur_rel',
        'vehicle_id',
        'employee_id',
        string='Conducteurs Autorisés'
    )
```

---

## 🔗 **INTÉGRATION AVEC SAMA MAIRIE EXISTANT**

### **Connexion avec mairie_citoyen**

```python
class HrEmployeeInherit(models.Model):
    _inherit = 'hr.employee'
    
    # Lien avec le socle SAMA MAIRIE
    citoyen_id = fields.Many2one(
        'mairie.citoyen',
        string='Citoyen SAMA',
        ondelete='restrict',  # Protection des données
        help="Lien avec le registre des citoyens SAMA MAIRIE"
    )
    
    @api.onchange('citoyen_id')
    def _onchange_citoyen_id(self):
        """Synchronisation automatique des données citoyen"""
        if self.citoyen_id:
            # Récupération automatique des données
            self.name = self.citoyen_id.nom_complet
            self.private_phone = self.citoyen_id.telephone
            self.private_email = self.citoyen_id.email
            # Éviter les conflits de données
    
    @api.constrains('citoyen_id')
    def _check_citoyen_unique(self):
        """Un citoyen ne peut être lié qu'à un seul employé"""
        for record in self:
            if record.citoyen_id:
                existing = self.search([
                    ('citoyen_id', '=', record.citoyen_id.id),
                    ('id', '!=', record.id)
                ])
                if existing:
                    raise ValidationError(
                        f"Le citoyen {record.citoyen_id.nom_complet} est déjà "
                        f"lié à l'employé {existing.name}"
                    )
```

### **Synchronisation des Données**

```python
class MairieCitoyenInherit(models.Model):
    """Extension du modèle citoyen pour la liaison RH"""
    
    _inherit = 'mairie.citoyen'
    
    # Lien inverse vers employé
    employee_id = fields.One2many(
        'hr.employee',
        'citoyen_id',
        string='Employé Municipal'
    )
    
    is_employee = fields.Boolean(
        string='Est Employé Municipal',
        compute='_compute_is_employee',
        store=True
    )
    
    @api.depends('employee_id')
    def _compute_is_employee(self):
        """Indique si le citoyen est un employé municipal"""
        for record in self:
            record.is_employee = bool(record.employee_id)
```

---

## 🧪 **STRATÉGIE DE TESTS D'HÉRITAGE**

### **Tests de Compatibilité**

```python
class TestHeritageSAMA(TransactionCase):
    """Tests de compatibilité d'héritage"""
    
    def test_hr_employee_base_functionality(self):
        """Vérifie que les fonctionnalités Odoo de base fonctionnent"""
        # Test création employé standard Odoo
        employee = self.env['hr.employee'].create({
            'name': 'Test Employee',
            'work_email': 'test@example.com'
        })
        self.assertTrue(employee.id)
        
        # Vérifier que les champs Odoo sont présents
        self.assertTrue(hasattr(employee, 'name'))
        self.assertTrue(hasattr(employee, 'work_email'))
        self.assertTrue(hasattr(employee, 'department_id'))
    
    def test_sama_extensions_functionality(self):
        """Vérifie que les extensions SAMA fonctionnent"""
        employee = self.env['hr.employee'].create({
            'name': 'Test Employee SAMA',
            'categorie_fp': 'a',
            'echelon_fp': 3
        })
        
        # Vérifier les champs SAMA
        self.assertEqual(employee.categorie_fp, 'a')
        self.assertEqual(employee.echelon_fp, 3)
        self.assertTrue(employee.indice_fp > 0)  # Calcul automatique
    
    def test_integration_mairie_citoyen(self):
        """Vérifie l'intégration avec mairie_citoyen"""
        citoyen = self.env['mairie.citoyen'].create({
            'nom': 'Test',
            'prenom': 'Citoyen',
            'identifiant_unique': 'SN123TEST2024'
        })
        
        employee = self.env['hr.employee'].create({
            'name': 'Test Citoyen',
            'citoyen_id': citoyen.id
        })
        
        # Vérifier la liaison
        self.assertEqual(employee.citoyen_id, citoyen)
        self.assertTrue(citoyen.is_employee)
```

### **Tests de Non-Régression**

```python
def test_odoo_standard_workflows(self):
    """Vérifie que les workflows Odoo standard fonctionnent toujours"""
    # Test workflow congés standard
    leave_type = self.env['hr.leave.type'].create({
        'name': 'Test Leave',
        'allocation_type': 'fixed'
    })
    
    employee = self.env['hr.employee'].create({'name': 'Test'})
    
    leave = self.env['hr.leave'].create({
        'name': 'Test Leave Request',
        'employee_id': employee.id,
        'holiday_status_id': leave_type.id,
        'date_from': fields.Date.today(),
        'date_to': fields.Date.today() + timedelta(days=1)
    })
    
    # Workflow standard doit fonctionner
    leave.action_approve()
    self.assertEqual(leave.state, 'validate')
```

---

## 📋 **CHECKLIST D'HÉRITAGE**

### **✅ Validation Technique**

- [ ] **Pas de redéfinition _name** : Utiliser uniquement _inherit
- [ ] **Super() appelé** : Dans toutes les méthodes surchargées
- [ ] **Noms uniques** : Champs et méthodes avec préfixes
- [ ] **Contraintes nommées** : Éviter les conflits de noms
- [ ] **Ordre de chargement** : Dépendances correctement définies

### **✅ Validation Fonctionnelle**

- [ ] **Fonctionnalités Odoo préservées** : Tests de non-régression
- [ ] **Extensions fonctionnelles** : Nouveaux besoins couverts
- [ ] **Intégration SAMA** : Connexion avec modules existants
- [ ] **Performance maintenue** : Pas de dégradation
- [ ] **Sécurité respectée** : Droits d'accès cohérents

### **✅ Validation Utilisateur**

- [ ] **Interface cohérente** : Ergonomie Odoo préservée
- [ ] **Nouvelles fonctionnalités accessibles** : Menus et actions
- [ ] **Documentation mise à jour** : Guides utilisateur
- [ ] **Formation adaptée** : Matériel pédagogique

---

## 🎯 **PROCHAINE ÉTAPE : `/specify`**

La stratégie d'héritage est définie pour garantir une intégration harmonieuse.

**Prochaine commande Specify** : `/specify mairie_ressources_humaines_plus`

Créer la spécification fonctionnelle détaillée du module mairie_ressources_humaines_plus.

---

**📅 Stratégie définie le** : 2024-12-19  
**🎯 Résultat** : Héritage sécurisé et compatible planifié  
**⏭️ Prochaine étape** : Spécification fonctionnelle complète  

---

**🇸🇳 SAMA MAIRIE - Héritage Maîtrisé pour l'Excellence** ✨