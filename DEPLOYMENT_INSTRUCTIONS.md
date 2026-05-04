# 🚀 Instructions de Déploiement GCP - Application Stress Vocal

## 📋 Informations du Projet
- **Projet GCP** : `deeplearning`
- **Cluster** : `cluster1`
- **Zone** : `us-central1-c` (à ajuster selon votre configuration)

## 🎯 Configuration des Environnements
- **DEV** : 2 replicas (backend + frontend)
- **TEST** : 2 replicas (backend + frontend)  
- **PRODUCTION** : 3 replicas (backend + frontend)

## 📝 Étapes de Déploiement

### 1. Prérequis
Assurez-vous d'avoir installé :
- Google Cloud SDK
- kubectl
- Docker

### 2. Configuration initiale GCP

```bash
# 1. Authentification
gcloud auth login

# 2. Configuration du projet
gcloud config set project deeplearning

# 3. Installation du plugin GKE
gcloud components install gke-gcloud-auth-plugin

# 4. Connexion au cluster (ajustez la zone si nécessaire)
gcloud container clusters get-credentials cluster1 --zone us-central1-c

# 5. Activation des services nécessaires
gcloud services enable containerregistry.googleapis.com
gcloud services enable container.googleapis.com

# 6. Configuration Docker pour GCR
gcloud auth configure-docker
```

### 3. Construction et Push des Images Docker

```bash
# Aller dans le répertoire du projet
cd projet-stress-vocal

# Construction et push de l'image backend
docker build -t gcr.io/deeplearning/stress-vocal-backend:latest ./backend/
docker push gcr.io/deeplearning/stress-vocal-backend:latest

# Construction et push de l'image frontend
docker build -t gcr.io/deeplearning/stress-vocal-frontend:latest ./frontend/
docker push gcr.io/deeplearning/stress-vocal-frontend:latest
```

### 4. Déploiement Kubernetes

```bash
# Création des namespaces
kubectl apply -f kubernetes/namespaces.yaml

# Déploiement environnement DEV (2 replicas)
kubectl apply -f kubernetes/dev/

# Déploiement environnement TEST (2 replicas)
kubectl apply -f kubernetes/test/

# Déploiement environnement PRODUCTION (3 replicas)
kubectl apply -f kubernetes/production/
```

### 5. Vérification des Déploiements

```bash
# Vérifier les pods et services DEV
kubectl get pods -n dev
kubectl get services -n dev

# Vérifier les pods et services TEST
kubectl get pods -n test
kubectl get services -n test

# Vérifier les pods et services PRODUCTION
kubectl get pods -n production
kubectl get services -n production
```

### 6. Obtenir les URLs d'accès

```bash
# URL DEV
kubectl get service stress-frontend-service-dev -n dev

# URL TEST
kubectl get service stress-frontend-service-test -n test

# URL PRODUCTION
kubectl get service stress-frontend-service-prod -n production
```

## 🌐 Accès aux Applications

Une fois déployées, vos applications seront accessibles via :

- **DEV** : `http://<EXTERNAL-IP-DEV>:8501`
- **TEST** : `http://<EXTERNAL-IP-TEST>:8501`
- **PRODUCTION** : `http://<EXTERNAL-IP-PROD>:8501`

## 📊 Monitoring et Logs

```bash
# Voir les logs d'un pod spécifique
kubectl logs <pod-name> -n <namespace>

# Suivre les logs en temps réel
kubectl logs -f <pod-name> -n <namespace>

# Décrire un pod pour diagnostiquer les problèmes
kubectl describe pod <pod-name> -n <namespace>
```

## 🔧 Commandes Utiles

```bash
# Redémarrer un déploiement
kubectl rollout restart deployment/<deployment-name> -n <namespace>

# Scaler un déploiement
kubectl scale deployment <deployment-name> --replicas=<number> -n <namespace>

# Supprimer un déploiement
kubectl delete -f kubernetes/<environment>/

# Supprimer tous les déploiements
kubectl delete -f kubernetes/dev/
kubectl delete -f kubernetes/test/
kubectl delete -f kubernetes/production/
kubectl delete -f kubernetes/namespaces.yaml
```

## 🚨 Dépannage

### Problèmes courants :

1. **Images non trouvées** : Vérifiez que les images sont bien poussées dans GCR
2. **Pods en erreur** : Vérifiez les logs avec `kubectl logs`
3. **Services inaccessibles** : Vérifiez que les LoadBalancers ont bien reçu une IP externe
4. **Problèmes de ressources** : Vérifiez que le cluster a suffisamment de ressources

