# Script PowerShell pour corriger le deploiement avec les modeles integres

Write-Host "Correction du deploiement Kubernetes..." -ForegroundColor Yellow

# 1. Supprimer les anciens pods en erreur
Write-Host "Suppression des pods en erreur..." -ForegroundColor Cyan
kubectl delete pods -n test --field-selector=status.phase=Failed
kubectl delete pods -n production --field-selector=status.phase=Failed

# 2. Reconstruire et pousser les images avec les modeles
Write-Host "Reconstruction des images Docker..." -ForegroundColor Cyan
docker build -t gcr.io/deeplearning-494313/stress-vocal-backend:latest ./backend
docker build -t gcr.io/deeplearning-494313/stress-vocal-frontend:latest ./frontend

Write-Host "Push des nouvelles images..." -ForegroundColor Cyan
docker push gcr.io/deeplearning-494313/stress-vocal-backend:latest
docker push gcr.io/deeplearning-494313/stress-vocal-frontend:latest

# 3. Redeployer les configurations corrigees
Write-Host "Redeploiement des configurations..." -ForegroundColor Cyan
kubectl apply -f kubernetes/test/
kubectl apply -f kubernetes/production/

# 4. Redemarrer les deploiements pour forcer l'utilisation des nouvelles images
Write-Host "Redemarrage des deploiements..." -ForegroundColor Cyan
kubectl rollout restart deployment/stress-backend-test -n test
kubectl rollout restart deployment/stress-frontend-test -n test
kubectl rollout restart deployment/stress-backend-prod -n production
kubectl rollout restart deployment/stress-frontend-prod -n production

Write-Host "Correction terminee ! Verification du statut..." -ForegroundColor Green
Write-Host ""
Write-Host "Statut des pods :" -ForegroundColor Yellow
kubectl get pods --all-namespaces | findstr stress

Write-Host ""
Write-Host "Services disponibles :" -ForegroundColor Yellow
kubectl get services --all-namespaces | findstr stress

Write-Host ""
Write-Host "Pour verifier les logs d'un pod :" -ForegroundColor Yellow
Write-Host "kubectl logs <pod-name> -n <namespace>" -ForegroundColor White