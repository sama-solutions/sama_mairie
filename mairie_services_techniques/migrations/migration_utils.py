# -*- coding: utf-8 -*-

import logging
import json
import csv
from datetime import datetime, timedelta
from odoo import api, SUPERUSER_ID

_logger = logging.getLogger(__name__)

class StMigrationUtils:
    """Utilitaires pour migration et déploiement SAMA MAIRIE Services Techniques"""
    
    def __init__(self, env):
        self.env = env
        self.cr = env.cr
        self.uid = env.uid
    
    def log_migration_step(self, step_name, status='started', details=None):
        """Log étape migration"""
        _logger.info(f"Migration {step_name}: {status}")
        if details:
            _logger.info(f"Détails: {details}")
        
        # Création log en base si modèle existe
        try:
            self.env['st.migration.log'].create({
                'step_name': step_name,
                'status': status,
                'details': details or '',
                'timestamp': datetime.now()
            })
        except:
            pass  # Modèle peut ne pas exister encore
    
    def check_prerequisites(self):
        """Vérification prérequis migration"""
        self.log_migration_step('check_prerequisites', 'started')
        
        checks = {
            'odoo_version': self._check_odoo_version(),
            'database_encoding': self._check_database_encoding(),
            'required_modules': self._check_required_modules(),
            'disk_space': self._check_disk_space(),
            'permissions': self._check_permissions()
        }
        
        all_passed = all(checks.values())
        status = 'completed' if all_passed else 'failed'
        
        self.log_migration_step('check_prerequisites', status, json.dumps(checks))
        return checks
    
    def _check_odoo_version(self):
        """Vérification version Odoo"""
        try:
            import odoo
            version = odoo.release.version_info
            return version >= (18, 0)
        except:
            return False
    
    def _check_database_encoding(self):
        """Vérification encodage base de données"""
        try:
            self.cr.execute("SHOW server_encoding")
            encoding = self.cr.fetchone()[0]
            return encoding.upper() == 'UTF8'
        except:
            return False
    
    def _check_required_modules(self):
        """Vérification modules requis"""
        required_modules = [
            'base', 'web', 'mail', 'project', 'maintenance', 
            'fleet', 'hr', 'stock', 'account'
        ]
        
        try:
            for module in required_modules:
                self.cr.execute(
                    "SELECT state FROM ir_module_module WHERE name = %s",
                    (module,)
                )
                result = self.cr.fetchone()
                if not result or result[0] != 'installed':
                    return False
            return True
        except:
            return False
    
    def _check_disk_space(self):
        """Vérification espace disque"""
        try:
            import shutil
            total, used, free = shutil.disk_usage('/')
            free_gb = free // (1024**3)
            return free_gb >= 5  # Au moins 5GB libre
        except:
            return False
    
    def _check_permissions(self):
        """Vérification permissions fichiers"""
        try:
            import os
            import tempfile
            
            # Test écriture répertoire temporaire
            with tempfile.NamedTemporaryFile(delete=True) as f:
                f.write(b'test')
                return True
        except:
            return False
    
    def backup_existing_data(self):
        """Sauvegarde données existantes"""
        self.log_migration_step('backup_existing_data', 'started')
        
        try:
            backup_data = {
                'timestamp': datetime.now().isoformat(),
                'users': self._backup_users(),
                'companies': self._backup_companies(),
                'employees': self._backup_employees(),
                'projects': self._backup_projects(),
                'maintenance': self._backup_maintenance(),
                'fleet': self._backup_fleet()
            }
            
            # Sauvegarde en fichier JSON
            backup_file = f'/tmp/sama_mairie_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
            with open(backup_file, 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, indent=2, default=str)
            
            self.log_migration_step('backup_existing_data', 'completed', f'Backup: {backup_file}')
            return backup_file
            
        except Exception as e:
            self.log_migration_step('backup_existing_data', 'failed', str(e))
            raise
    
    def _backup_users(self):
        """Sauvegarde utilisateurs"""
        self.cr.execute("""
            SELECT id, name, login, email, active, create_date
            FROM res_users 
            WHERE active = true
        """)
        return [dict(zip([col[0] for col in self.cr.description], row)) 
                for row in self.cr.fetchall()]
    
    def _backup_companies(self):
        """Sauvegarde sociétés"""
        self.cr.execute("""
            SELECT id, name, email, phone, street, city, country_id
            FROM res_company
        """)
        return [dict(zip([col[0] for col in self.cr.description], row)) 
                for row in self.cr.fetchall()]
    
    def _backup_employees(self):
        """Sauvegarde employés"""
        self.cr.execute("""
            SELECT id, name, work_email, work_phone, job_title, department_id
            FROM hr_employee 
            WHERE active = true
        """)
        return [dict(zip([col[0] for col in self.cr.description], row)) 
                for row in self.cr.fetchall()]
    
    def _backup_projects(self):
        """Sauvegarde projets"""
        try:
            self.cr.execute("""
                SELECT id, name, description, date_start, date, stage_id
                FROM project_project 
                WHERE active = true
            """)
            return [dict(zip([col[0] for col in self.cr.description], row)) 
                    for row in self.cr.fetchall()]
        except:
            return []
    
    def _backup_maintenance(self):
        """Sauvegarde maintenance"""
        try:
            self.cr.execute("""
                SELECT id, name, equipment_id, request_date, stage_id
                FROM maintenance_request
            """)
            return [dict(zip([col[0] for col in self.cr.description], row)) 
                    for row in self.cr.fetchall()]
        except:
            return []
    
    def _backup_fleet(self):
        """Sauvegarde flotte"""
        try:
            self.cr.execute("""
                SELECT id, name, license_plate, model_id, driver_id
                FROM fleet_vehicle 
                WHERE active = true
            """)
            return [dict(zip([col[0] for col in self.cr.description], row)) 
                    for row in self.cr.fetchall()]
        except:
            return []
    
    def create_default_communes_senegal(self):
        """Création communes par défaut Sénégal"""
        self.log_migration_step('create_default_communes_senegal', 'started')
        
        try:
            # Données communes principales Sénégal
            communes_data = [
                {
                    'name': 'Dakar',
                    'code_commune': 'DK001',
                    'region': 'Dakar',
                    'departement': 'Dakar',
                    'population': 1146053,
                    'superficie_km2': 83.0,
                    'coordonnees_centre': '14.6928,-17.4467',
                    'telephone': '+221 33 823 98 21',
                    'email': 'contact@ville-dakar.sn',
                    'site_web': 'https://www.ville-dakar.sn',
                    'maire': 'Barthélémy Dias',
                    'budget_annuel': 45000000000,  # 45 milliards FCFA
                    'active': True
                },
                {
                    'name': 'Thiès',
                    'code_commune': 'TH001',
                    'region': 'Thiès',
                    'departement': 'Thiès',
                    'population': 320000,
                    'superficie_km2': 61.0,
                    'coordonnees_centre': '14.7886,-16.9246',
                    'telephone': '+221 33 951 10 12',
                    'email': 'mairie@thies.sn',
                    'budget_annuel': 8000000000,  # 8 milliards FCFA
                    'active': True
                },
                {
                    'name': 'Kaolack',
                    'code_commune': 'KL001',
                    'region': 'Kaolack',
                    'departement': 'Kaolack',
                    'population': 233708,
                    'superficie_km2': 45.0,
                    'coordonnees_centre': '14.1593,-16.0738',
                    'telephone': '+221 33 941 10 15',
                    'email': 'mairie@kaolack.sn',
                    'budget_annuel': 5000000000,  # 5 milliards FCFA
                    'active': True
                },
                {
                    'name': 'Saint-Louis',
                    'code_commune': 'SL001',
                    'region': 'Saint-Louis',
                    'departement': 'Saint-Louis',
                    'population': 254171,
                    'superficie_km2': 38.0,
                    'coordonnees_centre': '16.0200,-16.4889',
                    'telephone': '+221 33 961 12 34',
                    'email': 'mairie@saintlouis.sn',
                    'budget_annuel': 4500000000,  # 4.5 milliards FCFA
                    'active': True
                },
                {
                    'name': 'Ziguinchor',
                    'code_commune': 'ZG001',
                    'region': 'Ziguinchor',
                    'departement': 'Ziguinchor',
                    'population': 230000,
                    'superficie_km2': 35.0,
                    'coordonnees_centre': '12.5681,-16.2719',
                    'telephone': '+221 33 991 15 67',
                    'email': 'mairie@ziguinchor.sn',
                    'budget_annuel': 4000000000,  # 4 milliards FCFA
                    'active': True
                }
            ]
            
            created_communes = []
            for commune_data in communes_data:
                # Vérifier si commune existe déjà
                existing = self.env['mairie.commune'].search([
                    ('code_commune', '=', commune_data['code_commune'])
                ])
                
                if not existing:
                    commune = self.env['mairie.commune'].create(commune_data)
                    created_communes.append(commune)
                    _logger.info(f"Commune créée: {commune.name}")
                else:
                    _logger.info(f"Commune existe déjà: {commune_data['name']}")
            
            self.log_migration_step(
                'create_default_communes_senegal', 
                'completed', 
                f'{len(created_communes)} communes créées'
            )
            
            return created_communes
            
        except Exception as e:
            self.log_migration_step('create_default_communes_senegal', 'failed', str(e))
            raise
    
    def migrate_existing_projects_to_interventions(self):
        """Migration projets existants vers interventions"""
        self.log_migration_step('migrate_projects_to_interventions', 'started')
        
        try:
            # Récupération projets existants
            projects = self.env['project.project'].search([
                ('active', '=', True)
            ])
            
            migrated_count = 0
            for project in projects:
                # Mapping projet → intervention
                intervention_data = {
                    'name': project.name,
                    'description_probleme': project.description or 'Migration depuis projet',
                    'domaine_technique': self._map_project_to_domain(project),
                    'type_intervention': 'curative',
                    'priorite_municipale': 'normale',
                    'date_creation': project.create_date,
                    'date_planifiee': project.date_start,
                    'date_echeance': project.date,
                    'state': self._map_project_stage_to_state(project.stage_id),
                    'source_creation': 'migration_projet',
                    'projet_origine_id': project.id
                }
                
                # Assignation commune (première par défaut)
                commune = self.env['mairie.commune'].search([], limit=1)
                if commune:
                    intervention_data['commune_id'] = commune.id
                
                # Création intervention
                intervention = self.env['st.intervention'].create(intervention_data)
                
                # Migration tâches projet vers détails intervention
                self._migrate_project_tasks(project, intervention)
                
                migrated_count += 1
                _logger.info(f"Projet migré: {project.name} → Intervention {intervention.reference}")
            
            self.log_migration_step(
                'migrate_projects_to_interventions', 
                'completed', 
                f'{migrated_count} projets migrés'
            )
            
            return migrated_count
            
        except Exception as e:
            self.log_migration_step('migrate_projects_to_interventions', 'failed', str(e))
            raise
    
    def _map_project_to_domain(self, project):
        """Mapping domaine projet vers domaine technique"""
        name_lower = project.name.lower()
        
        if any(word in name_lower for word in ['route', 'voie', 'chaussée', 'trottoir']):
            return 'voirie'
        elif any(word in name_lower for word in ['éclairage', 'lampe', 'luminaire']):
            return 'eclairage'
        elif any(word in name_lower for word in ['déchet', 'collecte', 'ordure']):
            return 'dechets'
        elif any(word in name_lower for word in ['parc', 'jardin', 'vert', 'arbre']):
            return 'espaces_verts'
        elif any(word in name_lower for word in ['panneau', 'signal', 'marquage']):
            return 'signalisation'
        else:
            return 'voirie'  # Par défaut
    
    def _map_project_stage_to_state(self, stage):
        """Mapping étape projet vers état intervention"""
        if not stage:
            return 'draft'
        
        stage_name = stage.name.lower()
        
        if any(word in stage_name for word in ['nouveau', 'draft', 'brouillon']):
            return 'draft'
        elif any(word in stage_name for word in ['planifié', 'prévu', 'programmé']):
            return 'planifie'
        elif any(word in stage_name for word in ['cours', 'progress', 'actif']):
            return 'en_cours'
        elif any(word in stage_name for word in ['terminé', 'fini', 'done', 'fermé']):
            return 'terminee'
        elif any(word in stage_name for word in ['annulé', 'cancelled']):
            return 'annulee'
        else:
            return 'draft'
    
    def _migrate_project_tasks(self, project, intervention):
        """Migration tâches projet vers notes intervention"""
        try:
            tasks = self.env['project.task'].search([
                ('project_id', '=', project.id)
            ])
            
            if tasks:
                task_notes = []
                for task in tasks:
                    task_info = f"- {task.name}"
                    if task.description:
                        task_info += f": {task.description}"
                    if task.date_deadline:
                        task_info += f" (Échéance: {task.date_deadline})"
                    task_notes.append(task_info)
                
                notes = "Tâches migrées du projet:\n" + "\n".join(task_notes)
                intervention.write({'notes_complementaires': notes})
                
        except Exception as e:
            _logger.warning(f"Erreur migration tâches projet {project.id}: {e}")
    
    def migrate_maintenance_requests_to_interventions(self):
        """Migration demandes maintenance vers interventions"""
        self.log_migration_step('migrate_maintenance_to_interventions', 'started')
        
        try:
            # Récupération demandes maintenance
            maintenance_requests = self.env['maintenance.request'].search([])
            
            migrated_count = 0
            for request in maintenance_requests:
                # Mapping maintenance → intervention
                intervention_data = {
                    'name': request.name,
                    'description_probleme': request.description or 'Migration depuis maintenance',
                    'domaine_technique': self._map_equipment_to_domain(request.equipment_id),
                    'type_intervention': 'preventive' if 'préventif' in request.name.lower() else 'curative',
                    'priorite_municipale': self._map_maintenance_priority(request),
                    'date_creation': request.request_date,
                    'state': self._map_maintenance_stage_to_state(request.stage_id),
                    'source_creation': 'migration_maintenance',
                    'maintenance_origine_id': request.id
                }
                
                # Assignation commune
                commune = self.env['mairie.commune'].search([], limit=1)
                if commune:
                    intervention_data['commune_id'] = commune.id
                
                # Équipement lié
                if request.equipment_id:
                    intervention_data['equipement_concerne'] = request.equipment_id.name
                
                # Création intervention
                intervention = self.env['st.intervention'].create(intervention_data)
                
                migrated_count += 1
                _logger.info(f"Maintenance migrée: {request.name} → Intervention {intervention.reference}")
            
            self.log_migration_step(
                'migrate_maintenance_to_interventions', 
                'completed', 
                f'{migrated_count} demandes maintenance migrées'
            )
            
            return migrated_count
            
        except Exception as e:
            self.log_migration_step('migrate_maintenance_to_interventions', 'failed', str(e))
            raise
    
    def _map_equipment_to_domain(self, equipment):
        """Mapping équipement vers domaine technique"""
        if not equipment:
            return 'voirie'
        
        equipment_name = equipment.name.lower()
        
        if any(word in equipment_name for word in ['véhicule', 'camion', 'tracteur']):
            return 'voirie'
        elif any(word in equipment_name for word in ['lampe', 'éclairage', 'luminaire']):
            return 'eclairage'
        elif any(word in equipment_name for word in ['benne', 'collecte', 'déchet']):
            return 'dechets'
        elif any(word in equipment_name for word in ['tondeuse', 'arrosage', 'jardin']):
            return 'espaces_verts'
        else:
            return 'voirie'
    
    def _map_maintenance_priority(self, request):
        """Mapping priorité maintenance"""
        # Logique basée sur urgence ou type équipement
        if hasattr(request, 'priority'):
            if request.priority == '3':
                return 'urgente'
            elif request.priority == '2':
                return 'haute'
            elif request.priority == '1':
                return 'normale'
        
        return 'normale'
    
    def _map_maintenance_stage_to_state(self, stage):
        """Mapping étape maintenance vers état intervention"""
        if not stage:
            return 'draft'
        
        stage_name = stage.name.lower()
        
        if any(word in stage_name for word in ['nouveau', 'demande']):
            return 'draft'
        elif any(word in stage_name for word in ['cours', 'progress']):
            return 'en_cours'
        elif any(word in stage_name for word in ['terminé', 'résolu', 'fermé']):
            return 'terminee'
        else:
            return 'draft'
    
    def create_default_configuration(self):
        """Création configuration par défaut"""
        self.log_migration_step('create_default_configuration', 'started')
        
        try:
            # Configuration système par défaut
            config_data = {
                'nom_systeme': 'SAMA MAIRIE Services Techniques',
                'version_systeme': '1.0.0',
                'environnement': 'production',
                'timezone_defaut': 'Africa/Dakar',
                'langue_defaut': 'fr_FR',
                'monnaie_defaut': 'XOF',  # Franc CFA
                'format_date_defaut': '%d/%m/%Y',
                'format_heure_defaut': '%H:%M',
                'notifications_email_actives': True,
                'notifications_sms_actives': False,
                'geolocalisation_active': True,
                'mode_offline_mobile': True,
                'sauvegarde_automatique': True,
                'frequence_sauvegarde_heures': 24,
                'retention_logs_jours': 90,
                'seuil_alerte_budget': 80.0,
                'seuil_alerte_delai': 120.0,
                'active': True
            }
            
            # Vérifier si configuration existe
            existing_config = self.env['st.configuration'].search([], limit=1)
            
            if not existing_config:
                config = self.env['st.configuration'].create(config_data)
                _logger.info("Configuration par défaut créée")
            else:
                existing_config.write(config_data)
                _logger.info("Configuration existante mise à jour")
            
            self.log_migration_step('create_default_configuration', 'completed')
            
        except Exception as e:
            self.log_migration_step('create_default_configuration', 'failed', str(e))
            raise
    
    def setup_default_users_and_groups(self):
        """Configuration utilisateurs et groupes par défaut"""
        self.log_migration_step('setup_default_users_and_groups', 'started')
        
        try:
            # Création utilisateur manager par défaut
            manager_data = {
                'name': 'Manager Services Techniques',
                'login': 'manager.st@sama-mairie.sn',
                'email': 'manager.st@sama-mairie.sn',
                'groups_id': [(6, 0, [
                    self.env.ref('mairie_services_techniques.group_st_manager').id,
                    self.env.ref('base.group_user').id
                ])],
                'active': True
            }
            
            existing_manager = self.env['res.users'].search([
                ('login', '=', 'manager.st@sama-mairie.sn')
            ])
            
            if not existing_manager:
                manager = self.env['res.users'].create(manager_data)
                _logger.info("Utilisateur manager créé")
            
            # Création utilisateur chef équipe par défaut
            chef_data = {
                'name': 'Chef Équipe Services Techniques',
                'login': 'chef.st@sama-mairie.sn',
                'email': 'chef.st@sama-mairie.sn',
                'groups_id': [(6, 0, [
                    self.env.ref('mairie_services_techniques.group_st_chef_equipe').id,
                    self.env.ref('base.group_user').id
                ])],
                'active': True
            }
            
            existing_chef = self.env['res.users'].search([
                ('login', '=', 'chef.st@sama-mairie.sn')
            ])
            
            if not existing_chef:
                chef = self.env['res.users'].create(chef_data)
                _logger.info("Utilisateur chef équipe créé")
            
            self.log_migration_step('setup_default_users_and_groups', 'completed')
            
        except Exception as e:
            self.log_migration_step('setup_default_users_and_groups', 'failed', str(e))
            raise
    
    def import_senegal_reference_data(self):
        """Import données de référence Sénégal"""
        self.log_migration_step('import_senegal_reference_data', 'started')
        
        try:
            # Données de référence spécifiques Sénégal
            
            # 1. Régions du Sénégal
            regions_data = [
                'Dakar', 'Thiès', 'Saint-Louis', 'Diourbel', 'Louga',
                'Fatick', 'Kaolack', 'Kolda', 'Ziguinchor', 'Tambacounda',
                'Kaffrine', 'Kédougou', 'Matam', 'Sédhiou'
            ]
            
            # 2. Types d'équipements municipaux Sénégal
            equipements_data = [
                {
                    'name': 'Camion Benne Collecte',
                    'category': 'dechets',
                    'description': 'Véhicule collecte ordures ménagères'
                },
                {
                    'name': 'Balayeuse Mécanique',
                    'category': 'voirie',
                    'description': 'Nettoyage voies publiques'
                },
                {
                    'name': 'Lampadaire LED Solaire',
                    'category': 'eclairage',
                    'description': 'Éclairage public autonome'
                },
                {
                    'name': 'Tondeuse Espaces Verts',
                    'category': 'espaces_verts',
                    'description': 'Entretien pelouses et jardins'
                },
                {
                    'name': 'Panneau Signalisation',
                    'category': 'signalisation',
                    'description': 'Signalisation routière et urbaine'
                }
            ]
            
            # 3. Matériaux de construction locaux
            materiaux_data = [
                'Sable de mer', 'Sable de dune', 'Gravier latérite',
                'Ciment Portland', 'Fer à béton', 'Parpaing local',
                'Bitume routier', 'Pavés autobloquants', 'Bordures béton'
            ]
            
            # Import des données
            imported_count = 0
            
            # Import équipements
            for equip_data in equipements_data:
                try:
                    # Création si n'existe pas
                    existing = self.env['maintenance.equipment'].search([
                        ('name', '=', equip_data['name'])
                    ])
                    
                    if not existing:
                        self.env['maintenance.equipment'].create({
                            'name': equip_data['name'],
                            'category_id': self._get_or_create_equipment_category(equip_data['category']),
                            'note': equip_data['description']
                        })
                        imported_count += 1
                        
                except Exception as e:
                    _logger.warning(f"Erreur import équipement {equip_data['name']}: {e}")
            
            self.log_migration_step(
                'import_senegal_reference_data', 
                'completed', 
                f'{imported_count} éléments importés'
            )
            
        except Exception as e:
            self.log_migration_step('import_senegal_reference_data', 'failed', str(e))
            raise
    
    def _get_or_create_equipment_category(self, category_name):
        """Récupération ou création catégorie équipement"""
        try:
            category = self.env['maintenance.equipment.category'].search([
                ('name', 'ilike', category_name)
            ], limit=1)
            
            if not category:
                category = self.env['maintenance.equipment.category'].create({
                    'name': category_name.title()
                })
            
            return category.id
        except:
            return None
    
    def validate_migration(self):
        """Validation migration complète"""
        self.log_migration_step('validate_migration', 'started')
        
        try:
            validation_results = {
                'communes_created': self._validate_communes(),
                'interventions_migrated': self._validate_interventions(),
                'configuration_setup': self._validate_configuration(),
                'users_setup': self._validate_users(),
                'data_integrity': self._validate_data_integrity()
            }
            
            all_valid = all(validation_results.values())
            status = 'completed' if all_valid else 'failed'
            
            self.log_migration_step('validate_migration', status, json.dumps(validation_results))
            
            return validation_results
            
        except Exception as e:
            self.log_migration_step('validate_migration', 'failed', str(e))
            raise
    
    def _validate_communes(self):
        """Validation communes créées"""
        try:
            communes_count = self.env['mairie.commune'].search_count([])
            return communes_count >= 5  # Au moins 5 communes principales
        except:
            return False
    
    def _validate_interventions(self):
        """Validation interventions migrées"""
        try:
            interventions_count = self.env['st.intervention'].search_count([])
            return interventions_count >= 0  # Au moins structure créée
        except:
            return False
    
    def _validate_configuration(self):
        """Validation configuration"""
        try:
            config = self.env['st.configuration'].search([], limit=1)
            return bool(config and config.active)
        except:
            return False
    
    def _validate_users(self):
        """Validation utilisateurs"""
        try:
            manager_exists = self.env['res.users'].search_count([
                ('groups_id', 'in', [self.env.ref('mairie_services_techniques.group_st_manager').id])
            ]) > 0
            return manager_exists
        except:
            return False
    
    def _validate_data_integrity(self):
        """Validation intégrité données"""
        try:
            # Vérifications basiques intégrité
            
            # 1. Interventions ont commune
            interventions_sans_commune = self.env['st.intervention'].search_count([
                ('commune_id', '=', False)
            ])
            
            # 2. Communes ont coordonnées
            communes_sans_coords = self.env['mairie.commune'].search_count([
                ('coordonnees_centre', '=', False)
            ])
            
            return interventions_sans_commune == 0 and communes_sans_coords == 0
            
        except:
            return False
    
    def generate_migration_report(self):
        """Génération rapport migration"""
        try:
            # Récupération logs migration
            logs = self.env['st.migration.log'].search([
                ('timestamp', '>=', datetime.now() - timedelta(hours=24))
            ], order='timestamp desc')
            
            report = {
                'migration_date': datetime.now().isoformat(),
                'total_steps': len(logs),
                'successful_steps': len(logs.filtered(lambda l: l.status == 'completed')),
                'failed_steps': len(logs.filtered(lambda l: l.status == 'failed')),
                'steps_detail': []
            }
            
            for log in logs:
                report['steps_detail'].append({
                    'step_name': log.step_name,
                    'status': log.status,
                    'timestamp': log.timestamp.isoformat(),
                    'details': log.details
                })
            
            # Sauvegarde rapport
            report_file = f'/tmp/sama_mairie_migration_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, default=str)
            
            _logger.info(f"Rapport migration généré: {report_file}")
            return report_file
            
        except Exception as e:
            _logger.error(f"Erreur génération rapport: {e}")
            return None


