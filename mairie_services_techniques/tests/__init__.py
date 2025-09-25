# -*- coding: utf-8 -*-

# ===== TESTS SAMA MAIRIE SERVICES TECHNIQUES =====

# Tests unitaires par module
from . import test_intervention
from . import test_infrastructure
from . import test_performance
from . import test_analytics
from . import test_mobile_sync
from . import test_sig_integration
from . import test_external_connectors

# Tests d'intégration
from . import test_integration_workflow
from . import test_integration_apis
from . import test_integration_mobile

# Tests de performance
from . import test_performance_load
from . import test_performance_stress

# Tests de sécurité
from . import test_security_auth
from . import test_security_data

# Utilitaires de test
from . import test_utils