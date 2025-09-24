/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, xml, useState } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

class MainMenuAction extends Component {
    static template = xml`
        <div class="mairie-dashboard-container">
            <!-- En-tête principal -->
            <div class="dashboard-header">
                <h1><i class="fa fa-city"/> Mairie Citoyen</h1>
                <div class="dashboard-subtitle">Gestion Municipale Moderne</div>
            </div>
            
            <!-- Navigation Breadcrumb -->
            <div t-if="state.currentView !== 'main'" class="dashboard-breadcrumb">
                <button t-on-click="() => this.goToMain()" class="btn-back">
                    <i class="fa fa-arrow-left"/> Retour au Menu
                </button>
                <span class="breadcrumb-separator">/</span>
                <span class="breadcrumb-current" t-esc="state.currentTitle"/>
            </div>
            
            <!-- NIVEAU 1 - Vue Principale -->
            <div t-if="state.currentView === 'main'" class="dashboard-grid-level1">
                
                <!-- Compétences Municipales -->
                <div class="dashboard-card-level1 municipal">
                    <a t-on-click="() => this.showSubmenu('competences-municipales')" class="card-link card-link-level1">
                        <i class="fa fa-building fa-3x"/>
                        <span>Compétences<br/>Municipales</span>
                        <div class="card-badge">4 domaines</div>
                    </a>
                </div>

                <!-- Compétences Transférées -->
                <div class="dashboard-card-level1 transferred">
                    <a t-on-click="() => this.showSubmenu('competences-transferees')" class="card-link card-link-level1">
                        <i class="fa fa-exchange-alt fa-3x"/>
                        <span>Compétences<br/>Transférées</span>
                        <div class="card-badge">9 domaines</div>
                    </a>
                </div>

            </div>
            
            <!-- NIVEAU 2 - Compétences Municipales -->
            <div t-if="state.currentView === 'competences-municipales'" class="dashboard-grid-level2">
                
                <!-- État Civil & Population -->
                <div class="dashboard-card-level2 etat-civil">
                    <a t-on-click="() => this.showSubmenu('etat-civil')" class="card-link card-link-level2">
                        <i class="fa fa-id-card fa-2x"/>
                        <span>État Civil &amp;<br/>Population</span>
                    </a>
                    <a t-on-click="() => this.openAction('mairie_etat_civil.action_etat_civil')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- Police & Sécurité -->
                <div class="dashboard-card-level2 police-securite">
                    <a t-on-click="() => this.showSubmenu('police-securite')" class="card-link card-link-level2">
                        <i class="fa fa-shield-alt fa-2x"/>
                        <span>Police &amp;<br/>Sécurité</span>
                    </a>
                    <a t-on-click="() => this.openAction('mairie_police.action_police')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- Services aux Citoyens -->
                <div class="dashboard-card-level2 services-citoyens">
                    <a t-on-click="() => this.showSubmenu('services-citoyens')" class="card-link card-link-level2">
                        <i class="fa fa-users fa-2x"/>
                        <span>Services aux<br/>Citoyens</span>
                    </a>
                    <a t-on-click="() => this.openAction('mairie_services_citoyens.action_services')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- Gestion Interne -->
                <div class="dashboard-card-level2 gestion-interne">
                    <a t-on-click="() => this.showSubmenu('gestion-interne')" class="card-link card-link-level2">
                        <i class="fa fa-cogs fa-2x"/>
                        <span>Gestion<br/>Interne</span>
                    </a>
                    <a t-on-click="() => this.openAction('mairie_gestion_interne.action_gestion')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

            </div>
            
            <!-- NIVEAU 2 - Compétences Transférées (9 domaines) -->
            <div t-if="state.currentView === 'competences-transferees'" class="dashboard-grid-level2">
                
                <!-- 1. Urbanisme -->
                <div class="dashboard-card-level2 urbanisme">
                    <a t-on-click="() => this.showSubmenu('urbanisme')" class="card-link card-link-level2">
                        <i class="fa fa-city fa-2x"/>
                        <span>Urbanisme</span>
                    </a>
                    <a t-on-click="() => this.openAction('mairie_urbanisme.action_urbanisme')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- 2. Environnement -->
                <div class="dashboard-card-level2 environnement">
                    <a t-on-click="() => this.showSubmenu('environnement')" class="card-link card-link-level2">
                        <i class="fa fa-leaf fa-2x"/>
                        <span>Environnement</span>
                    </a>
                    <a t-on-click="() => this.openAction('mairie_environnement.action_environnement')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- 3. Santé & Social -->
                <div class="dashboard-card-level2 sante-social">
                    <a t-on-click="() => this.showSubmenu('sante-social')" class="card-link card-link-level2">
                        <i class="fa fa-heartbeat fa-2x"/>
                        <span>Santé &amp;<br/>Social</span>
                    </a>
                    <a t-on-click="() => this.openAction('mairie_sante_social.action_sante')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- 4. Éducation & Culture -->
                <div class="dashboard-card-level2 education-culture">
                    <a t-on-click="() => this.showSubmenu('education-culture')" class="card-link card-link-level2">
                        <i class="fa fa-graduation-cap fa-2x"/>
                        <span>Éducation &amp;<br/>Culture</span>
                    </a>
                    <a t-on-click="() => this.openAction('mairie_education_culture.action_education')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- 5. Développement Économique -->
                <div class="dashboard-card-level2 dev-economique">
                    <a t-on-click="() => this.showSubmenu('dev-economique')" class="card-link card-link-level2">
                        <i class="fa fa-chart-line fa-2x"/>
                        <span>Développement<br/>Économique</span>
                    </a>
                    <a t-on-click="() => this.openAction('mairie_dev_eco.action_dev_eco')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- 6. Domaines & Forêts -->
                <div class="dashboard-card-level2 domaines-forets">
                    <a t-on-click="() => this.showSubmenu('domaines-forets')" class="card-link card-link-level2">
                        <i class="fa fa-tree fa-2x"/>
                        <span>Domaines &amp;<br/>Forêts</span>
                    </a>
                    <a t-on-click="() => this.openAction('mairie_domaine_forets.action_domaines')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- 7. Protection Civile -->
                <div class="dashboard-card-level2 protection-civile">
                    <a t-on-click="() => this.showSubmenu('protection-civile')" class="card-link card-link-level2">
                        <i class="fa fa-life-ring fa-2x"/>
                        <span>Protection<br/>Civile</span>
                    </a>
                    <a t-on-click="() => this.openAction('mairie_protection_civile.action_protection')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- 8. Assainissement -->
                <div class="dashboard-card-level2 assainissement">
                    <a t-on-click="() => this.showSubmenu('assainissement')" class="card-link card-link-level2">
                        <i class="fa fa-tint fa-2x"/>
                        <span>Assainissement</span>
                    </a>
                    <a t-on-click="() => this.openAction('mairie_assainissement.action_assainissement')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- 9. Équipements -->
                <div class="dashboard-card-level2 equipements">
                    <a t-on-click="() => this.showSubmenu('equipements')" class="card-link card-link-level2">
                        <i class="fa fa-tools fa-2x"/>
                        <span>Équipements</span>
                    </a>
                    <a t-on-click="() => this.openAction('mairie_equipements.action_equipements')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

            </div>
            
            <!-- NIVEAU 3 - Actions spécifiques -->
            <div t-if="this.isLevel3View(state.currentView)" class="dashboard-grid-level3">
                <div t-foreach="this.getLevel3Data(state.currentView)" t-as="item" t-key="item.title" 
                     class="dashboard-card-level3" t-att-class="item.category" 
                     t-on-click="() => this.openAction(item.action)">
                    <div class="card-link card-link-level3">
                        <i t-att-class="item.icon"/>
                        <span t-esc="item.title"/>
                    </div>
                </div>
            </div>
            
        </div>
    `;