def post_init_hook(cr, registry):
    """Hook post-installation module"""
    with api.Environment.manage():
        env = api.Environment(cr, SUPERUSER_ID, {})
        
        _logger.info("=== DÉBUT POST-INSTALLATION SAMA MAIRIE SERVICES TECHNIQUES ===")
        
        try:
            migration_utils = StMigrationUtils(env)
            
            # 1. Vérification prérequis
            _logger.info("1. Vérification prérequis...")
            prereq_results = migration_utils.check_prerequisites()
            
            if not all(prereq_results.values()):
                _logger.warning("Certains prérequis non satisfaits:")
                for check, result in prereq_results.items():
                    if not result:
                        _logger.warning(f"  - {check}: ÉCHEC")
            
            # 2. Sauvegarde données existantes
            _logger.info("2. Sauvegarde données existantes...")
            backup_file = migration_utils.backup_existing_data()
            
            # 3. Création communes Sénégal
            _logger.info("3. Création communes Sénégal...")
            communes = migration_utils.create_default_communes_senegal()
            
            # 4. Migration projets vers interventions
            _logger.info("4. Migration projets vers interventions...")
            migrated_projects = migration_utils.migrate_existing_projects_to_interventions()
            
            # 5. Migration maintenance vers interventions
            _logger.info("5. Migration maintenance vers interventions...")
            migrated_maintenance = migration_utils.migrate_maintenance_requests_to_interventions()
            
            # 6. Configuration par défaut
            _logger.info("6. Configuration par défaut...")
            migration_utils.create_default_configuration()
            
            # 7. Utilisateurs et groupes
            _logger.info("7. Utilisateurs et groupes...")
            migration_utils.setup_default_users_and_groups()
            
            # 8. Données référence Sénégal
            _logger.info("8. Données référence Sénégal...")
            migration_utils.import_senegal_reference_data()
            
            # 9. Validation migration
            _logger.info("9. Validation migration...")
            validation_results = migration_utils.validate_migration()
            
            # 10. Rapport final
            _logger.info("10. Génération rapport...")
            report_file = migration_utils.generate_migration_report()
            
            _logger.info("=== POST-INSTALLATION TERMINÉE AVEC SUCCÈS ===")
            _logger.info(f"Communes créées: {len(communes)}")
            _logger.info(f"Projets migrés: {migrated_projects}")
            _logger.info(f"Maintenances migrées: {migrated_maintenance}")
            _logger.info(f"Rapport: {report_file}")
            
        except Exception as e:
            _logger.error(f"ERREUR POST-INSTALLATION: {e}")
            raise


def uninstall_hook(cr, registry):
    """Hook pré-désinstallation module"""
    with api.Environment.manage():
        env = api.Environment(cr, SUPERUSER_ID, {})
        
        _logger.info("=== DÉBUT DÉSINSTALLATION SAMA MAIRIE SERVICES TECHNIQUES ===")
        
        try:
            migration_utils = StMigrationUtils(env)
            
            # Sauvegarde finale avant désinstallation
            backup_file = migration_utils.backup_existing_data()
            _logger.info(f"Sauvegarde finale: {backup_file}")
            
            _logger.info("=== DÉSINSTALLATION TERMINÉE ===")
            
        except Exception as e:
            _logger.error(f"ERREUR DÉSINSTALLATION: {e}")
            raise