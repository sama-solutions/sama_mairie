# ❓ ÉTAPE 6 : CLARIFICATION DES AMBIGUÏTÉS

## 📋 **COMMANDE SPECIFY : `/clarify`**

**Objectif** : Identifier et clarifier les zones d'ambiguïté dans la spécification du module mairie_ressources_humaines_plus avant la planification technique.

**Commande** : `/clarify`

---

## 🎯 **ZONES D'AMBIGUÏTÉ IDENTIFIÉES**

### **1. INTÉGRATION AVEC MAIRIE_CITOYEN**

#### **❓ Ambiguïté Identifiée**
La spécification mentionne un "lien avec mairie_citoyen" mais ne précise pas :
- Comment gérer les employés qui ne sont pas encore dans le registre citoyen ?
- Que faire si un citoyen devient employé après sa création ?
- Comment synchroniser les modifications de données entre les deux modules ?

#### **✅ Clarification Apportée**

##### **Scénarios de Liaison**

**Scénario 1 : Employé Existant + Citoyen Existant**
```python
# Liaison manuelle ou automatique par CNI/nom
employee = self.env['hr.employee'].browse(employee_id)
citoyen = self.env['mairie.citoyen'].search([('numero_cni', '=', employee.numero_cni)])
if citoyen:
    employee.citoyen_id = citoyen.id
```

**Scénario 2 : Nouvel Employé + Citoyen Inexistant**
```python
# Création automatique du citoyen lors de la création de l'employé
@api.model
def create(self, vals):
    employee = super().create(vals)
    if not employee.citoyen_id and employee.numero_cni:
        # Créer automatiquement le citoyen
        citoyen_vals = {
            'nom': employee.lastname,
            'prenom': employee.firstname,
            'numero_cni': employee.numero_cni,
            'telephone': employee.private_phone,
            'email': employee.private_email,
        }
        citoyen = self.env['mairie.citoyen'].create(citoyen_vals)
        employee.citoyen_id = citoyen.id
    return employee
```

**Scénario 3 : Synchronisation Bidirectionnelle**
```python
# Synchronisation automatique des modifications
def write(self, vals):
    result = super().write(vals)
    for record in self:
        if record.citoyen_id:
            # Synchroniser les champs communs
            sync_fields = {}
            if 'private_phone' in vals:
                sync_fields['telephone'] = vals['private_phone']
            if 'private_email' in vals:
                sync_fields['email'] = vals['private_email']
            if sync_fields:
                record.citoyen_id.write(sync_fields)
    return result
```

##### **Règles de Gestion Définies**
1. **Liaison obligatoire** : Tout employé doit avoir un citoyen associé
2. **Création automatique** : Si citoyen inexistant, création automatique
3. **Synchronisation** : Champs communs synchronisés automatiquement
4. **Unicité** : Un citoyen ne peut être lié qu'à un seul employé actif

---

### **2. GESTION DES MATRICULES FONCTION PUBLIQUE**

#### **❓ Ambiguïté Identifiée**
La spécification mentionne la génération automatique du matricule FP mais ne précise pas :
- Le format exact du matricule
- La gestion des doublons potentiels
- La récupération des matricules existants lors de la migration

#### **✅ Clarification Apportée**

##### **Format Matricule Fonction Publique**
```
Format : FP[CATEGORIE][ANNEE][SEQUENCE]
Exemples :
- FPA2024001 : Premier employé catégorie A de 2024
- FPB2024015 : 15ème employé catégorie B de 2024
- FPC2023127 : 127ème employé catégorie C de 2023
```