    setup() {
        this.action = useService("action");
        this.notification = useService("notification");
        this.state = useState({
            currentView: 'main',
            currentTitle: ''
        });
    }

    showSubmenu(submenuType) {
        this.state.currentView = submenuType;
        this.state.currentTitle = this.getSubmenuTitle(submenuType);
    }

    goToMain() {
        this.state.currentView = 'main';
        this.state.currentTitle = '';
    }

    isLevel3View(viewType) {
        const level3Views = [
            'etat-civil', 'police-securite', 'services-citoyens', 'gestion-interne',
            'urbanisme', 'environnement', 'sante-social', 'education-culture', 
            'dev-economique', 'domaines-forets', 'protection-civile', 
            'assainissement', 'equipements'
        ];
        return level3Views.includes(viewType);
    }

    getSubmenuTitle(submenuType) {
        const titles = {
            'competences-municipales': 'Compétences Municipales',
            'competences-transferees': 'Compétences Transférées',
            'etat-civil': 'État Civil & Population',
            'police-securite': 'Police & Sécurité',
            'services-citoyens': 'Services aux Citoyens',
            'gestion-interne': 'Gestion Interne',
            'urbanisme': 'Urbanisme',
            'environnement': 'Environnement',
            'sante-social': 'Santé & Social',
            'education-culture': 'Éducation & Culture',
            'dev-economique': 'Développement Économique',
            'domaines-forets': 'Domaines & Forêts',
            'protection-civile': 'Protection Civile',
            'assainissement': 'Assainissement',
            'equipements': 'Équipements'
        };
        return titles[submenuType] || submenuType;
    }

