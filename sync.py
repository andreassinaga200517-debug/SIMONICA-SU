from urllib.parse import quote
import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px


# ==========================================
# 1. KONFIGURASI WEBSITE & TEMA STIKER
# ==========================================

URL_WEBSITE_SIMONICA = "https://simonica-su-brsfbk9bt4oatxd8hezwqt.streamlit.app/"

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

# Gambar latar belakang panen cabai (gunakan URL gambar cabai langsung atau path lokal di repo)
BG_CABAI_SCROLL = (
    "https://encrypted-tbn3.gstatic.com/licensed-image?q=tbn:"
    "ANd9GcQhJyw8y_b2Q6RDT3ipLbaQWPbeOJS4JB0qRn6oOnYJmGOziSBAp1w0n-wLQM6BTqB4aaW1z8_raSVah4E"
)

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Plus Jakarta Sans', sans-serif;
    }}

    /* Background ikut di-scroll (background-attachment: scroll) & overlay tipis agar cabai terlihat */
    .stApp {{
        background-color: #2A0909;
        background-image:
            linear-gradient(180deg, rgba(40, 8, 8, 0.42) 0%, rgba(20, 45, 28, 0.52) 55%, rgba(25, 10, 10, 0.62) 100%),
            url("{BG_CABAI_SCROLL}");
        background-size: cover;
        background-position: center top;
        background-repeat: no-repeat;
        background-attachment: scroll;
    }}

    [data-testid="stAppViewContainer"] > .main {{
        background: transparent;
        background-attachment: scroll;
    }}

    [data-testid="stHeader"] {{
        background: rgba(42, 9, 9, 0.55) !important;
        backdrop-filter: blur(6px);
    }}

    .block-container {{
        padding-top: 1.75rem;
        padding-bottom: 2.5rem;
        background: transparent;
    }}

    /* Hero Banner dengan Background Cabai yang Ikut Scroll */
    .hero-card {{
        position: relative;
        overflow: hidden;
        background:
            linear-gradient(115deg, rgba(69, 10, 10, 0.72) 0%, rgba(153, 27, 27, 0.62) 52%, rgba(20, 83, 45, 0.68) 100%),
            url("{BG_CABAI_SCROLL}") center / cover scroll no-repeat;
        color: #FFFFFF;
        padding: 34px 36px;
        border-radius: 22px;
        box-shadow: 0 16px 34px rgba(0, 0, 0, 0.25);
        margin-bottom: 18px;
        border: 1px solid rgba(255, 255, 255, 0.28);
    }}

    .hero-badge {{
        display: inline-block;
        background: rgba(254, 240, 138, 0.2);
        color: #FEF08A;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        padding: 6px 13px;
        border-radius: 999px;
        margin-bottom: 12px;
        border: 1px solid rgba(254, 240, 138, 0.4);
    }}

    .hero-title {{
        font-size: 2.15rem;
        font-weight: 800;
        margin: 0 0 10px 0;
        line-height: 1.18;
        color: #FFFFFF;
        text-shadow: 0 2px 12px rgba(0, 0, 0, 0.45);
    }}

    .hero-subtitle {{
        font-size: 1rem;
        line-height: 1.65;
        margin: 0;
        color: #F8FAFC;
        max-width: 840px;
        text-shadow: 0 1px 8px rgba(0, 0, 0, 0.4);
    }}

    .hero-stickers {{
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 16px;
    }}

    .sticker-chip {{
        background: rgba(15, 23, 42, 0.45);
        backdrop-filter: blur(6px);
        border: 1px solid rgba(255, 255, 255, 0.28);
        color: #FFFFFF;
        font-size: 0.8rem;
        font-weight: 600;
        padding: 5px 12px;
        border-radius: 999px;
    }}

    /* Kartu Sorotan Awal di Halaman Utama */
    .welcome-strip {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 12px;
        margin-bottom: 20px;
    }}

    .welcome-box {{
        background: rgba(255, 255, 255, 0.90);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.7);
        border-radius: 16px;
        padding: 14px 16px;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.14);
    }}

    .welcome-box-title {{
        font-size: 0.9rem;
        font-weight: 800;
        color: #7F1D1D;
        margin: 0 0 4px 0;
    }}

    .welcome-box-text {{
        font-size: 0.82rem;
        color: #334155;
        margin: 0;
        line-height: 1.45;
    }}

    /* Kartu Bagikan / Share Website */
    .share-card {{
        background: rgba(255, 255, 255, 0.92);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.75);
        border-top: 4px solid #15803D;
        border-radius: 16px;
        padding: 18px 20px;
        margin-top: 20px;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.14);
    }}

    .share-card-title {{
        font-size: 1rem;
        font-weight: 800;
        color: #14532D;
        margin: 0 0 4px 0;
    }}

    .share-card-desc {{
        font-size: 0.84rem;
        color: #475569;
        margin: 0 0 12px 0;
    }}

    .share-btn-row {{
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-top: 10px;
    }}

    .share-btn-wa {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: #16A34A;
        color: #FFFFFF !important;
        text-decoration: none !important;
        font-weight: 700;
        font-size: 0.85rem;
        padding: 8px 14px;
        border-radius: 10px;
    }}

    .share-btn-tg {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: #0284C7;
        color: #FFFFFF !important;
        text-decoration: none !important;
        font-weight: 700;
        font-size: 0.85rem;
        padding: 8px 14px;
        border-radius: 10px;
    }}

    /* Baris Ringkasan Opsi Pilihan Aktif */
    .filter-summary-bar {{
        background: rgba(255, 255, 255, 0.92);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.75);
        border-left: 5px solid #B91C1C;
        border-radius: 14px;
        padding: 12px 18px;
        margin-bottom: 20px;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.12);
    }}

    .filter-pill-group {{
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        align-items: center;
    }}

    .filter-pill {{
        background: #FEF2F2;
        color: #991B1B;
        border: 1px solid #FECACA;
        padding: 4px 11px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
    }}

    .filter-pill.green {{
        background: #F0FDF4;
        color: #166534;
        border-color: #BBF7D0;
    }}

    .filter-pill.amber {{
        background: #FFFBEB;
        color: #92400E;
        border-color: #FDE68A;
    }}

    /* Kartu Metrik */
    [data-testid="stMetric"] {{
        background: rgba(255, 255, 255, 0.92);
        backdrop-filter: blur(8px);
        padding: 18px 20px;
        border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.75);
        border-top: 4px solid #DC2626;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.12);
    }}

    [data-testid="stMetricLabel"] {{
        font-size: 0.85rem !important;
        font-weight: 700 !important;
        color: #475569 !important;
    }}

    [data-testid="stMetricValue"] {{
        font-size: 1.55rem !important;
        font-weight: 800 !important;
        color: #0F172A !important;
    }}

    /* Judul Bagian */
    .section-header {{
        display: flex;
        align-items: center;
        gap: 10px;
        margin: 8px 0 14px 0;
        padding: 8px 14px;
        background: rgba(255, 255, 255, 0.88);
        backdrop-filter: blur(6px);
        border-radius: 12px;
        border-left: 4px solid #DC2626;
    }}

    .section-title {{
        font-size: 1.15rem;
        font-weight: 800;
        color: #1E293B;
        margin: 0;
    }}

    /* Sidebar Styling */
    [data-testid="stSidebar"] {{
        background: rgba(255, 255, 255, 0.96);
        border-right: 1px solid #E2E8F0;
    }}

    .sidebar-brand {{
        background: #FEF2F2;
        border: 1px solid #FECACA;
        border-radius: 14px;
        padding: 14px 16px;
        margin-bottom: 14px;
    }}

    .sidebar-brand-title {{
        font-weight: 800;
        font-size: 1rem;
        color: #991B1B;
        margin: 0 0 4px 0;
    }}

    .sidebar-brand-desc {{
        font-size: 0.8rem;
        color: #475569;
        margin: 0;
        line-height: 1.4;
    }}

    .filter-box-label {{
        font-size: 0.86rem;
        font-weight: 700;
        color: #7F1D1D;
        margin-top: 6px;
        margin-bottom: 4px;
    }}

    /* Container Chart & Tabel */
    [data-testid="stPlotlyChart"],
    [data-testid="stDataFrame"] {{
        background: rgba(255, 255, 255, 0.93);
        backdrop-filter: blur(8px);
        padding: 12px;
        border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.75);
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.14);
    }}

    /* Footer */
    .app-footer {{
        margin-top: 20px;
        padding: 16px 20px;
        background: rgba(255, 255, 255, 0.92);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.75);
        border-radius: 14px;
        display: flex;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 8px;
        font-size: 0.84rem;
        color: #334155;
    }}
