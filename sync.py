from urllib.parse import quote
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import psycopg2
import plotly.express as px
import plotly.graph_objects as go


# ==========================================
# 1. KONFIGURASI WEBSITE, AKUN ADMIN & TEMA
# ==========================================

URL_WEBSITE_SIMONICA = "https://simonica-su-brsfbk9bt4oatxd8hezwqt.streamlit.app/"

ADMIN_EMAIL = "andreassinaga200517@gmail.com"
ADMIN_PASSWORD = "AdminSimonica2026!"

st.set_page_config(
    page_title="SIMONICA-SU · Monitoring Cabai Sumut",
    page_icon="🌶️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Warna chart: Merah untuk Cabai Merah Keriting, Hijau untuk Cabai Rawit
WARNA_KOMODITAS = {
    "Cabai Merah Keriting": "#B91C1C",
    "Cabai Rawit": "#15803D",
    "Tidak Diketahui": "#64748B"
}

# Gambar panen cabai merah segar (cadangan & aksen Hero Banner)
BG_CABAI_SCROLL = (
    "https://png.pngtree.com/thumb_back/fh260/background/20250704/"
    "pngtree-fresh-red-chili-peppers-heap-spicy-food-harvest-image_17591770.webp"
)

# Video latar belakang cabai untuk halaman login awal (MP4 langsung + cadangan otomatis)
VIDEO_BG_CABAI_URLS = [
    "https://assets.mixkit.co/videos/preview/mixkit-red-chili-peppers-on-a-wooden-table-42885-large.mp4",
    "https://assets.mixkit.co/videos/preview/mixkit-red-peppers-falling-in-slow-motion-42889-large.mp4",
]

# Ilustrasi SVG 2D Animasi Cabai Merah & Cabai Rawit
HERO_2D_SVG = (
    '<div class="hero-2d-stage" aria-hidden="true">'
    '<svg class="hero-2d-particle p1" viewBox="0 0 40 40"><path d="M20 4 C30 10, 34 22, 20 36 C6 22, 10 10, 20 4 Z" fill="#4ADE80" fill-opacity="0.85"/></svg>'
    '<svg class="hero-2d-particle p2" viewBox="0 0 40 40"><circle cx="20" cy="20" r="10" fill="#FDE68A" fill-opacity="0.85"/></svg>'
    '<svg class="hero-2d-particle p3" viewBox="0 0 40 40"><path d="M20 4 C30 10, 34 22, 20 36 C6 22, 10 10, 20 4 Z" fill="#FCA5A5" fill-opacity="0.85"/></svg>'
    '<svg class="chili-2d-red" viewBox="0 0 180 180" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<ellipse cx="92" cy="162" rx="42" ry="8" fill="rgba(15,23,42,0.28)"/>'
    '<path d="M118 36 C126 22, 142 18, 150 24 C144 30, 134 34, 126 42" stroke="#22C55E" stroke-width="7" stroke-linecap="round"/>'
    '<path d="M106 44 C112 34, 126 34, 130 44 C122 50, 112 50, 106 44 Z" fill="#16A34A"/>'
    '<path d="M114 42 C132 58, 134 94, 106 124 C84 148, 50 156, 34 148 C28 145, 30 138, 38 134 C60 124, 78 104, 88 76 C94 58, 100 44, 114 42 Z" fill="url(#gradCabaiMerah)" stroke="#FEF3C7" stroke-width="2.5"/>'
    '<path d="M104 56 C112 68, 110 88, 96 106" stroke="#FFFFFF" stroke-opacity="0.65" stroke-width="4" stroke-linecap="round"/>'
    '<defs><linearGradient id="gradCabaiMerah" x1="34" y1="42" x2="128" y2="152" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#EF4444"/><stop offset="55%" stop-color="#DC2626"/><stop offset="100%" stop-color="#7F1D1D"/>'
    '</linearGradient></defs></svg>'
    '<svg class="chili-2d-green" viewBox="0 0 140 140" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<path d="M44 32 C36 20, 24 18, 18 24 C24 29, 32 32, 38 38" stroke="#86EFAC" stroke-width="5.5" stroke-linecap="round"/>'
    '<path d="M46 36 C32 48, 30 76, 52 98 C68 114, 92 120, 104 114 C108 112, 106 106, 100 103 C84 96, 70 82, 63 62 C59 49, 55 38, 46 36 Z" fill="url(#gradCabaiRawit)" stroke="#FEF3C7" stroke-width="2"/>'
    '<path d="M52 48 C48 58, 50 72, 60 85" stroke="#FFFFFF" stroke-opacity="0.6" stroke-width="3" stroke-linecap="round"/>'
    '<defs><linearGradient id="gradCabaiRawit" x1="32" y1="36" x2="106" y2="116" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#4ADE80"/><stop offset="55%" stop-color="#16A34A"/><stop offset="100%" stop-color="#14532D"/>'
    '</linearGradient></defs></svg>'
    '</div>'
    '<div class="hero-wave-2d" aria-hidden="true">'
    '<svg viewBox="0 0 1440 70" preserveAspectRatio="none">'
    '<path class="wave-layer-1" d="M0,36 C240,68 480,4 720,36 C960,68 1200,4 1440,36 L1440,70 L0,70 Z" fill="rgba(253,251,247,0.22)"/>'
    '<path class="wave-layer-2" d="M0,46 C320,14 640,72 960,38 C1180,16 1320,52 1440,42 L1440,70 L0,70 Z" fill="rgba(253,251,247,0.34)"/>'
    '</svg></div>'
)

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,700;0,800;1,700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html {{
        scroll-behavior: smooth;
    }}

    html, body, [class*="css"] {{
        font-family: 'Plus Jakarta Sans', sans-serif;
    }}

    /* ==========================================
       KEYFRAMES ANIMASI ENTRANCE, MARQUEE & MOTION
       ========================================== */
    @keyframes entranceCurtainFade {{
        0% {{
            opacity: 1;
            transform: translateY(0);
        }}
        72% {{
            opacity: 1;
            transform: translateY(0);
        }}
        100% {{
            opacity: 0;
            transform: translateY(-100%);
            visibility: hidden;
        }}
    }}

    @keyframes entranceLogoPop {{
        0% {{
            opacity: 0;
            transform: scale(0.86) translateY(14px);
            letter-spacing: 0.14em;
        }}
        55% {{
            opacity: 1;
            transform: scale(1.02) translateY(0);
            letter-spacing: 0.04em;
        }}
        100% {{
            opacity: 1;
            transform: scale(1) translateY(0);
            letter-spacing: 0.02em;
        }}
    }}

    @keyframes entranceLineExpand {{
        0% {{
            width: 0%;
            opacity: 0;
        }}
        100% {{
            width: 150px;
            opacity: 1;
        }}
    }}

    @keyframes fadeSlideUp {{
        0% {{
            opacity: 0;
            transform: translateY(26px) scale(0.985);
            filter: blur(2px);
        }}
        100% {{
            opacity: 1;
            transform: translateY(0) scale(1);
            filter: blur(0);
        }}
    }}

    @keyframes heroReveal {{
        0% {{
            opacity: 0;
            transform: translateY(22px) scale(0.98);
            filter: blur(3px);
        }}
        100% {{
            opacity: 1;
            transform: translateY(0) scale(1);
            filter: blur(0);
        }}
    }}

    @keyframes sidebarSlideIn {{
        0% {{
            opacity: 0;
            transform: translateX(-22px);
        }}
        100% {{
            opacity: 1;
            transform: translateX(0);
        }}
    }}

    @keyframes marqueeScroll {{
        0% {{
            transform: translateX(0%);
        }}
        100% {{
            transform: translateX(-50%);
        }}
    }}

    @keyframes floatGentle {{
        0%, 100% {{
            transform: translateY(0px);
        }}
        50% {{
            transform: translateY(-4px);
        }}
    }}

    @keyframes chiliSwayRed {{
        0%, 100% {{
            transform: translateY(0px) rotate(-4deg);
        }}
        50% {{
            transform: translateY(-10px) rotate(5deg);
        }}
    }}

    @keyframes chiliSwayGreen {{
        0%, 100% {{
            transform: translateY(0px) rotate(6deg);
        }}
        50% {{
            transform: translateY(-8px) rotate(-6deg);
        }}
    }}

    @keyframes particleFloat {{
        0%, 100% {{
            transform: translateY(0px) rotate(0deg) scale(1);
            opacity: 0.8;
        }}
        50% {{
            transform: translateY(-14px) rotate(22deg) scale(1.12);
            opacity: 1;
        }}
    }}

    @keyframes waveFlow {{
        0% {{
            transform: translateX(0px);
        }}
        50% {{
            transform: translateX(-28px);
        }}
        100% {{
            transform: translateX(0px);
        }}
    }}

    @keyframes shimmerSweep {{
        0% {{
            transform: translateX(-120%) skewX(-20deg);
        }}
        100% {{
            transform: translateX(260%) skewX(-20deg);
        }}
    }}

    @keyframes pulseDot {{
        0%, 100% {{
            box-shadow: 0 0 0 0 rgba(74, 222, 128, 0.75);
        }}
        50% {{
            box-shadow: 0 0 0 8px rgba(74, 222, 128, 0);
        }}
    }}

    @keyframes gradientShift {{
        0% {{ background-position: 0% 50%; }}
        50% {{ background-position: 100% 50%; }}
        100% {{ background-position: 0% 50%; }}
    }}

    /* Tirai Sambutan Entrance Saat Membuka / Ganti Mode */
    .simonica-entrance-curtain {{
        position: fixed;
        inset: 0;
        background: linear-gradient(135deg, #14361F 0%, #1C1917 55%, #7F1D1D 100%);
        z-index: 999998;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        pointer-events: none;
        animation: entranceCurtainFade 1.35s cubic-bezier(0.77, 0, 0.175, 1) forwards;
    }}

    .entrance-emblem {{
        font-family: 'Playfair Display', Georgia, serif;
        font-size: clamp(1.8rem, 3.6vw, 2.8rem);
        font-weight: 800;
        color: #FDFBF7;
        margin: 0;
        animation: entranceLogoPop 0.85s cubic-bezier(0.22, 1, 0.36, 1) both;
    }}

    .entrance-sub {{
        font-size: 0.86rem;
        font-weight: 600;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: #FDE68A;
        margin-top: 8px;
        animation: fadeSlideUp 0.7s ease-out 0.15s both;
    }}

    .entrance-line {{
        height: 3px;
        background: linear-gradient(90deg, #4ADE80, #FDE68A, #F87171);
        border-radius: 999px;
        margin-top: 14px;
        animation: entranceLineExpand 0.75s cubic-bezier(0.22, 1, 0.36, 1) 0.15s both;
    }}

    /* Video Background Fullscreen Khusus Halaman Login */
    .login-video-bg-wrap {{
        position: fixed;
        inset: 0;
        width: 100vw;
        height: 100vh;
        z-index: 0;
        overflow: hidden;
        pointer-events: none;
        background: url("{BG_CABAI_SCROLL}") center / cover no-repeat;
    }}

    .login-video-bg-wrap video {{
        position: absolute;
        top: 50%;
        left: 50%;
        min-width: 100%;
        min-height: 100%;
        width: auto;
        height: auto;
        transform: translate(-50%, -50%);
        object-fit: cover;
        filter: saturate(1.15) contrast(1.05);
    }}

    .login-video-overlay {{
        position: absolute;
        inset: 0;
        background: linear-gradient(
            135deg,
            rgba(20, 54, 31, 0.78) 0%,
            rgba(28, 25, 23, 0.72) 50%,
            rgba(127, 29, 29, 0.78) 100%
        );
        backdrop-filter: blur(2px);
        -webkit-backdrop-filter: blur(2px);
    }}

    /* Bilah Progres Scroll di Paling Atas Layar */
    #simonica-scroll-progress {{
        position: fixed;
        top: 0;
        left: 0;
        height: 4px;
        width: 0%;
        background: linear-gradient(90deg, #991B1B, #D97706, #15803D);
        background-size: 200% 200%;
        animation: gradientShift 4s ease infinite;
        z-index: 999999;
        border-radius: 0 4px 4px 0;
        transition: width 0.12s ease-out;
    }}

    /* Kelas helper untuk Scroll Reveal via JavaScript */
    .reveal-on-scroll {{
        opacity: 0;
        transform: translateY(24px);
        transition: opacity 0.65s cubic-bezier(0.22, 1, 0.36, 1),
                    transform 0.65s cubic-bezier(0.22, 1, 0.36, 1);
    }}

    .reveal-on-scroll.is-visible {{
        opacity: 1;
        transform: translateY(0);
    }}

    /* Latar Belakang Warm Ivory Bersih & Elegan Ala Editorial Modern */
    .stApp {{
        background-color: #FDFBF7;
        background-image:
            radial-gradient(#E2DAC8 0.85px, transparent 0.85px),
            linear-gradient(180deg, #FDFBF7 0%, #F7F4EB 100%);
        background-size: 22px 22px, 100% 100%;
        background-attachment: scroll;
        color: #1C1917;
    }}

    [data-testid="stAppViewContainer"] > .main {{
        background: transparent;
        position: relative;
        z-index: 1;
    }}

    [data-testid="stHeader"] {{
        background: rgba(253, 251, 247, 0.88) !important;
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border-bottom: 1px solid #E5DFD0;
        z-index: 2;
    }}

    .block-container {{
        padding-top: 1.75rem;
        padding-bottom: 2.75rem;
        max-width: 1240px;
        background: transparent;
        position: relative;
        z-index: 2;
    }}

    /* Seluruh teks umum & label widget gelap dan kontras */
    .main [data-testid="stMarkdownContainer"] p,
    .main [data-testid="stMarkdownContainer"] li,
    .main [data-testid="stMarkdownContainer"] span,
    .main label,
    .main [data-testid="stWidgetLabel"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {{
        color: #1C1917 !important;
        font-weight: 500;
    }}

    /* Kartu Kontrol Gaya Editorial Bersih */
    .main [data-testid="stSelectbox"],
    .main [data-testid="stRadio"],
    .main [data-testid="stMultiSelect"],
    .main [data-testid="stTextInput"],
    .main [data-testid="stNumberInput"],
    .main [data-testid="stForm"],
    [data-testid="stSidebar"] [data-testid="stSelectbox"],
    [data-testid="stSidebar"] [data-testid="stRadio"],
    [data-testid="stSidebar"] [data-testid="stMultiSelect"],
    [data-testid="stSidebar"] [data-testid="stTextInput"] {{
        background: rgba(255, 255, 255, 0.96) !important;
        backdrop-filter: blur(10px);
        padding: 13px 16px;
        border-radius: 16px;
        border: 1px solid #E5DFD0;
        box-shadow: 0 8px 24px rgba(28, 25, 23, 0.08);
        margin-bottom: 10px;
        transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
    }}

    .main [data-testid="stSelectbox"]:hover,
    .main [data-testid="stRadio"]:hover,
    .main [data-testid="stTextInput"]:hover,
    .main [data-testid="stForm"]:hover {{
        transform: translateY(-2px);
        box-shadow: 0 12px 26px rgba(28, 25, 23, 0.12);
        border-color: #15803D;
    }}

    [data-baseweb="select"] > div,
    [data-baseweb="input"] > div {{
        background-color: #FDFBF7 !important;
        color: #1C1917 !important;
        border-color: #D6CFC0 !important;
        border-radius: 11px !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }}

    [data-baseweb="select"] span,
    [data-baseweb="select"] div,
    [data-baseweb="input"] input {{
        color: #1C1917 !important;
    }}

    [data-baseweb="popover"],
    [data-baseweb="menu"],
    ul[role="listbox"] {{
        background-color: #FFFFFF !important;
        color: #1C1917 !important;
        border: 1px solid #D6CFC0 !important;
        border-radius: 14px !important;
        box-shadow: 0 14px 32px rgba(28, 25, 23, 0.14) !important;
        animation: fadeSlideUp 0.22s ease-out;
    }}

    ul[role="listbox"] li,
    [data-baseweb="menu"] li {{
        color: #1C1917 !important;
        background-color: #FFFFFF !important;
        transition: background-color 0.18s ease, padding-left 0.18s ease;
    }}

    ul[role="listbox"] li:hover,
    [data-baseweb="menu"] li:hover {{
        background-color: #ECFDF5 !important;
        color: #14532D !important;
        padding-left: 18px !important;
    }}

    .main [data-testid="stTabs"] {{
        background: #FFFFFF !important;
        padding: 18px 20px;
        border-radius: 20px;
        border: 1px solid #E5DFD0;
        box-shadow: 0 8px 24px rgba(28, 25, 23, 0.05);
        animation: fadeSlideUp 0.65s ease-out 0.25s both;
    }}

    .main [data-testid="stExpander"],
    [data-testid="stSidebar"] [data-testid="stExpander"] {{
        background: #FFFFFF !important;
        border-radius: 16px !important;
        border: 1px solid #E5DFD0 !important;
        box-shadow: 0 6px 18px rgba(28, 25, 23, 0.05);
        margin-bottom: 18px;
        animation: fadeSlideUp 0.65s ease-out 0.35s both;
        transition: transform 0.25s ease, box-shadow 0.25s ease;
    }}

    .main [data-testid="stExpander"]:hover {{
        transform: translateY(-2px);
        box-shadow: 0 12px 26px rgba(28, 25, 23, 0.09);
    }}

    .main [data-testid="stExpander"] summary,
    [data-testid="stSidebar"] [data-testid="stExpander"] summary {{
        background: linear-gradient(90deg, #FDFBF7, #ECFDF5) !important;
        border-radius: 14px !important;
        padding: 11px 16px !important;
    }}

    .main [data-testid="stExpander"] summary p,
    [data-testid="stSidebar"] [data-testid="stExpander"] summary p {{
        color: #14532D !important;
        font-weight: 700 !important;
    }}

    .main [data-testid="stExpanderDetails"],
    [data-testid="stSidebar"] [data-testid="stExpanderDetails"] {{
        background: #FFFFFF !important;
        padding: 12px 16px 16px 16px !important;
        border-radius: 0 0 16px 16px !important;
    }}

    [data-testid="stAlert"] {{
        background: #FFFFFF !important;
        border-radius: 16px !important;
        border: 1px solid #E5DFD0 !important;
        box-shadow: 0 6px 16px rgba(28, 25, 23, 0.05);
        animation: fadeSlideUp 0.55s ease-out both;
    }}

    /* Tombol Pill Organik Modern */
    [data-testid="stDownloadButton"] button,
    [data-testid="stButton"] button,
    [data-testid="stFormSubmitButton"] button {{
        background: #FFFFFF !important;
        color: #14532D !important;
        border: 1.5px solid #15803D !important;
        border-radius: 999px !important;
        font-weight: 600 !important;
        padding: 9px 22px !important;
        box-shadow: 0 4px 12px rgba(21, 128, 61, 0.12);
        transition: all 0.25s cubic-bezier(0.22, 1, 0.36, 1) !important;
    }}

    [data-testid="stDownloadButton"] button:hover,
    [data-testid="stButton"] button:hover,
    [data-testid="stFormSubmitButton"] button:hover {{
        background: linear-gradient(135deg, #15803D 0%, #166534 100%) !important;
        color: #FDFBF7 !important;
        transform: translateY(-2px);
        box-shadow: 0 10px 22px rgba(21, 128, 61, 0.28) !important;
    }}

    [data-testid="stDownloadButton"] button:active,
    [data-testid="stButton"] button:active,
    [data-testid="stFormSubmitButton"] button:active {{
        transform: translateY(0px) scale(0.98);
    }}

    /* Kartu Halaman Login Awal dengan Bingkai Glassmorphism di Atas Video */
    .login-role-card {{
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(253, 251, 247, 0.65);
        border-radius: 22px;
        padding: 26px 28px;
        box-shadow: 0 16px 36px rgba(0, 0, 0, 0.22);
        height: 100%;
        margin-bottom: 12px;
        transition: transform 0.32s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.32s ease;
    }}

    .login-role-card:hover {{
        transform: translateY(-6px);
        box-shadow: 0 22px 44px rgba(0, 0, 0, 0.30);
    }}

    .login-role-card.admin-card {{
        border-top: 5px solid #B91C1C;
        animation: fadeSlideUp 0.75s cubic-bezier(0.22, 1, 0.36, 1) 0.45s both;
    }}

    .login-role-card.user-card {{
        border-top: 5px solid #15803D;
        animation: fadeSlideUp 0.75s cubic-bezier(0.22, 1, 0.36, 1) 0.62s both;
    }}

    .login-card-title {{
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 1.28rem;
        font-weight: 800;
        color: #1C1917 !important;
        margin: 0 0 8px 0;
    }}

    .login-card-desc {{
        font-size: 0.89rem;
        color: #57534E !important;
        font-weight: 400 !important;
        margin: 0 0 6px 0;
        line-height: 1.6;
    }}

    /* Hero Banner Editorial Warm Organic + Ilustrasi 2D Animasi */
    .hero-card {{
        position: relative;
        overflow: hidden;
        background:
            linear-gradient(125deg, rgba(20, 54, 31, 0.90) 0%, rgba(127, 29, 29, 0.80) 56%, rgba(20, 83, 45, 0.88) 100%),
            url("{BG_CABAI_SCROLL}") center / cover scroll no-repeat;
        color: #FDFBF7;
        padding: 40px 42px 50px 42px;
        border-radius: 26px;
        box-shadow: 0 18px 38px rgba(28, 25, 23, 0.22);
        margin-bottom: 18px;
        border: 1px solid rgba(253, 251, 247, 0.35);
        animation: heroReveal 0.85s cubic-bezier(0.22, 1, 0.36, 1) 0.35s both;
    }}

    .hero-card.login-glass-hero {{
        background: linear-gradient(
            125deg,
            rgba(20, 54, 31, 0.76) 0%,
            rgba(127, 29, 29, 0.68) 56%,
            rgba(20, 83, 45, 0.76) 100%
        );
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
    }}

    .hero-card::after {{
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        width: 45%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(253, 251, 247, 0.14), transparent);
        animation: shimmerSweep 5.5s ease-in-out infinite;
        pointer-events: none;
    }}

    .hero-content-wrap {{
        position: relative;
        z-index: 2;
        max-width: calc(100% - 210px);
    }}

    @media (max-width: 900px) {{
        .hero-content-wrap {{
            max-width: 100%;
        }}
        .hero-2d-stage {{
            display: none;
        }}
    }}

    /* Panggung Animasi Vektor 2D di Sisi Kanan Hero */
    .hero-2d-stage {{
        position: absolute;
        right: 26px;
        top: 18px;
        width: 200px;
        height: 200px;
        z-index: 2;
        pointer-events: auto;
    }}

    .chili-2d-red {{
        position: absolute;
        right: 12px;
        top: 14px;
        width: 152px;
        height: 152px;
        filter: drop-shadow(0 10px 18px rgba(0, 0, 0, 0.35));
        animation: chiliSwayRed 3.8s ease-in-out infinite;
        transition: transform 0.3s ease;
    }}

    .hero-2d-stage:hover .chili-2d-red {{
        transform: scale(1.1) rotate(10deg);
    }}

    .chili-2d-green {{
        position: absolute;
        left: -6px;
        bottom: 12px;
        width: 104px;
        height: 104px;
        filter: drop-shadow(0 8px 14px rgba(0, 0, 0, 0.35));
        animation: chiliSwayGreen 3.2s ease-in-out infinite;
        transition: transform 0.3s ease;
    }}

    .hero-2d-stage:hover .chili-2d-green {{
        transform: scale(1.12) rotate(-12deg);
    }}

    .hero-2d-particle {{
        position: absolute;
        width: 22px;
        height: 22px;
        animation: particleFloat 4s ease-in-out infinite;
    }}

    .hero-2d-particle.p1 {{ top: 4px; left: 26px; animation-delay: 0s; }}
    .hero-2d-particle.p2 {{ top: 52px; right: 2px; width: 16px; height: 16px; animation-delay: 1.1s; }}
    .hero-2d-particle.p3 {{ bottom: 18px; right: 20px; animation-delay: 2.2s; }}

    /* Gelombang 2D Animasi di Bagian Bawah Hero */
    .hero-wave-2d {{
        position: absolute;
        bottom: -2px;
        left: 0;
        width: 108%;
        height: 44px;
        z-index: 1;
        pointer-events: none;
        overflow: hidden;
    }}

    .hero-wave-2d svg {{
        width: 100%;
        height: 100%;
        display: block;
    }}

    .wave-layer-1 {{
        animation: waveFlow 6s ease-in-out infinite;
    }}

    .wave-layer-2 {{
        animation: waveFlow 4.5s ease-in-out infinite reverse;
    }}

    .hero-badge {{
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: rgba(253, 251, 247, 0.14);
        backdrop-filter: blur(8px);
        color: #FDE68A !important;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        padding: 6px 16px;
        border-radius: 999px;
        margin-bottom: 14px;
        border: 1px solid rgba(253, 230, 138, 0.55);
        animation: floatGentle 3.4s ease-in-out infinite;
    }}

    .live-radar-dot {{
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #4ADE80;
        display: inline-block;
        animation: pulseDot 2s infinite;
    }}

    .hero-title {{
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 2.6rem;
        font-weight: 800;
        margin: 0 0 12px 0;
        line-height: 1.15;
        letter-spacing: -0.01em;
        color: #FDFBF7 !important;
        text-shadow: 0 2px 14px rgba(0, 0, 0, 0.55);
    }}

    .hero-subtitle {{
        font-size: 1rem;
        line-height: 1.65;
        margin: 0;
        color: #FDFBF7 !important;
        max-width: 780px;
        background: rgba(20, 35, 24, 0.62);
        backdrop-filter: blur(8px);
        padding: 14px 20px;
        border-radius: 16px;
        border: 1px solid rgba(253, 251, 247, 0.22);
    }}

    .hero-stickers {{
        display: flex;
        flex-wrap: wrap;
        gap: 9px;
        margin-top: 18px;
    }}

    .sticker-chip {{
        background: #FDFBF7;
        border: 1px solid #E5DFD0;
        color: #14532D !important;
        font-size: 0.8rem;
        font-weight: 700;
        padding: 6px 14px;
        border-radius: 999px;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.14);
        transition: transform 0.22s ease, background-color 0.22s ease, color 0.22s ease;
    }}

    .sticker-chip:hover {{
        transform: translateY(-3px) scale(1.05);
        background: #15803D;
        color: #FDFBF7 !important;
    }}

    /* Ticker Berita Pasar Berjalan (Marquee Kekinian) */
    .market-marquee-wrap {{
        background: #14361F;
        color: #FDFBF7;
        border-radius: 999px;
        padding: 9px 18px;
        margin-bottom: 20px;
        overflow: hidden;
        border: 1px solid #15803D;
        box-shadow: 0 8px 20px rgba(20, 54, 31, 0.14);
        display: flex;
        align-items: center;
        gap: 14px;
        animation: fadeSlideUp 0.7s ease-out 0.45s both;
    }}

    .marquee-tag {{
        background: #B91C1C;
        color: #FDFBF7 !important;
        font-size: 0.74rem;
        font-weight: 800;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        padding: 4px 12px;
        border-radius: 999px;
        white-space: nowrap;
        flex-shrink: 0;
    }}

    .marquee-viewport {{
        overflow: hidden;
        flex: 1;
        mask-image: linear-gradient(90deg, transparent, #000 4%, #000 96%, transparent);
        -webkit-mask-image: linear-gradient(90deg, transparent, #000 4%, #000 96%, transparent);
    }}

    .marquee-track {{
        display: inline-flex;
        white-space: nowrap;
        gap: 36px;
        animation: marqueeScroll 28s linear infinite;
    }}

    .market-marquee-wrap:hover .marquee-track {{
        animation-play-state: paused;
    }}

    .marquee-item {{
        font-size: 0.84rem;
        font-weight: 600;
        color: #FDFBF7 !important;
    }}

    /* Kartu Sorotan Awal Gaya Katalog Editorial */
    .welcome-strip {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 16px;
        margin-bottom: 22px;
    }}

    .welcome-box {{
        background: #FFFFFF;
        border: 1px solid #E5DFD0;
        border-radius: 20px;
        padding: 20px 22px;
        box-shadow: 0 8px 22px rgba(28, 25, 23, 0.05);
        transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.28s ease, border-color 0.28s ease;
        animation: fadeSlideUp 0.7s cubic-bezier(0.22, 1, 0.36, 1) both;
    }}

    .welcome-box:nth-child(1) {{ animation-delay: 0.50s; border-bottom: 4px solid #B91C1C; }}
    .welcome-box:nth-child(2) {{ animation-delay: 0.62s; border-bottom: 4px solid #15803D; }}
    .welcome-box:nth-child(3) {{ animation-delay: 0.74s; border-bottom: 4px solid #D97706; }}

    .welcome-box:hover {{
        transform: translateY(-5px);
        box-shadow: 0 16px 32px rgba(28, 25, 23, 0.10);
        border-color: #15803D;
    }}

    .welcome-box-head {{
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 8px;
    }}

    .icon-2d-badge {{
        width: 38px;
        height: 38px;
        border-radius: 12px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        transition: transform 0.3s ease;
    }}

    .welcome-box:hover .icon-2d-badge {{
        transform: rotate(-8deg) scale(1.1);
    }}

    .welcome-box-title {{
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 1.05rem;
        font-weight: 800;
        color: #1C1917 !important;
        margin: 0;
    }}

    .welcome-box-text {{
        font-size: 0.86rem;
        color: #57534E !important;
        font-weight: 400 !important;
        margin: 0;
        line-height: 1.55;
    }}

    /* Kartu Smart Insight Analitik */
    .insight-grid {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
        gap: 16px;
        margin: 18px 0 22px 0;
    }}

    .insight-card {{
        background: linear-gradient(145deg, #FFFFFF 0%, #FDFBF7 100%);
        border: 1px solid #E5DFD0;
        border-left: 5px solid #15803D;
        border-radius: 18px;
        padding: 16px 18px;
        box-shadow: 0 8px 20px rgba(28, 25, 23, 0.05);
        transition: transform 0.25s ease, box-shadow 0.25s ease;
    }}

    .insight-card.red {{ border-left-color: #B91C1C; }}
    .insight-card.amber {{ border-left-color: #D97706; }}

    .insight-card:hover {{
        transform: translateY(-4px);
        box-shadow: 0 14px 28px rgba(28, 25, 23, 0.10);
    }}

    .insight-kicker {{
        font-size: 0.74rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #57534E !important;
        margin: 0 0 4px 0;
    }}

    .insight-main {{
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 1.15rem;
        font-weight: 800;
        color: #1C1917 !important;
        margin: 0 0 4px 0;
    }}

    .insight-sub {{
        font-size: 0.82rem;
        color: #44403C !important;
        margin: 0;
    }}

    /* Kartu Bagikan / Share Website */
    .share-card {{
        background: #FFFFFF;
        border: 1px solid #E5DFD0;
        border-top: 4px solid #15803D;
        border-radius: 20px;
        padding: 20px 24px;
        margin-top: 24px;
        box-shadow: 0 8px 24px rgba(28, 25, 23, 0.05);
        transition: transform 0.28s ease, box-shadow 0.28s ease;
    }}

    .share-card:hover {{
        transform: translateY(-3px);
        box-shadow: 0 14px 30px rgba(28, 25, 23, 0.09);
    }}

    .share-card-title {{
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 1.12rem;
        font-weight: 800;
        color: #14532D !important;
        margin: 0 0 4px 0;
    }}

    .share-card-desc {{
        font-size: 0.86rem;
        color: #57534E !important;
        font-weight: 400 !important;
        margin: 0 0 12px 0;
    }}

    .share-btn-row {{
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-top: 10px;
        background: #FDFBF7;
        padding: 10px 14px;
        border-radius: 999px;
        border: 1px solid #E5DFD0;
        width: fit-content;
    }}

    .share-btn-wa {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: linear-gradient(135deg, #15803D, #166534);
        color: #FDFBF7 !important;
        text-decoration: none !important;
        font-weight: 700;
        font-size: 0.85rem;
        padding: 9px 16px;
        border-radius: 999px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }}

    .share-btn-wa:hover {{
        transform: translateY(-2px);
        box-shadow: 0 8px 16px rgba(21, 128, 61, 0.30);
    }}

    .share-btn-tg {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: linear-gradient(135deg, #B45309, #92400E);
        color: #FDFBF7 !important;
        text-decoration: none !important;
        font-weight: 700;
        font-size: 0.85rem;
        padding: 9px 16px;
        border-radius: 999px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }}

    .share-btn-tg:hover {{
        transform: translateY(-2px);
        box-shadow: 0 8px 16px rgba(180, 83, 9, 0.30);
    }}

    /* Baris Ringkasan Opsi Pilihan Aktif */
    .filter-summary-bar {{
        background: #FFFFFF;
        border: 1px solid #E5DFD0;
        border-left: 5px solid #15803D;
        border-radius: 16px;
        padding: 13px 18px;
        margin-bottom: 22px;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        box-shadow: 0 6px 20px rgba(28, 25, 23, 0.05);
        animation: fadeSlideUp 0.7s cubic-bezier(0.22, 1, 0.36, 1) 0.78s both;
    }}

    .filter-pill-group {{
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        align-items: center;
    }}

    .filter-pill {{
        background: #FEF2F2;
        color: #991B1B !important;
        border: 1px solid #FECACA;
        padding: 4px 13px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
        transition: transform 0.2s ease;
    }}

    .filter-pill:hover {{
        transform: scale(1.04);
    }}

    .filter-pill.green {{
        background: #ECFDF5;
        color: #14532D !important;
        border-color: #A7F3D0;
    }}

    .filter-pill.amber {{
        background: #FFFBEB;
        color: #92400E !important;
        border-color: #FDE68A;
    }}

    /* Kartu Metrik KPI Modern — Responsif Anti Terpotong & Anti Keluar Bingkai */
    [data-testid="stMetric"] {{
        background: #FFFFFF;
        padding: 16px 14px;
        border-radius: 20px;
        border: 1px solid #E5DFD0;
        border-bottom: 4px solid #15803D;
        box-shadow: 0 8px 24px rgba(28, 25, 23, 0.05);
        overflow: hidden;
        transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.28s ease, border-color 0.28s ease;
        animation: fadeSlideUp 0.7s cubic-bezier(0.22, 1, 0.36, 1) 0.85s both;
    }}

    [data-testid="stMetric"]:hover {{
        transform: translateY(-6px) scale(1.01);
        box-shadow: 0 16px 32px rgba(28, 25, 23, 0.11);
        border-color: #15803D;
    }}

    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] > div,
    [data-testid="stMetricLabel"] p {{
        font-size: 0.78rem !important;
        font-weight: 600 !important;
        color: #57534E !important;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: unset !important;
        line-height: 1.3 !important;
    }}

    [data-testid="stMetricValue"] {{
        font-size: clamp(0.92rem, 1.15vw, 1.22rem) !important;
        font-weight: 800 !important;
        color: #1C1917 !important;
        letter-spacing: -0.02em;
        line-height: 1.25 !important;
        margin-top: 4px;
    }}

    [data-testid="stMetricValue"] > div {{
        white-space: normal !important;
        overflow-wrap: anywhere !important;
        word-break: break-word !important;
    }}

    /* Judul Bagian Gaya Editorial Serif */
    .section-header {{
        display: flex;
        align-items: center;
        gap: 10px;
        margin: 8px 0 14px 0;
        padding: 12px 18px;
        background: #FFFFFF;
        border-radius: 16px;
        border: 1px solid #E5DFD0;
        border-left: 5px solid #B91C1C;
        box-shadow: 0 6px 18px rgba(28, 25, 23, 0.04);
        transition: transform 0.25s ease;
    }}

    .section-header:hover {{
        transform: translateX(4px);
    }}

    .section-title {{
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 1.22rem;
        font-weight: 800;
        color: #1C1917 !important;
        margin: 0;
    }}

    /* Sidebar Styling - Nuansa Warm Cream & Hijau Daun + Entrance Slide */
    [data-testid="stSidebar"] {{
        background: #F7F4EB;
        border-right: 1px solid #E5DFD0;
        animation: sidebarSlideIn 0.65s cubic-bezier(0.22, 1, 0.36, 1) 0.35s both;
    }}

    .sidebar-brand {{
        background: #FFFFFF;
        border: 1px solid #E5DFD0;
        border-left: 4px solid #15803D;
        border-radius: 16px;
        padding: 15px 16px;
        margin-bottom: 14px;
        box-shadow: 0 4px 12px rgba(28, 25, 23, 0.04);
        animation: fadeSlideUp 0.55s ease-out 0.45s both;
    }}

    .sidebar-brand-title {{
        font-family: 'Playfair Display', Georgia, serif;
        font-weight: 700 !important;
        font-size: 1.06rem;
        letter-spacing: 0.01em;
        color: #14532D !important;
        margin: 0 0 6px 0;
        line-height: 1.35;
    }}

    .sidebar-brand-desc {{
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 400 !important;
        font-size: 0.82rem;
        color: #57534E !important;
        margin: 0;
        line-height: 1.5;
    }}

    .filter-box-label {{
        background: #ECFDF5;
        border: 1px solid #A7F3D0;
        border-radius: 10px;
        padding: 6px 12px;
        font-size: 0.85rem;
        font-weight: 600;
        color: #14532D !important;
        margin-top: 8px;
        margin-bottom: 6px;
    }}

    /* Container Chart & Tabel dengan Kartu Putih Bersih */
    [data-testid="stPlotlyChart"],
    [data-testid="stDataFrame"] {{
        background: #FFFFFF;
        padding: 18px;
        border-radius: 20px;
        border: 1px solid #E5DFD0;
        box-shadow: 0 8px 24px rgba(28, 25, 23, 0.05);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }}

    [data-testid="stPlotlyChart"]:hover,
    [data-testid="stDataFrame"]:hover {{
        transform: translateY(-4px);
        box-shadow: 0 16px 32px rgba(28, 25, 23, 0.10);
    }}

    /* Footer */
    .app-footer {{
        margin-top: 22px;
        padding: 16px 22px;
        background: #FFFFFF;
        border: 1px solid #E5DFD0;
        border-radius: 18px;
        display: flex;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 8px;
        font-size: 0.84rem;
        color: #292524 !important;
    }}
</style>
""", unsafe_allow_html=True)


def tampilkan_tirai_entrance(mode_label="Portal Monitoring Cabai Sumatera Utara"):
    """Menampilkan tirai pembuka sinematik saat pertama membuka web atau masuk mode Pengguna/Admin."""
    st.markdown(
        f'<div class="simonica-entrance-curtain" aria-hidden="true">'
        f'<p class="entrance-emblem">🌶️ SIMONICA-SU</p>'
        f'<span class="entrance-sub">{mode_label}</span>'
        f'<div class="entrance-line"></div>'
        f'</div>',
        unsafe_allow_html=True
    )


def tampilkan_video_bg_login():
    """Memasang video cabai fullscreen di belakang layar login awal dengan cadangan gambar otomatis."""
    sources_html = "".join(
        f'<source src="{url}" type="video/mp4">' for url in VIDEO_BG_CABAI_URLS
    )
    st.markdown(
        f'<div class="login-video-bg-wrap" aria-hidden="true">'
        f'<video autoplay loop muted playsinline poster="{BG_CABAI_SCROLL}">'
        f'{sources_html}'
        f'</video>'
        f'<div class="login-video-overlay"></div>'
        f'</div>',
        unsafe_allow_html=True
    )


def aktifkan_scroll_motion():
    """Mengaktifkan scroll progress bar, scroll reveal, dan animasi counter angka KPI."""
    components.html(
        """
        <script>
        (function() {
            const doc = window.parent.document;
            const win = window.parent;

            // 1. Bilah Progres Scroll di Bagian Atas Layar
            let bar = doc.getElementById('simonica-scroll-progress');
            if (!bar) {
                bar = doc.createElement('div');
                bar.id = 'simonica-scroll-progress';
                doc.body.appendChild(bar);
            }

            function updateScrollBar() {
                const scrollContainer = doc.querySelector('[data-testid="stAppViewContainer"]') || doc.documentElement;
                const scrollTop = scrollContainer.scrollTop || win.scrollY || 0;
                const scrollHeight = scrollContainer.scrollHeight - scrollContainer.clientHeight;
                const pct = scrollHeight > 0 ? Math.min(100, Math.max(0, (scrollTop / scrollHeight) * 100)) : 0;
                bar.style.width = pct + '%';
            }

            const mainScroller = doc.querySelector('[data-testid="stAppViewContainer"]');
            if (mainScroller && !mainScroller.dataset.scrollBarBound) {
                mainScroller.dataset.scrollBarBound = "1";
                mainScroller.addEventListener('scroll', updateScrollBar, { passive: true });
            }
            win.addEventListener('scroll', updateScrollBar, { passive: true });
            updateScrollBar();

            // 2. Animasi Reveal saat Scrolling
            const selectors = [
                '.section-header',
                '[data-testid="stMetric"]',
                '[data-testid="stPlotlyChart"]',
                '[data-testid="stDataFrame"]',
                '.share-card',
                '.app-footer',
                '.welcome-box',
                '.insight-card',
                '.login-role-card'
            ];

            function initReveal() {
                const targets = doc.querySelectorAll(selectors.join(','));
                const observer = new IntersectionObserver((entries) => {
                    entries.forEach((entry, idx) => {
                        if (entry.isIntersecting) {
                            setTimeout(() => {
                                entry.target.classList.add('is-visible');
                            }, (idx % 4) * 80);
                            observer.unobserve(entry.target);
                        }
                    });
                }, { threshold: 0.06 });

                targets.forEach((el) => {
                    if (!el.dataset.motionBound) {
                        el.dataset.motionBound = "1";
                        el.classList.add('reveal-on-scroll');
                        observer.observe(el);
                    }
                });
            }

            // 3. Animasi Angka Berhitung Naik (Count-Up) pada Kartu Metrik
            function animateCounters() {
                const metricVals = doc.querySelectorAll('[data-testid="stMetricValue"] div');
                metricVals.forEach((el) => {
                    const raw = el.textContent.trim();
                    if (!raw || raw === '-' || el.dataset.counted === raw) return;

                    const match = raw.match(/^([^0-9-]*)([0-9.,]+)(.*)$/);
                    if (!match) return;

                    const prefix = match[1];
                    const numStr = match[2];
                    const suffix = match[3];
                    const hasDecimal = numStr.includes('.');
                    const decimalPlaces = hasDecimal ? (numStr.split('.')[1] || '').length : 0;
                    const target = parseFloat(numStr.replace(/,/g, ''));

                    if (isNaN(target) || target === 0) return;
                    el.dataset.counted = raw;

                    const duration = 950;
                    const startTime = performance.now();

                    function tick(now) {
                        const progress = Math.min((now - startTime) / duration, 1);
                        const eased = 1 - Math.pow(1 - progress, 3);
                        const current = target * eased;
                        const formatted = current.toLocaleString('en-US', {
                            minimumFractionDigits: decimalPlaces,
                            maximumFractionDigits: decimalPlaces
                        });
                        el.textContent = prefix + formatted + suffix;
                        if (progress < 1) {
                            requestAnimationFrame(tick);
                        } else {
                            el.textContent = raw;
                        }
                    }
                    requestAnimationFrame(tick);
                });
            }

            initReveal();
            animateCounters();
            setTimeout(() => { initReveal(); animateCounters(); }, 400);
            setTimeout(() => { initReveal(); animateCounters(); }, 1050);
        })();
        </script>
        """,
        height=0,
        width=0
    )


def section_heading(title_text):
    st.markdown(
        f'<div class="section-header"><h3 class="section-title">{title_text}</h3></div>',
        unsafe_allow_html=True
    )


def style_chart(fig, y_title=None, x_title=None, rotate_x=False, is_pie=False):
    raw_title = fig.layout.title.text or ""
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif", color="#1C1917", size=12),
        transition=dict(duration=600, easing="cubic-in-out"),
        hovermode="x unified" if not is_pie else "closest",
        title=dict(
            text=raw_title,
            x=0,
            xanchor="left",
            y=0.97,
            yanchor="top",
            font=dict(size=15, color="#1C1917")
        ),
        legend=dict(
            title_text="",
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            bgcolor="rgba(255,255,255,0.85)",
            bordercolor="#E5DFD0",
            borderwidth=1
        ),
        margin=dict(l=14, r=18, t=88, b=24),
    )
    if not is_pie:
        if y_title:
            fig.update_yaxes(title_text=y_title, showgrid=True, gridcolor="#E5DFD0", automargin=True)
        if x_title:
            fig.update_xaxes(title_text=x_title, showgrid=False, automargin=True)
        if rotate_x:
            fig.update_xaxes(tickangle=-35, automargin=True)
    return fig


def buat_chart_kategori(data_df, label_col, value_col, jenis_chart, title_text, y_label, x_label):
    if jenis_chart == "🥧 Pie Chart":
        fig = px.pie(
            data_df,
            names=label_col,
            values=value_col,
            color=label_col,
            color_discrete_map=WARNA_KOMODITAS if label_col == "komoditas" else None,
            title=title_text,
            hole=0.0
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        return style_chart(fig, is_pie=True)

    if jenis_chart == "🍩 Donut Chart":
        fig = px.pie(
            data_df,
            names=label_col,
            values=value_col,
            color=label_col,
            color_discrete_map=WARNA_KOMODITAS if label_col == "komoditas" else None,
            title=title_text,
            hole=0.45
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        return style_chart(fig, is_pie=True)

    if jenis_chart == "📈 Line Chart":
        fig = px.line(
            data_df,
            x=label_col,
            y=value_col,
            color=label_col if label_col == "komoditas" else None,
            color_discrete_map=WARNA_KOMODITAS if label_col == "komoditas" else None,
            markers=True,
            title=title_text,
            labels={label_col: x_label, value_col: y_label}
        )
        return style_chart(fig, y_title=y_label, x_title=x_label, rotate_x=(label_col == "kabupaten"))

    fig = px.bar(
        data_df,
        x=label_col,
        y=value_col,
        color=label_col if label_col == "komoditas" else None,
        color_discrete_map=WARNA_KOMODITAS if label_col == "komoditas" else None,
        text_auto=".2s",
        title=title_text,
        labels={label_col: x_label, value_col: y_label}
    )
    return style_chart(fig, y_title=y_label, x_title=x_label, rotate_x=(label_col == "kabupaten"))


def buat_chart_multi_seri(data_df, x_col, y_col, color_col, jenis_chart, title_text, y_label, x_label, rotate_x=False):
    if jenis_chart == "📊 Bar Chart":
        fig = px.bar(
            data_df,
            x=x_col,
            y=y_col,
            color=color_col,
            color_discrete_map=WARNA_KOMODITAS if color_col == "komoditas" else None,
            barmode="group",
            title=title_text,
            labels={x_col: x_label, y_col: y_label}
        )
        return style_chart(fig, y_title=y_label, x_title=x_label, rotate_x=rotate_x)

    if jenis_chart == "🌄 Area Chart":
        fig = px.area(
            data_df,
            x=x_col,
            y=y_col,
            color=color_col,
            color_discrete_map=WARNA_KOMODITAS if color_col == "komoditas" else None,
            markers=True,
            title=title_text,
            labels={x_col: x_label, y_col: y_label}
        )
        return style_chart(fig, y_title=y_label, x_title=x_label, rotate_x=rotate_x)

    if jenis_chart == "🥧 Pie Chart":
        fig = px.pie(
            data_df,
            names=color_col if x_col == "tahun" else x_col,
            values=y_col,
            color=color_col if x_col == "tahun" else x_col,
            color_discrete_map=WARNA_KOMODITAS if (color_col == "komoditas" and x_col == "tahun") else None,
            title=title_text
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        return style_chart(fig, is_pie=True)

    fig = px.line(
        data_df,
        x=x_col,
        y=y_col,
        color=color_col,
        color_discrete_map=WARNA_KOMODITAS if color_col == "komoditas" else None,
        markers=True,
        title=title_text,
        labels={x_col: x_label, y_col: y_label}
    )
    return style_chart(fig, y_title=y_label, x_title=x_label, rotate_x=rotate_x)


def ringkas_pilihan(selected_items, all_items, stiker_label):
    if not selected_items:
        return f"{stiker_label}: Belum dipilih"
    if len(selected_items) == len(all_items):
        return f"{stiker_label}: Semua ({len(all_items)})"
    if len(selected_items) <= 2:
        return f"{stiker_label}: {', '.join(str(x) for x in selected_items)}"
    return f"{stiker_label}: {len(selected_items)} dari {len(all_items)} dipilih"


def tampilkan_bagian_share(url_link, info_ringkas=""):
    pesan_share = (
        f"🌶️ Pantau data produksi & harga cabai Sumatera Utara di SIMONICA-SU"
        f"{f' ({info_ringkas})' if info_ringkas else ''}: {url_link}"
    )
    wa_url = f"https://wa.me/?text={quote(pesan_share)}"
    tg_url = f"https://t.me/share/url?url={quote(url_link)}&text={quote(pesan_share)}"

    st.markdown(
        '<div class="share-card">'
        '<p class="share-card-title">🔗 Bagikan Website SIMONICA-SU</p>'
        '<p class="share-card-desc">Salin tautan aplikasi di bawah ini atau bagikan langsung ke rekan dan kelompok Anda.</p>'
        '</div>',
        unsafe_allow_html=True
    )

    st.code(url_link, language="text")

    st.markdown(
        f'<div class="share-btn-row">'
        f'<a class="share-btn-wa" href="{wa_url}" target="_blank" rel="noopener noreferrer">💬 Bagikan ke WhatsApp</a>'
        f'<a class="share-btn-tg" href="{tg_url}" target="_blank" rel="noopener noreferrer">✈️ Bagikan ke Telegram</a>'
        f'</div>',
        unsafe_allow_html=True
    )


# ==========================================
# 2. KONEKSI DATABASE & AUTH
# ==========================================

def get_database_url():
    try:
        return st.secrets["datawarehouse"]["url"]
    except KeyError:
        st.error(
            "Konfigurasi database tidak ditemukan. "
            "Periksa Secrets Streamlit Cloud (.streamlit/secrets.toml) "
            "pada bagian [datawarehouse] -> url."
        )
        st.stop()


def cek_login_admin(email_input, password_input):
    return (
        email_input.strip().lower() == ADMIN_EMAIL.strip().lower()
        and password_input == ADMIN_PASSWORD
    )


def read_data(query, params=None):
    conn = None
    try:
        database_url = get_database_url()
        conn = psycopg2.connect(
            database_url,
            connect_timeout=20,
            sslmode="require",
            application_name="SIMONICA_SU"
        )
        with conn.cursor() as cur:
            cur.execute(query, params)
            columns = [description[0] for description in cur.description]
            rows = cur.fetchall()
            return pd.DataFrame(rows, columns=columns)

    except psycopg2.Error as e:
        st.error(f"Database Error: {type(e).__name__}: {e}")
        raise

    except Exception as e:
        st.error(f"Application Error: {type(e).__name__}: {e}")
        raise

    finally:
        if conn is not None:
            conn.close()


def execute_query(query, params=None):
    conn = None
    try:
        database_url = get_database_url()
        conn = psycopg2.connect(
            database_url,
            connect_timeout=20,
            sslmode="require",
            application_name="SIMONICA_SU_ADMIN"
        )
        with conn.cursor() as cur:
            cur.execute(query, params)
        conn.commit()
    except Exception as e:
        if conn:
            conn.rollback()
        st.error(f"Gagal menyimpan perubahan: {type(e).__name__}: {e}")
        raise
    finally:
        if conn is not None:
            conn.close()


# ==========================================
# 3. LAYAR LOGIN AWAL (VIDEO BG + ADMIN VS PENGGUNA)
# ==========================================

if "role" not in st.session_state:
    st.session_state["role"] = None

if "entrance_shown_for" not in st.session_state:
    st.session_state["entrance_shown_for"] = None

if st.session_state["role"] is None:
    tampilkan_video_bg_login()

    if st.session_state["entrance_shown_for"] != "login":
        tampilkan_tirai_entrance("Portal Monitoring Cabai Sumatera Utara")
        st.session_state["entrance_shown_for"] = "login"

    st.markdown(
        f'<div class="hero-card login-glass-hero">'
        f'<div class="hero-content-wrap">'
        f'<div class="hero-badge"><span class="live-radar-dot"></span> Portal Masuk SIMONICA-SU</div>'
        f'<h1 class="hero-title">🌶️ SIMONICA-SU</h1>'
        f'<p class="hero-subtitle">'
        f'Sistem Monitoring Cabai Sumatera Utara. Silakan pilih mode masuk: '
        f'<strong>Masuk sebagai Admin</strong> untuk mengelola & mengedit data (bisa diedit), atau '
        f'<strong>Masuk sebagai Pengguna</strong> untuk melihat statistik & data (tidak bisa diedit).'
        f'</p>'
        f'</div>'
        f'{HERO_2D_SVG}'
        f'</div>',
        unsafe_allow_html=True
    )

    col_admin_login, col_user_login = st.columns(2)

    with col_admin_login:
        st.markdown(
            '<div class="login-role-card admin-card">'
            '<p class="login-card-title">🛠️ Masuk sebagai Admin (Bisa Edit)</p>'
            '<p class="login-card-desc">Khusus pembuat/pengelola untuk menambah, mengubah, dan menghapus data cabai.</p>'
            '</div>',
            unsafe_allow_html=True
        )

        with st.form("form_login_awal_admin"):
            email_login = st.text_input("Email Admin", placeholder="Masukkan email admin")
            pass_login = st.text_input("Password Admin", type="password", placeholder="Masukkan password")
            submit_admin = st.form_submit_button("🔓 Masuk sebagai Admin", width="stretch")

            if submit_admin:
                if cek_login_admin(email_login, pass_login):
                    st.session_state["role"] = "admin"
                    st.session_state["entrance_shown_for"] = None
                    st.rerun()
                else:
                    st.error("Email atau password admin salah.")

    with col_user_login:
        st.markdown(
            '<div class="login-role-card user-card">'
            '<p class="login-card-title">👤 Masuk sebagai Pengguna (Tidak Bisa Edit)</p>'
            '<p class="login-card-desc">Akses lihat dashboard, grafik produksi & harga, filter data, serta unduh CSV tanpa hak edit.</p>'
            '</div>',
            unsafe_allow_html=True
        )

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("➡️ Masuk sebagai Pengguna", width="stretch"):
            st.session_state["role"] = "user"
            st.session_state["entrance_shown_for"] = None
            st.rerun()

    aktifkan_scroll_motion()
    st.stop()


is_admin = st.session_state["role"] == "admin"

if st.session_state["entrance_shown_for"] != st.session_state["role"]:
    label_entrance = (
        "Mode Admin · Akses Kelola & Edit Data"
        if is_admin
        else "Mode Pengguna · Eksplorasi Data Cabai Sumut"
    )
    tampilkan_tirai_entrance(label_entrance)
    st.session_state["entrance_shown_for"] = st.session_state["role"]


# ==========================================
# 4. MENGAMBIL & MEMBERSIHKAN DATA
# ==========================================

@st.cache_data(ttl=300)
def load_data():
    query = """
        SELECT
            kode_cabai,
            tahun,
            kabupaten,
            produksi_kw,
            harga_produsen_per_kg,
            harga_konsumen_per_kg,
            CASE
                WHEN kode_cabai LIKE 'CMK%' THEN 'Cabai Merah Keriting'
                WHEN kode_cabai LIKE 'CR%' THEN 'Cabai Rawit'
                ELSE 'Tidak Diketahui'
            END AS komoditas
        FROM cabai_pusat
        ORDER BY tahun, kabupaten
    """
    return read_data(query)


try:
    df = load_data()
except Exception:
    st.error("Gagal mengambil data dari database.")
    st.stop()

if df.empty:
    st.warning("Belum terdapat data pada database.")
    st.stop()

kolom_numerik = [
    "produksi_kw",
    "harga_produsen_per_kg",
    "harga_konsumen_per_kg"
]

for kolom in kolom_numerik:
    df[kolom] = pd.to_numeric(df[kolom], errors="coerce")


# ==========================================
# 5. HEADER WEBSITE & TICKER INFO PASAR
# ==========================================

st.markdown(
    f'<div class="hero-card">'
    f'<div class="hero-content-wrap">'
    f'<div class="hero-badge"><span class="live-radar-dot"></span> Portal Data Cabai Sumatera Utara</div>'
    f'<h1 class="hero-title">🌶️ SIMONICA-SU</h1>'
    f'<p class="hero-subtitle">'
    f'Sistem Monitoring Cabai Sumatera Utara — platform informasi terintegrasi untuk '
    f'memantau produksi, harga di tingkat produsen, dan harga konsumen '
    f'cabai merah keriting serta cabai rawit antar-kabupaten/kota.'
    f'</p>'
    f'<div class="hero-stickers">'
    f'<span class="sticker-chip">🌶️ Komoditas Cabai</span>'
    f'<span class="sticker-chip">🌾 Produksi (kw)</span>'
    f'<span class="sticker-chip">💰 Harga Produsen</span>'
    f'<span class="sticker-chip">💵 Harga Konsumen</span>'
    f'<span class="sticker-chip">📍 Kab/Kota Sumut</span>'
    f'</div>'
    f'</div>'
    f'{HERO_2D_SVG}'
    f'</div>',
    unsafe_allow_html=True
)

# Ringkasan cepat untuk ticker berjalan
top_kab_global = df.groupby("kabupaten")["produksi_kw"].sum().idxmax() if df["produksi_kw"].notna().any() else "-"
top_kab_val = df.groupby("kabupaten")["produksi_kw"].sum().max() if df["produksi_kw"].notna().any() else 0
avg_prod_all = df["harga_produsen_per_kg"].mean()
avg_kons_all = df["harga_konsumen_per_kg"].mean()
selisih_all = (avg_kons_all - avg_prod_all) if (pd.notna(avg_kons_all) and pd.notna(avg_prod_all)) else 0

ticker_items = (
    f'<span class="marquee-item">🏆 Sentra Produksi Tertinggi: <strong>{top_kab_global}</strong> ({top_kab_val:,.0f} kw)</span>'
    f'<span class="marquee-item">💰 Rata-rata Harga Produsen: <strong>Rp {avg_prod_all:,.0f}/kg</strong></span>'
    f'<span class="marquee-item">💵 Rata-rata Harga Konsumen: <strong>Rp {avg_kons_all:,.0f}/kg</strong></span>'
    f'<span class="marquee-item">📊 Selisih Rantai Pasok: <strong>Rp {selisih_all:,.0f}/kg</strong></span>'
    f'<span class="marquee-item">📍 Cakupan Wilayah: <strong>{df["kabupaten"].nunique()} Kabupaten/Kota</strong> di Sumatera Utara</span>'
)

st.markdown(
    f'<div class="market-marquee-wrap">'
    f'<span class="marquee-tag">⚡ Kilas Data Sumut</span>'
    f'<div class="marquee-viewport">'
    f'<div class="marquee-track">{ticker_items}{ticker_items}</div>'
    f'</div>'
    f'</div>'
    f'<div class="welcome-strip">'
    f'<div class="welcome-box">'
    f'<div class="welcome-box-head">'
    f'<span class="icon-2d-badge" style="background:#FEE2E2;">'
    f'<svg width="20" height="20" viewBox="0 0 24 24" fill="none"><rect x="3" y="12" width="4" height="8" rx="1.5" fill="#B91C1C"/><rect x="10" y="7" width="4" height="13" rx="1.5" fill="#DC2626"/><rect x="17" y="4" width="4" height="16" rx="1.5" fill="#15803D"/></svg>'
    f'</span>'
    f'<p class="welcome-box-title">Pantau Produksi Panen</p>'
    f'</div>'
    f'<p class="welcome-box-text">Cek volume produksi (kw) per tahun, wilayah, dan jenis cabai dengan pilihan chart fleksibel.</p>'
    f'</div>'
    f'<div class="welcome-box">'
    f'<div class="welcome-box-head">'
    f'<span class="icon-2d-badge" style="background:#DCFCE7;">'
    f'<svg width="20" height="20" viewBox="0 0 24 24" fill="none"><path d="M3 17L9 11L13 15L21 7" stroke="#15803D" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M16 7H21V12" stroke="#B91C1C" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    f'</span>'
    f'<p class="welcome-box-title">Bandingkan Harga & Margin</p>'
    f'</div>'
    f'<p class="welcome-box-text">Amati pergerakan harga produsen, konsumen, serta disparitas margin pasar (Rp/kg).</p>'
    f'</div>'
    f'<div class="welcome-box">'
    f'<div class="welcome-box-head">'
    f'<span class="icon-2d-badge" style="background:#FEF3C7;">'
    f'<svg width="20" height="20" viewBox="0 0 24 24" fill="none"><path d="M12 4V15M12 15L8 11M12 15L16 11" stroke="#D97706" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M4 18H20" stroke="#92400E" stroke-width="2.5" stroke-linecap="round"/></svg>'
    f'</span>'
    f'<p class="welcome-box-title">Cari Cepat & Unduh CSV</p>'
    f'</div>'
    f'<p class="welcome-box-text">Cari kabupaten secara instan, saring data sesuai kebutuhan, lalu unduh dalam format CSV.</p>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True
)

with st.expander("🔗 Link Share Website SIMONICA-SU (Klik untuk Salin & Bagikan)"):
    st.caption("Klik tombol salin di pojok kanan kotak link atau kirim langsung via aplikasi pesan:")
    st.code(URL_WEBSITE_SIMONICA, language="text")
    st.markdown(
        f'<div class="share-btn-row">'
        f'<a class="share-btn-wa" href="https://wa.me/?text={quote(f"🌶️ Cek dashboard SIMONICA-SU (Monitoring Cabai Sumatera Utara): {URL_WEBSITE_SIMONICA}")}" target="_blank" rel="noopener noreferrer">💬 Bagikan ke WhatsApp</a>'
        f'<a class="share-btn-tg" href="https://t.me/share/url?url={quote(URL_WEBSITE_SIMONICA)}&text={quote("🌶️ Cek dashboard SIMONICA-SU (Monitoring Cabai Sumatera Utara)")}" target="_blank" rel="noopener noreferrer">✈️ Bagikan ke Telegram</a>'
        f'</div>',
        unsafe_allow_html=True
    )


# ==========================================
# 6. SIDEBAR NAVIGASI, STATUS PERAN & FILTER
# ==========================================

st.sidebar.markdown(
    '<div class="sidebar-brand">'
    '<p class="sidebar-brand-title">🌶️ Panel Kontrol SIMONICA-SU</p>'
    '<p class="sidebar-brand-desc">Pilih halaman dan sesuaikan opsi 📅 Tahun, 📍 Kabupaten, serta 🌶️ Komoditas.</p>'
    '</div>',
    unsafe_allow_html=True
)

if is_admin:
    st.sidebar.success(f"🛠️ Mode Admin (Bisa Edit)\n{ADMIN_EMAIL}")
else:
    st.sidebar.info("👤 Mode Pengguna (Tidak Bisa Edit)")

if st.sidebar.button("🚪 Ganti Peran / Keluar", width="stretch"):
    st.session_state["role"] = None
    st.session_state["entrance_shown_for"] = None
    st.rerun()

daftar_halaman = [
    "🏠 Dashboard Utama",
    "🌾 Statistik Produksi",
    "💰 Statistik Harga",
    "📋 Data Cabai"
]

if is_admin:
    daftar_halaman.append("🛠️ Kelola & Edit Data (Admin)")

menu = st.sidebar.radio(
    "🧭 Halaman Tampilan",
    daftar_halaman
)

st.sidebar.divider()
st.sidebar.markdown("### 🎛️ Opsi Pilihan Data")

tahun_options = sorted(df["tahun"].dropna().unique().tolist())
kabupaten_options = sorted(df["kabupaten"].dropna().unique().tolist())
komoditas_options = sorted(df["komoditas"].dropna().unique().tolist())

if st.sidebar.button("🔄 Reset Semua Opsi ke Semua Data", width="stretch"):
    st.session_state["mode_tahun"] = "Semua Tahun"
    st.session_state["mode_kabupaten"] = "Semua Kabupaten"
    st.session_state["mode_komoditas"] = "Semua Komoditas"
    st.session_state["pilih_tahun_single"] = tahun_options[-1] if tahun_options else None
    st.session_state["pilih_tahun_multi"] = tahun_options
    st.session_state["pilih_kabupaten_single"] = kabupaten_options[0] if kabupaten_options else None
    st.session_state["pilih_kabupaten_multi"] = kabupaten_options
    st.session_state["pilih_komoditas_pills"] = komoditas_options
    st.rerun()

# --- Opsi Tahun ---
st.sidebar.markdown('<div class="filter-box-label">📅 Pilihan Tahun</div>', unsafe_allow_html=True)
mode_tahun = st.sidebar.radio(
    "Mode Pilihan Tahun",
    ["Semua Tahun", "Satu Tahun", "Pilih Beberapa Tahun"],
    key="mode_tahun",
    horizontal=True,
    label_visibility="collapsed"
)

if mode_tahun == "Semua Tahun":
    selected_tahun = tahun_options
elif mode_tahun == "Satu Tahun":
    tahun_tunggal = st.sidebar.selectbox(
        "📅 Pilih satu tahun",
        options=tahun_options,
        index=len(tahun_options) - 1 if tahun_options else 0,
        key="pilih_tahun_single"
    )
    selected_tahun = [tahun_tunggal] if tahun_tunggal is not None else []
else:
    selected_tahun = st.sidebar.multiselect(
        "📅 Pilih satu atau lebih tahun",
        options=tahun_options,
        default=st.session_state.get("pilih_tahun_multi", tahun_options),
        key="pilih_tahun_multi"
    )

# --- Opsi Kabupaten / Kota ---
st.sidebar.markdown('<div class="filter-box-label">📍 Pilihan Kabupaten / Kota</div>', unsafe_allow_html=True)
mode_kabupaten = st.sidebar.radio(
    "Mode Pilihan Kabupaten",
    ["Semua Kabupaten", "Satu Kabupaten", "Pilih Beberapa Kabupaten"],
    key="mode_kabupaten",
    horizontal=True,
    label_visibility="collapsed"
)

if mode_kabupaten == "Semua Kabupaten":
    selected_kabupaten = kabupaten_options
elif mode_kabupaten == "Satu Kabupaten":
    kab_tunggal = st.sidebar.selectbox(
        "📍 Pilih satu kabupaten / kota",
        options=kabupaten_options,
        key="pilih_kabupaten_single"
    )
    selected_kabupaten = [kab_tunggal] if kab_tunggal is not None else []
else:
    selected_kabupaten = st.sidebar.multiselect(
        "📍 Pilih satu atau lebih kabupaten / kota",
        options=kabupaten_options,
        default=st.session_state.get("pilih_kabupaten_multi", kabupaten_options),
        key="pilih_kabupaten_multi"
    )

# --- Opsi Komoditas ---
st.sidebar.markdown('<div class="filter-box-label">🌶️ Pilihan Komoditas Cabai</div>', unsafe_allow_html=True)
mode_komoditas = st.sidebar.radio(
    "Mode Pilihan Komoditas",
    ["Opsi Cepat (Pills)", "Semua Komoditas"],
    key="mode_komoditas",
    horizontal=True,
    label_visibility="collapsed"
)

if mode_komoditas == "Semua Komoditas":
    selected_komoditas = komoditas_options
else:
    if hasattr(st.sidebar, "pills"):
        selected_komoditas = st.sidebar.pills(
            "🌶️ Klik komoditas yang ingin ditampilkan",
            options=komoditas_options,
            default=st.session_state.get("pilih_komoditas_pills", komoditas_options),
            selection_mode="multi",
            key="pilih_komoditas_pills"
        )
        selected_komoditas = list(selected_komoditas) if selected_komoditas else []
    else:
        selected_komoditas = st.sidebar.multiselect(
            "🌶️ Pilih komoditas cabai",
            options=komoditas_options,
            default=st.session_state.get("pilih_komoditas_pills", komoditas_options),
            key="pilih_komoditas_pills"
        )


# ==========================================
# 7. FILTER DATA & RINGKASAN OPSI AKTIF
# ==========================================

filtered_df = df[
    (df["tahun"].isin(selected_tahun)) &
    (df["kabupaten"].isin(selected_kabupaten)) &
    (df["komoditas"].isin(selected_komoditas))
].copy()

ringkas_tahun = ringkas_pilihan(selected_tahun, tahun_options, "📅 Tahun")
ringkas_kab = ringkas_pilihan(selected_kabupaten, kabupaten_options, "📍 Kabupaten")
ringkas_kom = ringkas_pilihan(selected_komoditas, komoditas_options, "🌶️ Komoditas")
label_peran = "🛠️ Admin (Bisa Edit)" if is_admin else "👤 Pengguna (Tidak Bisa Edit)"

st.markdown(
    f'<div class="filter-summary-bar">'
    f'<div class="filter-pill-group">'
    f'<span style="font-size:0.84rem;font-weight:700;color:#1C1917;">🎯 Opsi Aktif:</span>'
    f'<span class="filter-pill">{ringkas_tahun}</span>'
    f'<span class="filter-pill">{ringkas_kab}</span>'
    f'<span class="filter-pill green">{ringkas_kom}</span>'
    f'<span class="filter-pill amber">{label_peran}</span>'
    f'</div>'
    f'<span class="filter-pill amber">📦 {len(filtered_df):,} baris data</span>'
    f'</div>',
    unsafe_allow_html=True
)

if filtered_df.empty and menu != "🛠️ Kelola & Edit Data (Admin)":
    st.warning("Tidak ada data sesuai opsi pilihan yang dipilih. Coba ubah pilihan di panel samping atau klik Reset.")
    st.stop()


# ==========================================
# 8. HALAMAN-HALAMAN DASHBOARD
# ==========================================

if menu == "🏠 Dashboard Utama":
    section_heading("📌 Ringkasan Indikator Utama")

    total_produksi = filtered_df["produksi_kw"].sum(min_count=1)
    rata_produsen = filtered_df["harga_produsen_per_kg"].mean()
    rata_konsumen = filtered_df["harga_konsumen_per_kg"].mean()
    total_kabupaten = filtered_df["kabupaten"].nunique()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "🌾 Total Produksi",
        f"{total_produksi:,.2f} kw" if pd.notna(total_produksi) else "-"
    )
    c2.metric(
        "💰 Rata-rata Harga Produsen",
        f"Rp {rata_produsen:,.0f}" if pd.notna(rata_produsen) else "-"
    )
    c3.metric(
        "💵 Rata-rata Harga Konsumen",
        f"Rp {rata_konsumen:,.0f}" if pd.notna(rata_konsumen) else "-"
    )
    c4.metric(
        "📍 Wilayah Tercakup",
        f"{total_kabupaten} Kab/Kota"
    )

    # Smart Insight Otomatis sesuai Filter Aktif
    prod_by_kab = filtered_df.groupby("kabupaten")["produksi_kw"].sum().dropna()
    sentra_nama = prod_by_kab.idxmax() if not prod_by_kab.empty else "-"
    sentra_val = prod_by_kab.max() if not prod_by_kab.empty else 0

    harga_by_kab = filtered_df.groupby("kabupaten")["harga_konsumen_per_kg"].mean().dropna()
    mahal_nama = harga_by_kab.idxmax() if not harga_by_kab.empty else "-"
    mahal_val = harga_by_kab.max() if not harga_by_kab.empty else 0

    selisih_margin = (rata_konsumen - rata_produsen) if (pd.notna(rata_konsumen) and pd.notna(rata_produsen)) else 0
    persen_margin = ((selisih_margin / rata_produsen) * 100) if (pd.notna(rata_produsen) and rata_produsen > 0) else 0

    st.markdown(
        f'<div class="insight-grid">'
        f'<div class="insight-card">'
        f'<p class="insight-kicker">🏆 Sentra Produksi Tertinggi</p>'
        f'<p class="insight-main">{sentra_nama}</p>'
        f'<p class="insight-sub">Kontribusi panen mencapai <strong>{sentra_val:,.2f} kw</strong> pada filter terpilih.</p>'
        f'</div>'
        f'<div class="insight-card red">'
        f'<p class="insight-kicker">🔥 Harga Konsumen Tertinggi</p>'
        f'<p class="insight-main">{mahal_nama}</p>'
        f'<p class="insight-sub">Rata-rata harga tingkat konsumen <strong>Rp {mahal_val:,.0f}/kg</strong>.</p>'
        f'</div>'
        f'<div class="insight-card amber">'
        f'<p class="insight-kicker">⚖️ Selisih Harga Produsen → Konsumen</p>'
        f'<p class="insight-main">Rp {selisih_margin:,.0f} / kg (+{persen_margin:.1f}%)</p>'
        f'<p class="insight-sub">Estimasi rata-rata margin distribusi dari petani ke pasar konsumen.</p>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True
    )

    col_j0, col_c0 = st.columns([2, 2])
    with col_j0:
        section_heading("🌶️ Produksi Cabai Berdasarkan Komoditas")
    with col_c0:
        jenis_chart_utama = st.selectbox(
            "📊 Pilih Jenis Chart",
            ["📊 Bar Chart", "🥧 Pie Chart", "🍩 Donut Chart", "📈 Line Chart"],
            key="chart_dashboard_utama"
        )

    produksi_komoditas = (
        filtered_df.groupby("komoditas", as_index=False)["produksi_kw"]
        .sum()
        .sort_values("produksi_kw", ascending=False)
    )

    fig = buat_chart_kategori(
        produksi_komoditas,
        label_col="komoditas",
        value_col="produksi_kw",
        jenis_chart=jenis_chart_utama,
        title_text="🌾 Produksi Cabai Berdasarkan Komoditas",
        y_label="🌾 Produksi (kw)",
        x_label="🌶️ Komoditas Cabai"
    )
    st.plotly_chart(fig, width="stretch")


elif menu == "🌾 Statistik Produksi":
    col_j1, col_c1 = st.columns([2, 2])
    with col_j1:
        section_heading("📈 Tren Produksi Tahunan")
    with col_c1:
        jenis_chart_prod_tahun = st.selectbox(
            "📊 Pilih Jenis Chart Tren",
            ["📈 Line Chart", "📊 Bar Chart", "🌄 Area Chart", "🥧 Pie Chart"],
            key="chart_prod_tahun"
        )

    produksi_tahun = (
        filtered_df.groupby(["tahun", "komoditas"], as_index=False)["produksi_kw"]
        .sum()
    )

    fig = buat_chart_multi_seri(
        produksi_tahun,
        x_col="tahun",
        y_col="produksi_kw",
        color_col="komoditas",
        jenis_chart=jenis_chart_prod_tahun,
        title_text="🌾 Perkembangan Produksi Cabai per Tahun",
        y_label="🌾 Produksi (kw)",
        x_label="📅 Tahun"
    )
    st.plotly_chart(fig, width="stretch")

    st.markdown("<br>", unsafe_allow_html=True)
    col_j2, col_c2 = st.columns([2, 2])
    with col_j2:
        section_heading("📍 Perbandingan Produksi Antar Kabupaten / Kota")
    with col_c2:
        jenis_chart_prod_kab = st.selectbox(
            "📊 Pilih Jenis Chart Wilayah",
            ["📊 Bar Chart", "📈 Line Chart", "🌄 Area Chart", "🥧 Pie Chart"],
            key="chart_prod_kab"
        )

    produksi_kabupaten = (
        filtered_df.groupby(["kabupaten", "komoditas"], as_index=False)["produksi_kw"]
        .sum()
    )

    fig2 = buat_chart_multi_seri(
        produksi_kabupaten,
        x_col="kabupaten",
        y_col="produksi_kw",
        color_col="komoditas",
        jenis_chart=jenis_chart_prod_kab,
        title_text="🌾 Produksi Cabai per Kabupaten / Kota",
        y_label="🌾 Produksi (kw)",
        x_label="📍 Kabupaten / Kota",
        rotate_x=True
    )
    st.plotly_chart(fig2, width="stretch")

    st.markdown("<br>", unsafe_allow_html=True)
    section_heading("🏆 Top 10 Sentra Produksi Cabai Tertinggi")
    top10_prod = (
        filtered_df.groupby("kabupaten", as_index=False)["produksi_kw"]
        .sum()
        .sort_values("produksi_kw", ascending=True)
        .tail(10)
    )
    fig_top10 = px.bar(
        top10_prod,
        x="produksi_kw",
        y="kabupaten",
        orientation="h",
        text_auto=".2s",
        title="🥇 10 Kabupaten / Kota dengan Volume Produksi Terbesar",
        labels={"produksi_kw": "🌾 Total Produksi (kw)", "kabupaten": "📍 Kabupaten / Kota"},
        color="produksi_kw",
        color_continuous_scale=["#86EFAC", "#15803D", "#14532D"]
    )
    fig_top10.update_coloraxes(showscale=False)
    st.plotly_chart(style_chart(fig_top10, y_title="📍 Kabupaten / Kota", x_title="🌾 Total Produksi (kw)"), width="stretch")


elif menu == "💰 Statistik Harga":
    section_heading("💸 Dinamika Harga Cabai")

    col_opt1, col_opt2 = st.columns([2, 2])
    with col_opt1:
        jenis_harga = st.radio(
            "💳 Pilih Tingkat Harga",
            ["💰 Harga Produsen", "💵 Harga Konsumen"],
            horizontal=True
        )
    with col_opt2:
        jenis_chart_harga = st.selectbox(
            "📊 Pilih Jenis Chart Harga",
            ["📈 Line Chart", "📊 Bar Chart", "🌄 Area Chart", "🥧 Pie Chart"],
            key="chart_harga"
        )

    kolom_harga = (
        "harga_produsen_per_kg"
        if jenis_harga == "💰 Harga Produsen"
        else "harga_konsumen_per_kg"
    )

    harga_tahun = (
        filtered_df.groupby(["tahun", "komoditas"], as_index=False)[kolom_harga]
        .mean()
    )

    fig = buat_chart_multi_seri(
        harga_tahun,
        x_col="tahun",
        y_col=kolom_harga,
        color_col="komoditas",
        jenis_chart=jenis_chart_harga,
        title_text=f"📈 Perkembangan Rata-rata {jenis_harga}",
        y_label=f"{jenis_harga} (Rp/kg)",
        x_label="📅 Tahun"
    )
    st.plotly_chart(fig, width="stretch")

    st.markdown("<br>", unsafe_allow_html=True)
    section_heading(f"📍 Rata-rata {jenis_harga} per Kabupaten / Kota")

    harga_kabupaten = (
        filtered_df.groupby(["kabupaten", "komoditas"], as_index=False)[kolom_harga]
        .mean()
    )

    fig2 = buat_chart_multi_seri(
        harga_kabupaten,
        x_col="kabupaten",
        y_col=kolom_harga,
        color_col="komoditas",
        jenis_chart="📊 Bar Chart" if jenis_chart_harga == "🥧 Pie Chart" else jenis_chart_harga,
        title_text=f"🏙️ {jenis_harga} per Kabupaten / Kota",
        y_label=f"{jenis_harga} (Rp/kg)",
        x_label="📍 Kabupaten / Kota",
        rotate_x=True
    )
    st.plotly_chart(fig2, width="stretch")

    st.markdown("<br>", unsafe_allow_html=True)
    section_heading("⚖️ Perbandingan Harga Produsen vs Harga Konsumen (Margin Pasar)")
    margin_df = (
        filtered_df.groupby("tahun", as_index=False)[["harga_produsen_per_kg", "harga_konsumen_per_kg"]]
        .mean()
    )
    fig_margin = go.Figure()
    fig_margin.add_trace(go.Bar(
        x=margin_df["tahun"],
        y=margin_df["harga_produsen_per_kg"],
        name="💰 Harga Produsen (Rp/kg)",
        marker_color="#15803D"
    ))
    fig_margin.add_trace(go.Bar(
        x=margin_df["tahun"],
        y=margin_df["harga_konsumen_per_kg"],
        name="💵 Harga Konsumen (Rp/kg)",
        marker_color="#B91C1C"
    ))
    fig_margin.update_layout(
        barmode="group",
        title="📊 Selisih Rata-rata Harga Produsen vs Konsumen per Tahun"
    )
    st.plotly_chart(style_chart(fig_margin, y_title="Harga (Rp/kg)", x_title="📅 Tahun"), width="stretch")


elif menu == "📋 Data Cabai":
    section_heading("📋 Tabel Data Produksi & Harga Cabai")

    kata_kunci = st.text_input(
        "🔍 Cari Cepat Kabupaten / Kota atau Kode Cabai",
        placeholder="Ketik nama kabupaten (misal: Karo, Simalungun, Deli Serdang) atau CMK01..."
    )

    tabel_sumber = filtered_df.copy()
    if kata_kunci.strip():
        q_cari = kata_kunci.strip().lower()
        tabel_sumber = tabel_sumber[
            tabel_sumber["kabupaten"].str.lower().str.contains(q_cari, na=False) |
            tabel_sumber["kode_cabai"].str.lower().str.contains(q_cari, na=False) |
            tabel_sumber["komoditas"].str.lower().str.contains(q_cari, na=False)
        ]

    tabel = tabel_sumber[
        [
            "kode_cabai",
            "tahun",
            "kabupaten",
            "komoditas",
            "produksi_kw",
            "harga_produsen_per_kg",
            "harga_konsumen_per_kg"
        ]
    ].copy()

    tabel.columns = [
        "🏷️ Kode Cabai",
        "📅 Tahun",
        "📍 Kabupaten / Kota",
        "🌶️ Komoditas",
        "🌾 Produksi (kw)",
        "💰 Harga Produsen (Rp/kg)",
        "💵 Harga Konsumen (Rp/kg)"
    ]

    st.dataframe(tabel, width="stretch", hide_index=True)

    csv = tabel.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="📥 Unduh Data CSV",
        data=csv,
        file_name="data_cabai_sumatera_utara.csv",
        mime="text/csv"
    )


elif menu == "🛠️ Kelola & Edit Data (Admin)" and is_admin:
    section_heading("🛠️ Panel Kelola & Edit Data (Khusus Admin)")
    st.info("Anda masuk sebagai Admin sehingga data dapat ditambah, diubah, atau dihapus.")

    tab_tambah, tab_edit, tab_hapus = st.tabs([
        "➕ Tambah Data",
        "✏️ Edit Data",
        "🗑️ Hapus Data"
    ])

    with tab_tambah:
        with st.form("form_tambah_cabai"):
            col_a, col_b = st.columns(2)
            with col_a:
                kode_baru = st.selectbox("🏷️ Kode Komoditas", ["CMK01", "CR01"])
                tahun_baru = st.number_input("📅 Tahun", min_value=2015, max_value=2035, value=2025, step=1)
                kab_baru = st.text_input("📍 Nama Kabupaten / Kota", placeholder="Contoh: Karo")
            with col_b:
                prod_baru = st.number_input("🌾 Produksi (kw)", min_value=0.0, step=10.0)
                hrg_prod_baru = st.number_input("💰 Harga Produsen (Rp/kg)", min_value=0.0, step=500.0)
                hrg_kons_baru = st.number_input("💵 Harga Konsumen (Rp/kg)", min_value=0.0, step=500.0)

            simpan = st.form_submit_button("💾 Simpan Data Baru")
            if simpan:
                if not kab_baru.strip():
                    st.warning("Nama kabupaten/kota wajib diisi.")
                else:
                    query_insert = """
                        INSERT INTO cabai_pusat (
                            kode_cabai, tahun, kabupaten, produksi_kw,
                            harga_produsen_per_kg, harga_konsumen_per_kg
                        )
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """
                    execute_query(
                        query_insert,
                        (kode_baru, int(tahun_baru), kab_baru.strip(), prod_baru, hrg_prod_baru, hrg_kons_baru)
                    )
                    st.cache_data.clear()
                    st.success("Data baru berhasil disimpan!")
                    st.rerun()

    with tab_edit:
        col_e1, col_e2, col_e3 = st.columns(3)
        with col_e1:
            edit_kode = st.selectbox("🏷️ Pilih Kode Cabai", sorted(df["kode_cabai"].unique()), key="edit_kode")
        with col_e2:
            edit_tahun = st.selectbox("📅 Pilih Tahun", sorted(df["tahun"].unique()), key="edit_tahun")
        with col_e3:
            edit_kab = st.selectbox("📍 Pilih Kabupaten", sorted(df["kabupaten"].unique()), key="edit_kab")

        baris_edit = df[
            (df["kode_cabai"] == edit_kode) &
            (df["tahun"] == edit_tahun) &
            (df["kabupaten"] == edit_kab)
        ]

        if baris_edit.empty:
            st.warning("Kombinasi kode, tahun, dan kabupaten tersebut tidak ditemukan.")
        else:
            row_awal = baris_edit.iloc[0]
            with st.form("form_edit_cabai"):
                col_ea, col_eb, col_ec = st.columns(3)
                with col_ea:
                    prod_edit = st.number_input(
                        "🌾 Produksi (kw)",
                        min_value=0.0,
                        value=float(row_awal["produksi_kw"]) if pd.notna(row_awal["produksi_kw"]) else 0.0,
                        step=10.0
                    )
                with col_eb:
                    hrg_prod_edit = st.number_input(
                        "💰 Harga Produsen (Rp/kg)",
                        min_value=0.0,
                        value=float(row_awal["harga_produsen_per_kg"]) if pd.notna(row_awal["harga_produsen_per_kg"]) else 0.0,
                        step=500.0
                    )
                with col_ec:
                    hrg_kons_edit = st.number_input(
                        "💵 Harga Konsumen (Rp/kg)",
                        min_value=0.0,
                        value=float(row_awal["harga_konsumen_per_kg"]) if pd.notna(row_awal["harga_konsumen_per_kg"]) else 0.0,
                        step=500.0
                    )

                simpan_edit = st.form_submit_button("✅ Perbarui Data")
                if simpan_edit:
                    query_update = """
                        UPDATE cabai_pusat
                        SET produksi_kw = %s,
                            harga_produsen_per_kg = %s,
                            harga_konsumen_per_kg = %s
                        WHERE kode_cabai = %s AND tahun = %s AND kabupaten = %s
                    """
                    execute_query(
                        query_update,
                        (prod_edit, hrg_prod_edit, hrg_kons_edit, edit_kode, int(edit_tahun), edit_kab)
                    )
                    st.cache_data.clear()
                    st.success("Data berhasil diperbarui!")
                    st.rerun()

    with tab_hapus:
        st.dataframe(df, width="stretch", hide_index=True)
        col_h1, col_h2, col_h3 = st.columns(3)
        with col_h1:
            hapus_kode = st.selectbox("🏷️ Pilih Kode Cabai", sorted(df["kode_cabai"].unique()), key="hapus_kode")
        with col_h2:
            hapus_tahun = st.selectbox("📅 Pilih Tahun", sorted(df["tahun"].unique()), key="hapus_tahun")
        with col_h3:
            hapus_kab = st.selectbox("📍 Pilih Kabupaten", sorted(df["kabupaten"].unique()), key="hapus_kab")

        if st.button("🗑️ Hapus Data Terpilih"):
            query_delete = """
                DELETE FROM cabai_pusat
                WHERE kode_cabai = %s AND tahun = %s AND kabupaten = %s
            """
            execute_query(query_delete, (hapus_kode, int(hapus_tahun), hapus_kab))
            st.cache_data.clear()
            st.success("Data berhasil dihapus.")
            st.rerun()


# ==========================================
# 9. BAGIAN SHARE & FOOTER
# ==========================================

tampilkan_bagian_share(
    URL_WEBSITE_SIMONICA,
    info_ringkas=f"{menu} · {ringkas_tahun} · {ringkas_kom}"
)

st.markdown(
    '<div class="app-footer">'
    '<span>🌶️ <strong>SIMONICA-SU</strong> · Sistem Monitoring Cabai Sumatera Utara</span>'
    '<span>🗄️ Sumber data: Data Warehouse Kelompok (<code>cabai_pusat</code>)</span>'
    '</div>',
    unsafe_allow_html=True
)

aktifkan_scroll_motion()
