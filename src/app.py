# src/app.py
import streamlit as st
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

# ============================================
# Configuration
# ============================================
st.set_page_config(
    page_title="Détection du Stress Vocal",
    page_icon="🎤",
    layout="wide"
)

# ============================================
# CSS — Thème Glassmorphism Clair & Lisible
# ============================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* ── Reset & base ── */
*, *::before, *::after { box-sizing: border-box; }

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
    color: #1e293b !important;
}

/* ── Fond général — dégradé pastel lumineux ── */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #e0e7ff 0%, #f0fdf4 40%, #fdf4ff 70%, #e0f2fe 100%);
    min-height: 100vh;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: rgba(255,255,255,0.75) !important;
    backdrop-filter: blur(20px);
    border-right: 1px solid rgba(99,102,241,0.15) !important;
    box-shadow: 4px 0 24px rgba(99,102,241,0.08);
}
[data-testid="stSidebar"] * { color: #1e293b !important; }
[data-testid="stSidebarContent"] { padding-top: 1.5rem; }

/* ── Header ── */
[data-testid="stHeader"] { background: transparent !important; }

/* ── Titre principal ── */
.main-title {
    text-align: center;
    font-size: 2.8rem;
    font-weight: 800;
    letter-spacing: -0.5px;
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 40%, #06b6d4 100%);
    background-size: 200% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: shimmer 4s linear infinite;
    margin-bottom: 0.3rem;
    line-height: 1.2;
}
.main-subtitle {
    text-align: center;
    color: #64748b;
    font-size: 1.05rem;
    font-weight: 500;
    margin-bottom: 1.5rem;
}
@keyframes shimmer {
    0%   { background-position: 0% center; }
    100% { background-position: 200% center; }
}

/* ── Ondes sonores animées ── */
.sound-wave {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 5px;
    height: 52px;
    margin: 0.8rem auto;
}
.sound-wave span {
    display: inline-block;
    width: 5px;
    border-radius: 4px;
    background: linear-gradient(180deg, #6366f1, #06b6d4);
    animation: wave 1.3s ease-in-out infinite;
    box-shadow: 0 0 6px rgba(99,102,241,0.4);
}
.sound-wave span:nth-child(1)  { height: 10px; animation-delay: 0.00s; }
.sound-wave span:nth-child(2)  { height: 22px; animation-delay: 0.10s; }
.sound-wave span:nth-child(3)  { height: 36px; animation-delay: 0.20s; }
.sound-wave span:nth-child(4)  { height: 18px; animation-delay: 0.30s; }
.sound-wave span:nth-child(5)  { height: 44px; animation-delay: 0.40s; }
.sound-wave span:nth-child(6)  { height: 52px; animation-delay: 0.50s; }
.sound-wave span:nth-child(7)  { height: 44px; animation-delay: 0.40s; }
.sound-wave span:nth-child(8)  { height: 18px; animation-delay: 0.30s; }
.sound-wave span:nth-child(9)  { height: 36px; animation-delay: 0.20s; }
.sound-wave span:nth-child(10) { height: 22px; animation-delay: 0.10s; }
.sound-wave span:nth-child(11) { height: 10px; animation-delay: 0.00s; }
@keyframes wave {
    0%, 100% { transform: scaleY(0.35); opacity: 0.5; }
    50%       { transform: scaleY(1.00); opacity: 1.0; }
}

/* ── Carte résultat ── */
.result-card {
    border-radius: 20px;
    padding: 2rem 1.8rem;
    text-align: center;
    margin-bottom: 1rem;
    animation: fadeInUp 0.5s cubic-bezier(.22,.68,0,1.2);
    backdrop-filter: blur(12px);
}
.result-stress {
    background: linear-gradient(135deg, rgba(254,226,226,0.9), rgba(252,165,165,0.6));
    border: 2px solid #f87171;
    box-shadow: 0 8px 32px rgba(239,68,68,0.2), 0 2px 8px rgba(0,0,0,0.06);
}
.result-calm {
    background: linear-gradient(135deg, rgba(220,252,231,0.9), rgba(167,243,208,0.6));
    border: 2px solid #34d399;
    box-shadow: 0 8px 32px rgba(34,197,94,0.2), 0 2px 8px rgba(0,0,0,0.06);
}
.result-card h2 {
    font-size: 1.9rem;
    font-weight: 800;
    margin: 0 0 0.4rem 0;
    color: #1e293b !important;
    letter-spacing: -0.3px;
}
.result-card p {
    font-size: 0.95rem;
    color: #475569 !important;
    margin: 0;
    font-weight: 500;
}
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(24px) scale(0.97); }
    to   { opacity: 1; transform: translateY(0)   scale(1.00); }
}

