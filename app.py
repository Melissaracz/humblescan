"""
Humble Scan — Streamlit App
Sessies 2, 3, 4, 6, 7, 8 gecombineerd
pip install streamlit pillow matplotlib
"""

import streamlit as st
import sqlite3
import hashlib
import os
import io
import re
from database import get_connection, init_database, seed_demo_data
from logic import analyze_snack, analyze_all_snacks, login_user, register_user, ensure_admin_exists

# ── PAGE CONFIG ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Humble Scan",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── INIT ──────────────────────────────────────────────────────────────────────

init_database()
seed_demo_data()
ensure_admin_exists()
analyze_all_snacks()

# ── STYLING ───────────────────────────────────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Nunito', sans-serif;
}

:root {
    --mint:      #B8E8D8;
    --blush:     #F7C5C5;
    --cream:     #FFF8F0;
    --lavender:  #D9C5F0;
    --sage:      #A8D5B5;
    --peach:     #FFD4B8;
    --accent:    #E8A0B0;
    --dark:      #3D3D3D;
    --mid:       #6B6B6B;
}

.stApp {
    background-color: #FCE5FC;
}

[data-testid="stSidebar"] {
    background-color: #E7C6FF;
}

[data-testid="stHeader"] {
    display: none;
}

[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] {
    background-color: #E7C6FF;
    border: 2px solid #E7C6FF;
    border-radius: 15px;
    color: #3D3D3D;
    font-weight: 600;
    box-shadow: 0 1px 4px rgba(0,0,0,0.03);
    padding: 0.3rem 0.8rem;
    margin-bottom: 0.3rem;
    transition: all 0.3s ease;
}

button[k="logo_button"] {
    background-color: #E7C6FF !important;
    border: none !important;
    border-radius: 50% !important;
    color: #3D3D3D !important;
    font-weight: 700;
    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    padding: 0 !important;
    width: 60px !important;
    height: 60px !important;
    font-size: 1.8rem;
    margin: 1rem auto 0.5rem auto;
}

[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"]:hover {
    background-color: #dbf3e7;
    border-color: #B8E8D8;
    box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}

