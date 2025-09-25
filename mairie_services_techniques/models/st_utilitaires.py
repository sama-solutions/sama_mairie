# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError
from datetime import datetime, timedelta, date
import json
import base64
import io
import logging

_logger = logging.getLogger(__name__)

class StUtilitaires(models.AbstractModel):
    """Méthodes utilitaires pour les services techniques"""
    
    _name = 'st.utilitaires'
    _description = 'Utilitaires Services Techniques'
    
    # ===== UTILITAIRES RECHERCHE ET FILTRAGE =====
    
    @api.model
    def search_interventions_advanced(self, criteria):
        """Recherche avancée d'interventions avec critères multiples"""
        domain = []
        
        # Critères de base
        if criteria.get('commune_id'):
            domain.append(('commune_id', '=', criteria['commune_id']))
        
        if criteria.get('domaine_technique'):
            domain.append(('domaine_technique', '=', criteria['domaine_technique']))
        
        if criteria.get('priorite_municipale'):
            domain.append(('priorite_municipale', '=', criteria['priorite_municipale']))
        
        if criteria.get('state'):
            domain.append(('state', '=', criteria['state']))
        
        # Critères temporels
        if criteria.get('date_debut'):
            domain.append(('date_planifiee', '>=', criteria['date_debut']))
        
        if criteria.get('date_fin'):
            domain.append(('date_planifiee', '<=', criteria['date_fin']))
        
        # Critères géographiques
        if criteria.get('quartier_id'):
            domain.append(('quartier_id', '=', criteria['quartier_id']))
        
        if criteria.get('zone_intervention'):
            domain.append(('zone_intervention', 'ilike', criteria['zone_intervention']))
        
        # Critères équipe
        if criteria.get('equipe_chef_id'):
            domain.append(('equipe_chef_id', '=', criteria['equipe_chef_id']))
        
        if criteria.get('agent_id'):
            domain.append(('agents_ids', 'in', [criteria['agent_id']]))
        
        # Critères coût
        if criteria.get('cout_min'):
            domain.append(('cout_total', '>=', criteria['cout_min']))
        
        if criteria.get('cout_max'):
            domain.append(('cout_total', '<=', criteria['cout_max']))
        
        # Critères satisfaction
        if criteria.get('satisfaction_min'):
            domain.append(('satisfaction_citoyen', '>=', str(criteria['satisfaction_min'])))
        
        # Recherche textuelle
        if criteria.get('texte'):
            domain.append('|')
            domain.append(('name', 'ilike', criteria['texte']))
            domain.append(('description', 'ilike', criteria['texte']))
        
        # Exécution recherche
        interventions = self.env['st.intervention'].search(domain)
        
        # Tri selon critères
        if criteria.get('order_by'):
            if criteria['order_by'] == 'date_desc':
                interventions = interventions.sorted('date_planifiee', reverse=True)
            elif criteria['order_by'] == 'priorite_desc':
                interventions = interventions.sorted(
                    key=lambda i: {'critique': 5, 'urgente': 4, 'importante': 3, 'normale': 2, 'routine': 1}.get(i.priorite_municipale, 0),
                    reverse=True
                )
            elif criteria['order_by'] == 'cout_desc':
                interventions = interventions.sorted('cout_total', reverse=True)
        
        return interventions
    
    @api.model
    def get_interventions_by_location(self, latitude, longitude, radius_km=5):
        """Récupérer interventions par localisation géographique"""
        interventions = self.env['st.intervention'].search([
            ('coordonnees_gps', '!=', False)
        ])
        
        interventions_proches = []
        calculs = self.env['st.calculs.avances']
        
        for intervention in interventions:
            try:
                coords = intervention.coordonnees_gps.split(',')
                if len(coords) == 2:
                    lat = float(coords[0].strip())
                    lon = float(coords[1].strip())
                    
                    distance = calculs.calculate_distance_haversine(
                        latitude, longitude, lat, lon
                    )
                    
                    if distance <= radius_km:
                        interventions_proches.append({
                            'intervention': intervention,
                            'distance_km': distance
                        })
            except:
                continue
        
        # Trier par distance
        interventions_proches.sort(key=lambda x: x['distance_km'])
        
        return interventions_proches
    
    @api.model
    def get_dashboard_data(self, commune_id=None, periode_jours=30):
        """Données pour tableau de bord"""
        date_debut = fields.Date.today() - timedelta(days=periode_jours)
        domain = [('date_creation', '>=', date_debut)]
        
        if commune_id:
            domain.append(('commune_id', '=', commune_id))
        
        interventions = self.env['st.intervention'].search(domain)
        
        # KPI de base
        total_interventions = len(interventions)
        interventions_terminees = len(interventions.filtered(lambda i: i.state == 'terminee'))
        interventions_en_cours = len(interventions.filtered(lambda i: i.state == 'en_cours'))
        interventions_urgentes = len(interventions.filtered(lambda i: i.priorite_municipale in ['urgente', 'critique']))
        
        # Répartition par domaine
        repartition_domaines = {}
        for domaine in ['voirie', 'maintenance', 'dechets', 'espaces_verts', 'signalisation', 'urgence']:
            count = len(interventions.filtered(lambda i: i.domaine_technique == domaine))
            repartition_domaines[domaine] = count
        
        # Répartition par état
        repartition_etats = {}
        for state in ['draft', 'planifie', 'en_cours', 'terminee', 'validee']:
            count = len(interventions.filtered(lambda i: i.state == state))
            repartition_etats[state] = count
        
        # Calculs moyens
        interventions_avec_duree = interventions.filtered(lambda i: i.duree_reelle_heures > 0)
        duree_moyenne = sum(interventions_avec_duree.mapped('duree_reelle_heures')) / len(interventions_avec_duree) if interventions_avec_duree else 0
        
        interventions_avec_cout = interventions.filtered(lambda i: i.cout_total > 0)
        cout_moyen = sum(interventions_avec_cout.mapped('cout_total')) / len(interventions_avec_cout) if interventions_avec_cout else 0
        
        # Satisfaction moyenne
        interventions_avec_satisfaction = interventions.filtered(lambda i: i.satisfaction_citoyen)
        if interventions_avec_satisfaction:
            satisfaction_moyenne = sum(int(i.satisfaction_citoyen) for i in interventions_avec_satisfaction) / len(interventions_avec_satisfaction)
        else:
            satisfaction_moyenne = 0
        
        # Tendances (comparaison période précédente)
        date_debut_precedente = date_debut - timedelta(days=periode_jours)
        domain_precedent = [
            ('date_creation', '>=', date_debut_precedente),
            ('date_creation', '<', date_debut)
        ]
        if commune_id:
            domain_precedent.append(('commune_id', '=', commune_id))
        
        interventions_precedentes = self.env['st.intervention'].search(domain_precedent)
        total_precedent = len(interventions_precedentes)
        
        tendance_interventions = ((total_interventions - total_precedent) / total_precedent * 100) if total_precedent > 0 else 0
        
        return {
            'kpi': {
                'total_interventions': total_interventions,
                'interventions_terminees': interventions_terminees,
                'interventions_en_cours': interventions_en_cours,
                'interventions_urgentes': interventions_urgentes,
                'taux_completion': (interventions_terminees / total_interventions * 100) if total_interventions > 0 else 0,
                'duree_moyenne_heures': round(duree_moyenne, 1),
                'cout_moyen': round(cout_moyen, 0),
                'satisfaction_moyenne': round(satisfaction_moyenne, 1),
                'tendance_interventions': round(tendance_interventions, 1)
            },
            'repartitions': {
                'domaines': repartition_domaines,
                'etats': repartition_etats
            },
            'periode': {
                'debut': date_debut,
                'fin': fields.Date.today(),
                'jours': periode_jours
            }
        }
    
    # ===== UTILITAIRES EXPORT/IMPORT =====
    
    @api.model
    def export_interventions_excel(self, intervention_ids, format_export='complet'):
        """Export interventions vers Excel"""
        try:
            import xlsxwriter
        except ImportError:
            raise UserError(_("La librairie xlsxwriter n'est pas installée"))
        
        interventions = self.env['st.intervention'].browse(intervention_ids)
        
        # Création fichier Excel en mémoire
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        
        # Formats
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'border': 1
        })
        
        cell_format = workbook.add_format({'border': 1})
        date_format = workbook.add_format({'border': 1, 'num_format': 'dd/mm/yyyy hh:mm'})
        number_format = workbook.add_format({'border': 1, 'num_format': '#,##0.00'})
        
        # Feuille principale
        worksheet = workbook.add_worksheet('Interventions')
        
        # En-têtes selon format
        if format_export == 'complet':
            headers = [
                'Numéro', 'Titre', 'Description', 'Type', 'Domaine', 'Priorité',
                'État', 'Commune', 'Quartier', 'Adresse', 'Date Création',
                'Date Planifiée', 'Date Début', 'Date Fin', 'Durée Prévue (h)',
                'Durée Réelle (h)', 'Chef Équipe', 'Nb Agents', 'Véhicule',
                'Coût Main Œuvre', 'Coût Matériel', 'Coût Transport', 'Coût Total',
                'Qualité', 'Satisfaction', 'Note Globale'
            ]
        else:  # format simplifié
            headers = [
                'Numéro', 'Titre', 'Type', 'Domaine', 'Priorité', 'État',
                'Date Planifiée', 'Durée (h)', 'Coût Total', 'Satisfaction'
            ]
        
        # Écriture en-têtes
        for col, header in enumerate(headers):
            worksheet.write(0, col, header, header_format)
        
        # Données
        for row, intervention in enumerate(interventions, 1):
            if format_export == 'complet':
                data = [
                    intervention.numero_intervention,
                    intervention.name,
                    intervention.description,
                    intervention.type_intervention,
                    intervention.domaine_technique,
                    intervention.priorite_municipale,
                    intervention.state,
                    intervention.commune_id.name,
                    intervention.quartier_id.name if intervention.quartier_id else '',
                    intervention.adresse_intervention,
                    intervention.date_creation,
                    intervention.date_planifiee,
                    intervention.date_debut_reelle,
                    intervention.date_fin_reelle,
                    intervention.duree_prevue_heures,
                    intervention.duree_reelle_heures,
                    intervention.equipe_chef_id.name,
                    len(intervention.agents_ids),
                    intervention.vehicule_id.name if intervention.vehicule_id else '',
                    intervention.cout_main_oeuvre,
                    intervention.cout_materiel,
                    intervention.cout_transport,
                    intervention.cout_total,
                    intervention.qualite_execution,
                    intervention.satisfaction_citoyen,
                    intervention.note_globale
                ]
            else:
                data = [
                    intervention.numero_intervention,
                    intervention.name,
                    intervention.type_intervention,
                    intervention.domaine_technique,
                    intervention.priorite_municipale,
                    intervention.state,
                    intervention.date_planifiee,
                    intervention.duree_reelle_heures or intervention.duree_prevue_heures,
                    intervention.cout_total,
                    intervention.satisfaction_citoyen
                ]
            
            for col, value in enumerate(data):
                if isinstance(value, datetime):
                    worksheet.write(row, col, value, date_format)
                elif isinstance(value, (int, float)) and col >= len(headers) - 6:  # Colonnes numériques
                    worksheet.write(row, col, value or 0, number_format)
                else:
                    worksheet.write(row, col, value or '', cell_format)
        
        # Ajustement largeur colonnes
        for col in range(len(headers)):
            worksheet.set_column(col, col, 15)
        
        workbook.close()
        output.seek(0)
        
        # Encodage base64
        file_data = base64.b64encode(output.read())
        filename = f"interventions_{fields.Date.today().strftime('%Y%m%d')}.xlsx"
        
        return {
            'file_data': file_data,
            'filename': filename,
            'mimetype': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        }
    
    @api.model
    def import_equipements_csv(self, file_data, mapping_colonnes):
        """Import équipements depuis CSV"""
        try:
            import csv
            import codecs
        except ImportError:
            raise UserError(_("Modules CSV non disponibles"))
        
        # Décodage fichier
        file_content = base64.b64decode(file_data).decode('utf-8')
        csv_reader = csv.DictReader(io.StringIO(file_content), delimiter=';')
        
        equipements_crees = 0
        erreurs = []
        
        for row_num, row in enumerate(csv_reader, 2):  # Ligne 2 car ligne 1 = en-têtes
            try:
                # Mapping des colonnes
                vals = {}
                for field_name, col_name in mapping_colonnes.items():
                    if col_name in row:
                        vals[field_name] = row[col_name].strip()
                
                # Validations spécifiques
                if not vals.get('name'):
                    raise ValueError("Nom équipement requis")
                
                # Recherche commune
                if vals.get('commune_name'):
                    commune = self.env['mairie.commune'].search([
                        ('name', 'ilike', vals['commune_name'])
                    ], limit=1)
                    if commune:
                        vals['maint_commune_id'] = commune.id
                    del vals['commune_name']
                
                # Création équipement
                vals['maint_is_municipal'] = True
                equipement = self.env['maintenance.equipment'].create(vals)
                equipements_crees += 1
                
            except Exception as e:
                erreurs.append(f"Ligne {row_num}: {str(e)}")
        
        return {
            'equipements_crees': equipements_crees,
            'erreurs': erreurs,
            'success': len(erreurs) == 0
        }
    
    # ===== UTILITAIRES RAPPORTS =====
    
    @api.model
    def generate_rapport_mensuel(self, mois, annee, commune_id=None):
        """Génération rapport mensuel automatisé"""
        date_debut = date(annee, mois, 1)
        if mois == 12:
            date_fin = date(annee + 1, 1, 1) - timedelta(days=1)
        else:
            date_fin = date(annee, mois + 1, 1) - timedelta(days=1)
        
        domain = [
            ('date_creation', '>=', date_debut),
            ('date_creation', '<=', date_fin)
        ]
        
        if commune_id:
            domain.append(('commune_id', '=', commune_id))
        
        interventions = self.env['st.intervention'].search(domain)
        
        # Calculs statistiques
        calculs = self.env['st.calculs.avances']
        stats = calculs.calculate_performance_stats(interventions)
        
        # Répartitions détaillées
        repartition_types = {}
        for type_int in ['preventive', 'curative', 'urgence', 'amenagement', 'controle']:
            count = len(interventions.filtered(lambda i: i.type_intervention == type_int))
            repartition_types[type_int] = count
        
        # Top 5 problèmes récurrents
        problemes_recurrents = {}
        for intervention in interventions:
            if intervention.description:
                # Analyse simple des mots-clés (à améliorer avec NLP)
                mots_cles = ['fuite', 'panne', 'cassé', 'bouché', 'défaillant']
                for mot in mots_cles:
                    if mot in intervention.description.lower():
                        problemes_recurrents[mot] = problemes_recurrents.get(mot, 0) + 1
        
        # Équipes les plus actives
        equipes_actives = {}
        for intervention in interventions:
            chef = intervention.equipe_chef_id.name
            equipes_actives[chef] = equipes_actives.get(chef, 0) + 1
        
        equipes_top = sorted(equipes_actives.items(), key=lambda x: x[1], reverse=True)[:5]
        
        rapport = {
            'periode': {
                'mois': mois,
                'annee': annee,
                'date_debut': date_debut,
                'date_fin': date_fin
            },
            'statistiques_generales': stats,
            'repartitions': {
                'types_intervention': repartition_types,
                'domaines': {d: len(interventions.filtered(lambda i: i.domaine_technique == d)) 
                           for d in ['voirie', 'maintenance', 'dechets', 'espaces_verts', 'signalisation']},
                'priorites': {p: len(interventions.filtered(lambda i: i.priorite_municipale == p))
                            for p in ['routine', 'normale', 'importante', 'urgente', 'critique']}
            },
            'analyses': {
                'problemes_recurrents': dict(sorted(problemes_recurrents.items(), key=lambda x: x[1], reverse=True)[:5]),
                'equipes_actives': equipes_top,
                'zones_problematiques': self._analyser_zones_problematiques(interventions)
            },
            'recommandations': self._generer_recommandations(interventions, stats)
        }
        
        return rapport
    
    def _analyser_zones_problematiques(self, interventions):
        """Analyse des zones avec le plus d'interventions"""
        zones = {}
        for intervention in interventions:
            if intervention.quartier_id:
                zone = intervention.quartier_id.name
                zones[zone] = zones.get(zone, 0) + 1
        
        return sorted(zones.items(), key=lambda x: x[1], reverse=True)[:5]
    
    def _generer_recommandations(self, interventions, stats):
        """Génération recommandations automatiques"""
        recommandations = []
        
        # Recommandations basées sur les statistiques
        if stats['taux_completion'] < 80:
            recommandations.append({
                'type': 'performance',
                'priorite': 'haute',
                'titre': 'Améliorer le taux de completion',
                'description': f"Le taux de completion ({stats['taux_completion']:.1f}%) est en dessous du seuil optimal (80%)",
                'actions': [
                    'Revoir la planification des interventions',
                    'Renforcer le suivi des équipes',
                    'Analyser les causes de non-completion'
                ]
            })
        
        if stats['ecart_duree_moyen'] > 2:
            recommandations.append({
                'type': 'planification',
                'priorite': 'moyenne',
                'titre': 'Améliorer l\'estimation des durées',
                'description': f"Écart moyen de {stats['ecart_duree_moyen']:.1f}h entre durée prévue et réelle",
                'actions': [
                    'Revoir les estimations par type d\'intervention',
                    'Former les équipes à l\'estimation',
                    'Utiliser l\'historique pour améliorer les prévisions'
                ]
            })
        
        if stats['taux_satisfaction'] < 70:
            recommandations.append({
                'type': 'qualite',
                'priorite': 'haute',
                'titre': 'Améliorer la satisfaction citoyenne',
                'description': f"Taux de satisfaction ({stats['taux_satisfaction']:.1f}%) insuffisant",
                'actions': [
                    'Renforcer la communication avec les citoyens',
                    'Améliorer la qualité des interventions',
                    'Mettre en place un suivi post-intervention'
                ]
            })
        
        return recommandations
    
    # ===== UTILITAIRES MAINTENANCE =====
    
    @api.model
    def check_system_health(self):
        """Vérification santé du système"""
        checks = {
            'database': self._check_database_health(),
            'configurations': self._check_configurations(),
            'sequences': self._check_sequences(),
            'permissions': self._check_permissions(),
            'integrations': self._check_integrations()
        }
        
        # Score global
        total_checks = sum(len(check['tests']) for check in checks.values())
        passed_checks = sum(len([t for t in check['tests'] if t['status'] == 'ok']) for check in checks.values())
        
        health_score = (passed_checks / total_checks * 100) if total_checks > 0 else 0
        
        return {
            'health_score': health_score,
            'status': 'healthy' if health_score >= 90 else 'warning' if health_score >= 70 else 'critical',
            'checks': checks,
            'timestamp': fields.Datetime.now()
        }
    
    def _check_database_health(self):
        """Vérification santé base de données"""
        tests = []
        
        # Test connexions actives
        try:
            self.env.cr.execute("SELECT count(*) FROM st_intervention")
            count = self.env.cr.fetchone()[0]
            tests.append({
                'name': 'Connexion base de données',
                'status': 'ok',
                'message': f'{count} interventions trouvées'
            })
        except Exception as e:
            tests.append({
                'name': 'Connexion base de données',
                'status': 'error',
                'message': str(e)
            })
        
        # Test intégrité données
        try:
            orphaned = self.env['st.intervention'].search([
                ('equipe_chef_id', '=', False),
                ('state', 'in', ['planifie', 'en_cours'])
            ])
            
            if len(orphaned) == 0:
                tests.append({
                    'name': 'Intégrité données interventions',
                    'status': 'ok',
                    'message': 'Aucune intervention orpheline'
                })
            else:
                tests.append({
                    'name': 'Intégrité données interventions',
                    'status': 'warning',
                    'message': f'{len(orphaned)} interventions sans chef d\'équipe'
                })
        except Exception as e:
            tests.append({
                'name': 'Intégrité données interventions',
                'status': 'error',
                'message': str(e)
            })
        
        return {'category': 'Base de données', 'tests': tests}
    
    def _check_configurations(self):
        """Vérification configurations"""
        tests = []
        
        # Test configurations par commune
        communes = self.env['mairie.commune'].search([])
        configs_manquantes = []
        
        for commune in communes:
            config = self.env['st.configuration'].search([('commune_id', '=', commune.id)], limit=1)
            if not config:
                configs_manquantes.append(commune.name)
        
        if not configs_manquantes:
            tests.append({
                'name': 'Configurations communes',
                'status': 'ok',
                'message': f'Configurations présentes pour {len(communes)} communes'
            })
        else:
            tests.append({
                'name': 'Configurations communes',
                'status': 'warning',
                'message': f'Configurations manquantes: {", ".join(configs_manquantes)}'
            })
        
        return {'category': 'Configurations', 'tests': tests}
    
    def _check_sequences(self):
        """Vérification séquences"""
        tests = []
        
        sequences_requises = [
            'st.intervention',
            'st.voie',
            'st.point.lumineux',
            'st.zone.collecte'
        ]
        
        sequences_manquantes = []
        for seq_code in sequences_requises:
            seq = self.env['ir.sequence'].search([('code', '=', seq_code)], limit=1)
            if not seq:
                sequences_manquantes.append(seq_code)
        
        if not sequences_manquantes:
            tests.append({
                'name': 'Séquences requises',
                'status': 'ok',
                'message': 'Toutes les séquences sont présentes'
            })
        else:
            tests.append({
                'name': 'Séquences requises',
                'status': 'error',
                'message': f'Séquences manquantes: {", ".join(sequences_manquantes)}'
            })
        
        return {'category': 'Séquences', 'tests': tests}
    
    def _check_permissions(self):
        """Vérification permissions"""
        tests = []
        
        # Test groupes sécurité
        groupes_requis = [
            'mairie_services_techniques.group_st_employee',
            'mairie_services_techniques.group_st_agent_terrain',
            'mairie_services_techniques.group_st_supervisor',
            'mairie_services_techniques.group_st_manager',
            'mairie_services_techniques.group_st_admin'
        ]
        
        groupes_manquants = []
        for groupe_xml_id in groupes_requis:
            try:
                self.env.ref(groupe_xml_id)
            except:
                groupes_manquants.append(groupe_xml_id.split('.')[-1])
        
        if not groupes_manquants:
            tests.append({
                'name': 'Groupes sécurité',
                'status': 'ok',
                'message': 'Tous les groupes sont présents'
            })
        else:
            tests.append({
                'name': 'Groupes sécurité',
                'status': 'error',
                'message': f'Groupes manquants: {", ".join(groupes_manquants)}'
            })
        
        return {'category': 'Permissions', 'tests': tests}
    
    def _check_integrations(self):
        """Vérification intégrations"""
        tests = []
        
        # Test intégration modules SAMA
        modules_sama = ['mairie_citoyen', 'mairie_fiscalite', 'mairie_ressources_humaines_plus']
        modules_installes = []
        
        for module in modules_sama:
            if module in self.env.registry._init_modules:
                modules_installes.append(module)
        
        tests.append({
            'name': 'Modules SAMA MAIRIE',
            'status': 'ok' if len(modules_installes) >= 2 else 'warning',
            'message': f'{len(modules_installes)}/{len(modules_sama)} modules installés: {", ".join(modules_installes)}'
        })
        
        return {'category': 'Intégrations', 'tests': tests}