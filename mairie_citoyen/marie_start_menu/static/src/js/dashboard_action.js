/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, xml, useState } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

class InasaniDashboard extends Component {
    static template = xml`
        <div class="inasani-dashboard-container">
            <div class="dashboard-header">
                <div class="logo-container">
                    <img src="/inasani_dashboard/static/description/logo_inasani.png" alt="Logo INASANI"/>
                </div>
                <div class="text-content">
                    <h1>INASANI</h1>
                    <div class="subtitle">Intelligence de l'Autorité Sanitaire</div>
                    <div class="tagline">Régulation Pharmaceutique ZÉRO-PAPIER</div>
                </div>
            </div>
            
            <!-- Navigation Breadcrumb -->
            <div t-if="state.currentView !== 'main'" class="dashboard-breadcrumb">
                <button t-on-click="() => this.goToMain()" class="btn-back">
                    <i class="fa fa-arrow-left"/> Retour au Dashboard
                </button>
                <span class="breadcrumb-separator">/</span>
                <span class="breadcrumb-current" t-esc="state.currentTitle"/>
            </div>
            
            <!-- Vue Principale -->
            <div t-if="state.currentView === 'main'" class="dashboard-grid">
                
                <!-- 1. Autorisation de Mise sur le Marché (AMM) -->
                <div class="dashboard-card amm">
                    <a t-on-click="() => this.showSubmenu('amm')" class="card-main-link">
                        <i class="fa fa-certificate"/>
                        <span>Autorisations<br/>de Mise sur le Marché</span>
                    </a>
                    <a t-on-click="() => this.openAction('inasani_amm_core.action_amm_request')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- 2. Inspection et Contrôle Qualité -->
                <div class="dashboard-card inspection">
                    <a t-on-click="() => this.showSubmenu('inspection')" class="card-main-link">
                        <i class="fa fa-search-plus"/>
                        <span>Inspections &amp;<br/>Contrôle Qualité</span>
                    </a>
                    <a t-on-click="() => this.openAction('base.action_res_partner')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- 3. Pharmacovigilance -->
                <div class="dashboard-card pharmacovigilance">
                    <a t-on-click="() => this.showSubmenu('pharmacovigilance')" class="card-main-link">
                        <i class="fa fa-shield-alt"/>
                        <span>Pharmacovigilance</span>
                    </a>
                    <a t-on-click="() => this.openAction('inasani_pv_core.action_adr_report')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- 4. Contrôle Import/Export -->
                <div class="dashboard-card import-export">
                    <a t-on-click="() => this.showSubmenu('import-export')" class="card-main-link">
                        <i class="fa fa-shipping-fast"/>
                        <span>Contrôle<br/>Import/Export</span>
                    </a>
                    <a t-on-click="() => this.openAction('base.action_res_partner')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- 5. Licences et Permis -->
                <div class="dashboard-card licences">
                    <a t-on-click="() => this.showSubmenu('licences')" class="card-main-link">
                        <i class="fa fa-id-card"/>
                        <span>Licences &amp;<br/>Permis</span>
                    </a>
                    <a t-on-click="() => this.openAction('base.action_res_partner')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- 6. Surveillance du Marché -->
                <div class="dashboard-card surveillance">
                    <a t-on-click="() => this.showSubmenu('surveillance')" class="card-main-link">
                        <i class="fa fa-eye"/>
                        <span>Surveillance<br/>du Marché</span>
                    </a>
                    <a t-on-click="() => this.openAction('base.action_res_partner')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- 7. Contrôle de la Publicité -->
                <div class="dashboard-card publicite">
                    <a t-on-click="() => this.showSubmenu('publicite')" class="card-main-link">
                        <i class="fa fa-bullhorn"/>
                        <span>Contrôle<br/>Publicité</span>
                    </a>
                    <a t-on-click="() => this.openAction('base.action_ir_actions_report')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- 8. Essais Cliniques -->
                <div class="dashboard-card essais-cliniques">
                    <a t-on-click="() => this.showSubmenu('essais-cliniques')" class="card-main-link">
                        <i class="fa fa-flask"/>
                        <span>Essais<br/>Cliniques</span>
                    </a>
                    <a t-on-click="() => this.openAction('base.action_res_partner')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

                <!-- 9. Substances Contrôlées -->
                <div class="dashboard-card substances-controlees">
                    <a t-on-click="() => this.showSubmenu('substances-controlees')" class="card-main-link">
                        <i class="fa fa-lock"/>
                        <span>Substances<br/>Contrôlées</span>
                    </a>
                    <a t-on-click="() => this.openAction('base.action_res_groups')" class="card-config-link">
                        <i class="fa fa-cog"/>
                    </a>
                </div>

            </div>
            
            <!-- Vue Sous-menu -->
            <div t-if="state.currentView !== 'main'" class="submenu-container">
                <div class="submenu-grid">
                    <div t-foreach="this.getSubmenuData(state.currentView)" t-as="item" t-key="item.title" 
                         class="submenu-item" t-att-class="item.category" 
                         t-on-click="() => this.openSubmenuAction(item.action)">
                        <div class="submenu-icon">
                            <i t-att-class="item.icon"/>
                        </div>
                        <div class="submenu-title" t-esc="item.title"/>
                        <div class="submenu-description" t-esc="item.description"/>
                    </div>
                </div>
            </div>
            
            <!-- Légende OMS -->
            <div t-if="state.currentView === 'main'" style="text-align: center; margin-top: 20px; color: #7F8C8D; font-size: 0.9em;">
                <i class="fa fa-info-circle"/> 9 Fonctions Réglementaires selon les Standards OMS
            </div>
        </div>
    `;

