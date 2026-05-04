# Script PowerShell pour configurer l'authentification GKE

Write-Host "🔐 Configuration de l'authentification GKE..." -ForegroundColor Yellow

# 1. Installer le plugin d'authentification GKE
Write-Host "📦 Installation du plugin gke-gcloud-auth-plugin..." -ForegroundColor Cyan
gcloud components install gke-gcloud-auth-plugin

# 2. Configurer kubectl pour utiliser le plugin
Write-Host "⚙️  Configuration de kubectl..." -ForegroundColor Cyan
gcloud container clusters get-credentials cluster-stress-vocal --zone=africa-south1-a --project=deeplearning-494313

# 3. Vérifier la connexion
Write-Host "✅ Test de connexion au cluster..." -ForegroundColor Cyan
kubectl cluster-info

Write-Host ""
Write-Host "🎯 Si vous voyez des erreurs d'authentification, exécutez :" -ForegroundColor Yellow
Write-Host '$env:USE_GKE_GCLOUD_AUTH_PLUGIN = "True"' -ForegroundColor White
Write-Host "puis relancez ce script." -ForegroundColor Yellow