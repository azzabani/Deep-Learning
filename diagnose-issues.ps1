# Script PowerShell de diagnostic pour identifier les problèmes de déploiement

Write-Host "🔍 Diagnostic des problèmes de déploiement..." -ForegroundColor Yellow
Write-Host "================================================" -ForegroundColor Yellow

Write-Host ""
Write-Host "📊 1. Statut des nodes du cluster :" -ForegroundColor Cyan
try {
    kubectl top nodes
} catch {
    Write-Host "❌ Impossible d'obtenir les métriques des nodes" -ForegroundColor Red
}

Write-Host ""
Write-Host "📦 2. Statut de tous les pods stress :" -ForegroundColor Cyan
kubectl get pods --all-namespaces | findstr stress

Write-Host ""
Write-Host "🌐 3. Services et leurs endpoints :" -ForegroundColor Cyan
kubectl get services --all-namespaces | findstr stress

Write-Host ""
Write-Host "⚠️  4. Pods en erreur - logs récents :" -ForegroundColor Cyan
Write-Host "--- TEST namespace ---" -ForegroundColor Yellow
$testPods = kubectl get pods -n test -o name | findstr stress-backend | findstr -v Running
foreach ($pod in $testPods) {
    if ($pod) {
        Write-Host "Logs pour $pod :" -ForegroundColor White
        try {
            kubectl logs $pod -n test --tail=10
        } catch {
            Write-Host "Pas de logs disponibles" -ForegroundColor Gray
        }
        Write-Host ""
    }
}

Write-Host "--- PRODUCTION namespace ---" -ForegroundColor Yellow
$prodPods = kubectl get pods -n production -o name | findstr stress-backend | findstr -v Running
foreach ($pod in $prodPods) {
    if ($pod) {
        Write-Host "Logs pour $pod :" -ForegroundColor White
        try {
            kubectl logs $pod -n production --tail=10
        } catch {
            Write-Host "Pas de logs disponibles" -ForegroundColor Gray
        }
        Write-Host ""
    }
}

Write-Host ""
Write-Host "🔧 5. Événements récents du cluster :" -ForegroundColor Cyan
kubectl get events --all-namespaces --sort-by='.lastTimestamp' | Select-Object -Last 20

Write-Host ""
Write-Host "💡 6. Recommandations :" -ForegroundColor Yellow
Write-Host "- Si les pods sont en 'Pending' : problème de ressources" -ForegroundColor White
Write-Host "- Si les pods sont en 'CrashLoopBackOff' : problème de configuration ou modèles manquants" -ForegroundColor White
Write-Host "- Si les pods sont 'Running' mais backend non disponible : vérifier les logs" -ForegroundColor White

Write-Host ""
Write-Host "🚀 Pour corriger les problèmes identifiés, exécutez :" -ForegroundColor Green
Write-Host ".\fix-deployment.ps1" -ForegroundColor White