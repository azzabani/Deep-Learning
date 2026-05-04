# Script pour diagnostiquer le probleme backend specifique

Write-Host "=== DIAGNOSTIC BACKEND NON DISPONIBLE ===" -ForegroundColor Red
Write-Host ""

# Test direct des backends via port-forward
Write-Host "Test 1: Verification de l'accessibilite des backends..." -ForegroundColor Cyan

# URLs des frontends pour identifier lequel a le probleme
$frontends = @{
    "DEV" = "http://34.35.14.195:8501"
    "TEST" = "http://34.35.71.225:8501" 
    "PRODUCTION" = "http://34.35.180.216:8501"
}

foreach ($env in $frontends.Keys) {
    $url = $frontends[$env]
    Write-Host "Frontend $env ($url):" -ForegroundColor Yellow
    
    try {
        $response = Invoke-WebRequest -Uri $url -TimeoutSec 5 -UseBasicParsing
        if ($response.Content -match "Backend non disponible") {
            Write-Host "  ❌ Backend non disponible detecte" -ForegroundColor Red
        } elseif ($response.Content -match "Transfer Learning") {
            Write-Host "  ✅ Backend fonctionne (modeles charges)" -ForegroundColor Green
        } else {
            Write-Host "  ⚠️  Statut inconnu" -ForegroundColor Yellow
        }
    } catch {
        Write-Host "  ❌ Frontend inaccessible: $($_.Exception.Message)" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "Test 2: Verification des pods backend..." -ForegroundColor Cyan
Write-Host "Executez manuellement ces commandes pour voir l'etat des pods:" -ForegroundColor Yellow
Write-Host ""
Write-Host "kubectl get pods -n dev | findstr backend" -ForegroundColor White
Write-Host "kubectl get pods -n test | findstr backend" -ForegroundColor White  
Write-Host "kubectl get pods -n production | findstr backend" -ForegroundColor White
Write-Host ""
Write-Host "Pour voir les logs d'un pod backend en erreur:" -ForegroundColor Yellow
Write-Host "kubectl logs <nom-du-pod> -n <namespace>" -ForegroundColor White
Write-Host ""
Write-Host "Test 3: Verification des services backend..." -ForegroundColor Cyan
Write-Host "kubectl get services -n dev | findstr backend" -ForegroundColor White
Write-Host "kubectl get services -n test | findstr backend" -ForegroundColor White
Write-Host "kubectl get services -n production | findstr backend" -ForegroundColor White