#!/bin/bash

# Script d'installation automatique pour mairie_ressources_humaines_plus
# Usage: ./install.sh [chemin_odoo_addons]

echo "🚀 Installation mairie_ressources_humaines_plus"
echo "================================"

# Vérifier les arguments
if [ $# -eq 0 ]; then
    echo "Usage: $0 <chemin_addons_odoo>"
    echo "Exemple: $0 /opt/odoo/addons"
    exit 1
fi

ODOO_ADDONS_PATH=$1
MODULE_NAME="mairie_ressources_humaines_plus"

# Vérifier que le chemin existe
if [ ! -d "$ODOO_ADDONS_PATH" ]; then
    echo "❌ Erreur: Le chemin $ODOO_ADDONS_PATH n'existe pas"
    exit 1
fi

# Copier le module
echo "📁 Copie du module vers $ODOO_ADDONS_PATH..."
cp -r "$MODULE_NAME" "$ODOO_ADDONS_PATH/"

if [ $? -eq 0 ]; then
    echo "✅ Module copié avec succès"
else
    echo "❌ Erreur lors de la copie"
    exit 1
fi

# Définir les permissions
echo "🔒 Configuration des permissions..."
chown -R odoo:odoo "$ODOO_ADDONS_PATH/$MODULE_NAME"
chmod -R 755 "$ODOO_ADDONS_PATH/$MODULE_NAME"

echo "✅ Installation terminée"
echo ""
echo "📋 Prochaines étapes:"
echo "1. Redémarrer Odoo"
echo "2. Mettre à jour la liste des modules"
echo "3. Installer le module depuis l'interface Odoo"
echo ""
echo "📖 Voir INSTALLATION.md pour plus de détails"