/* ── Barre de probabilité ── */
.prob-bar-wrap {
    background: rgba(226,232,240,0.8);
    border-radius: 999px;
    height: 12px;
    overflow: hidden;
    margin: 0.7rem 0;
    border: 1px solid rgba(148,163,184,0.3);
}
.prob-bar-fill {
    height: 100%;
    border-radius: 999px;
    animation: barGrow 1.2s cubic-bezier(.22,.68,0,1.1) forwards;
}
.prob-bar-stress { background: linear-gradient(90deg, #fb923c, #ef4444); }
.prob-bar-calm   { background: linear-gradient(90deg, #34d399, #06b6d4); }
@keyframes barGrow { from { width: 0%; } }

/* ── Carte modèle ── */
.model-card {
    background: rgba(255,255,255,0.7);
    border: 1.5px solid rgba(99,102,241,0.18);
    border-radius: 14px;
    padding: 0.85rem 1.1rem;
    margin-bottom: 0.55rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    backdrop-filter: blur(8px);
    box-shadow: 0 2px 8px rgba(99,102,241,0.06);
}
.model-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(99,102,241,0.15);
    border-color: rgba(99,102,241,0.4);
}
.model-name  { font-weight: 700; color: #4338ca !important; font-size: 0.88rem; }
.model-auc   { font-size: 0.73rem; color: #64748b !important; margin-top: 2px; }
.model-prob  { font-size: 1.05rem; font-weight: 700; }
.model-label-stress { color: #dc2626 !important; }
.model-label-calm   { color: #059669 !important; }

/* ── Upload zone ── */
[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.6) !important;
    border: 2px dashed rgba(99,102,241,0.4) !important;
    border-radius: 18px !important;
    padding: 1.2rem !important;
    transition: all 0.3s ease;
    backdrop-filter: blur(8px);
}
[data-testid="stFileUploader"]:hover {
    border-color: #6366f1 !important;
    background: rgba(255,255,255,0.85) !important;
    box-shadow: 0 4px 20px rgba(99,102,241,0.12);
}

/* ── Sidebar badge ── */
.sidebar-badge {
    background: linear-gradient(135deg, rgba(99,102,241,0.12), rgba(6,182,212,0.1));
    border: 1.5px solid rgba(99,102,241,0.3);
    border-radius: 14px;
    padding: 1rem 1.2rem;
    text-align: center;
    margin-top: 0.5rem;
    backdrop-filter: blur(8px);
}
.sidebar-badge .badge-title { font-size: 0.73rem; color: #64748b !important; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; }
.sidebar-badge .badge-value { font-size: 1.15rem; font-weight: 800; color: #4338ca !important; margin: 0.3rem 0 0.1rem; }

/* ── Metric override ── */
[data-testid="stMetric"] {
    background: rgba(255,255,255,0.65) !important;
    border: 1.5px solid rgba(99,102,241,0.2) !important;
    border-radius: 14px !important;
    padding: 0.8rem 1.1rem !important;
    backdrop-filter: blur(8px);
    box-shadow: 0 2px 8px rgba(99,102,241,0.07);
}
[data-testid="stMetricLabel"] { color: #64748b !important; font-weight: 600 !important; font-size: 0.82rem !important; }
[data-testid="stMetricValue"] { color: #1e293b !important; font-weight: 800 !important; }

/* ── Dataframe ── */
[data-testid="stDataFrame"] {
    border-radius: 14px !important;
    overflow: hidden;
    border: 1px solid rgba(99,102,241,0.15) !important;
    box-shadow: 0 2px 12px rgba(99,102,241,0.07);
}

/* ── Expander ── */
[data-testid="stExpander"] {
    background: rgba(255,255,255,0.6) !important;
    border: 1.5px solid rgba(99,102,241,0.18) !important;
    border-radius: 14px !important;
    backdrop-filter: blur(8px);
}
[data-testid="stExpander"] summary { color: #4338ca !important; font-weight: 600 !important; }

/* ── Divider ── */
hr { border-color: rgba(99,102,241,0.15) !important; }

/* ── Boutons ── */
[data-testid="stButton"] > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease !important;
}
[data-testid="stButton"] > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(99,102,241,0.35) !important;
}

/* ── Spinner ── */
[data-testid="stSpinner"] { color: #6366f1 !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(99,102,241,0.3); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(99,102,241,0.5); }

/* ── Section label ── */
.section-label {
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #6366f1 !important;
    margin-bottom: 0.5rem;
}

/* ── Info box ── */
.info-box {
    background: rgba(6,182,212,0.08);
    border: 1.5px solid rgba(6,182,212,0.3);
    border-radius: 12px;
    padding: 0.75rem 1rem;
    font-size: 0.83rem;
    color: #0e7490 !important;
    font-weight: 500;
}

/* ── Prob label ── */
.prob-label {
    display: flex;
    justify-content: space-between;
    font-size: 0.82rem;
    color: #475569 !important;
    margin-bottom: 4px;
    font-weight: 500;
}
.prob-value { font-weight: 700; color: #1e293b !important; }
</style>
""", unsafe_allow_html=True)

# ============================================
# En-tête
# ============================================
st.markdown('<h1 class="main-title">🎤 Détection du Stress Vocal</h1>', unsafe_allow_html=True)
st.markdown('<p class="main-subtitle">Analysez votre voix en temps réel grâce à l\'intelligence artificielle</p>', unsafe_allow_html=True)

# Ondes sonores animées
st.markdown("""
<div class="sound-wave">
  <span></span><span></span><span></span><span></span><span></span>
  <span></span><span></span><span></span><span></span><span></span>
  <span></span>
</div>
""", unsafe_allow_html=True)

st.divider()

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
            nn.Linear(128*8, 64), nn.ReLU(),
            nn.Dropout(dropout_rate/2),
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
        return self.classifier(x).squeeze()

# ============================================
# Chargement des modèles
# ============================================
@st.cache_resource
def load_all_models():
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    models = {}

    BASE_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    MODELS_DIR = os.path.join(BASE_DIR, 'models')

    try:
        m = StressMLPV2(input_dim=len(FEATURES_FINAL)).to(device)
        m.load_state_dict(torch.load(os.path.join(MODELS_DIR, 'stress_mlp_v2.pth'), map_location=device))
        m.eval()
        s = joblib.load(os.path.join(MODELS_DIR, 'scaler_v2.pkl'))
        models['MLP V2'] = {'model': m, 'scaler': s, 'auc': 0.850}
    except Exception as e:
        st.warning(f"MLP V2 non chargé : {e}")

    try:
        m = TransferStressModel(input_dim=len(FEATURES_FINAL)).to(device)
        m.load_state_dict(torch.load(os.path.join(MODELS_DIR, 'stress_transfer_v3.pth'), map_location=device))
        m.eval()
        s = joblib.load(os.path.join(MODELS_DIR, 'scaler_v3.pkl'))
        models['Transfer Learning V3'] = {'model': m, 'scaler': s, 'auc': 0.950}
    except Exception as e:
        st.warning(f"Transfer Learning V3 non chargé : {e}")

    try:
        m = StressCNN1D(input_dim=len(FEATURES_FINAL)).to(device)
        m.load_state_dict(torch.load(os.path.join(MODELS_DIR, 'stress_cnn_v1.pth'), map_location=device))
        m.eval()
        s = joblib.load(os.path.join(MODELS_DIR, 'scaler_v2.pkl'))
        models['CNN 1D'] = {'model': m, 'scaler': s, 'auc': 0.550}
    except Exception as e:
        st.warning(f"CNN 1D non chargé : {e}")

    return models, device

# ============================================
# Extraction features
# ============================================
def extract_features(audio_path):
    y, sr = librosa.load(audio_path, sr=None)
    duration = librosa.get_duration(y=y, sr=sr)
    snd = parselmouth.Sound(audio_path)

    pitch = call(snd, "To Pitch", 0.0, 75, 600)
    f0_values = pitch.selected_array['frequency']
    f0_values = f0_values[f0_values > 0]
    meanF0 = np.mean(f0_values) if len(f0_values) > 0 else 0
    minF0  = np.min(f0_values)  if len(f0_values) > 0 else 0
    maxF0  = np.max(f0_values)  if len(f0_values) > 0 else 0
    sdF0   = np.std(f0_values)  if len(f0_values) > 0 else 0

    formants   = call(snd, "To Formant (burg)", 0.0, 5, 5500, 0.025, 50)
    num_frames = call(formants, "Get number of frames")
    f1_list, f2_list, f3_list, f4_list = [], [], [], []
    for i in range(1, num_frames + 1):
        f1_list.append(call(formants, "Get value at time", 1, i*0.01, "hertz", "linear"))
        f2_list.append(call(formants, "Get value at time", 2, i*0.01, "hertz", "linear"))
        f3_list.append(call(formants, "Get value at time", 3, i*0.01, "hertz", "linear"))
        f4_list.append(call(formants, "Get value at time", 4, i*0.01, "hertz", "linear"))

    F1 = np.nanmean(f1_list)
    F2 = np.nanmean(f2_list)
    F3 = np.nanmean(f3_list)
    F4 = np.nanmean(f4_list)
    deltaF     = np.mean([F2-F1, F3-F2, F4-F3])
    deltaF_VTL = deltaF / 1000

    harmonicity = call(snd, "To Harmonicity (cc)", 0.01, 75, 0.1, 1.0)
    HNR   = call(harmonicity, "Get mean", 0, 0)
    sdHNR = call(harmonicity, "Get standard deviation", 0, 0)

    point_process = call(snd, "To PointProcess (periodic, cc)", 75, 600)
    jitter_local  = call(point_process, "Get jitter (local)", 0, 0, 0.0001, 0.02, 1.3)
    jitter_rap    = call(point_process, "Get jitter (rap)",   0, 0, 0.0001, 0.02, 1.3)
    shimmer_local = call([snd, point_process], "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
    shimmer_apq3  = call([snd, point_process], "Get shimmer (apq3)",  0, 0, 0.0001, 0.02, 1.3, 1.6)
    JitterPC  = (jitter_local + jitter_rap) / 2
    ShimmerPC = (shimmer_local + shimmer_apq3) / 2

    return {
        'dur': duration, 'wpm': 150,
        'meanF0': meanF0, 'minF0': minF0, 'maxF0': maxF0, 'sdF0': sdF0,
        'F1': F1, 'F2': F2, 'F3': F3, 'F4': F4,
        'deltaF': deltaF, 'deltaF_VTL': deltaF_VTL,
        'vowels_F1': F1*0.9, 'vowels_F2': F2*0.95,
        'vowels_F3': F3*0.97, 'vowels_F4': F4*0.98,
        'vowels_deltaF': deltaF*0.95,
        'vowels_deltaF_VTL': deltaF_VTL*0.95,
        'JitterPC': JitterPC, 'ShimmerPC': ShimmerPC,
        'HNR': HNR, 'sdHNR': sdHNR, 'num_formants': 5,
        'Speaker_Cortisol': 6.0,
        'Speaker_height_cm': 165.0,
        'Speaker_weight_kg': 53.6
    }

# ============================================
# Interface
# ============================================
models, device = load_all_models()

# ── Sidebar ──────────────────────────────────
with st.sidebar:
    st.markdown("## 📊 Comparaison des modèles")

    comparison_data = {
        'Modèle':   ['MLP V1', 'MLP V2', 'Transfer V3', 'CNN 1D'],
        'Accuracy': [0.550,     0.650,     0.650,          0.599],
        'F1':       [0.433,     0.500,     0.500,          0.601],
        'AUC':      [0.650,     0.850,     0.950,          0.550],
    }
    df_compare = pd.DataFrame(comparison_data)
    st.dataframe(df_compare.set_index('Modèle'), use_container_width=True)

    st.divider()

    st.markdown("""
    <div class="sidebar-badge">
        <div class="badge-title">🏆 Meilleur modèle</div>
        <div class="badge-value">Transfer Learning V3</div>
        <div class="badge-title" style="margin-top:4px;">AUC · 0.95</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div class="info-box">
        ✅ Le meilleur modèle est sélectionné <strong>automatiquement</strong> pour chaque analyse.
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    st.markdown("<div style='color:#94a3b8;font-size:0.75rem;text-align:center;font-weight:500;'>🎙️ Vocal Stress AI · v3.0</div>", unsafe_allow_html=True)

# ── Zone principale ───────────────────────────
st.markdown("### 📁 Importer un fichier audio")
uploaded_file = st.file_uploader(
    "Glissez-déposez un fichier WAV ou cliquez pour parcourir",
    type=["wav"],
    label_visibility="collapsed"
)

if uploaded_file is not None:
    st.markdown("<br>", unsafe_allow_html=True)
    col_audio, _ = st.columns([2, 1])
    with col_audio:
        st.audio(uploaded_file, format='audio/wav')

    with st.spinner("🔍 Analyse acoustique en cours..."):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            tmp.write(uploaded_file.read())
            tmp_path = tmp.name

        try:
            features = extract_features(tmp_path)
            X = pd.DataFrame([features])[FEATURES_FINAL].values

            # Sélection automatique du meilleur modèle (AUC le plus élevé)
            best_model_name = max(models, key=lambda k: models[k]['auc'])
            best = models[best_model_name]
            X_scaled = best['scaler'].transform(X)

            with torch.no_grad():
                output = best['model'](torch.FloatTensor(X_scaled).to(device))
                prob = float(output.squeeze().cpu().numpy())

            os.unlink(tmp_path)

            st.divider()

            # ── Résultat principal ──
            col1, col2 = st.columns([1, 1], gap="large")

            with col1:
                is_stress = prob > 0.5
                card_class = "result-stress" if is_stress else "result-calm"
                emoji      = "😰" if is_stress else "�"
                label      = "STRESS DÉTECTÉ" if is_stress else "VOIX CALME"
                desc       = "Des marqueurs de stress vocal ont été identifiés." if is_stress \
                             else "Aucun marqueur de stress significatif détecté."

                st.markdown(f"""
                <div class="result-card {card_class}">
                    <h2>{emoji} {label}</h2>
                    <p>{desc}</p>
                </div>
                """, unsafe_allow_html=True)

                # Barre de probabilité custom
                bar_class  = "prob-bar-stress" if is_stress else "prob-bar-calm"
                bar_width  = f"{prob*100:.1f}%"
                st.markdown(f"""
                <div style="margin-top:0.5rem;">
                    <div class="prob-label">
                        <span>Probabilité de stress</span>
                        <span class="prob-value">{prob:.1%}</span>
                    </div>
                    <div class="prob-bar-wrap">
                        <div class="prob-bar-fill {bar_class}" style="width:{bar_width};"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)
                st.metric("🤖 Modèle utilisé", f"{best_model_name}", f"AUC = {best['auc']}")

            # ── Comparaison tous les modèles ──
            with col2:
                st.markdown("#### 🤖 Résultats de tous les modèles")
                for name, info in models.items():
                    X_s = info['scaler'].transform(X)
                    with torch.no_grad():
                        out = info['model'](torch.FloatTensor(X_s).to(device))
                        p   = float(out.squeeze().cpu().numpy())
                    is_s       = p > 0.5
                    lbl        = "😰 STRESS" if is_s else "😊 CALME"
                    lbl_class  = "model-label-stress" if is_s else "model-label-calm"
                    best_badge = " 🏆" if name == best_model_name else ""
                    st.markdown(f"""
                    <div class="model-card">
                        <div>
                            <div class="model-name">{name}{best_badge}</div>
                            <div class="model-auc">AUC = {info['auc']}</div>
                        </div>
                        <div class="model-prob {lbl_class}">{p:.1%} &nbsp;{lbl}</div>
                    </div>
                    """, unsafe_allow_html=True)

            # ── Features acoustiques ──
            st.markdown("<br>", unsafe_allow_html=True)
            with st.expander("📊 Détail des features acoustiques extraites"):
                df_feat = pd.DataFrame([features]).T
                df_feat.columns = ["Valeur"]
                df_feat["Valeur"] = df_feat["Valeur"].round(4)
                st.dataframe(df_feat, use_container_width=True)

        except Exception as e:
            st.error(f"Erreur lors de l'analyse : {e}")
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

else:
    # État vide — invitation visuelle
    st.markdown("""
    <div style="text-align:center;padding:3.5rem 1rem;">
        <div style="font-size:4rem;margin-bottom:1rem;animation:fadeInUp 0.6s ease;">🎙️</div>
        <div style="font-size:1.15rem;color:#334155;font-weight:600;margin-bottom:0.5rem;">
            Importez un fichier <span style="color:#6366f1;font-weight:800;">WAV</span> pour démarrer l'analyse
        </div>
        <div style="font-size:0.88rem;color:#64748b;font-weight:500;">
            Le modèle analysera les caractéristiques acoustiques de votre voix
        </div>
        <div style="margin-top:1.5rem;display:flex;justify-content:center;gap:1.5rem;flex-wrap:wrap;">
            <div style="background:rgba(99,102,241,0.08);border:1.5px solid rgba(99,102,241,0.2);border-radius:12px;padding:0.7rem 1.2rem;font-size:0.82rem;color:#4338ca;font-weight:600;">
                🎵 Format WAV
            </div>
            <div style="background:rgba(6,182,212,0.08);border:1.5px solid rgba(6,182,212,0.2);border-radius:12px;padding:0.7rem 1.2rem;font-size:0.82rem;color:#0e7490;font-weight:600;">
                ⚡ Analyse instantanée
            </div>
            <div style="background:rgba(139,92,246,0.08);border:1.5px solid rgba(139,92,246,0.2);border-radius:12px;padding:0.7rem 1.2rem;font-size:0.82rem;color:#6d28d9;font-weight:600;">
                🤖 3 modèles IA
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