### Commandes de diagnostic :

```bash
# État général du cluster
kubectl get nodes

# Événements récents
kubectl get events --sort-by=.metadata.creationTimestamp

# Utilisation des ressources
kubectl top nodes
kubectl top pods --all-namespaces
```

## 📈 Structure des Fichiers Créés

```
kubernetes/
├── namespaces.yaml
├── dev/
│   ├── configmap.yaml
│   ├── backend-deployment.yaml
│   └── frontend-deployment.yaml
├── test/
│   ├── configmap.yaml
│   ├── backend-deployment.yaml
│   └── frontend-deployment.yaml
└── production/
    ├── configmap.yaml
    ├── backend-deployment.yaml
    └── frontend-deployment.yaml
```

## ✅ Checklist de Déploiement

- [ ] Authentification GCP configurée
- [ ] Projet et cluster configurés
- [ ] Services GCP activés
- [ ] Docker configuré pour GCR
- [ ] Images construites et poussées
- [ ] Namespaces créés
- [ ] ConfigMaps déployées
- [ ] Déploiements backend créés
- [ ] Déploiements frontend créés
- [ ] Services exposés
- [ ] IPs externes assignées
- [ ] Applications accessibles

## 🎉 Félicitations !

Votre application Stress Vocal est maintenant déployée sur Google Cloud Platform avec 3 environnements distincts !

---

## 🔧 Résolution des problèmes "Backend non disponible"

### Problèmes identifiés :
1. **Modèles manquants** : Les pods utilisaient un volume `emptyDir` qui écrasait les modèles
2. **Ressources insuffisantes** : Le cluster n'avait pas assez de CPU/mémoire
3. **Health checks échouent** : Sans modèles, l'endpoint `/health` ne peut pas se charger

### Solutions appliquées :

#### 1. Correction des déploiements Kubernetes
- Suppression des volumes `emptyDir` qui écrasaient les modèles
- Réduction des ressources demandées pour éviter les contraintes du cluster
- Les modèles sont maintenant intégrés directement dans l'image Docker

#### 2. Scripts de correction automatique

**Diagnostic des problèmes :**
```bash
chmod +x diagnose-issues.sh
./diagnose-issues.sh
```

**Configuration de l'authentification GKE :**
```bash
chmod +x setup-gke-auth.sh
./setup-gke-auth.sh
```

**Correction complète du déploiement :**
```bash
chmod +x fix-deployment.sh
./fix-deployment.sh
```

#### 3. Vérification manuelle

**Vérifier les pods :**
```bash
kubectl get pods --all-namespaces | grep stress
```

**Vérifier les services :**
```bash
kubectl get services --all-namespaces | grep stress
```

**Tester l'endpoint de santé :**
```bash
# Pour TEST
kubectl port-forward -n test svc/stress-backend-service-test 8000:8000
curl http://localhost:8000/health

# Pour PRODUCTION  
kubectl port-forward -n production svc/stress-backend-service-prod 8000:8000
curl http://localhost:8000/health
```

#### 4. Accès aux applications corrigées

Une fois les corrections appliquées, les applications seront disponibles à :

- **DEV** : http://34.35.14.195:8501 (déjà fonctionnel ✅)
- **TEST** : http://34.35.71.225:8501 
- **PRODUCTION** : http://34.35.180.216:8501

### Ressources optimisées

Les nouvelles configurations utilisent des ressources réduites :

**Backend :**
- TEST : 256Mi RAM, 100m CPU (limite : 512Mi, 250m)
- PRODUCTION : 128Mi RAM, 50m CPU (limite : 256Mi, 100m)

**Frontend :**
- Inchangé : ressources minimales déjà optimisées

### Étapes de correction rapide

1. **Exécuter le script de correction :**
   ```bash
   chmod +x fix-deployment.sh
   ./fix-deployment.sh
   ```

2. **Attendre que les pods redémarrent :**
   ```bash
   kubectl get pods --all-namespaces | grep stress
   ```

3. **Tester les applications :**
   - TEST : http://34.35.71.225:8501
   - PRODUCTION : http://34.35.180.216:8501

### Logs utiles pour le debugging

```bash
# Voir les logs d'un pod backend en erreur
kubectl logs -n test $(kubectl get pods -n test | grep stress-backend | head -1 | awk '{print $1}')

# Voir les événements récents
kubectl get events --all-namespaces --sort-by='.lastTimestamp' | tail -10
```