/* ── INPUT FIELDS AND BUTTONS ── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div > select {
    background-color: #fff5f5;
    border: 2px solid #E7C6FF;
    border-radius: 20px;
    color: #3D3D3D;
    font-weight: 600;
    transition: all 0.3s ease;
}

.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus,
.stSelectbox > div > div > select:focus {
    background-color: #fff5f5;
    border-color: #dbf3e7;
    box-shadow: 0 0 0 3px rgba(219, 243, 231, 0.3);
}

.stButton > button {
    background-color: #fff5f5;
    border: 2px solid #E7C6FF;
    border-radius: 20px;
    color: #3D3D3D;
    font-weight: 700;
    padding: 0.5rem 1.5rem;
    transition: all 0.3s ease;
}

.stButton > button:hover {
    background-color: #dbf3e7;
    border-color: #B8E8D8;
    box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}

.snack-card {
    background: #fff5f5;
    border-radius: 20px;
    padding: 1.2rem;
    margin-bottom: 1rem;
    border: 2px solid #E7C6FF;
    transition: transform 0.2s, box-shadow 0.2s;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}
.snack-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 20px rgba(0,0,0,0.10);
}

.health-bar-container {
    background: #F0EAE0;
    border-radius: 20px;
    height: 20px;
    overflow: hidden;
    margin: 0.4rem 0;
}
.health-bar-fill {
    height: 100%;
    border-radius: 20px;
    transition: width 0.5s ease;
}

.badge {
    display: inline-block;
    padding: 3px 12px;
    border-radius: 20px;
    font-size: 0.78rem;
    font-weight: 700;
    margin: 2px;
}
.badge-good   { background: #B8E8D8; color: #2A6B50; }
.badge-ok     { background: #FFD4B8; color: #7A4B1A; }
.badge-bad    { background: #F7C5C5; color: #8B2020; }
.badge-info   { background: #D9C5F0; color: #4B2A7A; }

.feed-post {
    background: #fff5f5;
    border-radius: 20px;
    padding: 1.2rem;
    margin-bottom: 1.2rem;
    border: 2px solid #E7C6FF;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

.section-title {
    font-size: 1.5rem;
    font-weight: 800;
    color: #3D3D3D;
    margin-bottom: 1rem;
}

.hero {
    background: linear-gradient(135deg, #B8E8D8 0%, #D9C5F0 100%);
    border-radius: 24px;
    padding: 2rem;
    margin-bottom: 2rem;
    text-align: center;
    position: relative;
    min-height: 250px;
    max-height: 350px;
    overflow: hidden;
}

.hero-bg {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    border-radius: 24px;
    z-index: 0;
    border: none;
    outline: none;
    box-shadow: inset 0 0 30px rgba(255, 248, 240, 0.5);
    filter: brightness(0.95);
}

.hero-content {
    position: relative;
    z-index: 1;
}

input[type="text"], input[type="password"], input[type="email"] {
    border-radius: 12px !important;
}

.stButton > button {
    border-radius: 20px;
    font-weight: 800;
    font-family: 'Nunito', sans-serif;
    font-size: 1.1rem;
}

/* ── HOME PAGE — NEW DESIGN ── */
.hero-new {
    background: linear-gradient(125deg, #B8E8D8 0%, #C8DDED 25%, #D9C5F0 65%, #F7C5C5 100%);
    border-radius: 24px;
    padding: 2rem;
    margin-bottom: 1.5rem;
    position: relative;
    min-height: 260px;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
}
.hero-oval-wrap {
    width: 300px;
    height: 210px;
    border-radius: 50%;
    overflow: hidden;
    border: 5px solid rgba(255,255,255,0.9);
    box-shadow: 0 8px 30px rgba(0,0,0,0.15);
    position: relative;
    z-index: 2;
    flex-shrink: 0;
}
.hero-oval-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}
.hero-leaf-deco {
    position: absolute;
    left: 6%;
    bottom: 12%;
    font-size: 3rem;
    z-index: 1;
    transform: rotate(-20deg);
    opacity: 0.8;
}
.hero-deco-heart { position: absolute; z-index: 1; }
.hero-deco-heart.h1 { font-size: 1.6rem; left: 18%; top: 22%; }
.hero-deco-heart.h2 { font-size: 1.1rem; right: 8%; bottom: 22%; opacity: 0.7; }
.hero-deco-sparkle { position: absolute; z-index: 1; color: rgba(255,255,255,0.9); font-weight: bold; }
.hero-deco-sparkle.s1 { font-size: 1.6rem; right: 15%; top: 15%; }
.hero-deco-sparkle.s2 { font-size: 1rem; left: 10%; top: 18%; }
.hero-dots-br {
    position: absolute;
    right: 4%;
    bottom: 15%;
    width: 80px;
    height: 60px;
    background-image: radial-gradient(circle, rgba(255,255,255,0.6) 2px, transparent 2px);
    background-size: 12px 12px;
}
.home-title-card {
    background: #fff5f5;
    border-radius: 24px;
    padding: 1.8rem 2rem;
    margin-bottom: 1.5rem;
    text-align: center;
    box-shadow: 0 4px 20px rgba(0,0,0,0.08);
    border: 1px solid #E7C6FF;
}
.feature-card {
    background: #fff5f5;
    border-radius: 20px;
    padding: 1.8rem 1.2rem 1.2rem;
    text-align: center;
    box-shadow: 0 4px 15px rgba(0,0,0,0.07);
    border: 1px solid #E7C6FF;
    margin-bottom: 0.5rem;
}
.feat-icon-wrap {
    width: 72px;
    height: 72px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.8rem;
    margin: 0 auto 1rem;
}
.pink-bg  { background: #F7C5C5; }
.mint-bg  { background: #B8E8D8; }
.lav-bg   { background: #D9C5F0; }
.feat-title {
    font-size: 1.05rem;
    font-weight: 800;
    color: #3D3D3D;
    margin: 0 0 0.5rem;
    font-family: 'Nunito', sans-serif;
}
.feat-desc {
    font-size: 0.85rem;
    color: #6B6B6B;
    line-height: 1.4;
    margin-bottom: 1rem;
    font-family: 'Nunito', sans-serif;
}
button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, #F5C842 0%, #E8A030 100%) !important;
    color: white !important;
    border: none !important;
    font-weight: 700 !important;
    border-radius: 25px !important;
    font-size: 0.95rem !important;
}
button[data-testid="stBaseButton-primary"]:hover {
    background: linear-gradient(135deg, #F0C030 0%, #D89020 100%) !important;
    box-shadow: 0 4px 15px rgba(232, 160, 48, 0.4) !important;
}
[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] {
    background: #E7C6FF !important;
    color: #3D3D3D !important;
    border: 1.5px solid #E7C6FF !important;
    border-radius: 16px !important;
    text-align: left !important;
    box-shadow: 0 2px 6px rgba(0,0,0,0.04) !important;
    margin-bottom: 0.2rem !important;
}
[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:hover {
    background: #FFF5F8 !important;
    border-color: #F7C5C5 !important;
}

/* ── BALLOON ANIMATION ── */
.balloon-container {
    position: fixed;
    bottom: 0;
    left: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 9999;
    overflow: hidden;
}

.balloon {
    position: absolute;
    bottom: -100px;
    width: 40px;
    height: 50px;
    border-radius: 50% 50% 50% 50%;
    animation: floatUp 4s ease-out forwards;
    opacity: 0.9;
}

.balloon::before {
    content: '';
    position: absolute;
    bottom: -10px;
    left: 50%;
    transform: translateX(-50%);
    width: 2px;
    height: 15px;
    background: currentColor;
}

.balloon-mint { background: #B8E8D8; color: #B8E8D8; }
.balloon-pink { background: #F7C5C5; color: #F7C5C5; }
.balloon-lavender { background: #D9C5F0; color: #D9C5F0; }
.balloon-blue { background: #C8DDED; color: #C8DDED; }
.balloon-yellow { background: #FFF4B8; color: #FFF4B8; }
.balloon-peach { background: #FFD4B8; color: #FFD4B8; }

@keyframes floatUp {
    0% {
        bottom: -100px;
        transform: translateX(0) rotate(0deg);
        opacity: 0.9;
    }
    100% {
        bottom: 120%;
        transform: translateX(var(--drift)) rotate(var(--rotation));
        opacity: 0;
    }
}

.balloon-container {
    animation: fadeContainer 4s ease-out forwards;
}

@keyframes fadeContainer {
    0%, 80% {
        opacity: 1;
    }
    100% {
        opacity: 0;
    }
}

/* ── FALLING FRUITS ANIMATION ── */
.falling-fruits-container {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 9998;
    overflow: hidden;
}

.falling-fruit {
    position: absolute;
    top: -50px;
    font-size: 2.5rem;
    animation: fallDown linear forwards;
    opacity: 0.9;
}

@keyframes fallDown {
    0% {
        top: -50px;
        transform: rotate(0deg);
        opacity: 0.9;
    }
    100% {
        top: 110%;
        transform: rotate(360deg);
        opacity: 0;
    }
}

.easter-egg-message {
    position: fixed;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    background: linear-gradient(135deg, #FFF8F0 0%, #F0F8FF 100%);
    padding: 2rem 3rem;
    border-radius: 30px;
    box-shadow: 0 10px 40px rgba(184, 232, 216, 0.5);
    z-index: 9999;
    animation: popIn 0.5s ease-out, fadeOutMessage 0.5s ease-in 3.5s forwards;
    text-align: center;
    font-weight: 700;
    color: #3D3D3D;
    font-size: 1.2rem;
    border: 3px solid #B8E8D8;
}

@keyframes popIn {
    from {
        transform: translate(-50%, -50%) scale(0.5);
        opacity: 0;
    }
    to {
        transform: translate(-50%, -50%) scale(1);
        opacity: 1;
    }
}

@keyframes fadeOutMessage {
    from {
        opacity: 1;
    }
    to {
        opacity: 0;
    }
}

/* ── ADMIN EASTER EGG TOAST ── */
.admin-toast {
    position: fixed;
    top: 20px;
    left: 50%;
    transform: translateX(-50%);
    background: #d2c1ec;
    padding: 1.5rem 2rem;
    border-radius: 20px;
    box-shadow: 0 8px 30px rgba(210, 193, 236, 0.5);
    z-index: 10001;
    animation: slideDownToast 0.5s ease-out, fadeOutToast 0.5s ease-in 3.5s forwards;
    text-align: center;
    font-weight: 700;
    color: #4B2A7A;
    font-size: 1rem;
    max-width: 500px;
    line-height: 1.5;
}

@keyframes slideDownToast {
    from {
        top: -100px;
        opacity: 0;
    }
    to {
        top: 20px;
        opacity: 1;
    }
}

@keyframes fadeOutToast {
    from {
        opacity: 1;
    }
    to {
        opacity: 0;
    }
}
</style>
""", unsafe_allow_html=True)

# ── SESSION STATE ─────────────────────────────────────────────────────────────

if "user" not in st.session_state:
    st.session_state.user = None
if "page" not in st.session_state:
    st.session_state.page = "home"
if "selected_snack" not in st.session_state:
    st.session_state.selected_snack = None
if "edit_snack_id" not in st.session_state:
    st.session_state.edit_snack_id = None
if "show_balloons" not in st.session_state:
    st.session_state.show_balloons = False
if "logo_clicks" not in st.session_state:
    st.session_state.logo_clicks = 0
if "show_falling_fruits" not in st.session_state:
    st.session_state.show_falling_fruits = False
if "admin_easter_egg" not in st.session_state:
    st.session_state.admin_easter_egg = False

# ── EASTER EGG ANIMATION ──────────────────────────────────────────────────────────

if st.session_state.show_falling_fruits:
    st.success("🎉 Goed bezig! Bewuste keuzes maken een groot verschil voor kleine avonturiers! 🍎🍌🥕🥝🍓")
    st.session_state.show_falling_fruits = False

# ── ADMIN EASTER EGG ───────────────────────────────────────────────────────────────

if st.session_state.admin_easter_egg:
    st.success("🧸 Knorrende babybuikjes goedgekeurd! Je hebt zojuist een geheim level van Humble Scan ontgrendeld. Blijf gezonde keuzes maken voor jullie mini-boss! 🍼✨")
    confetti_colors = ['#d2c1ec', '#fbc3bc', '#c3ecd0', '#fef5c9']
    confetti_html = '<div class="falling-fruits-container">'
    for i in range(30):
        color = confetti_colors[i % len(confetti_colors)]
        left_pos = 2 + (i * 3.5)
        duration = 1.5 + (i % 2)
        confetti_html += f'<div class="falling-fruit" style="left: {left_pos}%; animation-duration: {duration}s; animation-delay: {i * 0.05}s; background: {color}; width: 10px; height: 10px; border-radius: 50%;"></div>'
    confetti_html += '</div>'
    st.markdown(confetti_html, unsafe_allow_html=True)
    st.session_state.admin_easter_egg = False


# ── HELPERS ───────────────────────────────────────────────────────────────────

def score_color(score: int) -> str:
    if score >= 75:
        return "#6BBF8E"
    elif score >= 50:
        return "#FFB347"
    elif score >= 25:
        return "#FF8C69"
    else:
        return "#E05555"


def score_emoji(score: int) -> str:
    if score >= 75: return "🌿"
    if score >= 50: return "🟡"
    if score >= 25: return "🟠"
    return "🔴"


def add_snack(naam: str, merk: str, beschrijving: str, categorie: str, leeftijd_min: int,
              ingredienten_list: list, voedingswaarden_dict: dict, image_path: str = None) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    try:
        # Insert snack
        cursor.execute(
            "INSERT INTO snacks (naam, merk, beschrijving, categorie, leeftijd_min, image_path) VALUES (?,?,?,?,?,?)",
            (naam, merk, beschrijving, categorie, leeftijd_min, image_path)
        )
        snack_id = cursor.lastrowid

        # Insert ingredients
        for ing in ingredienten_list:
            cursor.execute(
                "INSERT INTO ingredienten (snack_id, ingredient_naam, hoeveelheid, is_additief, is_allergeen) VALUES (?,?,?,?,?)",
                (snack_id, ing["naam"], ing["hoeveelheid"], ing["is_additief"], ing["is_allergeen"])
            )

        # Insert nutritional values
        cursor.execute(
            """INSERT INTO voedingswaarden 
               (snack_id, calorieën, suiker, vet, verzadigd_vet, vezels, eiwitten, zout) 
               VALUES (?,?,?,?,?,?,?,?)""",
            (snack_id, voedingswaarden_dict["calorieën"], voedingswaarden_dict["suiker"],
             voedingswaarden_dict["vet"], voedingswaarden_dict["verzadigd_vet"],
             voedingswaarden_dict["vezels"], voedingswaarden_dict["eiwitten"],
             voedingswaarden_dict["zout"])
        )

        conn.commit()
        conn.close()
        return {"success": True, "snack_id": snack_id}
    except Exception as e:
        conn.close()
        return {"success": False, "error": str(e)}


def render_health_bar(score: int):
    color = score_color(score)
    st.markdown(f"""
    <div class="health-bar-container">
      <div class="health-bar-fill" style="width:{score}%; background:{color};"></div>
    </div>
    <div style="font-size:0.8rem; color:#6B6B6B; margin-bottom:0.5rem">
      {score_emoji(score)} Gezondheidsscore: <b>{score}/100</b>
    </div>
    """, unsafe_allow_html=True)


def get_all_snacks_with_scores():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.*, hs.score, hs.label, hs.baby_safe
        FROM snacks s
        LEFT JOIN health_scores hs ON s.id = hs.snack_id
        ORDER BY hs.score DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_snack_detail(snack_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM snacks WHERE id = ?", (snack_id,))
    snack = dict(cursor.fetchone())
    cursor.execute("SELECT * FROM ingredienten WHERE snack_id = ?", (snack_id,))
    snack["ingredienten"] = [dict(r) for r in cursor.fetchall()]
    cursor.execute("SELECT * FROM voedingswaarden WHERE snack_id = ?", (snack_id,))
    row = cursor.fetchone()
    snack["voedingswaarden"] = dict(row) if row else {}
    cursor.execute("SELECT * FROM health_scores WHERE snack_id = ?", (snack_id,))
    row = cursor.fetchone()
    snack["health"] = dict(row) if row else {}
    conn.close()
    return snack


def get_prijzen(snack_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT w.naam as winkel, w.website, sp.prijs, sp.beschikbaar
        FROM snack_prijzen sp
        JOIN winkels w ON sp.winkel_id = w.id
        WHERE sp.snack_id = ? AND sp.beschikbaar = 1
        ORDER BY sp.prijs
    """, (snack_id,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def get_similar_snacks(snack_id: int, categorie: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.id, s.naam, s.merk, hs.score
        FROM snacks s
        LEFT JOIN health_scores hs ON s.id = hs.snack_id
        WHERE s.categorie = ? AND s.id != ?
        ORDER BY hs.score DESC
        LIMIT 4
    """, (categorie, snack_id))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def delete_snack(snack_id: int) -> dict:
    conn = get_connection()
    try:
        conn.execute("DELETE FROM health_scores WHERE snack_id = ?", (snack_id,))
        conn.execute("DELETE FROM voedingswaarden WHERE snack_id = ?", (snack_id,))
        conn.execute("DELETE FROM ingredienten WHERE snack_id = ?", (snack_id,))
        conn.execute("DELETE FROM snack_prijzen WHERE snack_id = ?", (snack_id,))
        conn.execute("UPDATE posts SET snack_id = NULL WHERE snack_id = ?", (snack_id,))
        conn.execute("DELETE FROM snacks WHERE id = ?", (snack_id,))
        conn.commit()
        conn.close()
        return {"success": True}
    except Exception as e:
        conn.close()
        return {"success": False, "error": str(e)}


def update_snack(snack_id: int, naam: str, merk: str, beschrijving: str, categorie: str,
                 leeftijd_min: int, ingredienten_list: list, voedingswaarden_dict: dict,
                 image_path: str = None) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    try:
        if image_path:
            cursor.execute(
                "UPDATE snacks SET naam=?, merk=?, beschrijving=?, categorie=?, leeftijd_min=?, image_path=? WHERE id=?",
                (naam, merk, beschrijving, categorie, leeftijd_min, image_path, snack_id)
            )
        else:
            cursor.execute(
                "UPDATE snacks SET naam=?, merk=?, beschrijving=?, categorie=?, leeftijd_min=? WHERE id=?",
                (naam, merk, beschrijving, categorie, leeftijd_min, snack_id)
            )
        cursor.execute("DELETE FROM ingredienten WHERE snack_id = ?", (snack_id,))
        for ing in ingredienten_list:
            cursor.execute(
                "INSERT INTO ingredienten (snack_id, ingredient_naam, hoeveelheid, is_additief, is_allergeen) VALUES (?,?,?,?,?)",
                (snack_id, ing["naam"], ing["hoeveelheid"], ing["is_additief"], ing["is_allergeen"])
            )
        cursor.execute("""
            INSERT INTO voedingswaarden (snack_id, calorieën, suiker, vet, verzadigd_vet, vezels, eiwitten, zout)
            VALUES (?,?,?,?,?,?,?,?)
            ON CONFLICT(snack_id) DO UPDATE SET
                calorieën=excluded.calorieën, suiker=excluded.suiker, vet=excluded.vet,
                verzadigd_vet=excluded.verzadigd_vet, vezels=excluded.vezels,
                eiwitten=excluded.eiwitten, zout=excluded.zout
        """, (snack_id, voedingswaarden_dict["calorieën"], voedingswaarden_dict["suiker"],
              voedingswaarden_dict["vet"], voedingswaarden_dict["verzadigd_vet"],
              voedingswaarden_dict["vezels"], voedingswaarden_dict["eiwitten"],
              voedingswaarden_dict["zout"]))
        conn.commit()
        conn.close()
        return {"success": True}
    except Exception as e:
        conn.close()
        return {"success": False, "error": str(e)}


def match_snack_by_name(query: str):
    conn = get_connection()
    cursor = conn.cursor()
    q = f"%{query.lower()}%"
    cursor.execute("""
        SELECT s.*, hs.score, hs.label
        FROM snacks s
        LEFT JOIN health_scores hs ON s.id = hs.snack_id
        WHERE LOWER(s.naam) LIKE ? OR LOWER(s.merk) LIKE ? OR LOWER(s.beschrijving) LIKE ?
        LIMIT 5
    """, (q, q, q))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


# ── SIDEBAR ───────────────────────────────────────────────────────────────────

with st.sidebar:
    if st.session_state.user:
        # Profile picture with upload option
        col_profile = st.columns([1])
        with col_profile[0]:
            if st.session_state.user.get("profile_image_path") and os.path.exists(st.session_state.user["profile_image_path"]):
                import base64
                with open(st.session_state.user["profile_image_path"], "rb") as img_file:
                    encoded_string = base64.b64encode(img_file.read()).decode()
                st.markdown(f"""
                <div style="display:flex; justify-content:center; margin: 0 auto;">
                    <img src="data:image/png;base64,{encoded_string}" 
                         style="width:120px; height:120px; border-radius:50%; object-fit:cover; border:3px solid #D9C5F0; box-shadow:0 2px 8px rgba(0,0,0,0.1);">
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div style="background:#D9C5F0; border-radius:50%; width:120px; height:120px;
                            display:flex; align-items:center; justify-content:center; font-weight:700;
                            margin: 0 auto; font-size:2.5rem; border:3px solid #D9C5F0; box-shadow:0 2px 8px rgba(0,0,0,0.1);">🌿</div>
                """, unsafe_allow_html=True)

        # Profile name with decorative elements and pastel styling
        st.markdown(f"""
        <div style="text-align:center; margin: 0.3rem 0; padding: 0.4rem 0.6rem; background: #E7C6FF; border-radius: 12px; border: none; box-shadow: none;">
            <h2 style="font-size: 1.2rem; font-weight: 600; color: #3D3D3D; margin: 0; font-family: 'Nunito', sans-serif;">
                 {st.session_state.user['username']}
            </h2>
        </div>
        """, unsafe_allow_html=True)
    else:
        if st.button("🌿", key="logo_button"):
            st.session_state.logo_clicks += 1
            if st.session_state.logo_clicks >= 2:
                st.session_state.logo_clicks = 0
                st.session_state.admin_easter_egg = True
                st.rerun()
        st.markdown("""
        <div style="text-align:center; margin: 1rem 0 0.5rem;">
            <h2 style="font-family:'Nunito',sans-serif; font-size:1.7rem; font-weight:800;
                       color:#3D3D3D; margin:0.5rem 0 0.3rem 0; letter-spacing:-0.3px;">
                Humble Scan
            </h2>
            <p style="font-family:'Nunito',sans-serif; font-size:0.85rem; color:#6B6B6B;
                      margin:0; font-weight:500; line-height:1.4;">
                Eerlijke keuzes voor<br>groeiende avonturiers
            </p>
        </div>
        """, unsafe_allow_html=True)
    st.divider()

    if st.session_state.user:
        if st.session_state.user.get("role") == "admin":
            st.markdown('<span class="badge badge-info">Admin</span>', unsafe_allow_html=True)

        with st.expander("⚙️ Profiel instellingen"):
            new_profile_image = st.file_uploader("Profielfoto wijzigen", type=["png", "jpg", "jpeg"], key="profile_upload")
            if new_profile_image and st.button("Foto opslaan", key="save_profile"):
                from logic import update_profile_image
                result = update_profile_image(st.session_state.user["user_id"], st.session_state.user["username"], new_profile_image)
                if result["success"]:
                    st.session_state.user["profile_image_path"] = result["profile_image_path"]
                    st.success("Profielfoto bijgewerkt!")
                    st.rerun()
                else:
                    st.error(result["error"])

        st.divider()
        if st.button("🏠 Home", use_container_width=True):
            st.session_state.page = "home"
        if st.button("🔍 Babysnacks", use_container_width=True):
            st.session_state.page = "snacks"
        if st.button("📸 Foodscanner", use_container_width=True):
            st.session_state.page = "scanner"
        if st.button("📱 Blog", use_container_width=True):
            st.session_state.page = "feed"
        if st.button("🛒 Winkels", use_container_width=True):
            st.session_state.page = "winkels"
        if st.session_state.user.get("role") == "admin":
            st.divider()
            if st.button("➕ Product Toevoegen", use_container_width=True, type="primary"):
                st.session_state.page = "admin_add_snack"
            if st.button("🗂️ Producten Beheren", use_container_width=True):
                st.session_state.page = "admin_products"
        st.divider()
        if st.button("🚪 Uitloggen", use_container_width=True):
            st.session_state.user = None
            st.session_state.page = "home"
            st.rerun()
    else:
        if st.button("🏠 Home", use_container_width=True):
            st.session_state.page = "home"
        if st.button("🔑 Inloggen", use_container_width=True):
            st.session_state.page = "login"
        if st.button("📝 Registreren", use_container_width=True):
            st.session_state.page = "register"
        if st.button("🔍 Snacks bekijken", use_container_width=True):
            st.session_state.page = "snacks"


# ── PAGES ─────────────────────────────────────────────────────────────────────

# HOME
if st.session_state.page == "home":
    import base64

    # ── Hero banner ──────────────────────────────────────────────────────────
    image_path = "uploads/mombaby.png"
    if os.path.exists(image_path):
        with open(image_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode()
        oval_img_html = f'<img src="data:image/png;base64,{encoded_string}" class="hero-oval-img" alt="Humble Scan">'
    else:
        oval_img_html = '<div style="font-size:4rem;display:flex;align-items:center;justify-content:center;height:100%;">👶</div>'

    st.markdown(f"""
    <div class="hero-new">
        <div class="hero-leaf-deco">🌿</div>
        <div class="hero-oval-wrap">{oval_img_html}</div>
        <span class="hero-deco-heart h1">💗</span>
        <span class="hero-deco-heart h2">🤍</span>
        <span class="hero-deco-sparkle s1">✨</span>
        <span class="hero-deco-sparkle s2">✦</span>
        <div class="hero-dots-br"></div>
    </div>
    """, unsafe_allow_html=True)

    # ── Title card ───────────────────────────────────────────────────────────
    st.markdown("""
    <div class="home-title-card">
        <div style="font-size:1.8rem; margin-bottom:0.4rem;">💗</div>
        <h1 style="font-size:2.4rem; font-weight:800; color:#3D3D3D; margin:0.2rem 0 0.5rem;
                   font-family:'Nunito',sans-serif;">Humble Scan</h1>
        <p style="font-size:1rem; color:#6B6B6B; margin:0 0 1.2rem;
                  font-family:'Nunito',sans-serif;">
            Transparant advies over babyvoeding en kindersnacks
        </p>
        <div style="display:flex; align-items:center; justify-content:center; gap:0.5rem;">
            <div style="flex:1; max-width:100px; height:2px;
                        background:linear-gradient(90deg, transparent, #E8C56B);"></div>
            <span style="color:#E8C56B; font-size:1.1rem;">✦</span>
            <div style="flex:1; max-width:100px; height:2px;
                        background:linear-gradient(90deg, #E8C56B, transparent);"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Feature cards ────────────────────────────────────────────────────────
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="feature-card">
            <div class="feat-icon-wrap pink-bg">🔍</div>
            <div class="feat-title">Scan een product</div>
            <div class="feat-desc">Ontdek direct hoe gezond jouw snack is.</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Scannen →", key="home_btn_scan", use_container_width=True, type="primary"):
            st.session_state.page = "scanner"
            st.rerun()

    with col2:
        st.markdown("""
        <div class="feature-card">
            <div class="feat-icon-wrap mint-bg">📊</div>
            <div class="feat-title">Analyseer</div>
            <div class="feat-desc">Bekijk ingrediënten en gezondheidsinfo.</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Analyseer →", key="home_btn_analyse", use_container_width=True, type="primary"):
            st.session_state.page = "snacks"
            st.rerun()

    with col3:
        st.markdown("""
        <div class="feature-card">
            <div class="feat-icon-wrap lav-bg">💬</div>
            <div class="feat-title">Advies & tips</div>
            <div class="feat-desc">Lees handige tips voor gezonde keuzes.</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Bekijk tips →", key="home_btn_tips", use_container_width=True, type="primary"):
            st.session_state.page = "feed"
            st.rerun()

    # ── Beste keuzes ─────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-title"> Beste keuzes van de week</div>', unsafe_allow_html=True)
    snacks = get_all_snacks_with_scores()
    top = sorted(snacks, key=lambda x: x.get("score") or 0, reverse=True)[:3]
    cols = st.columns(3)
    for i, s in enumerate(top):
        with cols[i]:
            score = s.get("score") or 0
            st.markdown(f"""
            <div class="snack-card">
                <div style="font-size:1.5rem">{score_emoji(score)}</div>
                <b>{s['naam']}</b><br>
                <small style="color:#6B6B6B">{s['merk']}</small>
            </div>""", unsafe_allow_html=True)
            render_health_bar(score)
            if st.button("Bekijk →", key=f"home_snack_{s['id']}"):
                st.session_state.selected_snack = s["id"]
                st.session_state.page = "detail"
                st.rerun()

    # ── Statistieken Grafiek ───────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)

    # Get statistics from database
    conn = get_connection()
    cursor = conn.cursor()

    # Total products
    cursor.execute("SELECT COUNT(*) FROM snacks")
    total_products = cursor.fetchone()[0]

    # Average health score
    cursor.execute("SELECT AVG(score) FROM health_scores")
    avg_score = cursor.fetchone()[0] or 0

    # Baby-safe percentage
    cursor.execute("SELECT COUNT(*) FROM health_scores WHERE baby_safe = 1")
    baby_safe_count = cursor.fetchone()[0]
    baby_safe_percentage = (baby_safe_count / total_products * 100) if total_products > 0 else 0

    # Total ingredients analyzed
    cursor.execute("SELECT COUNT(*) FROM ingredienten")
    total_ingredients = cursor.fetchone()[0]

    # Total stores with prices
    cursor.execute("SELECT COUNT(DISTINCT winkel_id) FROM snack_prijzen")
    total_stores = cursor.fetchone()[0]

    conn.close()

    # Display statistics in a creative layout
    stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)

    with stat_col1:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #F8D5DC 0%, #E8A0B0 100%); padding: 2rem; border-radius: 25px; text-align:center; box-shadow: 0 12px 35px rgba(0,0,0,0.08); position:relative; overflow:hidden;">
            <div style="position:absolute; top:-15px; right:-15px; font-size:2.5rem; opacity:0.15;">🌿</div>
            <div style="font-size:2.8rem; font-weight:700; color:#2D3748; font-family:'Poppins', sans-serif;">{total_products}</div>
            <div style="font-size:0.95rem; color:#6B7280; font-weight:500; font-family:'Poppins', sans-serif; margin-top:0.3rem;">Producten</div>
        </div>
        """, unsafe_allow_html=True)

    with stat_col2:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #DCCFF6 0%, #C5A8E8 100%); padding: 2rem; border-radius: 25px; text-align:center; box-shadow: 0 12px 35px rgba(0,0,0,0.08); position:relative; overflow:hidden;">
            <div style="position:absolute; top:-15px; right:-15px; font-size:2.5rem; opacity:0.15;">✨</div>
            <div style="font-size:2.8rem; font-weight:700; color:#2D3748; font-family:'Poppins', sans-serif;">{avg_score:.1f}</div>
            <div style="font-size:0.95rem; color:#6B7280; font-weight:500; font-family:'Poppins', sans-serif; margin-top:0.3rem;">Gem. Score</div>
        </div>
        """, unsafe_allow_html=True)

    with stat_col3:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #A8E6CF 0%, #88D8B0 100%); padding: 2rem; border-radius: 25px; text-align:center; box-shadow: 0 12px 35px rgba(0,0,0,0.08); position:relative; overflow:hidden;">
            <div style="position:absolute; top:-15px; right:-15px; font-size:2.5rem; opacity:0.15;">🛡️</div>
            <div style="font-size:2.8rem; font-weight:700; color:#2D3748; font-family:'Poppins', sans-serif;">{baby_safe_percentage:.0f}%</div>
            <div style="font-size:0.95rem; color:#6B7280; font-weight:500; font-family:'Poppins', sans-serif; margin-top:0.3rem;">Baby-Safe</div>
        </div>
        """, unsafe_allow_html=True)

    with stat_col4:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #F2B94B 0%, #E8A840 100%); padding: 2rem; border-radius: 25px; text-align:center; box-shadow: 0 12px 35px rgba(0,0,0,0.08); position:relative; overflow:hidden;">
            <div style="position:absolute; top:-15px; right:-15px; font-size:2.5rem; opacity:0.15;">⭐</div>
            <div style="font-size:2.8rem; font-weight:700; color:#2D3748; font-family:'Poppins', sans-serif;">{total_ingredients}</div>
            <div style="font-size:0.95rem; color:#6B7280; font-weight:500; font-family:'Poppins', sans-serif; margin-top:0.3rem;">Ingrediënten</div>
        </div>
        """, unsafe_allow_html=True)

    # Add a visual chart section
    st.markdown("---")
    st.markdown('<div class="section-title"> Product Categorie Verdeling</div>', unsafe_allow_html=True)

    # Get category distribution
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT categorie, COUNT(*) as count
        FROM snacks
        GROUP BY categorie
        ORDER BY count DESC
    """)
    category_data = cursor.fetchall()
    conn.close()

    if category_data:
        import matplotlib.pyplot as plt
        import matplotlib.patches as mpatches

        categories = [row['categorie'] for row in category_data]
        counts = [row['count'] for row in category_data]

        # Create pie chart with custom colors
        fig, ax = plt.subplots(figsize=(12, 7))
        fig.patch.set_facecolor('none')
        ax.set_facecolor('none')
        colors = ['#B8E8D8', '#D9C5F0', '#F7C5C5', '#FFD4B8', '#A8D5B5', '#E8A0B0', '#87CEEB',
                  '#C5A8E8', '#A8D5E8', '#F0EAE0', '#E8D5B5', '#D5E8D5', '#E8D5E8']
        # Repeat colors if needed
        chart_colors = [colors[i % len(colors)] for i in range(len(categories))]
        wedges, texts, autotexts = ax.pie(counts, labels=None, autopct='%1.1f%%',
                                          colors=chart_colors,
                                          startangle=90,
                                          textprops={'fontsize': 5, 'weight': 'normal'})

        # Customize the chart
        ax.set_title('Verdeling van Productcategorieën', fontsize=12, fontweight='bold', pad=20)

        # Add legend with smaller font
        legend_patches = [mpatches.Patch(color=chart_colors[i], label=categories[i]) for i in range(len(categories))]
        ax.legend(handles=legend_patches, loc='center left', bbox_to_anchor=(1, 0, 0.5, 1), fontsize=7)

        plt.tight_layout()
        st.pyplot(fig)
        plt.close()


# LOGIN
elif st.session_state.page == "login":
    st.markdown('<div class="section-title"> Voor elke hap een gerust gevoel — log in om te starten! </div>', unsafe_allow_html=True)
    col1, col2 = st.columns([1, 2])
    with col2:
        with st.container():
            username = st.text_input("Gebruikersnaam")
            password = st.text_input("Wachtwoord", type="password")
            if st.button("Inloggen", type="primary"):
                if username and password:
                    result = login_user(username, password)
                    if result["success"]:
                        st.session_state.user = result
                        st.session_state.page = "home"
                        st.success(f"Welkom terug, {username}! 👋")
                        st.rerun()
                    else:
                        st.error(result["error"])
                else:
                    st.warning("Vul alle velden in.")


# REGISTER
elif st.session_state.page == "register":
    st.markdown('<div class="section-title"> Maak een account en ontdek alles over babyvoeding op een eenvoudige manier. </div>', unsafe_allow_html=True)
    col1, col2 = st.columns([1, 2])
    with col2:
        username = st.text_input("Gebruikersnaam")
        email = st.text_input("E-mailadres")
        password = st.text_input("Wachtwoord", type="password")
        password2 = st.text_input("Bevestig wachtwoord", type="password")
        profile_image = st.file_uploader("Profielfoto (optioneel)", type=["png", "jpg", "jpeg"])
        if st.button("Account aanmaken", type="primary"):
            if not (username and email and password):
                st.warning("Vul alle velden in.")
            elif password != password2:
                st.error("Wachtwoorden komen niet overeen.")
            elif len(password) < 6:
                st.error("Wachtwoord moet minstens 6 tekens zijn.")
            else:
                result = register_user(username, email, password, profile_image)
                if result["success"]:
                    st.session_state.user = result
                    st.session_state.page = "home"
                    st.success("Welkom! Je account is aangemaakt! 🎉")
                    st.rerun()
                else:
                    st.error(result["error"])


# SNACKS OVERZICHT
elif st.session_state.page == "snacks":
    st.markdown('<div class="section-title">🔍 Alle Snacks</div>', unsafe_allow_html=True)

    col_f1, col_f2 = st.columns([3, 1])
    with col_f1:
        zoek = st.text_input("🔎 Zoek op naam of merk", placeholder="bijv. HiPP, Organix…")
    with col_f2:
        cat_filter = st.selectbox("Categorie", ["Alle", "fruitsnack", "koekje", "puff", "gummi", "pap", "beschuit", "fruitreep"])

    snacks = get_all_snacks_with_scores()

    if zoek:
        zoek_l = zoek.lower()
        snacks = [s for s in snacks if zoek_l in s["naam"].lower() or zoek_l in (s["merk"] or "").lower()]
    if cat_filter != "Alle":
        snacks = [s for s in snacks if s.get("categorie") == cat_filter]

    if not snacks:
        st.info("Geen snacks gevonden.")
    else:
        cols = st.columns(2)
        for i, s in enumerate(snacks):
            score = s.get("score") or 0
            with cols[i % 2]:
                st.markdown(f"""
                <div class="snack-card">
                    <div style="display:flex; justify-content:space-between; align-items:start">
                        <div>
                            <b style="font-size:1.05rem">{s['naam']}</b><br>
                            <small style="color:#6B6B6B">{s['merk']} · {s.get('categorie','')}</small>
                        </div>
                        <div style="font-size:1.8rem">{score_emoji(score)}</div>
                    </div>
                </div>""", unsafe_allow_html=True)
                render_health_bar(score)
                baby_txt = "✅ Baby-safe" if s.get("baby_safe") else "⚠️ Controleer"
                badge_cls = "badge-good" if s.get("baby_safe") else "badge-bad"
                st.markdown(f'<span class="badge {badge_cls}">{baby_txt}</span>', unsafe_allow_html=True)
                if st.button(f"Details →", key=f"snack_{s['id']}"):
                    st.session_state.selected_snack = s["id"]
                    st.session_state.page = "detail"
                    st.rerun()


# DETAIL
elif st.session_state.page == "detail" and st.session_state.selected_snack:
    snack_id = st.session_state.selected_snack
    s = get_snack_detail(snack_id)
    h = s.get("health", {})
    v = s.get("voedingswaarden", {})

    if st.button("← Terug naar overzicht"):
        st.session_state.page = "snacks"
        st.rerun()

    st.markdown(f"## {s['naam']}")
    st.markdown(f"**{s['merk']}** · *{s.get('categorie', '')}* · Vanaf {s.get('leeftijd_min', 6)} maanden")

    col1, col2 = st.columns([1, 1])
    with col1:
        score = h.get("score", 0)
        st.markdown("### 📊 Gezondheidsscore")
        render_health_bar(score)
        st.markdown(f"**Label:** {h.get('label', 'Onbekend')}")
        st.markdown(f"**Advies:** {h.get('advies', '')}")

        if h.get("baby_safe"):
            st.success("✅ Baby-safe")
        else:
            st.warning("⚠️ Niet volledig aanbevolen voor baby's")

    with col2:
        if v:
            st.markdown("### 🥗 Voedingswaarden (per 100g)")
            nv_data = {
                "🔥 Calorieën": f"{v.get('calorieën', 0)} kcal",
                "🍬 Suiker": f"{v.get('suiker', 0)}g",
                "🧈 Vet": f"{v.get('vet', 0)}g",
                "  Waarvan verzadigd": f"{v.get('verzadigd_vet', 0)}g",
                "🌾 Vezels": f"{v.get('vezels', 0)}g",
                "💪 Eiwitten": f"{v.get('eiwitten', 0)}g",
                "🧂 Zout": f"{v.get('zout', 0)}g",
            }
            for k, val in nv_data.items():
                st.markdown(f"**{k}:** {val}")

    st.markdown("---")
    col3, col4 = st.columns([1, 1])

    with col3:
        st.markdown("### Ingrediënten")
        for ing in s.get("ingredienten", []):
            cls = "badge-bad" if ing.get("is_additief") else ("badge-ok" if ing.get("is_allergeen") else "badge-good")
            suffix = " ⚠️" if ing.get("is_additief") else (" 🚨" if ing.get("is_allergeen") else "")
            st.markdown(
                f'<span class="badge {cls}">{ing["ingredient_naam"]} {ing.get("hoeveelheid","")}{suffix}</span>',
                unsafe_allow_html=True
            )

    with col4:
        result = analyze_snack(snack_id)
        if result.get("waarschuwingen"):
            st.markdown("### ⚠️ Waarschuwingen")
            for w in result["waarschuwingen"]:
                st.markdown(f"- {w}")
        if result.get("positieven"):
            st.markdown("### ✅ Positieve punten")
            for p in result["positieven"]:
                st.markdown(f"- {p}")

    st.markdown("---")
    st.markdown("### 🛒 Prijzen & Beschikbaarheid")
    prijzen = get_prijzen(snack_id)
    if prijzen:
        best = min(prijzen, key=lambda x: x["prijs"])
        cols = st.columns(len(prijzen))
        for i, p in enumerate(prijzen):
            with cols[i]:
                is_best = p == best
                border = "border: 2px solid #6BBF8E;" if is_best else ""
                st.markdown(f"""
                <div class="snack-card" style="{border} text-align:center; padding:0.8rem">
                    <b>{p['winkel']}</b><br>
                    <span style="font-size:1.3rem; color:#E8A0B0">€ {p['prijs']:.2f}</span>
                    {'<br><span class="badge badge-good">Beste prijs</span>' if is_best else ''}
                </div>""", unsafe_allow_html=True)
    else:
        st.info("Geen prijsinfo beschikbaar.")

    similars = get_similar_snacks(snack_id, s.get("categorie", ""))
    if similars:
        st.markdown("---")
        st.markdown("### 🔄 Vergelijkbare producten")
        cols = st.columns(len(similars))
        for i, sim in enumerate(similars):
            with cols[i]:
                sim_score = sim.get("score") or 0
                st.markdown(f"""
                <div class="snack-card" style="text-align:center">
                    {score_emoji(sim_score)}<br>
                    <b>{sim['naam']}</b><br>
                    <small>{sim['merk']}</small>
                </div>""", unsafe_allow_html=True)
                render_health_bar(sim_score)
                if st.button("Bekijk", key=f"sim_{sim['id']}"):
                    st.session_state.selected_snack = sim["id"]
                    st.rerun()

    # Admin: prijzen & beschikbaarheid beheren
    if st.session_state.user and st.session_state.user.get("role") == "admin":
        st.markdown("---")
        st.markdown("### 🔧 Prijzen & Beschikbaarheid beheren")

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM winkels ORDER BY naam")
        alle_winkels = [dict(r) for r in cursor.fetchall()]
        cursor.execute("""
            SELECT sp.id, w.naam as winkel_naam, w.id as winkel_id, sp.prijs, sp.beschikbaar
            FROM snack_prijzen sp
            JOIN winkels w ON sp.winkel_id = w.id
            WHERE sp.snack_id = ?
            ORDER BY w.naam
        """, (snack_id,))
        alle_prijzen = [dict(r) for r in cursor.fetchall()]
        conn.close()

        if alle_prijzen:
            col_h1, col_h2, col_h3, col_h4 = st.columns([3, 2, 2, 1])
            col_h1.markdown("**Winkel**")
            col_h2.markdown("**Prijs**")
            col_h3.markdown("**Beschikbaar**")

            for p in alle_prijzen:
                c1, c2, c3, c4 = st.columns([3, 2, 2, 1])
                c1.markdown(p["winkel_naam"])
                c2.markdown(f"€ {p['prijs']:.2f}")
                beschikbaar_label = "✅ Ja" if p["beschikbaar"] else "❌ Nee"
                if c3.button(beschikbaar_label, key=f"toggle_b_{p['id']}"):
                    conn = get_connection()
                    conn.execute("UPDATE snack_prijzen SET beschikbaar = ? WHERE id = ?",
                                 (0 if p["beschikbaar"] else 1, p["id"]))
                    conn.commit()
                    conn.close()
                    st.rerun()
                if c4.button("🗑️", key=f"del_p_{p['id']}"):
                    conn = get_connection()
                    conn.execute("DELETE FROM snack_prijzen WHERE id = ?", (p["id"],))
                    conn.commit()
                    conn.close()
                    st.rerun()
        else:
            st.info("Nog geen prijzen toegevoegd.")

        st.markdown("**Prijs toevoegen / bijwerken:**")
        with st.form(f"prijs_form_{snack_id}"):
            winkel_opties = [w["naam"] for w in alle_winkels] + ["+ Nieuwe winkel"]
            col_f1, col_f2 = st.columns(2)
            with col_f1:
                winkel_keuze = st.selectbox("Winkel", winkel_opties)
                nieuwe_winkel_naam = st.text_input("Naam nieuwe winkel (alleen invullen bij '+ Nieuwe winkel')")
                nieuwe_winkel_url = st.text_input("Website nieuwe winkel (optioneel)")
            with col_f2:
                nieuwe_prijs = st.number_input("Prijs (€)", min_value=0.0, step=0.01, format="%.2f")
                nieuwe_beschikbaar = st.checkbox("Beschikbaar", value=True)

            if st.form_submit_button("➕ Toevoegen / Bijwerken", type="primary"):
                winkel_id = None
                if winkel_keuze == "+ Nieuwe winkel":
                    if not nieuwe_winkel_naam:
                        st.error("Geef een naam op voor de nieuwe winkel.")
                    else:
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("INSERT INTO winkels (naam, website) VALUES (?, ?)",
                                       (nieuwe_winkel_naam, nieuwe_winkel_url))
                        winkel_id = cursor.lastrowid
                        conn.commit()
                        conn.close()
                else:
                    winkel_id = next((w["id"] for w in alle_winkels if w["naam"] == winkel_keuze), None)

                if winkel_id:
                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute(
                        "SELECT id FROM snack_prijzen WHERE snack_id = ? AND winkel_id = ?",
                        (snack_id, winkel_id)
                    )
                    bestaand = cursor.fetchone()
                    if bestaand:
                        cursor.execute(
                            "UPDATE snack_prijzen SET prijs = ?, beschikbaar = ? WHERE id = ?",
                            (nieuwe_prijs, 1 if nieuwe_beschikbaar else 0, bestaand["id"])
                        )
                    else:
                        cursor.execute(
                            "INSERT INTO snack_prijzen (snack_id, winkel_id, prijs, beschikbaar) VALUES (?, ?, ?, ?)",
                            (snack_id, winkel_id, nieuwe_prijs, 1 if nieuwe_beschikbaar else 0)
                        )
                    conn.commit()
                    conn.close()
                    st.success("Prijs opgeslagen!")
                    st.rerun()


# SCANNER
elif st.session_state.page == "scanner":
    st.markdown('<div class="section-title"> Product Scanner</div>', unsafe_allow_html=True)
    st.markdown("Typ de naam van een product om het te zoeken.")

    query = st.text_input("Productnaam of merk", placeholder="bijv. HiPP Fruitsnack")
    if query and len(query) >= 2:
        results = match_snack_by_name(query)
        if results:
            for r in results:
                sc = r.get("score") or 0
                col_a, col_b = st.columns([3, 1])
                with col_a:
                    st.markdown(f"**{r['naam']}** — *{r['merk']}*")
                    render_health_bar(sc)
                with col_b:
                    if st.button("Details", key=f"search_{r['id']}"):
                        st.session_state.selected_snack = r["id"]
                        st.session_state.page = "detail"
                        st.rerun()
        else:
            st.info("Geen resultaten. Probeer een andere zoekterm.")


# FEED
elif st.session_state.page == "feed":
    st.markdown('<div class="section-title"> Parents Feed</div>', unsafe_allow_html=True)

    if st.session_state.user:
        with st.expander("➕ Nieuwe post maken"):
            snacks_list = get_all_snacks_with_scores()
            snack_options = {s["naam"]: s["id"] for s in snacks_list}
            post_tekst = st.text_area("Wat wil je delen?", placeholder="Mijn kleine ontdekking van vandaag…")
            post_snack = st.selectbox("Tag een product (optioneel)", ["— geen —"] + list(snack_options.keys()))
            post_img = st.file_uploader("Foto (optioneel)", type=["png","jpg","jpeg"], key="post_img")
            if st.button("Delen", type="primary"):
                if post_tekst:
                    img_path = None
                    if post_img:
                        os.makedirs("uploads", exist_ok=True)
                        img_path = f"uploads/{post_img.name}"
                        with open(img_path, "wb") as f:
                            f.write(post_img.read())
                    snack_id_val = snack_options.get(post_snack) if post_snack != "— geen —" else None
                    # Remove HTML tags from post text
                    clean_tekst = re.sub(r'<[^>]*>', '', post_tekst, flags=re.DOTALL)
                    conn = get_connection()
                    conn.execute(
                        "INSERT INTO posts (user_id, snack_id, tekst, image_path) VALUES (?,?,?,?)",
                        (st.session_state.user["user_id"], snack_id_val, clean_tekst, img_path)
                    )
                    conn.commit()
                    conn.close()
                    st.session_state.show_balloons = True
                    st.rerun()
                else:
                    st.warning("Schrijf eerst iets!")
    else:
        st.info("Log in om posts te maken en te liken.")

    # Show balloon animation if post was just published
    if st.session_state.show_balloons:
        st.success("🎉 Je blog is succesvol gepubliceerd! Bedankt om inspiratie te delen!")
        balloon_colors = ['balloon-mint', 'balloon-pink', 'balloon-lavender', 'balloon-blue', 'balloon-yellow', 'balloon-peach']
        balloon_html = '<div class="balloon-container">'
        for i in range(12):
            color = balloon_colors[i % len(balloon_colors)]
            left_pos = 5 + (i * 8)
            drift = f"{(-50 + (i * 10))}px"
            rotation = f"{(-30 + (i * 5))}deg"
            balloon_html += f'<div class="balloon {color}" style="left: {left_pos}%; --drift: {drift}; --rotation: {rotation}; animation-delay: {i * 0.15}s;"></div>'
        balloon_html += '</div>'
        st.markdown(balloon_html, unsafe_allow_html=True)
        st.session_state.show_balloons = False

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.*, u.username, u.profile_image_path, s.naam as snack_naam,
               (SELECT COUNT(*) FROM likes WHERE post_id = p.id) as like_count
        FROM posts p
        JOIN users u ON p.user_id = u.id
        LEFT JOIN snacks s ON p.snack_id = s.id
        ORDER BY p.created_at DESC
        LIMIT 20
    """)
    posts = [dict(r) for r in cursor.fetchall()]
    conn.close()

    if not posts:
        st.info("Nog geen posts. Wees de eerste! ")

    for post in posts:
        st.markdown(f"""
        <div class="feed-post">
            <div style="display:flex; align-items:center; gap:0.5rem; margin-bottom:0.5rem">
        """, unsafe_allow_html=True)

        if post.get('profile_image_path') and os.path.exists(post['profile_image_path']):
            st.image(post['profile_image_path'], width=40, caption=post['username'])
        else:
            st.markdown(f"""
                <div style="background:#D9C5F0; border-radius:50%; width:36px; height:36px;
                            display:flex; align-items:center; justify-content:center; font-weight:700">
                    {post['username'][0].upper()}
                </div>
            """, unsafe_allow_html=True)

        # Remove HTML tags from post text when displaying
        clean_tekst = post['tekst'].replace('<div>', '').replace('</div>', '').replace('<p style="margin:0.5rem 0">', '').replace('</p>', '')
        clean_tekst = re.sub(r'\s+', ' ', clean_tekst).strip()
        st.markdown(f"""
                <div>
                    <b>{post['username']}</b>
                    {'<br><span class="badge badge-info">🏷️ ' + post['snack_naam'] + '</span>' if post.get('snack_naam') else ''}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.text(clean_tekst)

        if post.get('image_path') and os.path.exists(post['image_path']):
            st.image(post['image_path'], width=400)

        st.markdown(f'<small style="color:#6B6B6B">❤️ {post['like_count']} likes</small>', unsafe_allow_html=True)

        col_l, col_c = st.columns([1, 4])
        with col_l:
            if st.session_state.user:
                if st.button(f"❤️ Like", key=f"like_{post['id']}"):
                    try:
                        conn = get_connection()
                        conn.execute(
                            "INSERT OR IGNORE INTO likes (post_id, user_id) VALUES (?,?)",
                            (post["id"], st.session_state.user["user_id"])
                        )
                        conn.commit()
                        conn.close()
                        st.rerun()
                    except:
                        pass

                if st.session_state.user["user_id"] == post["user_id"] or st.session_state.user.get("role") == "admin":
                    if st.button("️Verwijder deze post", key=f"delete_{post['id']}", type="secondary"):
                        try:
                            conn = get_connection()
                            conn.execute("DELETE FROM comments WHERE post_id = ?", (post["id"],))
                            conn.execute("DELETE FROM likes WHERE post_id = ?", (post["id"],))
                            conn.execute("DELETE FROM posts WHERE id = ?", (post["id"],))
                            conn.commit()
                            conn.close()
                            st.success("Post verwijderd!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Fout bij verwijderen: {e}")
                else:
                    st.caption(f"Post ID: {post['id']}, User ID: {post['user_id']}, Jouw ID: {st.session_state.user['user_id']}")

        with col_c:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT c.tekst, u.username FROM comments c
                JOIN users u ON c.user_id = u.id
                WHERE c.post_id = ? ORDER BY c.created_at
            """, (post["id"],))
            comments = cursor.fetchall()
            conn.close()

            for cm in comments:
                st.markdown(f"💬 **{cm['username']}:** {cm['tekst']}")

            if st.session_state.user:
                comment_key = f"comment_{post['id']}"
                new_comment = st.text_input("Reageer…", key=comment_key, label_visibility="collapsed")
                if new_comment and st.button("Stuur", key=f"send_{post['id']}"):
                    conn = get_connection()
                    conn.execute(
                        "INSERT INTO comments (post_id, user_id, tekst) VALUES (?,?,?)",
                        (post["id"], st.session_state.user["user_id"], new_comment)
                    )
                    conn.commit()
                    conn.close()
                    st.rerun()


# WINKELS
elif st.session_state.page == "winkels":
    st.markdown('<div class="section-title"> Winkels & Prijsvergelijking</div>', unsafe_allow_html=True)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.naam as snack, s.merk, w.naam as winkel, sp.prijs,
               hs.score, hs.label
        FROM snack_prijzen sp
        JOIN snacks s ON sp.snack_id = s.id
        JOIN winkels w ON sp.winkel_id = w.id
        LEFT JOIN health_scores hs ON s.id = hs.snack_id
        WHERE sp.beschikbaar = 1
        ORDER BY s.naam, sp.prijs
    """)
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()

    if rows:
        import pandas as pd
        df = pd.DataFrame(rows)
        df["score_label"] = df["score"].apply(lambda x: f"{score_emoji(x or 0)} {x}/100" if x else "—")
        df["prijs_str"] = df["prijs"].apply(lambda x: f"€ {x:.2f}")
        st.dataframe(
            df[["snack", "merk", "winkel", "prijs_str", "score_label"]].rename(columns={
                "snack": "Product", "merk": "Merk", "winkel": "Winkel",
                "prijs_str": "Prijs", "score_label": "Score"
            }),
            use_container_width=True,
            hide_index=True,
        )

        st.markdown("---")
        st.markdown("### Beste deals (laagste prijs per product)")
        beste = df.loc[df.groupby("snack")["prijs"].idxmin()]
        cols = st.columns(3)
        for i, (_, row) in enumerate(beste.head(6).iterrows()):
            with cols[i % 3]:
                st.markdown(f"""
                <div class="snack-card" style="text-align:center">
                    <b>{row['snack']}</b><br>
                    <small>{row['merk']}</small><br>
                    <span style="font-size:1.3rem; color:#E8A0B0; font-weight:800">€ {row['prijs']:.2f}</span><br>
                    <span class="badge badge-info">{row['winkel']}</span>
                </div>""", unsafe_allow_html=True)
    else:
        st.info("Geen prijsdata beschikbaar.")


# ADMIN PRODUCTS BEHEREN
elif st.session_state.page == "admin_products":
    if not st.session_state.user or st.session_state.user.get("role") != "admin":
        st.error("Je hebt geen toegang tot deze pagina.")
        st.session_state.page = "home"
        st.rerun()

    st.markdown('<div class="section-title"> Producten Beheren</div>', unsafe_allow_html=True)
    if st.button("← Terug"):
        st.session_state.page = "home"
        st.rerun()

    snacks = get_all_snacks_with_scores()
    st.markdown(f"**{len(snacks)} producten** in de database")
    st.markdown("---")

    zoek_admin = st.text_input(" Zoek het product", placeholder="naam of merk…")
    if zoek_admin:
        zoek_l = zoek_admin.lower()
        snacks = [s for s in snacks if zoek_l in s["naam"].lower() or zoek_l in (s["merk"] or "").lower()]

    for s in snacks:
        score = s.get("score") or 0
        col1, col2, col3 = st.columns([5, 1, 1])
        with col1:
            st.markdown(f"**{s['naam']}** — *{s['merk']}* · {s.get('categorie','')} · {score_emoji(score)} {score}/100")
        with col2:
            if st.button("✏️", key=f"edit_{s['id']}", help="Bewerken"):
                st.session_state.edit_snack_id = s["id"]
                st.session_state.page = "admin_edit_snack"
                st.rerun()
        with col3:
            if st.button("🗑️", key=f"del_{s['id']}", help="Verwijderen"):
                result = delete_snack(s["id"])
                if result["success"]:
                    st.success(f"'{s['naam']}' verwijderd.")
                    st.rerun()
                else:
                    st.error(result["error"])


# ADMIN EDIT SNACK
elif st.session_state.page == "admin_edit_snack" and st.session_state.edit_snack_id:
    if not st.session_state.user or st.session_state.user.get("role") != "admin":
        st.error("Je hebt geen toegang tot deze pagina.")
        st.session_state.page = "home"
        st.rerun()

    snack_id = st.session_state.edit_snack_id
    s = get_snack_detail(snack_id)
    existing_ings = s.get("ingredienten", [])
    existing_v = s.get("voedingswaarden", {})

    st.markdown('<div class="section-title">✏️ Product Bewerken</div>', unsafe_allow_html=True)
    if st.button("← Terug naar producten"):
        st.session_state.page = "admin_products"
        st.rerun()

    CATEGORIEEN = ["fruitsnack", "koekje", "puff", "gummi", "pap", "beschuit", "fruitreep",
                   "melk", "groentepotje", "fruitpotje", "maaltijdpotje", "muesli", "smoothie", "fruitpuree"]

    with st.form("edit_snack_form"):
        st.markdown("### Product Informatie")
        col1, col2 = st.columns(2)
        with col1:
            naam = st.text_input("Productnaam *", value=s["naam"])
            merk = st.text_input("Merk *", value=s.get("merk", "") or "")
            cat_idx = CATEGORIEEN.index(s["categorie"]) if s.get("categorie") in CATEGORIEEN else 0
            categorie = st.selectbox("Categorie *", CATEGORIEEN, index=cat_idx)
        with col2:
            leeftijd_min = st.number_input("Minimum leeftijd (maanden) *", min_value=0, max_value=48, value=int(s.get("leeftijd_min") or 6))
            beschrijving = st.text_area("Beschrijving", value=s.get("beschrijving", "") or "")
            image = st.file_uploader("Nieuwe afbeelding (optioneel)", type=["png", "jpg", "jpeg"])

        st.markdown("---")
        st.markdown("### 🧪 Ingrediënten")
        num_ingredients = st.number_input("Aantal ingrediënten", min_value=1, max_value=20, value=max(1, len(existing_ings)))
        ingredienten_list = []

        for i in range(int(num_ingredients)):
            ex = existing_ings[i] if i < len(existing_ings) else {}
            with st.expander(f"Ingrediënt {i+1}", expanded=(i == 0)):
                ci1, ci2, ci3 = st.columns([3, 2, 2])
                with ci1:
                    ing_naam = st.text_input(f"Naam {i+1} *", key=f"e_ing_naam_{i}", value=ex.get("ingredient_naam", ""))
                with ci2:
                    ing_hoeveelheid = st.text_input(f"Hoeveelheid {i+1}", key=f"e_ing_hoev_{i}", value=ex.get("hoeveelheid", "") or "")
                with ci3:
                    ing_additief = st.checkbox(f"Additief {i+1}", key=f"e_ing_add_{i}", value=bool(ex.get("is_additief", 0)))
                    ing_allergeen = st.checkbox(f"Allergeen {i+1}", key=f"e_ing_all_{i}", value=bool(ex.get("is_allergeen", 0)))
                if ing_naam:
                    ingredienten_list.append({
                        "naam": ing_naam,
                        "hoeveelheid": ing_hoeveelheid,
                        "is_additief": 1 if ing_additief else 0,
                        "is_allergeen": 1 if ing_allergeen else 0,
                    })

        st.markdown("---")
        st.markdown("### 🥗 Voedingswaarden (per 100g)")
        cn1, cn2 = st.columns(2)
        with cn1:
            calorieën   = st.number_input("Calorieën (kcal)", min_value=0.0, value=float(existing_v.get("calorieën", 0) or 0))
            suiker       = st.number_input("Suiker (g)",       min_value=0.0, value=float(existing_v.get("suiker", 0) or 0))
            vet          = st.number_input("Vet (g)",          min_value=0.0, value=float(existing_v.get("vet", 0) or 0))
            verzadigd_vet = st.number_input("Verzadigd vet (g)", min_value=0.0, value=float(existing_v.get("verzadigd_vet", 0) or 0))
        with cn2:
            vezels   = st.number_input("Vezels (g)",   min_value=0.0, value=float(existing_v.get("vezels", 0) or 0))
            eiwitten = st.number_input("Eiwitten (g)", min_value=0.0, value=float(existing_v.get("eiwitten", 0) or 0))
            zout     = st.number_input("Zout (g)",     min_value=0.0, value=float(existing_v.get("zout", 0) or 0))

        voedingswaarden_dict = {
            "calorieën": calorieën, "suiker": suiker, "vet": vet,
            "verzadigd_vet": verzadigd_vet, "vezels": vezels,
            "eiwitten": eiwitten, "zout": zout,
        }

        st.markdown("---")
        submitted = st.form_submit_button("💾 Wijzigingen Opslaan", type="primary")

        if submitted:
            if not naam or not merk or not categorie:
                st.error("Vul alle verplichte velden in.")
            elif not ingredienten_list:
                st.error("Voeg minimaal één ingrediënt toe.")
            else:
                image_path = s.get("image_path")
                if image:
                    os.makedirs("uploads/products", exist_ok=True)
                    image_path = f"uploads/products/{naam.replace(' ', '_')}_{image.name}"
                    with open(image_path, "wb") as f:
                        f.write(image.read())
                result = update_snack(snack_id, naam, merk, beschrijving, categorie, leeftijd_min,
                                      ingredienten_list, voedingswaarden_dict, image_path)
                if result["success"]:
                    analyze_snack(snack_id)
                    st.success(f"Product '{naam}' bijgewerkt!")
                    st.session_state.page = "admin_products"
                    st.rerun()
                else:
                    st.error(f"Fout bij opslaan: {result['error']}")


# ADMIN ADD SNACK
elif st.session_state.page == "admin_add_snack":
    # Check if user is admin
    if not st.session_state.user or st.session_state.user.get("role") != "admin":
        st.error("Je hebt geen toegang tot deze pagina.")
        st.session_state.page = "home"
        st.rerun()
    
    st.markdown('<div class="section-title">➕ Nieuw Product Toevoegen</div>', unsafe_allow_html=True)
    
    with st.form("add_snack_form"):
        st.markdown("### 📦 Product Informatie")
        col1, col2 = st.columns(2)
        with col1:
            naam = st.text_input("Productnaam *", placeholder="bijv. HiPP Organic Fruitsnack")
            merk = st.text_input("Merk *", placeholder="bijv. HiPP")
            categorie = st.selectbox("Categorie *", ["fruitsnack", "koekje", "puff", "gummi", "pap", "beschuit", "fruitreep", "melk", "groentepotje", "fruitpotje", "maaltijdpotje", "muesli", "smoothie", "fruitpuree"])
        with col2:
            leeftijd_min = st.number_input("Minimum leeftijd (maanden) *", min_value=0, max_value=48, value=6)
            beschrijving = st.text_area("Beschrijving", placeholder="Korte beschrijving van het product...")
            image = st.file_uploader("Productafbeelding (optioneel)", type=["png", "jpg", "jpeg"])
        
        st.markdown("---")
        st.markdown("### 🧪 Ingrediënten")
        st.info("Voeg minimaal één ingrediënt toe.")
        
        # Dynamic ingredient input
        num_ingredients = st.number_input("Aantal ingrediënten", min_value=1, max_value=20, value=1)
        ingredienten_list = []
        
        for i in range(num_ingredients):
            with st.expander(f"Ingrediënt {i+1}", expanded=(i == 0)):
                col_ing1, col_ing2, col_ing3 = st.columns([3, 2, 2])
                with col_ing1:
                    ing_naam = st.text_input(f"Ingrediëntnaam {i+1} *", key=f"ing_naam_{i}")
                with col_ing2:
                    ing_hoeveelheid = st.text_input(f"Hoeveelheid {i+1}", key=f"ing_hoeveelheid_{i}", placeholder="bijv. 30%")
                with col_ing3:
                    ing_is_additief = st.checkbox(f"Additief {i+1}", key=f"ing_additief_{i}")
                    ing_is_allergeen = st.checkbox(f"Allergeen {i+1}", key=f"ing_allergeen_{i}")
                
                if ing_naam:
                    ingredienten_list.append({
                        "naam": ing_naam,
                        "hoeveelheid": ing_hoeveelheid or "",
                        "is_additief": 1 if ing_is_additief else 0,
                        "is_allergeen": 1 if ing_is_allergeen else 0
                    })
        
        st.markdown("---")
        st.markdown("### 🥗 Voedingswaarden (per 100g)")
        col_nut1, col_nut2 = st.columns(2)
        with col_nut1:
            calorieën = st.number_input("Calorieën (kcal)", min_value=0.0, value=0.0)
            suiker = st.number_input("Suiker (g)", min_value=0.0, value=0.0)
            vet = st.number_input("Vet (g)", min_value=0.0, value=0.0)
            verzadigd_vet = st.number_input("Verzadigd vet (g)", min_value=0.0, value=0.0)
        with col_nut2:
            vezels = st.number_input("Vezels (g)", min_value=0.0, value=0.0)
            eiwitten = st.number_input("Eiwitten (g)", min_value=0.0, value=0.0)
            zout = st.number_input("Zout (g)", min_value=0.0, value=0.0)
        
        voedingswaarden_dict = {
            "calorieën": calorieën,
            "suiker": suiker,
            "vet": vet,
            "verzadigd_vet": verzadigd_vet,
            "vezels": vezels,
            "eiwitten": eiwitten,
            "zout": zout
        }
        
        st.markdown("---")
        submitted = st.form_submit_button("Product Toevoegen", type="primary")
        
        if submitted:
            # Validation
            if not naam or not merk or not categorie:
                st.error("Vul alle verplichte velden in (Productnaam, Merk, Categorie).")
            elif not ingredienten_list:
                st.error("Voeg minimaal één ingrediënt toe.")
            else:
                # Handle image upload
                image_path = None
                if image:
                    os.makedirs("uploads/products", exist_ok=True)
                    image_path = f"uploads/products/{naam.replace(' ', '_')}_{image.name}"
                    with open(image_path, "wb") as f:
                        f.write(image.read())
                
                # Add snack to database
                result = add_snack(naam, merk, beschrijving, categorie, leeftijd_min, ingredienten_list, voedingswaarden_dict, image_path)
                
                if result["success"]:
                    analyze_snack(result["snack_id"])
                    st.success(f"Product '{naam}' succesvol toegevoegd! 🎉")
                    st.balloons()
                    st.session_state.page = "snacks"
                    st.rerun()
                else:
                    st.error(f"Fout bij toevoegen: {result['error']}")
