# 🚨 Guide de Correction Rapide - "Backend non disponible"

## 🎯 Problème Identifié
Vos pods backend dans les environnements TEST et PRODUCTION affichent "Backend non disponible" car :
1. Les modèles ML ne sont pas accessibles (volume `emptyDir` écrasait les modèles)
2. Ressources insuffisantes sur le cluster
3. Les health checks échouent sans les modèles

## ⚡ Solution Rapide (5 minutes)

### Étape 1 : Configuration de l'authentification GKE
```powershell
# Si vous avez des erreurs d'authentification
$env:USE_GKE_GCLOUD_AUTH_PLUGIN = "True"
.\setup-gke-auth.ps1
```

### Étape 2 : Diagnostic des problèmes
```powershell
.\diagnose-issues.ps1
```

### Étape 3 : Correction automatique
```powershell
.\fix-deployment.ps1
```

## 📊 Vérification du Succès

Après 2-3 minutes, vérifiez que tous les pods sont "Running" :
```powershell
kubectl get pods --all-namespaces | findstr stress
```

Résultat attendu :
```
dev          stress-backend-dev-xxx     1/1  Running  0  Xm
dev          stress-frontend-dev-xxx    1/1  Running  0  Xm
test         stress-backend-test-xxx    1/1  Running  0  Xm
test         stress-frontend-test-xxx   1/1  Running  0  Xm
production   stress-backend-prod-xxx    1/1  Running  0  Xm
production   stress-frontend-prod-xxx   1/1  Running  0  Xm
```

## 🌐 Test des Applications

Une fois tous les pods "Running", testez les URLs :

- **DEV** : http://34.35.14.195:8501 ✅ (déjà fonctionnel)
- **TEST** : http://34.35.71.225:8501 
- **PRODUCTION** : http://34.35.180.216:8501

## 🔍 Si le Problème Persiste

### Vérifier les logs d'un pod backend :
```powershell
# Pour TEST
kubectl logs -n test $(kubectl get pods -n test | findstr stress-backend | Select-Object -First 1).Split()[0]

# Pour PRODUCTION
kubectl logs -n production $(kubectl get pods -n production | findstr stress-backend | Select-Object -First 1).Split()[0]
```

### Tester l'endpoint de santé directement :
```powershell
# Port-forward vers un backend
kubectl port-forward -n test svc/stress-backend-service-test 8000:8000

# Dans un autre terminal
curl http://localhost:8000/health
```

## 📈 Changements Appliqués

1. **Suppression des volumes `emptyDir`** qui écrasaient les modèles
2. **Réduction des ressources** pour éviter les contraintes du cluster :
   - TEST Backend : 256Mi RAM, 100m CPU
   - PROD Backend : 128Mi RAM, 50m CPU
3. **Modèles intégrés** directement dans l'image Docker

## 🎉 Résultat Final

Après correction, vous aurez :
- ✅ **DEV** : 2 replicas fonctionnels
- ✅ **TEST** : 2 replicas fonctionnels  
- ✅ **PRODUCTION** : 3 replicas fonctionnels

Toutes les applications de détection de stress vocal seront accessibles et opérationnelles !

---

**⏱️ Temps estimé de correction : 5-10 minutes**
**🔧 Complexité : Automatisée via scripts**