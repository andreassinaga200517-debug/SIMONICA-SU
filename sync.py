import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px


# ==========================================
# 1. KONFIGURASI WEBSITE & TEMA
# ==========================================

st.set_page_config(
    page_title="SIMONICA-SU · Monitoring Cabai Sumut",
    page_icon="🌶️",
    layout="wide",
    initial_sidebar_state="expanded"
)

WARNA_KOMODITAS = {
    "Cabai Merah Keriting": "#DC2626",
    "Cabai Rawit": "#EA580C",
    "Tidak Diketahui": "#64748B"
}

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    .stApp {
        background: linear-gradient(180deg, #FEF6F6 0%, #F8FAFC 220px, #F8FAFC 100%);
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2.5rem;
    }

    /* Hero Banner Tema Cabai Sumatera Utara */
    .hero-card {
        background: linear-gradient(125deg, #7F1D1D 0%, #B91C1C 55%, #14532D 135%);
        color: #FFFFFF;
        padding: 28px 32px;
        border-radius: 20px;
        box-shadow: 0 12px 28px rgba(127, 29, 29, 0.14);
        margin-bottom: 18px;
        border: 1px solid rgba(255, 255, 255, 0.14);
    }

    .hero-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.16);
        color: #FEF08A;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        padding: 5px 12px;
        border-radius: 999px;
        margin-bottom: 10px;
    }

    .hero-title {
        font-size: 2rem;
        font-weight: 800;
        margin: 0 0 8px 0;
        line-height: 1.2;
        color: #FFFFFF;
    }

    .hero-subtitle {
        font-size: 0.98rem;
        line-height: 1.6;
        margin: 0;
        color: #F1F5F9;
        max-width: 820px;
    }

    /* Baris Ringkasan Opsi Pilihan Aktif */
    .filter-summary-bar {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 5px solid #B91C1C;
        border-radius: 14px;
        padding: 12px 18px;
        margin-bottom: 20px;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.03);
    }

    .filter-pill-group {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        align-items: center;
    }

    .filter-pill {
        background: #FEF2F2;
        color: #991B1B;
        border: 1px solid #FECACA;
        padding: 4px 11px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
    }

    .filter-pill.green {
        background: #F0FDF4;
        color: #166534;
        border-color: #BBF7D0;
    }

    /* Kartu
