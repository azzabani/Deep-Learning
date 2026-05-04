# backend/main.py
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import torch
import torch.nn as nn
import joblib
import numpy as np
import pandas as pd
import parselmouth
from parselmouth.praat import call
import librosa
import tempfile
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Vocal Stress Detection API",
    description="API de détection du stress vocal par deep learning",
    version="3.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# Features
# ============================================
FEATURES_FINAL = [
    "dur", "wpm", "meanF0", "minF0", "maxF0", "sdF0",
    "F1", "F2", "F3", "F4", "deltaF", "deltaF_VTL",
    "vowels_F1", "vowels_F2", "vowels_F3", "vowels_F4",
    "vowels_deltaF", "vowels_deltaF_VTL",
    "JitterPC", "ShimmerPC", "HNR", "sdHNR", "num_formants",
    "Speaker_Cortisol", "Speaker_height_cm", "Speaker_weight_kg"
]

# ============================================
# Architectures
# ============================================
class StressMLPV2(nn.Module):
    def __init__(self, input_dim):
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(input_dim, 128), nn.BatchNorm1d(128), nn.ReLU(), nn.Dropout(0.4),
            nn.Linear(128, 64),  nn.BatchNorm1d(64),  nn.ReLU(), nn.Dropout(0.3),
            nn.Linear(64, 32),   nn.BatchNorm1d(32),  nn.ReLU(), nn.Dropout(0.2),
            nn.Linear(32, 1),    nn.Sigmoid()
        )
    def forward(self, x):
        return self.network(x)


class TransferStressModel(nn.Module):
    def __init__(self, input_dim=26, proj_dim=768):
        super().__init__()
        self.feature_extractor = nn.Sequential(
            nn.Linear(input_dim, 256), nn.BatchNorm1d(256), nn.ReLU(), nn.Dropout(0.3),
            nn.Linear(256, proj_dim),  nn.BatchNorm1d(proj_dim), nn.ReLU(),
        )
        self.classifier = nn.Sequential(
            nn.Linear(proj_dim, 128), nn.BatchNorm1d(128), nn.ReLU(), nn.Dropout(0.4),
            nn.Linear(128, 32), nn.ReLU(), nn.Dropout(0.2),
            nn.Linear(32, 1),   nn.Sigmoid()
        )
    def forward(self, x):
        return self.classifier(self.feature_extractor(x))


class StressCNN1D(nn.Module):
    def __init__(self, input_dim=26, seq_length=5, dropout_rate=0.3):
        super().__init__()
        self.seq_length = seq_length
        self.conv_block1 = nn.Sequential(
            nn.Conv1d(1, 32, kernel_size=3, padding=1), nn.BatchNorm1d(32),
            nn.ReLU(), nn.MaxPool1d(2)
        )
        self.conv_block2 = nn.Sequential(
            nn.Conv1d(32, 64, kernel_size=3, padding=1), nn.BatchNorm1d(64),
            nn.ReLU(), nn.MaxPool1d(2)
        )
        self.conv_block3 = nn.Sequential(
            nn.Conv1d(64, 128, kernel_size=3, padding=1), nn.BatchNorm1d(128),
            nn.ReLU(), nn.AdaptiveAvgPool1d(8)
        )
        self.classifier = nn.Sequential(
            nn.Dropout(dropout_rate),
            nn.Linear(128 * 8, 64), nn.ReLU(),
            nn.Dropout(dropout_rate / 2),
            nn.Linear(64, 32), nn.ReLU(),
            nn.Linear(32, 1),  nn.Sigmoid()
        )
    def forward(self, x):
        b = x.shape[0]
        x = x.view(b, 1, -1)
        x = self.conv_block1(x)
        x = self.conv_block2(x)
        x = self.conv_block3(x)
        x = x.view(x.size(0), -1)
        return self.classifier(x).squeeze(-1)