</style>
""", unsafe_allow_html=True)


def section_heading(title_text):
    st.markdown(
        f"""
        <div class="section-header">
            <h3 class="section-title">{title_text}</h3>
        </div>
        """,
        unsafe_allow_html=True
    )


def style_chart(fig, y_title=None, x_title=None, rotate_x=False, is_pie=False):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif", color="#1E293B", size=12),
        legend=dict(
            title_text="",
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        margin=dict(l=12, r=12, t=48, b=12),
    )
    if not is_pie:
        if y_title:
            fig.update_yaxes(title_text=y_title, showgrid=True, gridcolor="#F1F5F9")
        if x_title:
            fig.update_xaxes(title_text=x_title, showgrid=False)
        if rotate_x:
            fig.update_xaxes(tickangle=-35)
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

    st.markdown("""
    <div class="share-card">
        <p class="share-card-title">🔗 Bagikan Website SIMONICA-SU</p>
        <p class="share-card-desc">Salin tautan aplikasi di bawah ini atau bagikan langsung ke rekan dan kelompok Anda.</p>
    </div>
    """, unsafe_allow_html=True)

    st.code(url_link, language="text")

    st.markdown(
        f"""
        <div class="share-btn-row">
            <a class="share-btn-wa" href="{wa_url}" target="_blank" rel="noopener noreferrer">💬 Bagikan ke WhatsApp</a>
            <a class="share-btn-tg" href="{tg_url}" target="_blank" rel="noopener noreferrer">✈️ Bagikan ke Telegram</a>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# 2. KONEKSI DATABASE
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


