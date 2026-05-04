# ── Backend — FastAPI ──────────────────────────────────────────────
FROM python:3.11-slim

# Dépendances système minimales — libsndfile1 pour WAV, pas besoin de praat système
# (praat-parselmouth est un binding Python autonome)
RUN apt-get update && apt-get install -y --no-install-recommends \
        libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Installer les dépendances Python (torch CPU-only ~250MB)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code source
COPY main.py .

# Copier les modèles dans l'image
COPY models /app/models
ENV MODELS_DIR=/app/models

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