    getLevel3Data(submenuType) {
        const level3Data = {
            'etat-civil': [
                { title: 'Naissances', icon: 'fa fa-baby', action: 'mairie_etat_civil.action_naissances', category: 'etat-civil' },
                { title: 'Mariages', icon: 'fa fa-ring', action: 'mairie_etat_civil.action_mariages', category: 'etat-civil' },
                { title: 'Décès', icon: 'fa fa-cross', action: 'mairie_etat_civil.action_deces', category: 'etat-civil' },
                { title: 'Certificats', icon: 'fa fa-certificate', action: 'mairie_etat_civil.action_certificats', category: 'etat-civil' },
                { title: 'Légalisations', icon: 'fa fa-stamp', action: 'mairie_etat_civil.action_legalisations', category: 'etat-civil' },
                { title: 'Registres', icon: 'fa fa-book', action: 'mairie_etat_civil.action_registres', category: 'etat-civil' }
            ],
            'police-securite': [
                { title: 'Contraventions', icon: 'fa fa-ticket-alt', action: 'mairie_police.action_contraventions', category: 'police-securite' },
                { title: 'Plaintes', icon: 'fa fa-file-alt', action: 'mairie_police_plainte.action_plaintes', category: 'police-securite' },
                { title: 'Patrouilles', icon: 'fa fa-route', action: 'mairie_police.action_patrouilles', category: 'police-securite' },
                { title: 'Incidents', icon: 'fa fa-exclamation-triangle', action: 'mairie_police.action_incidents', category: 'police-securite' },
                { title: 'Rapports', icon: 'fa fa-clipboard-list', action: 'mairie_police.action_rapports', category: 'police-securite' },
                { title: 'Équipements', icon: 'fa fa-shield-alt', action: 'mairie_police.action_equipements', category: 'police-securite' }
            ],
            'services-citoyens': [
                { title: 'Demandes Citoyens', icon: 'fa fa-hand-paper', action: 'mairie_services_citoyens.action_demandes', category: 'services-citoyens' },
                { title: 'Réclamations', icon: 'fa fa-comment-dots', action: 'mairie_services_citoyens.action_reclamations', category: 'services-citoyens' },
                { title: 'Autorisations', icon: 'fa fa-check-circle', action: 'mairie_services_citoyens.action_autorisations', category: 'services-citoyens' },
                { title: 'Contrats', icon: 'fa fa-file-contract', action: 'mairie_contrats.action_contrats', category: 'services-citoyens' },
                { title: 'Suivi Dossiers', icon: 'fa fa-tasks', action: 'mairie_services_citoyens.action_suivi', category: 'services-citoyens' },
                { title: 'Statistiques', icon: 'fa fa-chart-bar', action: 'mairie_services_citoyens.action_stats', category: 'services-citoyens' }
            ],
            'gestion-interne': [
                { title: 'Personnel', icon: 'fa fa-users', action: 'mairie_gestion_interne.action_personnel', category: 'gestion-interne' },
                { title: 'Budget', icon: 'fa fa-calculator', action: 'mairie_fiscalite.action_budget', category: 'gestion-interne' },
                { title: 'Comptabilité', icon: 'fa fa-coins', action: 'mairie_fiscalite.action_comptabilite', category: 'gestion-interne' },
                { title: 'Marchés Publics', icon: 'fa fa-handshake', action: 'mairie_gestion_interne.action_marches', category: 'gestion-interne' },
                { title: 'Patrimoine', icon: 'fa fa-building', action: 'mairie_gestion_interne.action_patrimoine', category: 'gestion-interne' },
                { title: 'Archives', icon: 'fa fa-archive', action: 'mairie_gestion_interne.action_archives', category: 'gestion-interne' }
            ],
            'urbanisme': [
                { title: 'Permis de Construire', icon: 'fa fa-hammer', action: 'mairie_urbanisme.action_permis_construire', category: 'urbanisme' },
                { title: 'Autorisations Travaux', icon: 'fa fa-tools', action: 'mairie_urbanisme.action_autorisations', category: 'urbanisme' },
                { title: 'Lotissements', icon: 'fa fa-map', action: 'mairie_urbanisme.action_lotissements', category: 'urbanisme' },
                { title: 'Voirie', icon: 'fa fa-road', action: 'mairie_urbanisme.action_voirie', category: 'urbanisme' },
                { title: 'Éclairage Public', icon: 'fa fa-lightbulb', action: 'mairie_urbanisme.action_eclairage', category: 'urbanisme' },
                { title: 'Espaces Verts', icon: 'fa fa-tree', action: 'mairie_urbanisme.action_espaces_verts', category: 'urbanisme' }
            ],
            'environnement': [
                { title: 'Gestion Déchets', icon: 'fa fa-trash', action: 'mairie_environnement.action_dechets', category: 'environnement' },
                { title: 'Pollution', icon: 'fa fa-smog', action: 'mairie_environnement.action_pollution', category: 'environnement' },
                { title: 'Espaces Protégés', icon: 'fa fa-leaf', action: 'mairie_environnement.action_espaces_proteges', category: 'environnement' },
                { title: 'Études Impact', icon: 'fa fa-search', action: 'mairie_environnement.action_etudes_impact', category: 'environnement' },
                { title: 'Sensibilisation', icon: 'fa fa-bullhorn', action: 'mairie_environnement.action_sensibilisation', category: 'environnement' },
                { title: 'Contrôles', icon: 'fa fa-clipboard-check', action: 'mairie_environnement.action_controles', category: 'environnement' }
            ],
            'sante-social': [
                { title: 'Centres de Santé', icon: 'fa fa-hospital', action: 'mairie_sante_social.action_centres_sante', category: 'sante-social' },
                { title: 'Aide Sociale', icon: 'fa fa-hands-helping', action: 'mairie_sante_social.action_aide_sociale', category: 'sante-social' },
                { title: 'Personnes Âgées', icon: 'fa fa-user-friends', action: 'mairie_sante_social.action_personnes_agees', category: 'sante-social' },
                { title: 'Handicap', icon: 'fa fa-wheelchair', action: 'mairie_sante_social.action_handicap', category: 'sante-social' },
                { title: 'Prévention', icon: 'fa fa-shield-alt', action: 'mairie_sante_social.action_prevention', category: 'sante-social' },
                { title: 'Urgences Sociales', icon: 'fa fa-ambulance', action: 'mairie_sante_social.action_urgences', category: 'sante-social' }
            ],
            'education-culture': [
                { title: 'Écoles Primaires', icon: 'fa fa-school', action: 'mairie_education_culture.action_ecoles', category: 'education-culture' },
                { title: 'Bibliothèques', icon: 'fa fa-book-open', action: 'mairie_education_culture.action_bibliotheques', category: 'education-culture' },
                { title: 'Centres Culturels', icon: 'fa fa-theater-masks', action: 'mairie_education_culture.action_centres_culturels', category: 'education-culture' },
                { title: 'Événements', icon: 'fa fa-calendar-alt', action: 'mairie_education_culture.action_evenements', category: 'education-culture' },
                { title: 'Sports', icon: 'fa fa-futbol', action: 'mairie_education_culture.action_sports', category: 'education-culture' },
                { title: 'Patrimoine', icon: 'fa fa-monument', action: 'mairie_education_culture.action_patrimoine', category: 'education-culture' }
            ],
            'dev-economique': [
                { title: 'Entreprises', icon: 'fa fa-industry', action: 'mairie_dev_eco.action_entreprises', category: 'dev-economique' },
                { title: 'Commerce', icon: 'fa fa-store', action: 'mairie_dev_eco.action_commerce', category: 'dev-economique' },
                { title: 'Marchés', icon: 'fa fa-shopping-basket', action: 'mairie_dev_eco.action_marches', category: 'dev-economique' },
                { title: 'Tourisme', icon: 'fa fa-camera', action: 'mairie_dev_eco.action_tourisme', category: 'dev-economique' },
                { title: 'Emploi', icon: 'fa fa-briefcase', action: 'mairie_dev_eco.action_emploi', category: 'dev-economique' },
                { title: 'Investissements', icon: 'fa fa-chart-line', action: 'mairie_dev_eco.action_investissements', category: 'dev-economique' }
            ],
            'domaines-forets': [
                { title: 'Gestion Forestière', icon: 'fa fa-tree', action: 'mairie_domaine_forets.action_gestion_forestiere', category: 'domaines-forets' },
                { title: 'Coupes de Bois', icon: 'fa fa-cut', action: 'mairie_domaine_forets.action_coupes_bois', category: 'domaines-forets' },
                { title: 'Reboisement', icon: 'fa fa-seedling', action: 'mairie_domaine_forets.action_reboisement', category: 'domaines-forets' },
                { title: 'Chasse', icon: 'fa fa-crosshairs', action: 'mairie_domaine_forets.action_chasse', category: 'domaines-forets' },
                { title: 'Pêche', icon: 'fa fa-fish', action: 'mairie_domaine_forets.action_peche', category: 'domaines-forets' },
                { title: 'Surveillance', icon: 'fa fa-binoculars', action: 'mairie_domaine_forets.action_surveillance', category: 'domaines-forets' }
            ],
            'protection-civile': [
                { title: 'Pompiers', icon: 'fa fa-fire-extinguisher', action: 'mairie_protection_civile.action_pompiers', category: 'protection-civile' },
                { title: 'Secours', icon: 'fa fa-ambulance', action: 'mairie_protection_civile.action_secours', category: 'protection-civile' },
                { title: 'Prévention Risques', icon: 'fa fa-exclamation-triangle', action: 'mairie_protection_civile.action_prevention', category: 'protection-civile' },
                { title: 'Plans Urgence', icon: 'fa fa-clipboard-list', action: 'mairie_protection_civile.action_plans_urgence', category: 'protection-civile' },
                { title: 'Catastrophes', icon: 'fa fa-bolt', action: 'mairie_protection_civile.action_catastrophes', category: 'protection-civile' },
                { title: 'Formation', icon: 'fa fa-graduation-cap', action: 'mairie_protection_civile.action_formation', category: 'protection-civile' }
            ],
            'assainissement': [
                { title: 'Égouts', icon: 'fa fa-water', action: 'mairie_assainissement.action_egouts', category: 'assainissement' },
                { title: 'Stations Épuration', icon: 'fa fa-cog', action: 'mairie_assainissement.action_stations', category: 'assainissement' },
                { title: 'Réseaux', icon: 'fa fa-project-diagram', action: 'mairie_assainissement.action_reseaux', category: 'assainissement' },
                { title: 'Contrôles Qualité', icon: 'fa fa-vial', action: 'mairie_assainissement.action_controles', category: 'assainissement' },
                { title: 'Maintenance', icon: 'fa fa-wrench', action: 'mairie_assainissement.action_maintenance', category: 'assainissement' },
                { title: 'Raccordements', icon: 'fa fa-plug', action: 'mairie_assainissement.action_raccordements', category: 'assainissement' }
            ],
            'equipements': [
                { title: 'Bâtiments Publics', icon: 'fa fa-building', action: 'mairie_equipements.action_batiments', category: 'equipements' },
                { title: 'Véhicules', icon: 'fa fa-car', action: 'mairie_equipements.action_vehicules', category: 'equipements' },
                { title: 'Matériel', icon: 'fa fa-tools', action: 'mairie_equipements.action_materiel', category: 'equipements' },
                { title: 'Maintenance', icon: 'fa fa-wrench', action: 'mairie_equipements.action_maintenance', category: 'equipements' },
                { title: 'Inventaire', icon: 'fa fa-list', action: 'mairie_equipements.action_inventaire', category: 'equipements' },
                { title: 'Acquisitions', icon: 'fa fa-shopping-cart', action: 'mairie_equipements.action_acquisitions', category: 'equipements' }
            ]
        };
        
        return level3Data[submenuType] || [];
    }

    async openAction(xmlid) {
        try {
            await this.action.doAction(xmlid);
        } catch (error) {
            console.error("Erreur lors de l'ouverture de l'action:", xmlid, error);
            
            this.notification.add(
                `Module en cours de développement. Action: ${xmlid}`,
                {
                    title: "Fonction en développement",
                    type: "info",
                    sticky: false
                }
            );
            
            // Fallback vers une action générique
            try {
                await this.action.doAction("base.action_res_partner");
            } catch (fallbackError) {
                console.error("Erreur fallback:", fallbackError);
            }
        }
    }
}

registry.category("actions").add("mairie_landing_page.main_menu_action", MainMenuAction);