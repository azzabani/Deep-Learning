# 🐳 Déploiement Docker — Vocal Stress AI

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   Docker Network                     │
│                                                     │
│  ┌──────────────────┐      ┌──────────────────────┐ │
│  │   FRONTEND       │      │   BACKEND            │ │
│  │   Streamlit      │─────▶│   FastAPI            │ │
│  │   :8501          │ HTTP │   :8000              │ │
│  └──────────────────┘      └──────────────────────┘ │
│                                      │               │
│                              ┌───────▼──────┐        │
│                              │  models/     │        │
│                              │  (volume)    │        │
│                              └──────────────┘        │
└─────────────────────────────────────────────────────┘
```

## Démarrage rapide

```bash
# Build + démarrage
docker compose up --build

# En arrière-plan
docker compose up --build -d
```

## URLs

| Service  | URL                          |
|----------|------------------------------|
| Frontend | http://localhost:8501        |
| Backend  | http://localhost:8000        |
| API Docs | http://localhost:8000/docs   |
| Health   | http://localhost:8000/health |

## Commandes utiles

```bash
# Voir les logs en temps réel
docker compose logs -f

# Logs d'un seul service
docker compose logs -f backend
docker compose logs -f frontend

# Arrêter
docker compose down

# Rebuild un seul service
docker compose build backend
docker compose up -d backend

# Statut des conteneurs
docker compose ps
```

## Endpoints API Backend

| Méthode | Route      | Description                        |
|---------|------------|------------------------------------|
| GET     | /health    | Statut + modèles chargés           |
| GET     | /models    | Liste des modèles disponibles      |
| POST    | /predict   | Analyse d'un fichier WAV           |
| GET     | /docs      | Documentation Swagger interactive  |

### Exemple d'appel direct au backend

```bash
curl -X POST http://localhost:8000/predict \
  -F "file=@mon_audio.wav"
```

## Structure des fichiers

```
.
├── backend/
│   ├── Dockerfile
│   ├── main.py          # FastAPI + modèles + extraction features
│   └── requirements.txt
├── frontend/
│   ├── Dockerfile
│   ├── app.py           # Streamlit UI (appelle le backend)
│   └── requirements.txt
├── models/              # Monté en volume read-only dans le backend
│   ├── stress_mlp_v2.pth
│   ├── stress_transfer_v3.pth
│   ├── stress_cnn_v1.pth
│   ├── scaler_v2.pkl
│   └── scaler_v3.pkl
├── docker-compose.yml
└── .dockerignore
```
