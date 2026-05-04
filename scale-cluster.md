# 🚀 Augmentation des Ressources du Cluster GKE

## Problème Identifié
Votre cluster n'a pas assez de ressources pour faire tourner :
- DEV : 2 replicas (✅ fonctionne)
- TEST : 2 replicas (❌ pods en Pending)
- PRODUCTION : 3 replicas (❌ pods en Pending/CrashLoopBackOff)

**Total requis** : 7 replicas backend + 7 replicas frontend = 14 pods

## 🔧 Solutions pour Augmenter les Ressources

### Option 1 : Via Google Cloud Console (Recommandée)

1. **Accédez à Google Cloud Console** : https://console.cloud.google.com
2. **Kubernetes Engine > Clusters**
3. **Cliquez sur votre cluster** : `cluster-stress-vocal`
4. **Onglet "Nœuds"** > Cliquez sur votre pool de nœuds
5. **Cliquez "Modifier"**
6. **Augmentez le nombre de nœuds** :
   - Minimum : 3 nœuds
   - Maximum : 5 nœuds
   - Ou fixe : 4 nœuds
7. **Enregistrer**

### Option 2 : Via gcloud CLI

```bash
# Augmenter le nombre de nœuds du cluster
gcloud container clusters resize cluster-stress-vocal \
    --num-nodes=4 \
    --zone=africa-south1-a \
    --project=deeplearning-494313
```

### Option 3 : Activer l'Autoscaling

```bash
# Activer l'autoscaling automatique
gcloud container clusters update cluster-stress-vocal \
    --enable-autoscaling \
    --min-nodes=2 \
    --max-nodes=6 \
    --zone=africa-south1-a \
    --project=deeplearning-494313
```

## 📊 Ressources Actuelles vs Requises

### Estimation des Besoins :
- **Par pod backend** : ~256Mi RAM, ~100m CPU
- **Par pod frontend** : ~128Mi RAM, ~50m CPU
- **Total pour 14 pods** : ~3.5Gi RAM, ~1.5 CPU

### Recommandation :
- **4 nœuds e2-standard-2** (2 vCPU, 8Gi RAM chacun)
- Ou **3 nœuds e2-standard-4** (4 vCPU, 16Gi RAM chacun)

## ⚡ Solution Temporaire (Sans Augmenter le Cluster)

Si vous ne pouvez pas augmenter le cluster maintenant, nous pouvons :

1. **Réduire temporairement les ressources** des pods :
   ```yaml
   resources:
     requests:
       memory: "128Mi"
       cpu: "50m"
     limits:
       memory: "256Mi"
       cpu: "100m"
   ```

2. **Déployer un environnement à la fois** :
   - D'abord TEST complet
   - Puis PRODUCTION complet
   - Garder DEV qui fonctionne

## 🎯 Après Augmentation du Cluster

Une fois les ressources augmentées :

```bash
# Forcer le redéploiement
kubectl rollout restart deployment/stress-backend-test -n test
kubectl rollout restart deployment/stress-backend-prod -n production

# Vérifier le statut
kubectl get pods --all-namespaces | grep stress
```

## 💰 Coût Estimé

- **Cluster actuel** : ~3 nœuds e2-standard-2 = ~$60-80/mois
- **Cluster étendu** : ~4-5 nœuds e2-standard-2 = ~$80-120/mois

L'augmentation coûtera environ $20-40/mois supplémentaires.