##### **Génération Automatique**
```python
@api.model
def _generate_matricule_fp(self, categorie_fp):
    """Génère un matricule FP unique"""
    current_year = fields.Date.today().year
    
    # Séquence par catégorie et année
    sequence_code = f'hr.employee.matricule.fp.{categorie_fp}.{current_year}'
    sequence = self.env['ir.sequence'].search([('code', '=', sequence_code)])
    
    if not sequence:
        # Créer la séquence si elle n'existe pas
        sequence = self.env['ir.sequence'].create({
            'name': f'Matricule FP {categorie_fp.upper()} {current_year}',
            'code': sequence_code,
            'prefix': f'FP{categorie_fp.upper()}{current_year}',
            'padding': 3,
            'number_increment': 1,
        })
    
    return sequence.next_by_id()
```

##### **Gestion Migration**
```python
def migrate_existing_matricules(self):
    """Migration des matricules existants"""
    employees_without_matricule = self.search([
        ('matricule_fonction_publique', '=', False),
        ('categorie_fp', '!=', False)
    ])
    
    for employee in employees_without_matricule:
        employee.matricule_fonction_publique = self._generate_matricule_fp(employee.categorie_fp)
```

---

### **3. CALCUL DES INDICES DE RÉMUNÉRATION**

#### **❓ Ambiguïté Identifiée**
La grille des indices est mentionnée mais :
- Que faire si la grille officielle change ?
- Comment gérer les cas particuliers (détachements, positions spéciales) ?
- Faut-il historiser les changements d'indices ?

#### **✅ Clarification Apportée**

##### **Grille Configurable**
```python
# Stockage de la grille en configuration système
class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'
    
    grille_indices_fp = fields.Text(
        'Grille Indices Fonction Publique',
        default=json.dumps({
            'a': {1: 800, 2: 850, 3: 900, 4: 950, 5: 1000, 6: 1050, 7: 1100, 8: 1150, 9: 1200, 10: 1250},
            'b': {1: 600, 2: 650, 3: 700, 4: 750, 5: 800, 6: 850, 7: 900, 8: 950, 9: 1000, 10: 1050},
            'c': {1: 400, 2: 450, 3: 500, 4: 550, 5: 600, 6: 650, 7: 700, 8: 750, 9: 800, 10: 850}
        }),
        config_parameter='mairie_rh_plus.grille_indices_fp'
    )
```

##### **Historisation des Indices**
```python
class HrEmployeeIndiceHistory(models.Model):
    """Historique des indices de rémunération"""
    _name = 'hr.employee.indice.history'
    _description = 'Historique Indices Rémunération'
    _order = 'date_changement desc'
    
    employee_id = fields.Many2one('hr.employee', required=True, ondelete='cascade')
    date_changement = fields.Date('Date Changement', required=True)
    ancien_indice = fields.Integer('Ancien Indice')
    nouvel_indice = fields.Integer('Nouvel Indice')
    motif_changement = fields.Selection([
        ('avancement', 'Avancement Échelon'),
        ('promotion', 'Promotion Grade'),
        ('revision_grille', 'Révision Grille'),
        ('regularisation', 'Régularisation'),
    ])
    numero_decision = fields.Char('Numéro Décision')
```

##### **Gestion Positions Spéciales**
```python
# Ajout champ position spéciale
position_speciale = fields.Selection([
    ('activite', 'En Activité'),
    ('detachement', 'Détachement'),
    ('disponibilite', 'Disponibilité'),
    ('conge_longue_duree', 'Congé Longue Durée'),
], default='activite')

# Calcul conditionnel de l'indice
@api.depends('categorie_fp', 'echelon_fp', 'position_speciale')
def _compute_indice_fp(self):
    for record in self:
        if record.position_speciale != 'activite':
            # Positions spéciales : indice gelé ou calculé différemment
            record.indice_fp = record._get_indice_position_speciale()
        else:
            # Calcul normal selon grille
            record.indice_fp = record._get_indice_normal()
```

---

### **4. WORKFLOW DES ÉVALUATIONS**

#### **❓ Ambiguïté Identifiée**
Le processus d'évaluation est décrit mais :
- Qui peut évaluer qui ? (hiérarchie stricte ou flexible ?)
- Que faire si l'évaluateur est absent ?
- Comment gérer les conflits d'évaluation ?

#### **✅ Clarification Apportée**

