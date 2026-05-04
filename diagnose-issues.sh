#!/bin/bash

# Script de diagnostic pour identifier les problèmes de déploiement

echo "🔍 Diagnostic des problèmes de déploiement..."
echo "================================================"

echo ""
echo "📊 1. Statut des nodes du cluster :"
kubectl top nodes 2>/dev/null || echo "❌ Impossible d'obtenir les métriques des nodes"

echo ""
echo "📦 2. Statut de tous les pods stress :"
kubectl get pods --all-namespaces | grep stress

echo ""
echo "🌐 3. Services et leurs endpoints :"
kubectl get services --all-namespaces | grep stress

echo ""
echo "⚠️  4. Pods en erreur - logs récents :"
echo "--- TEST namespace ---"
for pod in $(kubectl get pods -n test -o name | grep stress-backend | grep -v Running); do
    echo "Logs pour $pod :"
    kubectl logs $pod -n test --tail=10 2>/dev/null || echo "Pas de logs disponibles"
    echo ""
done

echo "--- PRODUCTION namespace ---"
for pod in $(kubectl get pods -n production -o name | grep stress-backend | grep -v Running); do
    echo "Logs pour $pod :"
    kubectl logs $pod -n production --tail=10 2>/dev/null || echo "Pas de logs disponibles"
    echo ""
done

echo ""
echo "🔧 5. Événements récents du cluster :"
kubectl get events --all-namespaces --sort-by='.lastTimestamp' | tail -20

echo ""
echo "💡 6. Recommandations :"
echo "- Si les pods sont en 'Pending' : problème de ressources"
echo "- Si les pods sont en 'CrashLoopBackOff' : problème de configuration ou modèles manquants"
echo "- Si les pods sont 'Running' mais backend non disponible : vérifier les logs"

echo ""
echo "🚀 Pour corriger les problèmes identifiés, exécutez :"
echo "./fix-deployment.sh"