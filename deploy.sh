#!/bin/bash

# Script de déploiement automatisé pour CotizPro
# Ce script tire la dernière version du code, construit les conteneurs et les lance.

echo "🚀 Démarrage du déploiement de CotizPro..."

# 1. Mise à jour du code (optionnel, utile si tu utilises git clone sur le serveur)
if [ -d ".git" ]; then
    echo "📥 Récupération des dernières modifications depuis Git..."
    git pull origin main
else
    echo "⚠️ Git non détecté, on suppose que les fichiers sont à jour."
fi

# 2. Construction et démarrage des conteneurs
echo "🐳 Construction et démarrage des conteneurs Docker..."
docker compose build
docker compose up -d

# 3. Application des migrations de la base de données
echo "🗄️ Application des migrations de la base de données..."
# On attend 5 secondes que la DB soit bien démarrée
sleep 5
docker compose exec -T backend alembic upgrade head

echo "✅ Déploiement terminé avec succès !"
echo "🌐 L'application est maintenant accessible via Nginx sur le port 80."
