# 🎤 Détection de Stress Vocal - Déploiement Cloud Native

Application d'intelligence artificielle pour la détection de stress dans la voix, déployée sur Google Cloud Platform avec Docker et Kubernetes.

## 📋 Description

Cette application utilise des techniques de machine learning pour analyser des enregistrements vocaux et détecter le niveau de stress. Elle est construite avec une architecture microservices et déployée sur Google Kubernetes Engine (GKE).

## 🏗️ Architecture

- **Backend** : FastAPI avec modèles PyTorch pour l'analyse ML
- **Frontend** : Streamlit pour l'interface utilisateur web
- **Conteneurisation** : Docker avec images optimisées
- **Orchestration** : Kubernetes sur Google Cloud Platform
- **Registry** : Google Container Registry (GCR)

## 🚀 Déploiement

### Prérequis
- Docker
- Google Cloud SDK
- kubectl
- Compte GCP avec projet configuré

### Déploiement local
```bash
# Lancer avec Docker Compose
docker-compose up --build

# Accès
# Frontend: http://localhost:8501
# Backend API: http://localhost:8000
```

### Déploiement sur GCP
```bash
# Script de déploiement automatisé
chmod +x deploy-to-gcp.sh
./deploy-to-gcp.sh
```

## 📁 Structure du projet

```
├── backend/                 # API FastAPI
│   ├── main.py             # Application principale
│   ├── Dockerfile          # Image Docker backend
│   ├── requirements.txt    # Dépendances Python
│   └── models/            # Modèles ML pré-entraînés
├── frontend/               # Interface Streamlit
│   ├── app.py             # Application web
│   ├── Dockerfile         # Image Docker frontend
│   └── requirements.txt   # Dépendances Python
├── kubernetes/            # Configurations K8s
│   ├── namespaces.yaml   # Environnements
│   ├── dev/              # Configuration développement
│   ├── test/             # Configuration test
│   └── production/       # Configuration production
├── notebooks/            # Notebooks Jupyter d'analyse
├── data/                # Données d'entraînement
├── reports/             # Rapports et visualisations
└── docker-compose.yml   # Orchestration locale
```

## 🔧 Technologies utilisées

- **ML/AI** : PyTorch, scikit-learn, librosa
- **Backend** : FastAPI, uvicorn
- **Frontend** : Streamlit
- **Conteneurisation** : Docker, Docker Compose
- **Orchestration** : Kubernetes, Google Kubernetes Engine
- **Cloud** : Google Cloud Platform
- **CI/CD** : Scripts de déploiement automatisés

## 📊 Modèles ML

L'application utilise plusieurs modèles de machine learning :
- **MLP (Multi-Layer Perceptron)** : Modèle de base
- **CNN 1D** : Analyse des séquences temporelles
- **Transfer Learning** : Modèle pré-entraîné optimisé

## 🌐 Environnements

- **DEV** : Développement et tests (2 replicas)
- **TEST** : Tests d'intégration (2 replicas)
- **PRODUCTION** : Application live (3 replicas)

## 📈 Monitoring

- Health checks automatiques
- Métriques de performance
- Logs centralisés avec Google Cloud Operations
- Auto-scaling basé sur la charge CPU

## 🔒 Sécurité

- Images Docker basées sur des distributions minimales
- Secrets gérés via Kubernetes Secrets
- Network policies pour l'isolation
- Scan de vulnérabilités automatique

## 📝 Documentation

- [Rapport technique complet](RAPPORT_PROJET_CLOUD.md)
- [Instructions de déploiement](DEPLOYMENT_INSTRUCTIONS.md)
- [Guide de dépannage](QUICK_FIX_GUIDE.md)

## 🤝 Contribution

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add some AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 👨‍💻 Auteur

**Azza Bani**
- GitHub: [@azzabani](https://github.com/azzabani)

## 🙏 Remerciements

- Google Cloud Platform pour l'infrastructure
- Communauté open source pour les outils utilisés
- Équipe de recherche pour les données d'entraînement