# ============================================
# Chargement des modèles au démarrage
# ============================================
MODELS: dict = {}
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
MODELS_DIR = os.environ.get("MODELS_DIR", "/app/models")


def load_models():
    global MODELS
    logger.info(f"Chargement des modèles depuis {MODELS_DIR} sur {DEVICE}")

    try:
        m = StressMLPV2(input_dim=len(FEATURES_FINAL)).to(DEVICE)
        m.load_state_dict(torch.load(
            os.path.join(MODELS_DIR, "stress_mlp_v2.pth"), map_location=DEVICE))
        m.eval()
        s = joblib.load(os.path.join(MODELS_DIR, "scaler_v2.pkl"))
        MODELS["MLP V2"] = {"model": m, "scaler": s, "auc": 0.850}
        logger.info("✅ MLP V2 chargé")
    except Exception as e:
        logger.warning(f"⚠️  MLP V2 non chargé : {e}")

    try:
        m = TransferStressModel(input_dim=len(FEATURES_FINAL)).to(DEVICE)
        m.load_state_dict(torch.load(
            os.path.join(MODELS_DIR, "stress_transfer_v3.pth"), map_location=DEVICE))
        m.eval()
        s = joblib.load(os.path.join(MODELS_DIR, "scaler_v3.pkl"))
        MODELS["Transfer Learning V3"] = {"model": m, "scaler": s, "auc": 0.950}
        logger.info("✅ Transfer Learning V3 chargé")
    except Exception as e:
        logger.warning(f"⚠️  Transfer Learning V3 non chargé : {e}")

    try:
        m = StressCNN1D(input_dim=len(FEATURES_FINAL)).to(DEVICE)
        m.load_state_dict(torch.load(
            os.path.join(MODELS_DIR, "stress_cnn_v1.pth"), map_location=DEVICE))
        m.eval()
        s = joblib.load(os.path.join(MODELS_DIR, "scaler_v2.pkl"))
        MODELS["CNN 1D"] = {"model": m, "scaler": s, "auc": 0.550}
        logger.info("✅ CNN 1D chargé")
    except Exception as e:
        logger.warning(f"⚠️  CNN 1D non chargé : {e}")

    if not MODELS:
        raise RuntimeError("Aucun modèle n'a pu être chargé.")


@app.on_event("startup")
async def startup_event():
    load_models()


