# Script pour monitorer le deploiement sequentiel

Write-Host "=== MONITORING DU DEPLOIEMENT SEQUENTIEL ===" -ForegroundColor Green
Write-Host ""

Write-Host "Attente de 60 secondes pour que les pods se stabilisent..." -ForegroundColor Yellow
Start-Sleep -Seconds 60

Write-Host ""
Write-Host "=== STATUT ACTUEL DES PODS ===" -ForegroundColor Cyan

Write-Host ""
Write-Host "DEV (doit etre stable):" -ForegroundColor Green
kubectl get pods -n dev | findstr stress

Write-Host ""
Write-Host "TEST (en cours de stabilisation):" -ForegroundColor Yellow
kubectl get pods -n test | findstr stress

Write-Host ""
Write-Host "PRODUCTION (redemarrage recent):" -ForegroundColor Magenta
kubectl get pods -n production | findstr stress

Write-Host ""
Write-Host "=== RESUME PAR ENVIRONNEMENT ===" -ForegroundColor Cyan

# Compter les pods Running par environnement
Write-Host ""
Write-Host "Comptage des pods Running:" -ForegroundColor White

$devRunning = (kubectl get pods -n dev | findstr "stress.*Running" | Measure-Object).Count
$testRunning = (kubectl get pods -n test | findstr "stress.*Running" | Measure-Object).Count  
$prodRunning = (kubectl get pods -n production | findstr "stress.*Running" | Measure-Object).Count

Write-Host "  DEV: $devRunning/4 pods Running" -ForegroundColor $(if($devRunning -eq 4){"Green"}else{"Yellow"})
Write-Host "  TEST: $testRunning/4 pods Running" -ForegroundColor $(if($testRunning -eq 4){"Green"}else{"Yellow"})
Write-Host "  PRODUCTION: $prodRunning/6 pods Running" -ForegroundColor $(if($prodRunning -eq 6){"Green"}else{"Yellow"})

Write-Host ""
Write-Host "=== PROCHAINES ETAPES ===" -ForegroundColor Yellow

if ($testRunning -lt 4) {
    Write-Host "1. TEST n'est pas encore stable. Attendez encore 2-3 minutes." -ForegroundColor White
    Write-Host "2. Si les pods TEST restent en Pending, executez:" -ForegroundColor White
    Write-Host "   kubectl describe pods -n test | findstr -A5 -B5 'Events:'" -ForegroundColor Gray
}

if ($prodRunning -lt 6) {
    Write-Host "3. PRODUCTION en cours de demarrage. Attendez 2-3 minutes." -ForegroundColor White
}

if ($testRunning -eq 4 -and $prodRunning -eq 6) {
    Write-Host "🎉 TOUS LES ENVIRONNEMENTS SONT OPERATIONNELS!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Testez maintenant vos applications:" -ForegroundColor Cyan
    Write-Host "- DEV: http://34.35.14.195:8501" -ForegroundColor White
    Write-Host "- TEST: http://34.35.71.225:8501" -ForegroundColor White
    Write-Host "- PRODUCTION: http://34.35.180.216:8501" -ForegroundColor White
}

Write-Host ""
Write-Host "Pour re-executer cette verification:" -ForegroundColor Gray
Write-Host ".\monitor-deployment.ps1" -ForegroundColor Gray