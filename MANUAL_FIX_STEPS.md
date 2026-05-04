# 🔧 Étapes Manuelles de Correction

## Problèmes identifiés :
1. ✅ **Images Docker construites** (backend et frontend)
2. ❌ **Plugin GKE manquant** (`gke-gcloud-auth-plugin.exe`)
3. ❌ **Credentials Docker manquants** pour GCR

## 🚀 Solution Étape par Étape

### Étape 1 : Installer le plugin GKE
```powershell
gcloud components install gke-gcloud-auth-plugin
```

### Étape 2 : Configurer les variables d'environnement
```powershell
$env:USE_GKE_GCLOUD_AUTH_PLUGIN = "True"
```

### Étape 3 : Reconfigurer kubectl
```powershell
gcloud container clusters get-credentials cluster-stress-vocal --zone=africa-south1-a --project=deeplearning-494313
```

### Étape 4 : Configurer Docker pour GCR
```powershell
gcloud auth configure-docker
```

### Étape 5 : Tester la connexion
```powershell
kubectl cluster-info
```

### Étape 6 : Push des images vers GCR
```powershell
docker push gcr.io/deeplearning-494313/stress-vocal-backend:latest
docker push gcr.io/deeplearning-494313/stress-vocal-frontend:latest
```

### Étape 7 : Déployer les configurations corrigées
```powershell
kubectl apply -f kubernetes/test/ --validate=false
kubectl apply -f kubernetes/production/ --validate=false
```

### Étape 8 : Redémarrer les déploiements
```powershell
kubectl rollout restart deployment/stress-backend-test -n test
kubectl rollout restart deployment/stress-frontend-test -n test
kubectl rollout restart deployment/stress-backend-prod -n production
kubectl rollout restart deployment/stress-frontend-prod -n production
```

### Étape 9 : Vérifier le statut
```powershell
# Attendre 1-2 minutes puis vérifier
kubectl get pods --all-namespaces | findstr stress
kubectl get services --all-namespaces | findstr stress
```

## 🎯 Résultat Attendu

Après ces étapes, vous devriez voir :

```
dev          stress-backend-dev-xxx     1/1  Running  0  Xm
dev          stress-frontend-dev-xxx    1/1  Running  0  Xm
test         stress-backend-test-xxx    1/1  Running  0  Xm
test         stress-frontend-test-xxx   1/1  Running  0  Xm
production   stress-backend-prod-xxx    1/1  Running  0  Xm
production   stress-frontend-prod-xxx   1/1  Running  0  Xm
```

## 🌐 URLs des Applications

- **DEV** : http://34.35.14.195:8501 ✅ (déjà fonctionnel)
- **TEST** : http://34.35.71.225:8501 
- **PRODUCTION** : http://34.35.180.216:8501

## 🔍 Dépannage

### Si kubectl ne fonctionne toujours pas :
```powershell
# Vérifier l'installation du plugin
gcloud components list | findstr gke-gcloud-auth-plugin

# Réinstaller si nécessaire
gcloud components update
```

### Si Docker push échoue :
```powershell
# Vérifier l'authentification
gcloud auth list
gcloud auth application-default login
```

### Si les pods restent en "Pending" :
```powershell
# Vérifier les ressources du cluster
kubectl describe nodes
kubectl get events --sort-by=.metadata.creationTimestamp
```

## ⚡ Script Automatique

Pour exécuter toutes ces étapes automatiquement :
```powershell
.\fix-auth-and-deploy.ps1
```