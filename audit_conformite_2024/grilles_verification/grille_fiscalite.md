# GRILLE DE VÉRIFICATION - MODULE FISCALITÉ

## Informations générales
- **Module**: mairie_fiscalite
- **Date d'audit**: 
- **Auditeur**: 
- **Version**: 18.0.1.0.0

## Exigences réglementaires

| Exigence | Référence légale | Fichier à vérifier | Statut | Commentaires |
|----------|------------------|-------------------|--------|--------------|
| Barèmes taxes foncières | CGI Art. 256-260 | data/fiscalite_baremes.xml | ⏳ | |
| Délais de paiement | CGI Art. 265 | models/fiscalite_avis_imposition.py | ⏳ | |
| Majorations 10%/mois | CGI Art. 267 | models/fiscalite_paiement.py | ⏳ | |
| Procédure de relance | Décret 2014-1212 | models/fiscalite_relance.py | ⏳ | |
| Quittances officielles | CGI Art. 270 | report/quittance_template.xml | ⏳ | |
| Exonérations légales | CGI Art. 258 | models/fiscalite_exoneration.py | ⏳ | |
| Séparation ordonnateur/comptable | Code Collectivités | security/ir.model.access.csv | ⏳ | |

## Résumé
- **Conformité globale**: __%
- **Non-conformités critiques**: 
- **Non-conformités importantes**: 
- **Recommandations**: 

