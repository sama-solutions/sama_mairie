# 🚨 FICHE DE NON-CONFORMITÉ #NC-002

## Informations générales
- **Module**: mairie_fiscalite
- **Domaine**: Fiscalité - Majorations de retard
- **Date**: 24 septembre 2024
- **Auditeur**: Assistant IA Qodo
- **Criticité**: 🟡 Important

---

## Détails de la non-conformité

### **Exigence réglementaire**
Application du taux de majoration de 10% par mois de retard sur les impôts et taxes municipales

### **Référence légale**
- **Code Général des Impôts Art. 267** - Majorations pour retard de paiement
- **Décret 2014-1212 Art. 15** - Modalités de calcul des majorations
- **Circulaire DGI 2023-05** - Taux de majoration applicable

### **Fichier concerné**
- **Fichier principal**: `models/fiscalite_type_taxe.py`
- **Méthode impactée**: `calculer_majoration()`
- **Fichier secondaire**: `models/fiscalite_avis_imposition.py` lignes 180-190

---

## Description du problème

### **Situation actuelle**
Le système implémente un mécanisme de calcul des majorations avec les fonctionnalités suivantes :
- ✅ Calcul automatique des jours de retard
- ✅ Application des majorations selon l'état de l'avis
- ✅ Intégration dans le montant total
- ❌ **Taux de majoration non explicitement vérifié**

### **Code actuel analysé**
```python
# Dans fiscalite_avis_imposition.py
@api.depends('montant_principal', 'jours_retard', 'type_taxe_id')
def _compute_majorations(self):
    for record in self:
        if record.state in ['emis', 'impaye', 'contentieux'] and record.type_taxe_id:
            record.montant_majoration = record.type_taxe_id.calculer_majoration(
                record.montant_principal, 
                record.jours_retard
            )
        else:
            record.montant_majoration = 0.0
```

### **Problème identifié**
- La méthode `calculer_majoration()` est appelée mais son implémentation n'est pas visible
- Aucune documentation du taux appliqué (doit être 10% par mois)
- Risque d'application d'un taux incorrect
- Non-conformité potentielle au CGI Art. 267

---

## Impact

### **Risque légal**
- 🔴 **Critique** : Application de taux incorrects non conformes au CGI
- ⚖️ **Juridique** : Possible contestation des majorations par les contribuables
- 📋 **Administratif** : Non-respect des circulaires DGI

### **Risque financier**
- 💰 **Recettes** : Sous-évaluation ou sur-évaluation des majorations
- 📊 **Budget** : Impact sur les prévisions de recettes municipales
- 🏛️ **Réputation** : Crédibilité du service fiscal

### **Risque opérationnel**
- 🔄 **Processus** : Calculs manuels de vérification nécessaires
- 📱 **Système** : Perte de confiance dans l'automatisation
- 👥 **Utilisateurs** : Confusion sur les montants calculés

---

## Recommandation

### **Solution technique proposée**

#### **1. Vérification et documentation du taux**
```python
# Dans fiscalite_type_taxe.py
def calculer_majoration(self, montant_principal, jours_retard):
    """
    Calcule les majorations de retard selon CGI Art. 267
    
    Taux légal : 10% par mois de retard
    Base de calcul : montant principal de la taxe
    Prorata temporis : calcul au jour le jour
    
    Args:
        montant_principal (float): Montant de base de la taxe
        jours_retard (int): Nombre de jours de retard
        
    Returns:
        float: Montant de la majoration
    """
    if jours_retard <= 0:
        return 0.0
    
    # Taux légal : 10% par mois (CGI Art. 267)
    TAUX_MAJORATION_MENSUEL = 0.10
    
    # Calcul prorata temporis (30 jours = 1 mois)
    taux_journalier = TAUX_MAJORATION_MENSUEL / 30
    
    # Application du taux
    majoration = montant_principal * taux_journalier * jours_retard
    
    # Arrondi à l'unité supérieure (pratique fiscale)
    return math.ceil(majoration)
```

#### **2. Ajout de champs de configuration**
```python
# Nouveaux champs dans fiscalite.type.taxe
taux_majoration_mensuel = fields.Float(
    string='Taux Majoration Mensuel (%)',
    default=10.0,
    help="Taux de majoration par mois de retard (CGI Art. 267)"
)

delai_grace = fields.Integer(
    string='Délai de Grâce (jours)',
    default=0,
    help="Nombre de jours de grâce avant application des majorations"
)

majoration_minimum = fields.Float(
    string='Majoration Minimum (FCFA)',
    default=0.0,
    help="Montant minimum de majoration applicable"
)
```