# ============================================
# Extraction features
# ============================================
def extract_features(audio_path: str) -> dict:
    y, sr = librosa.load(audio_path, sr=None)
    duration = librosa.get_duration(y=y, sr=sr)
    snd = parselmouth.Sound(audio_path)

    pitch = call(snd, "To Pitch", 0.0, 75, 600)
    f0_values = pitch.selected_array["frequency"]
    f0_values = f0_values[f0_values > 0]
    meanF0 = float(np.mean(f0_values)) if len(f0_values) > 0 else 0.0
    minF0  = float(np.min(f0_values))  if len(f0_values) > 0 else 0.0
    maxF0  = float(np.max(f0_values))  if len(f0_values) > 0 else 0.0
    sdF0   = float(np.std(f0_values))  if len(f0_values) > 0 else 0.0

    formants   = call(snd, "To Formant (burg)", 0.0, 5, 5500, 0.025, 50)
    num_frames = call(formants, "Get number of frames")
    f1_list, f2_list, f3_list, f4_list = [], [], [], []
    for i in range(1, num_frames + 1):
        t = call(formants, "Get time from frame number", i)
        f1_list.append(call(formants, "Get value at time", 1, t, "hertz", "linear"))
        f2_list.append(call(formants, "Get value at time", 2, t, "hertz", "linear"))
        f3_list.append(call(formants, "Get value at time", 3, t, "hertz", "linear"))
        f4_list.append(call(formants, "Get value at time", 4, t, "hertz", "linear"))

    F1 = float(np.nanmean(f1_list))
    F2 = float(np.nanmean(f2_list))
    F3 = float(np.nanmean(f3_list))
    F4 = float(np.nanmean(f4_list))
    deltaF     = float(np.mean([F2 - F1, F3 - F2, F4 - F3]))
    deltaF_VTL = deltaF / 1000.0

    harmonicity = call(snd, "To Harmonicity (cc)", 0.01, 75, 0.1, 1.0)
    HNR   = float(call(harmonicity, "Get mean", 0, 0))
    sdHNR = float(call(harmonicity, "Get standard deviation", 0, 0))

    point_process = call(snd, "To PointProcess (periodic, cc)", 75, 600)
    jitter_local  = call(point_process, "Get jitter (local)", 0, 0, 0.0001, 0.02, 1.3)
    jitter_rap    = call(point_process, "Get jitter (rap)",   0, 0, 0.0001, 0.02, 1.3)
    shimmer_local = call([snd, point_process], "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
    shimmer_apq3  = call([snd, point_process], "Get shimmer (apq3)",  0, 0, 0.0001, 0.02, 1.3, 1.6)
    JitterPC  = (jitter_local + jitter_rap) / 2.0
    ShimmerPC = (shimmer_local + shimmer_apq3) / 2.0

    return {
        "dur": float(duration), "wpm": 150.0,
        "meanF0": meanF0, "minF0": minF0, "maxF0": maxF0, "sdF0": sdF0,
        "F1": F1, "F2": F2, "F3": F3, "F4": F4,
        "deltaF": deltaF, "deltaF_VTL": deltaF_VTL,
        "vowels_F1": F1 * 0.9,  "vowels_F2": F2 * 0.95,
        "vowels_F3": F3 * 0.97, "vowels_F4": F4 * 0.98,
        "vowels_deltaF": deltaF * 0.95,
        "vowels_deltaF_VTL": deltaF_VTL * 0.95,
        "JitterPC": float(JitterPC), "ShimmerPC": float(ShimmerPC),
        "HNR": HNR, "sdHNR": sdHNR, "num_formants": 5.0,
        "Speaker_Cortisol": 6.0,
        "Speaker_height_cm": 165.0,
        "Speaker_weight_kg": 53.6,
    }


# ============================================
# Routes
# ============================================
@app.get("/health")
def health():
    return {
        "status": "ok",
        "models_loaded": list(MODELS.keys()),
        "device": str(DEVICE),
    }


@app.get("/models")
def get_models():
    return [
        {"name": name, "auc": info["auc"]}
        for name, info in MODELS.items()
    ]


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".wav"):
        raise HTTPException(status_code=400, detail="Seuls les fichiers WAV sont acceptés.")

    if not MODELS:
        raise HTTPException(status_code=503, detail="Aucun modèle disponible.")

    # Sauvegarde temporaire
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        features = extract_features(tmp_path)
        X = pd.DataFrame([features])[FEATURES_FINAL].values

        # Meilleur modèle (AUC max)
        best_name = max(MODELS, key=lambda k: MODELS[k]["auc"])

        results = []
        for name, info in MODELS.items():
            X_scaled = info["scaler"].transform(X)
            with torch.no_grad():
                out = info["model"](torch.FloatTensor(X_scaled).to(DEVICE))
                prob = float(out.squeeze().cpu().numpy())
            results.append({
                "model": name,
                "auc": info["auc"],
                "probability": round(prob, 4),
                "is_stress": prob > 0.5,
                "is_best": name == best_name,
            })

        best_result = next(r for r in results if r["is_best"])

        return {
            "best_model": best_name,
            "probability": best_result["probability"],
            "is_stress": best_result["is_stress"],
            "label": "STRESS DÉTECTÉ" if best_result["is_stress"] else "VOIX CALME",
            "all_models": results,
            "features": {k: round(v, 4) for k, v in features.items()},
        }

    except Exception as e:
        logger.error(f"Erreur prédiction : {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
