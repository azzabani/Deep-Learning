#!/bin/bash

# Script pour corriger le déploiement avec les modèles intégrés

echo "🔧 Correction du déploiement Kubernetes..."

# 1. Supprimer les anciens pods en erreur
echo "📦 Suppression des pods en erreur..."
kubectl delete pods -n test --field-selector=status.phase=Failed
kubectl delete pods -n production --field-selector=status.phase=Failed

# 2. Reconstruire et pousser les images avec les modèles
echo "🏗️  Reconstruction des images Docker..."
docker build -t gcr.io/deeplearning-494313/stress-vocal-backend:latest ./backend
docker build -t gcr.io/deeplearning-494313/stress-vocal-frontend:latest ./frontend

echo "📤 Push des nouvelles images..."
docker push gcr.io/deeplearning-494313/stress-vocal-backend:latest
docker push gcr.io/deeplearning-494313/stress-vocal-frontend:latest

# 3. Redéployer les configurations corrigées
echo "🚀 Redéploiement des configurations..."
kubectl apply -f kubernetes/test/
kubectl apply -f kubernetes/production/

# 4. Redémarrer les déploiements pour forcer l'utilisation des nouvelles images
echo "🔄 Redémarrage des déploiements..."
kubectl rollout restart deployment/stress-backend-test -n test
kubectl rollout restart deployment/stress-frontend-test -n test
kubectl rollout restart deployment/stress-backend-prod -n production
kubectl rollout restart deployment/stress-frontend-prod -n production

echo "✅ Correction terminée ! Vérification du statut..."
echo ""
echo "📊 Statut des pods :"
kubectl get pods --all-namespaces | grep stress

echo ""
echo "🌐 Services disponibles :"
kubectl get services --all-namespaces | grep stress

echo ""
echo "🔍 Pour vérifier les logs d'un pod :"
echo "kubectl logs <pod-name> -n <namespace>"