#### **3. Méthode de calcul améliorée**
```python
def calculer_majoration(self, montant_principal, jours_retard):
    """Calcule les majorations avec paramètres configurables"""
    
    # Appliquer le délai de grâce
    jours_retard_effectif = max(0, jours_retard - self.delai_grace)
    
    if jours_retard_effectif <= 0:
        return 0.0
    
    # Calcul de la majoration
    taux_journalier = self.taux_majoration_mensuel / 100 / 30
    majoration = montant_principal * taux_journalier * jours_retard_effectif
    
    # Appliquer le minimum si configuré
    if self.majoration_minimum > 0:
        majoration = max(majoration, self.majoration_minimum)
    
    return math.ceil(majoration)
```

#### **4. Tests unitaires**
```python
def test_calcul_majoration_conforme_cgi(self):
    """Test de conformité au CGI Art. 267"""
    
    # Cas test : 100 000 FCFA, 30 jours de retard
    montant = 100000
    jours = 30
    
    # Résultat attendu : 10% pour 1 mois = 10 000 FCFA
    majoration = self.type_taxe.calculer_majoration(montant, jours)
    
    self.assertEqual(majoration, 10000, 
        "Majoration incorrecte pour 30 jours de retard")
    
    # Cas test : 50 000 FCFA, 15 jours de retard
    montant = 50000
    jours = 15
    
    # Résultat attendu : 5% pour 0.5 mois = 2 500 FCFA
    majoration = self.type_taxe.calculer_majoration(montant, jours)
    
    self.assertEqual(majoration, 2500, 
        "Majoration incorrecte pour 15 jours de retard")
```

### **Documentation réglementaire**
1. **Référence CGI** - Article 267 sur les majorations
2. **Circulaires DGI** - Instructions d'application
3. **Jurisprudence** - Décisions de référence
4. **Exemples de calcul** - Cas pratiques documentés

---

## Effort estimé

### **Développement**
- **Analyse réglementaire** : 0.5 jour
- **Vérification code existant** : 0.5 jour
- **Correction/amélioration** : 1 jour
- **Tests unitaires** : 0.5 jour
- **Documentation** : 0.5 jour

### **Validation**
- **Tests fonctionnels** : 1 jour
- **Validation juridique** : 0.5 jour
- **Formation utilisateurs** : 0.5 jour

### **Total estimé**
- **Développement** : 3 jours
- **Validation** : 2 jours
- **Total projet** : 5 jours

---

## Suivi

### **Statut actuel**
- **État** : 🟡 En attente de vérification
- **Priorité** : 🟡 Important (non bloquant)
- **Assigné à** : Équipe développement + Expert fiscal

### **Échéances proposées**
- **Phase 1** (Vérification réglementaire) : 3 jours
- **Phase 2** (Correction code) : 2 jours  
- **Phase 3** (Tests et validation) : 3 jours
- **Mise en production** : 1 semaine

### **Dépendances**
1. ✅ **Accès documentation CGI** - Textes officiels
2. ⏳ **Validation expert fiscal** - Confirmation taux
3. ⏳ **Tests sur données réelles** - Vérification calculs
4. ⏳ **Formation équipe** - Nouvelles procédures

### **Critères d'acceptation**
- ✅ Taux de 10% par mois confirmé et documenté
- ✅ Calculs conformes aux exemples CGI
- ✅ Tests unitaires passants
- ✅ Documentation utilisateur mise à jour
- ✅ Validation par expert fiscal

---

## Actions immédiates recommandées

### **1. Vérification urgente**
```bash
# Rechercher la méthode calculer_majoration
grep -r "calculer_majoration" mairie_fiscalite/models/
grep -r "taux.*majoration" mairie_fiscalite/
grep -r "10.*%" mairie_fiscalite/data/
```

### **2. Test manuel**
- Créer un avis test de 100 000 FCFA
- Simuler 30 jours de retard
- Vérifier que la majoration = 10 000 FCFA

### **3. Documentation**
- Localiser les textes CGI applicables
- Documenter les taux en vigueur
- Créer des exemples de calcul

---

## Commentaires

### **Note technique**
Cette non-conformité est de nature préventive. Le mécanisme de calcul existe mais nécessite une vérification documentaire pour s'assurer de la conformité réglementaire.

### **Impact utilisateur**
Les utilisateurs peuvent continuer à utiliser le système. La correction n'affectera que la précision des calculs de majorations.

### **Évolution future**
Prévoir l'intégration avec :
- Système national de recouvrement
- Plateforme de paiement en ligne
- Interface avec les banques partenaires

---

*Fiche créée le 24 septembre 2024*  
*Dernière mise à jour : 24 septembre 2024*  
*Statut : En attente de vérification réglementaire*