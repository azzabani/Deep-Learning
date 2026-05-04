# Script pour forcer la reconstruction complete et le redeploiement

Write-Host "=== RECONSTRUCTION COMPLETE ET REDEPLOIEMENT ===" -ForegroundColor Yellow
Write-Host ""

# Etape 1: Verifier que les modeles sont bien dans le dossier backend
Write-Host "Etape 1: Verification des modeles dans backend/models..." -ForegroundColor Cyan
if (Test-Path "backend/models") {
    $modelFiles = Get-ChildItem "backend/models" -Filter "*.pth" | Measure-Object
    $scalerFiles = Get-ChildItem "backend/models" -Filter "*.pkl" | Measure-Object
    Write-Host "  Modeles .pth trouves: $($modelFiles.Count)" -ForegroundColor Green
    Write-Host "  Scalers .pkl trouves: $($scalerFiles.Count)" -ForegroundColor Green
    
    if ($modelFiles.Count -eq 0 -or $scalerFiles.Count -eq 0) {
        Write-Host "  ❌ Modeles manquants! Copie depuis le dossier models..." -ForegroundColor Red
        Copy-Item "models/*" "backend/models/" -Force
        Write-Host "  ✅ Modeles copies" -ForegroundColor Green
    }
} else {
    Write-Host "  ❌ Dossier backend/models manquant! Creation..." -ForegroundColor Red
    New-Item -ItemType Directory -Path "backend/models" -Force
    Copy-Item "models/*" "backend/models/" -Force
    Write-Host "  ✅ Dossier cree et modeles copies" -ForegroundColor Green
}

# Etape 2: Supprimer les anciennes images Docker locales
Write-Host ""
Write-Host "Etape 2: Suppression des anciennes images Docker..." -ForegroundColor Cyan
docker rmi gcr.io/deeplearning-494313/stress-vocal-backend:latest -f 2>$null
docker rmi gcr.io/deeplearning-494313/stress-vocal-frontend:latest -f 2>$null
Write-Host "  ✅ Anciennes images supprimees" -ForegroundColor Green

# Etape 3: Reconstruction des images avec --no-cache
Write-Host ""
Write-Host "Etape 3: Reconstruction des images (--no-cache)..." -ForegroundColor Cyan
Write-Host "  Construction backend..." -ForegroundColor Yellow
docker build --no-cache -t gcr.io/deeplearning-494313/stress-vocal-backend:latest ./backend
Write-Host "  Construction frontend..." -ForegroundColor Yellow  
docker build --no-cache -t gcr.io/deeplearning-494313/stress-vocal-frontend:latest ./frontend

# Etape 4: Verification du contenu de l'image backend
Write-Host ""
Write-Host "Etape 4: Verification du contenu de l'image backend..." -ForegroundColor Cyan
Write-Host "  Verification des modeles dans l'image..." -ForegroundColor Yellow
docker run --rm gcr.io/deeplearning-494313/stress-vocal-backend:latest ls -la /app/models

# Etape 5: Test local rapide du backend
Write-Host ""
Write-Host "Etape 5: Test local du backend..." -ForegroundColor Cyan
Write-Host "  Demarrage temporaire du backend..." -ForegroundColor Yellow
$backendContainer = docker run -d -p 8000:8000 gcr.io/deeplearning-494313/stress-vocal-backend:latest
Start-Sleep -Seconds 10

try {
    $healthResponse = Invoke-WebRequest -Uri "http://localhost:8000/health" -TimeoutSec 5 -UseBasicParsing
    Write-Host "  ✅ Backend local fonctionne: $($healthResponse.StatusCode)" -ForegroundColor Green
    Write-Host "  Contenu: $($healthResponse.Content)" -ForegroundColor Gray
} catch {
    Write-Host "  ❌ Backend local ne repond pas: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "  Arret du container de test..." -ForegroundColor Yellow
docker stop $backendContainer | Out-Null
docker rm $backendContainer | Out-Null

# Etape 6: Push des nouvelles images
Write-Host ""
Write-Host "Etape 6: Push des nouvelles images vers GCR..." -ForegroundColor Cyan
Write-Host "  Push backend..." -ForegroundColor Yellow
docker push gcr.io/deeplearning-494313/stress-vocal-backend:latest
Write-Host "  Push frontend..." -ForegroundColor Yellow
docker push gcr.io/deeplearning-494313/stress-vocal-frontend:latest

Write-Host ""
Write-Host "=== IMAGES RECONSTRUITES ET PUSHEES ===" -ForegroundColor Green
Write-Host ""
Write-Host "Maintenant, pour deployer sur Kubernetes:" -ForegroundColor Yellow
Write-Host "1. Installez Google Cloud SDK (voir INSTALL_GCLOUD_SDK.md)" -ForegroundColor White
Write-Host "2. Executez: .\fix-auth-and-deploy.ps1" -ForegroundColor White
Write-Host ""
Write-Host "Ou manuellement:" -ForegroundColor Yellow
Write-Host "kubectl rollout restart deployment/stress-backend-test -n test" -ForegroundColor White
Write-Host "kubectl rollout restart deployment/stress-backend-prod -n production" -ForegroundColor White