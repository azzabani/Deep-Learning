#!/bin/bash

# Script pour configurer l'authentification GKE

echo "🔐 Configuration de l'authentification GKE..."

# 1. Installer le plugin d'authentification GKE
echo "📦 Installation du plugin gke-gcloud-auth-plugin..."
gcloud components install gke-gcloud-auth-plugin

# 2. Configurer kubectl pour utiliser le plugin
echo "⚙️  Configuration de kubectl..."
gcloud container clusters get-credentials cluster-stress-vocal \
    --zone=africa-south1-a \
    --project=deeplearning-494313

# 3. Vérifier la connexion
echo "✅ Test de connexion au cluster..."
kubectl cluster-info

echo ""
echo "🎯 Si vous voyez des erreurs d'authentification, exécutez :"
echo "export USE_GKE_GCLOUD_AUTH_PLUGIN=True"
echo "puis relancez ce script."