# ==========================================
# 3. TAMPILAN AWAL & HEADER WEBSITE
# ==========================================

st.markdown("""
<div class="hero-card">
    <div class="hero-badge">🌶️ Selamat Datang di Portal Data Cabai Sumatera Utara</div>
    <h1 class="hero-title">🌶️ SIMONICA-SU</h1>
    <p class="hero-subtitle">
        Sistem Monitoring Cabai Sumatera Utara — platform informasi terintegrasi untuk
        memantau produksi, harga di tingkat produsen, dan harga konsumen
        cabai merah keriting serta cabai rawit antar-kabupaten/kota.
    </p>
    <div class="hero-stickers">
        <span class="sticker-chip">🌶️ Komoditas Cabai</span>
        <span class="sticker-chip">🌾 Produksi (kw)</span>
        <span class="sticker-chip">💰 Harga Produsen</span>
        <span class="sticker-chip">💵 Harga Konsumen</span>
        <span class="sticker-chip">📍 Kab/Kota Sumut</span>
    </div>
</div>

<div class="welcome-strip">
    <div class="welcome-box">
        <p class="welcome-box-title">🌾 Pantau Produksi Panen</p>
        <p class="welcome-box-text">Cek volume produksi (kw) per tahun, wilayah, dan jenis cabai dengan pilihan chart fleksibel.</p>
    </div>
    <div class="welcome-box">
        <p class="welcome-box-title">💰 Bandingkan Harga Pasar</p>
        <p class="welcome-box-text">Amati pergerakan rata-rata harga produsen dan harga konsumen (Rp/kg) secara interaktif.</p>
    </div>
    <div class="welcome-box">
        <p class="welcome-box-title">📥 Eksplorasi & Unduh CSV</p>
        <p class="welcome-box-text">Saring data sesuai kebutuhan lalu unduh tabel hasil filter langsung dalam format CSV.</p>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("🔗 Link Share Website SIMONICA-SU (Klik untuk Salin & Bagikan)"):
    st.caption("Klik tombol salin di pojok kanan kotak link atau kirim langsung via aplikasi pesan:")
    st.code(URL_WEBSITE_SIMONICA, language="text")
    st.markdown(
        f"""
        <div class="share-btn-row">
            <a class="share-btn-wa" href="https://wa.me/?text={quote(f'🌶️ Cek dashboard SIMONICA-SU (Monitoring Cabai Sumatera Utara): {URL_WEBSITE_SIMONICA}')}" target="_blank" rel="noopener noreferrer">💬 Bagikan ke WhatsApp</a>
            <a class="share-btn-tg" href="https://t.me/share/url?url={quote(URL_WEBSITE_SIMONICA)}&text={quote('🌶️ Cek dashboard SIMONICA-SU (Monitoring Cabai Sumatera Utara)')}" target="_blank" rel="noopener noreferrer">✈️ Bagikan ke Telegram</a>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# 4. MENGAMBIL DATA DARI DATABASE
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


# ==========================================
# 5. MEMBERSIHKAN DATA
# ==========================================

kolom_numerik = [
    "produksi_kw",
    "harga_produsen_per_kg",
    "harga_konsumen_per_kg"
]

for kolom in kolom_numerik:
    df[kolom] = pd.to_numeric(df[kolom], errors="coerce")


# ==========================================
# 6. SIDEBAR NAVIGASI & OPSI PILIHAN FILTER
# ==========================================

st.sidebar.markdown("""
<div class="sidebar-brand">
    <p class="sidebar-brand-title">🌶️ Panel Kontrol SIMONICA-SU</p>
    <p class="sidebar-brand-desc">Pilih halaman dan sesuaikan opsi 📅 Tahun, 📍 Kabupaten, serta 🌶️ Komoditas.</p>
</div>
""", unsafe_allow_html=True)

menu = st.sidebar.radio(
    "🧭 Halaman Tampilan",
    [
        "🏠 Dashboard Utama",
        "🌾 Statistik Produksi",
        "💰 Statistik Harga",
        "📋 Data Cabai"
    ]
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
]

ringkas_tahun = ringkas_pilihan(selected_tahun, tahun_options, "📅 Tahun")
ringkas_kab = ringkas_pilihan(selected_kabupaten, kabupaten_options, "📍 Kabupaten")
ringkas_kom = ringkas_pilihan(selected_komoditas, komoditas_options, "🌶️ Komoditas")

st.markdown(
    f"""
    <div class="filter-summary-bar">
        <div class="filter-pill-group">
            <span style="font-size:0.84rem;font-weight:700;color:#334155;">🎯 Opsi Aktif:</span>
            <span class="filter-pill">{ringkas_tahun}</span>
            <span class="filter-pill">{ringkas_kab}</span>
            <span class="filter-pill green">{ringkas_kom}</span>
        </div>
        <span class="filter-pill amber">📦 {len(filtered_df):,} baris data</span>
    </div>
    """,
    unsafe_allow_html=True
)

if filtered_df.empty:
    st.warning("Tidak ada data sesuai opsi pilihan yang dipilih. Coba ubah pilihan di panel samping atau klik Reset.")
    st.stop()


# ==========================================
# 8. DASHBOARD UTAMA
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

    st.markdown("<br>", unsafe_allow_html=True)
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


# ==========================================
# 9. STATISTIK PRODUKSI
# ==========================================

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


# ==========================================
# 10. STATISTIK HARGA
# ==========================================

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
        title_text=f"🏙️ {jenis_harga} Berdasarkan Kabupaten / Kota",
        y_label=f"{jenis_harga} (Rp/kg)",
        x_label="📍 Kabupaten / Kota",
        rotate_x=True
    )
    st.plotly_chart(fig2, width="stretch")


# ==========================================
# 11. DATA CABAI
# ==========================================

elif menu == "📋 Data Cabai":
    section_heading("📋 Tabel Data Produksi & Harga Cabai")

    tabel = filtered_df[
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


# ==========================================
# 12. BAGIAN SHARE & FOOTER
# ==========================================

tampilkan_bagian_share(
    URL_WEBSITE_SIMONICA,
    info_ringkas=f"{menu} · {ringkas_tahun} · {ringkas_kom}"
)

st.markdown("""
<div class="app-footer">
    <span>🌶️ <strong>SIMONICA-SU</strong> · Sistem Monitoring Cabai Sumatera Utara</span>
    <span>🗄️ Sumber data: Data Warehouse Kelompok (<code>cabai_pusat</code>)</span>
</div>
""", unsafe_allow_html=True)
