# -*- coding: utf-8 -*-

# ===== MODÈLES PRINCIPAUX =====
# Modèle central du système
from . import st_intervention

# Modèles de configuration et gestion
from . import st_configuration

# ===== EXTENSIONS ODOO =====
# Extensions des modules standards Odoo
from . import st_project_inherit
from . import st_maintenance_inherit
from . import st_fleet_inherit

# ===== MODÈLES DE RELATIONS =====
# Modèles de liaison et détails
from . import st_relations

# ===== SYSTÈMES AVANCÉS =====
# Workflow et états
from . import st_workflow

# Notifications multi-canal
from . import st_notifications

# Calculs avancés et algorithmes
from . import st_calculs

# Utilitaires et outils système
from . import st_utilitaires

# ===== MODÈLES FUTURS (À IMPLÉMENTER) =====
# Ces imports seront activés lors du développement des jours suivants

# Jour 3 - Infrastructure et Équipements (COMPLÉTÉ)
from . import st_voirie
from . import st_eclairage
from . import st_dechets
from . import st_espaces_verts
from . import st_signalisation
from . import st_intervention_extend

# Jour 4 - Interfaces et Vues (COMPLÉTÉ)
from . import st_dashboard

# Jour 5 - Performance et Analytics (COMPLÉTÉ)
from . import st_performance
from . import st_analytics
from . import st_optimisation

# Jour 6 - Intégrations (COMPLÉTÉ)
from . import st_mobile_sync
from . import st_sig_integration
from . import st_external_connectors

# Jour 7 - Tests et Finalisation
# from . import st_data_migration
# from . import st_validation_finale