##### **Règles d'Évaluation**
```python
class HrEvaluationMunicipale(models.Model):
    _name = 'hr.evaluation.municipale'
    
    @api.onchange('employee_id')
    def _onchange_employee_id(self):
        """Détermine l'évaluateur selon la hiérarchie"""
        if self.employee_id:
            # Règle 1 : Manager direct
            if self.employee_id.parent_id:
                self.evaluateur_id = self.employee_id.parent_id
            # Règle 2 : Chef de département
            elif self.employee_id.department_id.manager_id:
                self.evaluateur_id = self.employee_id.department_id.manager_id
            # Règle 3 : Responsable RH
            else:
                rh_manager = self.env['hr.employee'].search([
                    ('job_id.name', 'ilike', 'responsable rh')
                ], limit=1)
                self.evaluateur_id = rh_manager
    
    @api.constrains('employee_id', 'evaluateur_id')
    def _check_evaluateur_autorise(self):
        """Vérifie que l'évaluateur est autorisé"""
        for record in self:
            if record.employee_id == record.evaluateur_id:
                raise ValidationError("Un employé ne peut pas s'auto-évaluer")
            
            # Vérifier la hiérarchie
            if not record._is_evaluateur_autorise():
                raise ValidationError(
                    f"{record.evaluateur_id.name} n'est pas autorisé à évaluer "
                    f"{record.employee_id.name}"
                )
```

##### **Gestion Évaluateur Absent**
```python
def action_deleguer_evaluation(self):
    """Déléguer l'évaluation à un autre évaluateur"""
    return {
        'type': 'ir.actions.act_window',
        'name': 'Déléguer Évaluation',
        'res_model': 'hr.evaluation.delegation.wizard',
        'view_mode': 'form',
        'target': 'new',
        'context': {'default_evaluation_id': self.id}
    }

class HrEvaluationDelegationWizard(models.TransientModel):
    _name = 'hr.evaluation.delegation.wizard'
    
    evaluation_id = fields.Many2one('hr.evaluation.municipale', required=True)
    nouvel_evaluateur_id = fields.Many2one('hr.employee', required=True)
    motif_delegation = fields.Text('Motif de délégation', required=True)
    
    def action_deleguer(self):
        self.evaluation_id.write({
            'evaluateur_id': self.nouvel_evaluateur_id.id,
            'delegue': True,
            'motif_delegation': self.motif_delegation
        })
```

##### **Gestion Conflits**
```python
# Processus de recours
def action_contester_evaluation(self):
    """Contester une évaluation"""
    self.write({'state': 'conteste'})
    # Créer une activité pour le responsable RH
    self.activity_schedule(
        'mail.mail_activity_data_todo',
        user_id=self.env.ref('hr.group_hr_manager').users[0].id,
        summary=f"Contestation évaluation - {self.employee_id.name}",
        note=f"L'employé {self.employee_id.name} conteste son évaluation."
    )
```

---

### **5. FORMATIONS OBLIGATOIRES**

#### **❓ Ambiguïté Identifiée**
Les formations obligatoires sont listées mais :
- Comment gérer les équivalences (formations externes) ?
- Quelle est la périodicité exacte des recyclages ?
- Comment traiter les cas de force majeure (maladie, congé) ?

#### **✅ Clarification Apportée**

##### **Gestion des Équivalences**
```python
class HrFormationMunicipale(models.Model):
    _name = 'hr.formation.municipale'
    
    formation_equivalente = fields.Boolean(
        'Formation Équivalente',
        help="Formation externe reconnue équivalente"
    )
    
    formation_reference_id = fields.Many2one(
        'hr.formation.type',
        'Formation de Référence',
        help="Formation obligatoire à laquelle cette formation est équivalente"
    )
    
    organisme_agrement = fields.Char(
        'Organisme Agréé',
        help="Organisme de formation agréé"
    )
    
    @api.constrains('formation_equivalente', 'formation_reference_id')
    def _check_equivalence(self):
        for record in self:
            if record.formation_equivalente and not record.formation_reference_id:
                raise ValidationError(
                    "Une formation équivalente doit référencer une formation obligatoire"
                )
```

