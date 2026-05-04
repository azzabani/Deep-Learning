# Script pour lancer l'application en local avec Docker

Write-Host "=== LANCEMENT LOCAL AVEC DOCKER ===" -ForegroundColor Green
Write-Host ""

# Arreter les containers existants s'ils existent
Write-Host "Arret des containers existants..." -ForegroundColor Yellow
docker stop stress-backend-local stress-frontend-local 2>$null
docker rm stress-backend-local stress-frontend-local 2>$null

# Lancer le backend
Write-Host ""
Write-Host "Demarrage du backend..." -ForegroundColor Cyan
docker run -d `
    --name stress-backend-local `
    -p 8000:8000 `
    -e MODELS_DIR="/app/models" `
    -e LOG_LEVEL="INFO" `
    gcr.io/deeplearning-494313/stress-vocal-backend:latest

# Attendre que le backend demarre
Write-Host "Attente du demarrage du backend (10 secondes)..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Tester le backend
Write-Host ""
Write-Host "Test du backend..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -TimeoutSec 5 -UseBasicParsing
    Write-Host "✅ Backend OK: $($response.Content)" -ForegroundColor Green
} catch {
    Write-Host "❌ Backend non accessible: $($_.Exception.Message)" -ForegroundColor Red
}

# Lancer le frontend
Write-Host ""
Write-Host "Demarrage du frontend..." -ForegroundColor Cyan
docker run -d `
    --name stress-frontend-local `
    -p 8501:8501 `
    -e BACKEND_URL="http://host.docker.internal:8000" `
    gcr.io/deeplearning-494313/stress-vocal-frontend:latest

Write-Host ""
Write-Host "=== APPLICATION LOCALE DEMARREE ===" -ForegroundColor Green
Write-Host ""
Write-Host "URLs d'acces:" -ForegroundColor Yellow
Write-Host "- Backend API: http://localhost:8000" -ForegroundColor White
Write-Host "- Frontend Web: http://localhost:8501" -ForegroundColor White
Write-Host ""
Write-Host "Pour tester le backend:" -ForegroundColor Yellow
Write-Host "curl http://localhost:8000/health" -ForegroundColor Gray
Write-Host ""
Write-Host "Pour voir les logs:" -ForegroundColor Yellow
Write-Host "docker logs stress-backend-local" -ForegroundColor Gray
Write-Host "docker logs stress-frontend-local" -ForegroundColor Gray
Write-Host ""
Write-Host "Pour arreter:" -ForegroundColor Yellow
Write-Host "docker stop stress-backend-local stress-frontend-local" -ForegroundColor Gray