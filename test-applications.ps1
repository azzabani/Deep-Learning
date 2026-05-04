# Script pour tester les applications deployees

Write-Host "=== TEST DES APPLICATIONS DEPLOYEES ===" -ForegroundColor Yellow
Write-Host ""

# URLs des applications
$urls = @{
    "DEV" = "http://34.35.14.195:8501"
    "TEST" = "http://34.35.71.225:8501"
    "PRODUCTION" = "http://34.35.180.216:8501"
}

foreach ($env in $urls.Keys) {
    $url = $urls[$env]
    Write-Host "Test de l'environnement $env : $url" -ForegroundColor Cyan
    
    try {
        $response = Invoke-WebRequest -Uri $url -TimeoutSec 10 -UseBasicParsing
        if ($response.StatusCode -eq 200) {
            Write-Host "✅ $env : Application accessible" -ForegroundColor Green
        } else {
            Write-Host "⚠️  $env : Code de reponse $($response.StatusCode)" -ForegroundColor Yellow
        }
    } catch {
        Write-Host "❌ $env : Application non accessible" -ForegroundColor Red
        Write-Host "   Erreur: $($_.Exception.Message)" -ForegroundColor Gray
    }
    Write-Host ""
}

Write-Host "=== RESUME ===" -ForegroundColor Yellow
Write-Host "Si DEV fonctionne mais pas TEST/PRODUCTION :" -ForegroundColor White
Write-Host "- Le probleme vient des modeles manquants dans les pods backend" -ForegroundColor White
Write-Host "- Installez Google Cloud SDK puis executez fix-auth-and-deploy.ps1" -ForegroundColor White
Write-Host ""
Write-Host "Instructions d'installation : voir INSTALL_GCLOUD_SDK.md" -ForegroundColor Cyan