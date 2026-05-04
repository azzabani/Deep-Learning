# Script pour corriger l'authentification et deployer

Write-Host "=== CORRECTION DE L'AUTHENTIFICATION ET DEPLOIEMENT ===" -ForegroundColor Yellow
Write-Host ""

# Etape 1: Installer le plugin GKE
Write-Host "Etape 1: Installation du plugin GKE..." -ForegroundColor Cyan
try {
    gcloud components install gke-gcloud-auth-plugin --quiet
    Write-Host "Plugin GKE installe avec succes" -ForegroundColor Green
} catch {
    Write-Host "Erreur lors de l'installation du plugin GKE" -ForegroundColor Red
    Write-Host "Veuillez executer manuellement: gcloud components install gke-gcloud-auth-plugin" -ForegroundColor Yellow
}

# Etape 2: Configurer les variables d'environnement
Write-Host ""
Write-Host "Etape 2: Configuration des variables d'environnement..." -ForegroundColor Cyan
$env:USE_GKE_GCLOUD_AUTH_PLUGIN = "True"
Write-Host "Variable USE_GKE_GCLOUD_AUTH_PLUGIN definie" -ForegroundColor Green

# Etape 3: Reconfigurer kubectl
Write-Host ""
Write-Host "Etape 3: Reconfiguration de kubectl..." -ForegroundColor Cyan
try {
    gcloud container clusters get-credentials cluster-stress-vocal --zone=africa-south1-a --project=deeplearning-494313
    Write-Host "kubectl reconfigure avec succes" -ForegroundColor Green
} catch {
    Write-Host "Erreur lors de la reconfiguration de kubectl" -ForegroundColor Red
}

# Etape 4: Configurer Docker pour GCR
Write-Host ""
Write-Host "Etape 4: Configuration de Docker pour GCR..." -ForegroundColor Cyan
try {
    gcloud auth configure-docker --quiet
    Write-Host "Docker configure pour GCR" -ForegroundColor Green
} catch {
    Write-Host "Erreur lors de la configuration Docker" -ForegroundColor Red
}

# Etape 5: Tester la connexion
Write-Host ""
Write-Host "Etape 5: Test de la connexion au cluster..." -ForegroundColor Cyan
try {
    kubectl cluster-info --request-timeout=10s
    Write-Host "Connexion au cluster reussie" -ForegroundColor Green
} catch {
    Write-Host "Impossible de se connecter au cluster" -ForegroundColor Red
    Write-Host "Veuillez verifier votre configuration GCP" -ForegroundColor Yellow
    return
}

# Etape 6: Push des images (si necessaire)
Write-Host ""
Write-Host "Etape 6: Push des images vers GCR..." -ForegroundColor Cyan
try {
    docker push gcr.io/deeplearning-494313/stress-vocal-backend:latest
    docker push gcr.io/deeplearning-494313/stress-vocal-frontend:latest
    Write-Host "Images pushees avec succes" -ForegroundColor Green
} catch {
    Write-Host "Erreur lors du push des images" -ForegroundColor Red
}

# Etape 7: Deploiement des configurations
Write-Host ""
Write-Host "Etape 7: Deploiement des configurations..." -ForegroundColor Cyan
try {
    kubectl apply -f kubernetes/test/ --validate=false
    kubectl apply -f kubernetes/production/ --validate=false
    Write-Host "Configurations deployees" -ForegroundColor Green
} catch {
    Write-Host "Erreur lors du deploiement" -ForegroundColor Red
}

# Etape 8: Redemarrage des deploiements
Write-Host ""
Write-Host "Etape 8: Redemarrage des deploiements..." -ForegroundColor Cyan
try {
    kubectl rollout restart deployment/stress-backend-test -n test
    kubectl rollout restart deployment/stress-frontend-test -n test
    kubectl rollout restart deployment/stress-backend-prod -n production
    kubectl rollout restart deployment/stress-frontend-prod -n production
    Write-Host "Deploiements redemarres" -ForegroundColor Green
} catch {
    Write-Host "Erreur lors du redemarrage" -ForegroundColor Red
}

# Etape 9: Verification finale
Write-Host ""
Write-Host "Etape 9: Verification finale..." -ForegroundColor Cyan
Write-Host "Attente de 30 secondes pour que les pods demarrent..." -ForegroundColor Yellow
Start-Sleep -Seconds 30

Write-Host ""
Write-Host "Statut des pods:" -ForegroundColor Yellow
kubectl get pods --all-namespaces | findstr stress

Write-Host ""
Write-Host "Services disponibles:" -ForegroundColor Yellow
kubectl get services --all-namespaces | findstr stress

Write-Host ""
Write-Host "=== DEPLOIEMENT TERMINE ===" -ForegroundColor Green
Write-Host "Testez vos applications:" -ForegroundColor Yellow
Write-Host "- DEV: http://34.35.14.195:8501" -ForegroundColor White
Write-Host "- TEST: http://34.35.71.225:8501" -ForegroundColor White  
Write-Host "- PRODUCTION: http://34.35.180.216:8501" -ForegroundColor White