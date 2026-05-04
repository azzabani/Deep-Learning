# Script pour verifier le statut apres correction

Write-Host "=== VERIFICATION DU STATUT APRES CORRECTION ===" -ForegroundColor Green
Write-Host ""

Write-Host "Attente de 30 secondes pour que les pods demarrent..." -ForegroundColor Yellow
Start-Sleep -Seconds 30

Write-Host ""
Write-Host "Statut des pods TEST:" -ForegroundColor Cyan
kubectl get pods -n test | findstr stress

Write-Host ""
Write-Host "Statut des pods PRODUCTION:" -ForegroundColor Cyan  
kubectl get pods -n production | findstr stress

Write-Host ""
Write-Host "Statut des pods DEV (pour comparaison):" -ForegroundColor Cyan
kubectl get pods -n dev | findstr stress

Write-Host ""
Write-Host "Services et IPs externes:" -ForegroundColor Cyan
kubectl get services --all-namespaces | findstr stress

Write-Host ""
Write-Host "=== TEST DES APPLICATIONS ===" -ForegroundColor Yellow

$urls = @{
    "DEV" = "http://34.35.14.195:8501"
    "TEST" = "http://34.35.71.225:8501"
    "PRODUCTION" = "http://34.35.180.216:8501"
}

foreach ($env in $urls.Keys) {
    $url = $urls[$env]
    Write-Host "Test $env ($url):" -ForegroundColor White
    
    try {
        $response = Invoke-WebRequest -Uri $url -TimeoutSec 10 -UseBasicParsing
        if ($response.Content -match "Backend non disponible") {
            Write-Host "  ❌ Backend encore non disponible" -ForegroundColor Red
        } elseif ($response.Content -match "Backend connecté|Transfer Learning") {
            Write-Host "  ✅ Backend fonctionne!" -ForegroundColor Green
        } else {
            Write-Host "  ⚠️  Statut a verifier manuellement" -ForegroundColor Yellow
        }
    } catch {
        Write-Host "  ❌ Application inaccessible: $($_.Exception.Message)" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "=== INSTRUCTIONS ===" -ForegroundColor Yellow
Write-Host "Si certains pods sont encore en 'ContainerCreating' ou 'Pending':" -ForegroundColor White
Write-Host "- Attendez encore 2-3 minutes" -ForegroundColor White
Write-Host "- Les images Docker sont en cours de telechargement" -ForegroundColor White
Write-Host ""
Write-Host "Si tous les pods sont 'Running', testez les applications:" -ForegroundColor White
Write-Host "- DEV: http://34.35.14.195:8501" -ForegroundColor Cyan
Write-Host "- TEST: http://34.35.71.225:8501" -ForegroundColor Cyan
Write-Host "- PRODUCTION: http://34.35.180.216:8501" -ForegroundColor Cyan