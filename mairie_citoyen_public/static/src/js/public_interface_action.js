/** @odoo-module **/

import { Component } from "@odoo/owl";
import { registry } from "@web/core/registry";

/**
 * Interface Publique Mairie Citoyen - Évolutive
 * S'enrichit progressivement avec le développement des micromodules
 */
class MairieCitoyenPublic extends Component {
    static template = `
        <div class="mairie-citoyen-public-container">
            <!-- En-tête -->
            <div class="public-interface-header">
                <h1><i class="fa fa-city"/> Mairie Citoyen – Interface Publique</h1>
                <div class="public-interface-subtitle">Accès aux services municipaux (version évolutive)</div>
            </div>

            <!-- Navigation principale -->
            <div class="public-interface-grid-level1">
                
                <!-- Services aux Citoyens (FONCTIONNEL) -->
                <div class="public-interface-card-level1 services-citoyens" t-on-click="() => this.navigateTo('/my/requests')">
                    <div class="card-link card-link-level1">
                        <i class="fa fa-users fa-3x"/>
                        <span>Services aux<br/>Citoyens</span>
                        <div class="card-badge">✅ Opérationnel</div>
                    </div>
                </div>

                <!-- Module en cours de développement -->
                <div class="public-interface-card-level1 municipal" t-on-click="() => this.showDevelopmentInfo()">
                    <div class="card-link card-link-level1">
                        <i class="fa fa-cogs fa-3x"/>
                        <span>Module en<br/>Développement</span>
                        <div class="card-badge">🔄 En cours</div>
                    </div>
                </div>

            </div>

            <!-- Micromodules à venir -->
            <div class="public-interface-header" style="margin-top: 40px;">
                <h2><i class="fa fa-clock"/> Micromodules à Venir</h2>
                <div class="public-interface-subtitle">Développement progressif selon priorités</div>
            </div>

            <div class="public-interface-grid-level2">
                
                <!-- État Civil (PRIORITÉ 1) -->
                <div class="public-interface-card-level2 etat-civil" t-on-click="() => this.showComingSoon('État Civil')">
                    <div class="card-link card-link-level2">
                        <i class="fa fa-id-card fa-2x"/>
                        <span>État Civil</span>
                        <div class="card-badge">📋 Priorité 1</div>
                    </div>
                </div>

                <!-- Police (PRIORITÉ 2) -->
                <div class="public-interface-card-level2 police-securite" t-on-click="() => this.showComingSoon('Police & Sécurité')">
                    <div class="card-link card-link-level2">
                        <i class="fa fa-shield-alt fa-2x"/>
                        <span>Police &amp; Sécurité</span>
                        <div class="card-badge">📋 Priorité 2</div>
                    </div>
                </div>

                <!-- Fiscalité (PRIORITÉ 3) -->
                <div class="public-interface-card-level2 fiscalite" t-on-click="() => this.showComingSoon('Fiscalité')">
                    <div class="card-link card-link-level2">
                        <i class="fa fa-calculator fa-2x"/>
                        <span>Fiscalité</span>
                        <div class="card-badge">📋 Priorité 3</div>
                    </div>
                </div>

                <!-- Urbanisme (PRIORITÉ 4) -->
                <div class="public-interface-card-level2 urbanisme" t-on-click="() => this.showComingSoon('Urbanisme')">
                    <div class="card-link card-link-level2">
                        <i class="fa fa-city fa-2x"/>
                        <span>Urbanisme</span>
                        <div class="card-badge">📋 Priorité 4</div>
                    </div>
                </div>

            </div>

            <!-- Informations -->
            <div class="info-section" style="margin-top: 40px; text-align: center; color: white;">
                <p><i class="fa fa-info-circle"/> Cette interface évolue progressivement avec le développement des micromodules</p>
                <p><strong>Actuellement fonctionnel :</strong> Services aux Citoyens</p>
                <p><strong>En développement :</strong> <span t-esc="state.moduleEnCours"/></p>
            </div>

        </div>
    `;

    setup() {
        this.state = {
            moduleEnCours: "État Civil"
        };
    }

    /**
     * Navigation vers une URL
     */
    navigateTo(url) {
        window.location.href = url;
    }

    /**
     * Affiche les informations de développement
     */
    showDevelopmentInfo() {
        alert(`Module en cours de développement: ${this.state.moduleEnCours}\n\nCe module sera bientôt disponible.`);
    }

    /**
     * Affiche un message pour les modules à venir
     */
    showComingSoon(moduleName) {
        alert(`${moduleName}\n\nCe module sera développé prochainement selon les priorités définies.`);
    }

    /**
     * Met à jour le module en cours de développement
     * (Appelé dynamiquement quand on change de module)
     */
    setModuleEnCours(moduleName) {
        this.state.moduleEnCours = moduleName;
        this.render();
    }

    /**
     * Active un nouveau micromodule
     * (Appelé quand un micromodule est terminé)
     */
    activateModule(moduleConfig) {
        // Logique pour activer dynamiquement un nouveau module
        console.log(`Activation du module: ${moduleConfig.name}`);
        
        // Ici on pourrait :
        // 1. Ajouter le module à la liste des fonctionnels
        // 2. Retirer le module de la liste "à venir"
        // 3. Mettre à jour l'interface
        
        this.render();
    }
}

// Enregistrement du composant
registry.category("actions").add("mairie_citoyen_public.public_interface_action", MairieCitoyenPublic);