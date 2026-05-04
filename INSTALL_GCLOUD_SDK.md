# 🔧 Installation et Configuration de Google Cloud SDK

## Problème Identifié
La commande `gcloud` n'est pas reconnue, ce qui signifie que Google Cloud SDK n'est pas installé ou pas dans le PATH.

## 🚀 Solution : Installation de Google Cloud SDK

### Option 1 : Installation via l'installateur Windows

1. **Télécharger l'installateur** :
   - Allez sur : https://cloud.google.com/sdk/docs/install
   - Téléchargez "Google Cloud CLI installer for Windows"

2. **Exécuter l'installateur** :
   - Lancez le fichier `.exe` téléchargé
   - Suivez les instructions d'installation
   - ✅ Cochez "Add gcloud to my PATH"
   - ✅ Cochez "Run 'gcloud init'"

3. **Redémarrer PowerShell** après l'installation

### Option 2 : Installation via Chocolatey (si installé)

```powershell
choco install gcloudsdk
```

### Option 3 : Installation manuelle

1. Téléchargez l'archive ZIP depuis le site Google Cloud
2. Extrayez dans `C:\Program Files\Google\Cloud SDK\`
3. Ajoutez au PATH : `C:\Program Files\Google\Cloud SDK\google-cloud-sdk\bin`

## 🔑 Configuration Après Installation

### 1. Vérifier l'installation
```powershell
gcloud --version
```

### 2. Authentification
```powershell
gcloud auth login
```

### 3. Configuration du projet
```powershell
gcloud config set project deeplearning-494313
```

### 4. Installation du plugin GKE
```powershell
gcloud components install gke-gcloud-auth-plugin
```

### 5. Configuration de kubectl
```powershell
gcloud container clusters get-credentials cluster-stress-vocal --zone=africa-south1-a --project=deeplearning-494313
```

### 6. Configuration Docker
```powershell
gcloud auth configure-docker
```

## ✅ Test de Fonctionnement

Après installation et configuration, testez :

```powershell
# Test gcloud
gcloud auth list

# Test kubectl
kubectl cluster-info

# Test Docker
docker images | findstr gcr.io
```

## 🚀 Une Fois Configuré

Exécutez le script de correction :
```powershell
.\fix-auth-and-deploy.ps1
```

Ou suivez les étapes manuelles dans `MANUAL_FIX_STEPS.md`

## 🎯 Résultat Final Attendu

Une fois Google Cloud SDK installé et configuré, vous pourrez :
- ✅ Pousser les images vers GCR
- ✅ Déployer les configurations Kubernetes
- ✅ Accéder aux 3 environnements :
  - DEV : http://34.35.14.195:8501
  - TEST : http://34.35.71.225:8501
  - PRODUCTION : http://34.35.180.216:8501

## 📞 Support

Si vous rencontrez des problèmes :
1. Vérifiez que `gcloud` est dans votre PATH
2. Redémarrez PowerShell après installation
3. Vérifiez les permissions d'administrateur si nécessaire