    setup() {
        this.action = useService("action");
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

    getSubmenuTitle(submenuType) {
        const titles = {
            'amm': 'Autorisations de Mise sur le Marché (AMM)',
            'inspection': 'Inspections et Contrôle Qualité',
            'pharmacovigilance': 'Pharmacovigilance',
            'import-export': 'Contrôle Import/Export',
            'licences': 'Licences et Permis',
            'surveillance': 'Surveillance du Marché',
            'publicite': 'Contrôle de la Publicité',
            'essais-cliniques': 'Essais Cliniques',
            'substances-controlees': 'Substances Contrôlées'
        };
        return titles[submenuType] || submenuType;
    }



    getSubmenuData(submenuType) {
        const submenus = {
            'amm': [
                { title: 'Toutes les Demandes AMM', description: 'Toutes les demandes d\'autorisation', icon: 'fa fa-list-alt', action: 'inasani_amm_core.action_amm_request', category: 'requests' },
                { title: 'Mes Demandes', description: 'Mes demandes AMM', icon: 'fa fa-user-edit', action: 'inasani_amm_core.action_amm_request_my', category: 'requests' },
                { title: 'Demandes en Attente', description: 'Demandes en cours d\'examen', icon: 'fa fa-clock', action: 'inasani_amm_core.action_amm_request_pending', category: 'requests' },
                { title: 'Mes Assignations', description: 'Dossiers qui me sont assignés', icon: 'fa fa-tasks', action: 'inasani_amm_core.action_amm_request_assignments', category: 'requests' },
                { title: 'Demandes en Retard', description: 'Demandes dépassant les délais', icon: 'fa fa-exclamation-triangle', action: 'inasani_amm_core.action_amm_request_overdue', category: 'requests' },
                { title: 'Toutes les Évaluations', description: 'Toutes les évaluations techniques', icon: 'fa fa-clipboard-check', action: 'inasani_amm_evaluation.action_amm_evaluation', category: 'evaluations' },
                { title: 'Mes Évaluations', description: 'Évaluations que j\'ai réalisées', icon: 'fa fa-user-check', action: 'inasani_amm_evaluation.action_amm_evaluation_my', category: 'evaluations' },
                { title: 'Évaluations en Attente', description: 'Évaluations à réaliser', icon: 'fa fa-hourglass-half', action: 'inasani_amm_evaluation.action_amm_evaluation_pending', category: 'evaluations' },
                { title: 'Tous les Certificats', description: 'Tous les certificats AMM', icon: 'fa fa-certificate', action: 'inasani_amm_certificates.action_amm_certificate', category: 'certificates' },
                { title: 'Mes Certificats', description: 'Certificats que j\'ai délivrés', icon: 'fa fa-award', action: 'inasani_amm_certificates.action_amm_certificate_my', category: 'certificates' },
                { title: 'Certificats Expirant', description: 'Certificats arrivant à expiration', icon: 'fa fa-calendar-times', action: 'inasani_amm_certificates.action_amm_certificate_expiring', category: 'certificates' },
                { title: 'Certificats Expirés', description: 'Certificats arrivés à expiration', icon: 'fa fa-ban', action: 'inasani_amm_certificates.action_amm_certificate_expired', category: 'certificates' }
            ],
            'inspection': [
                { title: 'Toutes les Inspections', description: 'Toutes les inspections réalisées', icon: 'fa fa-search', action: 'base.action_res_partner', category: 'inspections' },
                { title: 'Mes Inspections', description: 'Inspections que j\'ai réalisées', icon: 'fa fa-user-check', action: 'base.action_res_partner', category: 'inspections' },
                { title: 'Inspections Programmées', description: 'Inspections à venir', icon: 'fa fa-calendar-check', action: 'base.action_res_partner', category: 'inspections' },
                { title: 'Inspections Terminées', description: 'Inspections achevées', icon: 'fa fa-check-circle', action: 'base.action_res_partner', category: 'inspections' },
                { title: 'Tests de Contrôle Qualité', description: 'Analyses et tests qualité', icon: 'fa fa-vial', action: 'base.action_res_partner', category: 'quality' },
                { title: 'Non-Conformités', description: 'Défauts et non-conformités', icon: 'fa fa-exclamation-circle', action: 'base.action_res_partner', category: 'quality' },
                { title: 'Rapports d\'Inspection', description: 'Comptes-rendus d\'inspection', icon: 'fa fa-file-alt', action: 'base.action_ir_attachment', category: 'reports' },
                { title: 'Établissements', description: 'Sites et établissements', icon: 'fa fa-building', action: 'base.action_res_partner', category: 'facilities' }
            ],
            'pharmacovigilance': [
                { title: 'Tous les Rapports ADR', description: 'Tous les effets indésirables', icon: 'fa fa-file-medical', action: 'inasani_pv_core.action_adr_report', category: 'reports' },
                { title: 'Mes Rapports', description: 'Rapports que j\'ai saisis', icon: 'fa fa-user-md', action: 'inasani_pv_core.action_adr_report_my', category: 'reports' },
                { title: 'En Attente d\'Investigation', description: 'Rapports à investiguer', icon: 'fa fa-search-plus', action: 'inasani_pv_core.action_adr_report_pending', category: 'reports' },
                { title: 'Effets Indésirables Graves', description: 'ADR graves et sérieux', icon: 'fa fa-exclamation-circle', action: 'inasani_pv_core.action_adr_report_serious', category: 'reports' },
                { title: 'Rapports Récents', description: 'Derniers rapports reçus', icon: 'fa fa-clock', action: 'inasani_pv_core.action_adr_report_recent', category: 'reports' },
                { title: 'Patients ADR', description: 'Gestion des patients', icon: 'fa fa-user-injured', action: 'inasani_pv_core.action_adr_patient', category: 'analysis' },
                { title: 'Rapporteurs', description: 'Gestion des rapporteurs', icon: 'fa fa-user-md', action: 'inasani_pv_core.action_adr_reporter', category: 'analysis' },
                { title: 'Produits ADR', description: 'Produits impliqués', icon: 'fa fa-pills', action: 'inasani_pv_core.action_adr_product', category: 'analysis' }
            ],
            'import-export': [
                { title: 'Permis d\'Importation', description: 'Autorisations d\'importation', icon: 'fa fa-download', action: 'base.action_ir_attachment', category: 'permits' },
                { title: 'Permis d\'Exportation', description: 'Autorisations d\'exportation', icon: 'fa fa-upload', action: 'base.action_ir_attachment', category: 'permits' },
                { title: 'Dédouanement', description: 'Procédures douanières', icon: 'fa fa-stamp', action: 'base.action_ir_attachment', category: 'customs' },
                { title: 'Inspections Frontalières', description: 'Contrôles aux frontières', icon: 'fa fa-border-style', action: 'base.action_res_partner', category: 'inspections' },
                { title: 'Produits Saisis', description: 'Saisies et confiscations', icon: 'fa fa-hand-paper', action: 'base.action_res_partner', category: 'enforcement' },
                { title: 'Statistiques Import/Export', description: 'Données commerciales', icon: 'fa fa-chart-line', action: 'base.action_ir_actions_report', category: 'statistics' }
            ],
            'licences': [
                { title: 'Licences de Fabrication', description: 'Autorisations de production', icon: 'fa fa-industry', action: 'base.action_res_partner', category: 'manufacturing' },
                { title: 'Licences de Distribution', description: 'Autorisations de distribution', icon: 'fa fa-truck', action: 'base.action_res_partner', category: 'distribution' },
                { title: 'Licences de Pharmacie', description: 'Autorisations d\'officine', icon: 'fa fa-mortar-pestle', action: 'base.action_res_partner', category: 'pharmacy' },
                { title: 'Licences de Grossiste', description: 'Autorisations de gros', icon: 'fa fa-warehouse', action: 'base.action_res_partner', category: 'wholesale' },
                { title: 'Renouvellements de Licences', description: 'Demandes de renouvellement', icon: 'fa fa-redo', action: 'base.action_res_partner', category: 'renewals' },
                { title: 'Licences Expirées', description: 'Licences arrivées à terme', icon: 'fa fa-calendar-times', action: 'base.action_res_partner', category: 'expired' }
            ],
            'surveillance': [
                { title: 'Surveillance du Marché', description: 'Surveillance continue', icon: 'fa fa-eye', action: 'base.action_res_partner', category: 'surveillance' },
                { title: 'Rappels de Produits', description: 'Retraits et rappels', icon: 'fa fa-undo', action: 'base.action_res_partner', category: 'recalls' },
                { title: 'Défauts Qualité', description: 'Problèmes de qualité', icon: 'fa fa-exclamation-triangle', action: 'base.action_res_partner', category: 'defects' },
                { title: 'Produits Contrefaits', description: 'Falsifications détectées', icon: 'fa fa-ban', action: 'base.action_res_partner', category: 'counterfeit' },
                { title: 'Analyse du Marché', description: 'Études de marché', icon: 'fa fa-chart-pie', action: 'base.action_res_partner', category: 'analysis' },
                { title: 'Surveillance Conformité', description: 'Contrôle réglementaire', icon: 'fa fa-clipboard-check', action: 'base.action_res_partner', category: 'compliance' }
            ],
            'publicite': [
                { title: 'Approbations Publicitaires', description: 'Publicités approuvées', icon: 'fa fa-check-circle', action: 'base.action_ir_actions_report', category: 'approvals' },
                { title: 'Examens en Attente', description: 'Dossiers à examiner', icon: 'fa fa-hourglass-half', action: 'base.action_ir_actions_report', category: 'reviews' },
                { title: 'Publicités Rejetées', description: 'Demandes refusées', icon: 'fa fa-times-circle', action: 'base.action_ir_actions_report', category: 'rejected' },
                { title: 'Surveillance Conformité', description: 'Contrôle publicitaire', icon: 'fa fa-shield-alt', action: 'base.action_ir_actions_report', category: 'monitoring' },
                { title: 'Violations', description: 'Infractions détectées', icon: 'fa fa-exclamation-triangle', action: 'base.action_ir_actions_report', category: 'violations' },
                { title: 'Directives', description: 'Règles et guidelines', icon: 'fa fa-book', action: 'base.action_ir_actions_report', category: 'guidelines' }
            ],
            'essais-cliniques': [
                { title: 'Demandes d\'Essais Cliniques', description: 'Nouvelles demandes', icon: 'fa fa-flask', action: 'base.action_res_partner', category: 'applications' },
                { title: 'Essais Approuvés', description: 'Essais autorisés', icon: 'fa fa-check-circle', action: 'base.action_res_partner', category: 'approved' },
                { title: 'Essais en Cours', description: 'Essais actifs', icon: 'fa fa-play-circle', action: 'base.action_res_partner', category: 'ongoing' },
                { title: 'Essais Terminés', description: 'Essais achevés', icon: 'fa fa-flag-checkered', action: 'base.action_res_partner', category: 'completed' },
                { title: 'Surveillance des Essais', description: 'Monitoring et suivi', icon: 'fa fa-eye', action: 'base.action_res_partner', category: 'monitoring' },
                { title: 'Événements Indésirables', description: 'Effets secondaires', icon: 'fa fa-exclamation-circle', action: 'base.action_res_partner', category: 'adverse' },
                { title: 'Comité d\'\u00c9thique', description: 'Approbations éthiques', icon: 'fa fa-gavel', action: 'base.action_res_partner', category: 'ethics' },
                { title: 'Rapports d\'Essais', description: 'Comptes-rendus finaux', icon: 'fa fa-file-alt', action: 'base.action_res_partner', category: 'reports' }
            ],
            'substances-controlees': [
                { title: 'Substances Contrôlées', description: 'Liste des substances', icon: 'fa fa-lock', action: 'base.action_res_users', category: 'substances' },
                { title: 'Permis Stupéfiants', description: 'Autorisations stupéfiants', icon: 'fa fa-certificate', action: 'base.action_res_users', category: 'permits' },
                { title: 'Licences Psychotropes', description: 'Autorisations psychotropes', icon: 'fa fa-brain', action: 'base.action_res_users', category: 'licenses' },
                { title: 'Autorisations d\'Importation', description: 'Permis d\'importation', icon: 'fa fa-download', action: 'base.action_res_users', category: 'import' },
                { title: 'Surveillance d\'Usage', description: 'Contrôle utilisation', icon: 'fa fa-eye', action: 'base.action_res_users', category: 'monitoring' },
                { title: 'Violations', description: 'Infractions détectées', icon: 'fa fa-exclamation-triangle', action: 'base.action_res_users', category: 'violations' },
                { title: 'Registres de Destruction', description: 'Procédures de destruction', icon: 'fa fa-trash-alt', action: 'base.action_res_users', category: 'disposal' },
                { title: 'Rapports Annuels', description: 'Bilans annuels', icon: 'fa fa-calendar-alt', action: 'base.action_res_users', category: 'reports' }
            ]
        };
        
        return submenus[submenuType] || [];
    }

    async openAction(xmlid) {
        try {
            await this.action.doAction(xmlid);
        } catch (error) {
            console.error("Erreur lors de l'ouverture de l'action:", xmlid, error);
            
            // Afficher un message informatif
            this.env.services.notification.add(
                `Module en cours de développement. Action: ${xmlid}`,
                {
                    title: "Fonction en développement",
                    type: "info",
                    sticky: false
                }
            );
            
            // Fallback vers une action générique selon le type
            if (xmlid.includes('amm')) {
                await this.action.doAction("inasani_amm_core.action_amm_request");
            } else if (xmlid.includes('adr') || xmlid.includes('pv')) {
                await this.action.doAction("inasani_pv_core.action_adr_report");
            } else {
                await this.action.doAction("base.action_res_partner");
            }
        }
    }

    openSubmenuAction(xmlid) {
        this.openAction(xmlid);
    }
}

registry.category("actions").add("inasani_dashboard.dashboard_action", InasaniDashboard);