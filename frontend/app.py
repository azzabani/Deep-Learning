# frontend/app.py
import streamlit as st
import requests
import pandas as pd
import os

# ============================================
# Configuration
# ============================================
st.set_page_config(
    page_title="Détection du Stress Vocal",
    page_icon="🎤",
    layout="wide"
)

BACKEND_URL = os.environ.get("BACKEND_URL", "http://backend:8000")

# ============================================
# CSS — Thème Glassmorphism Clair & Lisible
# ============================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

*, *::before, *::after { box-sizing: border-box; }

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
    color: #1e293b !important;
}

[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #e0e7ff 0%, #f0fdf4 40%, #fdf4ff 70%, #e0f2fe 100%);
    min-height: 100vh;
}

[data-testid="stSidebar"] {
    background: rgba(255,255,255,0.75) !important;
    backdrop-filter: blur(20px);
    border-right: 1px solid rgba(99,102,241,0.15) !important;
    box-shadow: 4px 0 24px rgba(99,102,241,0.08);
}
[data-testid="stSidebar"] * { color: #1e293b !important; }
[data-testid="stSidebarContent"] { padding-top: 1.5rem; }
[data-testid="stHeader"] { background: transparent !important; }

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

[data-testid="stDataFrame"] {
    border-radius: 14px !important;
    overflow: hidden;
    border: 1px solid rgba(99,102,241,0.15) !important;
    box-shadow: 0 2px 12px rgba(99,102,241,0.07);
}

[data-testid="stExpander"] {
    background: rgba(255,255,255,0.6) !important;
    border: 1.5px solid rgba(99,102,241,0.18) !important;
    border-radius: 14px !important;
    backdrop-filter: blur(8px);
}
[data-testid="stExpander"] summary { color: #4338ca !important; font-weight: 600 !important; }

hr { border-color: rgba(99,102,241,0.15) !important; }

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

[data-testid="stSpinner"] { color: #6366f1 !important; }

::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(99,102,241,0.3); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(99,102,241,0.5); }

.info-box {
    background: rgba(6,182,212,0.08);
    border: 1.5px solid rgba(6,182,212,0.3);
    border-radius: 12px;
    padding: 0.75rem 1rem;
    font-size: 0.83rem;
    color: #0e7490 !important;
    font-weight: 500;
}

.prob-label {
    display: flex;
    justify-content: space-between;
    font-size: 0.82rem;
    color: #475569 !important;
    margin-bottom: 4px;
    font-weight: 500;
}
.prob-value { font-weight: 700; color: #1e293b !important; }

.status-dot {
    display: inline-block;
    width: 8px; height: 8px;
    border-radius: 50%;
    margin-right: 6px;
    animation: pulse 2s ease-in-out infinite;
}
.status-ok   { background: #22c55e; box-shadow: 0 0 6px #22c55e; }
.status-err  { background: #ef4444; box-shadow: 0 0 6px #ef4444; }
@keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50%       { opacity: 0.6; transform: scale(1.3); }
}
</style>
""", unsafe_allow_html=True)

# ============================================
# En-tête
# ============================================
st.markdown('<h1 class="main-title">🎤 Détection du Stress Vocal</h1>', unsafe_allow_html=True)
st.markdown('<p class="main-subtitle">Analysez votre voix en temps réel grâce à l\'intelligence artificielle</p>', unsafe_allow_html=True)

st.markdown("""
<div class="sound-wave">
  <span></span><span></span><span></span><span></span><span></span>
  <span></span><span></span><span></span><span></span><span></span>
  <span></span>
</div>
""", unsafe_allow_html=True)

st.divider()

# ============================================
# Sidebar
# ============================================
with st.sidebar:
    # Statut backend
    try:
        resp = requests.get(f"{BACKEND_URL}/health", timeout=3)
        health = resp.json()
        st.markdown(f"""
        <div style="display:flex;align-items:center;font-size:0.82rem;font-weight:600;
                    color:#059669;margin-bottom:1rem;">
            <span class="status-dot status-ok"></span> Backend connecté
        </div>
        """, unsafe_allow_html=True)
        models_loaded = health.get("models_loaded", [])
    except Exception:
        st.markdown("""
        <div style="display:flex;align-items:center;font-size:0.82rem;font-weight:600;
                    color:#dc2626;margin-bottom:1rem;">
            <span class="status-dot status-err"></span> Backend non disponible
        </div>
        """, unsafe_allow_html=True)
        models_loaded = []

    st.markdown("## 📊 Comparaison des modèles")
    comparison_data = {
        "Modèle":   ["MLP V1", "MLP V2", "Transfer V3", "CNN 1D"],
        "Accuracy": [0.550,     0.650,     0.650,          0.599],
        "F1":       [0.433,     0.500,     0.500,          0.601],
        "AUC":      [0.650,     0.850,     0.950,          0.550],
    }
    df_compare = pd.DataFrame(comparison_data)
    st.dataframe(df_compare.set_index("Modèle"), use_container_width=True)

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
    st.markdown(
        "<div style='color:#94a3b8;font-size:0.75rem;text-align:center;font-weight:500;'>"
        "🎙️ Vocal Stress AI · v3.0</div>",
        unsafe_allow_html=True
    )

# ============================================
# Zone principale
# ============================================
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
        st.audio(uploaded_file, format="audio/wav")

    with st.spinner("🔍 Analyse acoustique en cours..."):
        try:
            response = requests.post(
                f"{BACKEND_URL}/predict",
                files={"file": (uploaded_file.name, uploaded_file.getvalue(), "audio/wav")},
                timeout=60,
            )
            if response.status_code != 200:
                st.error(f"Erreur backend ({response.status_code}) : {response.text}")
                st.stop()

            data = response.json()

        except requests.exceptions.ConnectionError:
            st.error("❌ Impossible de joindre le backend. Vérifiez que le service est démarré.")
            st.stop()
        except Exception as e:
            st.error(f"Erreur lors de l'analyse : {e}")
            st.stop()

    st.divider()

    prob       = data["probability"]
    is_stress  = data["is_stress"]
    best_name  = data["best_model"]
    all_models = data["all_models"]
    features   = data.get("features", {})

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        card_class = "result-stress" if is_stress else "result-calm"
        emoji      = "😰" if is_stress else "😊"
        label      = data["label"]
        desc       = ("Des marqueurs de stress vocal ont été identifiés."
                      if is_stress else "Aucun marqueur de stress significatif détecté.")

        st.markdown(f"""
        <div class="result-card {card_class}">
            <h2>{emoji} {label}</h2>
            <p>{desc}</p>
        </div>
        """, unsafe_allow_html=True)

        bar_class = "prob-bar-stress" if is_stress else "prob-bar-calm"
        bar_width = f"{prob * 100:.1f}%"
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
        best_info = next((m for m in all_models if m["is_best"]), None)
        if best_info:
            st.metric("🤖 Modèle utilisé", best_name, f"AUC = {best_info['auc']}")

    with col2:
        st.markdown("#### 🤖 Résultats de tous les modèles")
        for m in all_models:
            is_s      = m["is_stress"]
            lbl       = "😰 STRESS" if is_s else "😊 CALME"
            lbl_class = "model-label-stress" if is_s else "model-label-calm"
            badge     = " 🏆" if m["is_best"] else ""
            st.markdown(f"""
            <div class="model-card">
                <div>
                    <div class="model-name">{m['model']}{badge}</div>
                    <div class="model-auc">AUC = {m['auc']}</div>
                </div>
                <div class="model-prob {lbl_class}">{m['probability']:.1%} &nbsp;{lbl}</div>
            </div>
            """, unsafe_allow_html=True)

    if features:
        st.markdown("<br>", unsafe_allow_html=True)
        with st.expander("📊 Détail des features acoustiques extraites"):
            df_feat = pd.DataFrame(list(features.items()), columns=["Feature", "Valeur"])
            df_feat = df_feat.set_index("Feature")
            st.dataframe(df_feat, use_container_width=True)

else:
    st.markdown("""
    <div style="text-align:center;padding:3.5rem 1rem;">
        <div style="font-size:4rem;margin-bottom:1rem;">🎙️</div>
        <div style="font-size:1.15rem;color:#334155;font-weight:600;margin-bottom:0.5rem;">
            Importez un fichier <span style="color:#6366f1;font-weight:800;">WAV</span> pour démarrer l'analyse
        </div>
        <div style="font-size:0.88rem;color:#64748b;font-weight:500;">
            Le modèle analysera les caractéristiques acoustiques de votre voix
        </div>
        <div style="margin-top:1.5rem;display:flex;justify-content:center;gap:1.5rem;flex-wrap:wrap;">
            <div style="background:rgba(99,102,241,0.08);border:1.5px solid rgba(99,102,241,0.2);
                        border-radius:12px;padding:0.7rem 1.2rem;font-size:0.82rem;
                        color:#4338ca;font-weight:600;">🎵 Format WAV</div>
            <div style="background:rgba(6,182,212,0.08);border:1.5px solid rgba(6,182,212,0.2);
                        border-radius:12px;padding:0.7rem 1.2rem;font-size:0.82rem;
                        color:#0e7490;font-weight:600;">⚡ Analyse instantanée</div>
            <div style="background:rgba(139,92,246,0.08);border:1.5px solid rgba(139,92,246,0.2);
                        border-radius:12px;padding:0.7rem 1.2rem;font-size:0.82rem;
                        color:#6d28d9;font-weight:600;">🤖 3 modèles IA</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