##### **Périodicité des Formations**
```python
class HrFormationType(models.Model):
    """Types de formations avec règles de périodicité"""
    _name = 'hr.formation.type'
    
    name = fields.Char('Nom Formation', required=True)
    is_obligatoire = fields.Boolean('Formation Obligatoire')
    periodicite_mois = fields.Integer(
        'Périodicité (mois)',
        help="Fréquence de recyclage en mois (0 = une seule fois)"
    )
    delai_grace_jours = fields.Integer(
        'Délai de grâce (jours)',
        default=30,
        help="Délai supplémentaire accordé après échéance"
    )
    
    # Formations obligatoires prédéfinies
    @api.model
    def create_formations_obligatoires(self):
        formations = [
            {'name': 'Accueil et service citoyen', 'is_obligatoire': True, 'periodicite_mois': 0},
            {'name': 'Procédures administratives', 'is_obligatoire': True, 'periodicite_mois': 0},
            {'name': 'Éthique et déontologie', 'is_obligatoire': True, 'periodicite_mois': 12},
            {'name': 'Sécurité au travail', 'is_obligatoire': True, 'periodicite_mois': 12},
        ]
        for formation_data in formations:
            if not self.search([('name', '=', formation_data['name'])]):
                self.create(formation_data)
```

##### **Gestion Force Majeure**
```python
class HrFormationReport(models.Model):
    """Report de formation pour force majeure"""
    _name = 'hr.formation.report'
    
    employee_id = fields.Many2one('hr.employee', required=True)
    formation_type_id = fields.Many2one('hr.formation.type', required=True)
    date_echeance_initiale = fields.Date('Échéance Initiale', required=True)
    date_echeance_reportee = fields.Date('Échéance Reportée', required=True)
    motif_report = fields.Selection([
        ('maladie', 'Maladie'),
        ('conge_maternite', 'Congé Maternité'),
        ('mission_longue', 'Mission Longue Durée'),
        ('indisponibilite_formation', 'Formation Indisponible'),
    ], required=True)
    justificatif = fields.Text('Justificatif', required=True)
    valide_par_id = fields.Many2one('hr.employee', 'Validé par')
    state = fields.Selection([
        ('demande', 'Demandé'),
        ('valide', 'Validé'),
        ('refuse', 'Refusé'),
    ], default='demande')
```

---

### **6. INTÉGRATION AVEC MODULES ODOO EXISTANTS**

#### **❓ Ambiguïté Identifiée**
L'extension des modules Odoo est prévue mais :
- Comment gérer les conflits avec d'autres modules tiers ?
- Que faire si Odoo met à jour les modules de base ?
- Comment assurer la rétrocompatibilité ?

#### **✅ Clarification Apportée**

##### **Stratégie de Compatibilité**
```python
# Vérification de compatibilité au démarrage
@api.model
def _check_module_compatibility(self):
    """Vérifie la compatibilité avec les modules installés"""
    
    # Modules potentiellement conflictuels
    conflicting_modules = [
        'hr_payroll_community',  # Peut redéfinir hr.employee
        'hr_employee_firstname',  # Conflit sur les noms
        'hr_holidays_public',     # Conflit sur les congés
    ]
    
    installed_modules = self.env['ir.module.module'].search([
        ('name', 'in', conflicting_modules),
        ('state', '=', 'installed')
    ])
    
    if installed_modules:
        _logger.warning(
            f"Modules potentiellement conflictuels détectés : "
            f"{', '.join(installed_modules.mapped('name'))}"
        )
        # Envoyer notification à l'administrateur
        self._notify_admin_conflicts(installed_modules)
```

##### **Gestion des Mises à Jour Odoo**
```python
# Hooks de migration pour les mises à jour
def migrate(cr, version):
    """Hook de migration pour les mises à jour Odoo"""
    
    if version < '18.0.1.1.0':
        # Migration spécifique pour nouvelle version
        _migrate_employee_fields(cr)
        _update_security_rules(cr)
    
    # Vérifier l'intégrité après migration
    _check_data_integrity(cr)

def _migrate_employee_fields(cr):
    """Migration des champs employés"""
    # Vérifier si les champs existent toujours
    cr.execute("""
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_name = 'hr_employee' 
        AND column_name = 'matricule_fonction_publique'
    """)
    
    if not cr.fetchone():
        # Recréer le champ si supprimé par mise à jour
        cr.execute("""
            ALTER TABLE hr_employee 
            ADD COLUMN matricule_fonction_publique VARCHAR
        """)
```

##### **Tests de Non-Régression**
```python
class TestCompatibilityOdoo(TransactionCase):
    """Tests de compatibilité avec Odoo standard"""
    
    def test_hr_employee_standard_fields(self):
        """Vérifie que les champs Odoo standard existent toujours"""
        employee_model = self.env['hr.employee']
        
        # Champs critiques Odoo
        required_fields = [
            'name', 'work_email', 'department_id', 'job_id',
            'parent_id', 'work_phone', 'mobile_phone'
        ]
        
        for field_name in required_fields:
            self.assertIn(
                field_name, 
                employee_model._fields,
                f"Champ Odoo standard '{field_name}' manquant"
            )
    
    def test_hr_leave_workflow(self):
        """Vérifie que le workflow Odoo des congés fonctionne"""
        # Test workflow standard Odoo
        leave = self.env['hr.leave'].create({
            'name': 'Test Leave',
            'employee_id': self.env.user.employee_id.id,
            'holiday_status_id': self.env.ref('hr_holidays.holiday_status_cl').id,
            'date_from': fields.Date.today(),
            'date_to': fields.Date.today() + timedelta(days=1)
        })
        
        # Workflow standard doit fonctionner
        leave.action_approve()
        self.assertEqual(leave.state, 'validate')
```

---

## 📋 **DÉCISIONS TECHNIQUES FINALES**

### **1. Architecture d'Intégration**
- **Héritage pur** : Utilisation exclusive de `_inherit` sans redéfinition
- **Champs préfixés** : Tous les nouveaux champs avec préfixe explicite
- **Méthodes surchargées** : Appel systématique de `super()`
- **Tests de compatibilité** : Suite de tests automatisés

### **2. Gestion des Données**
- **Migration automatique** : Scripts de migration pour données existantes
- **Synchronisation bidirectionnelle** : Entre employé et citoyen
- **Historisation** : Traçabilité des changements importants
- **Sauvegarde** : Stratégie de sauvegarde renforcée

### **3. Workflow et Processus**
- **Règles métier configurables** : Paramétrage via interface
- **Délégation flexible** : Gestion des absences d'évaluateurs
- **Gestion d'exception** : Processus pour cas particuliers
- **Audit et contrôle** : Traçabilité complète des actions

### **4. Performance et Scalabilité**
- **Indexation optimisée** : Index sur champs de recherche fréquents
- **Cache intelligent** : Mise en cache des calculs coûteux
- **Pagination** : Gestion des grandes listes d'employés
- **Optimisation requêtes** : Requêtes SQL optimisées

---

## 🎯 **PROCHAINE ÉTAPE : `/plan`**

Toutes les ambiguïtés ont été clarifiées avec des solutions techniques précises.

**Prochaine commande Specify** : `/plan`

Créer le plan technique détaillé d'implémentation du module mairie_ressources_humaines_plus.

---

**📅 Clarifications apportées le** : 2024-12-19  
**🎯 Résultat** : Toutes les ambiguïtés résolues avec solutions techniques  
**⏭️ Prochaine étape** : Plan technique détaillé  

---

**🇸🇳 SAMA MAIRIE - Clarifications Précises pour l'Excellence** ✨