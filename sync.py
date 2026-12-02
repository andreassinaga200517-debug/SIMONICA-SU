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
        margin-bottom: 22px;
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

    /* Kartu Metrik */
    [data-testid="stMetric"] {
        background: #FFFFFF;
        padding: 18px 20px;
        border-radius: 16px;
        border: 1px solid #E2E8F0;
        border-top: 4px solid #DC2626;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
    }

    [data-testid="stMetricLabel"] {
        font-size: 0.85rem !important;
        font-weight: 600 !important;
        color: #475569 !important;
    }

    [data-testid="stMetricValue"] {
        font-size: 1.55rem !important;
        font-weight: 800 !important;
        color: #0F172A !important;
    }

    /* Judul Bagian */
    .section-header {
        display: flex;
        align-items: center;
        gap: 10px;
        margin: 8px 0 14px 0;
        padding-bottom: 8px;
        border-bottom: 2px solid #FEE2E2;
    }

    .section-title {
        font-size: 1.2rem;
        font-weight: 700;
        color: #1E293B;
        margin: 0;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }

    .sidebar-brand {
        background: #FEF2F2;
        border: 1px solid #FECACA;
        border-radius: 14px;
        padding: 14px 16px;
        margin-bottom: 16px;
    }

    .sidebar-brand-title {
        font-weight: 800;
        font-size: 1rem;
        color: #991B1B;
        margin: 0 0 4px 0;
    }

    .sidebar-brand-desc {
        font-size: 0.8rem;
        color: #475569;
        margin: 0;
        line-height: 1.4;
    }

    /* Container Chart & Tabel */
    [data-testid="stPlotlyChart"],
    [data-testid="stDataFrame"] {
        background: #FFFFFF;
        padding: 12px;
        border-radius: 16px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.03);
    }

    /* Footer */
    .app-footer {
        margin-top: 28px;
        padding: 16px 20px;
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        display: flex;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 8px;
        font-size: 0.84rem;
        color: #64748B;
    }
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


def style_chart(fig, y_title, x_title=None, rotate_x=False):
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
        yaxis_title=y_title
    )
    if x_title:
        fig.update_xaxes(title_text=x_title, showgrid=False)
    fig.update_yaxes(showgrid=True, gridcolor="#F1F5F9")
    if rotate_x:
        fig.update_xaxes(tickangle=-35)
    return fig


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
# 3. HEADER WEBSITE
# ==========================================

st.markdown("""
<div class="hero-card">
    <div class="hero-badge">Provinsi Sumatera Utara · Agribisnis Komoditas Cabai</div>
    <h1 class="hero-title">🌶️ SIMONICA-SU</h1>
    <p class="hero-subtitle">
        Sistem Monitoring Cabai Sumatera Utara — platform informasi terintegrasi untuk
        memantau produksi, harga di tingkat produsen, dan harga di tingkat konsumen
        cabai merah keriting serta cabai rawit antar-kabupaten/kota.
    </p>
</div>
""", unsafe_allow_html=True)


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
# 6. SIDEBAR FILTER & NAVIGASI
# ==========================================

st.sidebar.markdown("""
<div class="sidebar-brand">
    <p class="sidebar-brand-title">🌶️ Panel Kontrol SIMONICA-SU</p>
    <p class="sidebar-brand-desc">Saring data berdasarkan tahun, wilayah, dan jenis cabai.</p>
</div>
""", unsafe_allow_html=True)

menu = st.sidebar.radio(
    "Menu Navigasi",
    [
        "Dashboard Utama",
        "Statistik Produksi",
        "Statistik Harga",
        "Data Cabai"
    ]
)

st.sidebar.divider()

tahun_options = sorted(df["tahun"].dropna().unique().tolist())
kabupaten_options = sorted(df["kabupaten"].dropna().unique().tolist())
komoditas_options = sorted(df["komoditas"].dropna().unique().tolist())

selected_tahun = st.sidebar.multiselect(
    "Pilih Tahun",
    tahun_options,
    default=tahun_options
)

selected_kabupaten = st.sidebar.multiselect(
    "Pilih Kabupaten / Kota",
    kabupaten_options,
    default=kabupaten_options
)

selected_komoditas = st.sidebar.multiselect(
    "Pilih Komoditas",
    komoditas_options,
    default=komoditas_options
)


# ==========================================
# 7. FILTER DATA
# ==========================================

filtered_df = df[
    (df["tahun"].isin(selected_tahun)) &
    (df["kabupaten"].isin(selected_kabupaten)) &
    (df["komoditas"].isin(selected_komoditas))
]

if filtered_df.empty:
    st.warning("Tidak ada data sesuai filter yang dipilih.")
    st.stop()


# ==========================================
# 8. DASHBOARD UTAMA
# ==========================================

if menu == "Dashboard Utama":
    section_heading("Ringkasan Indikator Utama")

    total_produksi = filtered_df["produksi_kw"].sum(min_count=1)
    rata_produsen = filtered_df["harga_produsen_per_kg"].mean()
    rata_konsumen = filtered_df["harga_konsumen_per_kg"].mean()
    total_kabupaten = filtered_df["kabupaten"].nunique()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Produksi",
        f"{total_produksi:,.2f} kw" if pd.notna(total_produksi) else "-"
    )
    c2.metric(
        "Rata-rata Harga Produsen",
        f"Rp {rata_produsen:,.0f}" if pd.notna(rata_produsen) else "-"
    )
    c3.metric(
        "Rata-rata Harga Konsumen",
        f"Rp {rata_konsumen:,.0f}" if pd.notna(rata_konsumen) else "-"
    )
    c4.metric(
        "Wilayah Tercakup",
        f"{total_kabupaten} Kab/Kota"
    )

    st.markdown("<br>", unsafe_allow_html=True)
    section_heading("Produksi Cabai Berdasarkan Komoditas")

    produksi_komoditas = (
        filtered_df.groupby("komoditas", as_index=False)["produksi_kw"]
        .sum()
        .sort_values("produksi_kw", ascending=False)
    )

    fig = px.bar(
        produksi_komoditas,
        x="komoditas",
        y="produksi_kw",
        color="komoditas",
        color_discrete_map=WARNA_KOMODITAS,
        text_auto=".2s",
        labels={
            "komoditas": "Jenis Cabai",
            "produksi_kw": "Produksi (kw)"
        }
    )
    style_chart(fig, y_title="Produksi (kw)", x_title="Komoditas Cabai")
    st.plotly_chart(fig, width="stretch")


# ==========================================
# 9. STATISTIK PRODUKSI
# ==========================================

elif menu == "Statistik Produksi":
    section_heading("Tren Produksi Tahunan")

    produksi_tahun = (
        filtered_df.groupby(["tahun", "komoditas"], as_index=False)["produksi_kw"]
        .sum()
    )

    fig = px.line(
        produksi_tahun,
        x="tahun",
        y="produksi_kw",
        color="komoditas",
        color_discrete_map=WARNA_KOMODITAS,
        markers=True,
        title="Perkembangan Produksi Cabai per Tahun"
    )
    style_chart(fig, y_title="Produksi (kw)", x_title="Tahun")
    st.plotly_chart(fig, width="stretch")

    st.markdown("<br>", unsafe_allow_html=True)
    section_heading("Perbandingan Produksi Antar Kabupaten / Kota")

    produksi_kabupaten = (
        filtered_df.groupby(["kabupaten", "komoditas"], as_index=False)["produksi_kw"]
        .sum()
    )

    fig2 = px.bar(
        produksi_kabupaten,
        x="kabupaten",
        y="produksi_kw",
        color="komoditas",
        color_discrete_map=WARNA_KOMODITAS,
        barmode="group",
        title="Produksi Cabai per Kabupaten / Kota"
    )
    style_chart(fig2, y_title="Produksi (kw)", x_title="Kabupaten / Kota", rotate_x=True)
    st.plotly_chart(fig2, width="stretch")


# ==========================================
# 10. STATISTIK HARGA
# ==========================================

elif menu == "Statistik Harga":
    section_heading("Dinamika Harga Cabai")

    jenis_harga = st.selectbox(
        "Pilih Tingkat Harga",
        ["Harga Produsen", "Harga Konsumen"]
    )
    kolom_harga = (
        "harga_produsen_per_kg"
        if jenis_harga == "Harga Produsen"
        else "harga_konsumen_per_kg"
    )

    harga_tahun = (
        filtered_df.groupby(["tahun", "komoditas"], as_index=False)[kolom_harga]
        .mean()
    )

    fig = px.line(
        harga_tahun,
        x="tahun",
        y=kolom_harga,
        color="komoditas",
        color_discrete_map=WARNA_KOMODITAS,
        markers=True,
        title=f"Perkembangan Rata-rata {jenis_harga}"
    )
    style_chart(fig, y_title="Harga (Rp/kg)", x_title="Tahun")
    st.plotly_chart(fig, width="stretch")

    st.markdown("<br>", unsafe_allow_html=True)
    section_heading(f"Rata-rata {jenis_harga} per Kabupaten / Kota")

    harga_kabupaten = (
        filtered_df.groupby(["kabupaten", "komoditas"], as_index=False)[kolom_harga]
        .mean()
    )

    fig2 = px.bar(
        harga_kabupaten,
        x="kabupaten",
        y=kolom_harga,
        color="komoditas",
        color_discrete_map=WARNA_KOMODITAS,
        barmode="group",
        title=f"{jenis_harga} Berdasarkan Kabupaten / Kota"
    )
    style_chart(fig2, y_title="Harga (Rp/kg)", x_title="Kabupaten / Kota", rotate_x=True)
    st.plotly_chart(fig2, width="stretch")


# ==========================================
# 11. DATA CABAI
# ==========================================

elif menu == "Data Cabai":
    section_heading("Tabel Data Produksi & Harga Cabai")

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
        "Kode Cabai",
        "Tahun",
        "Kabupaten / Kota",
        "Komoditas",
        "Produksi (kw)",
        "Harga Produsen (Rp/kg)",
        "Harga Konsumen (Rp/kg)"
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
# 12. FOOTER
# ==========================================

st.markdown("""
<div class="app-footer">
    <span><strong>SIMONICA-SU</strong> · Sistem Monitoring Cabai Sumatera Utara</span>
    <span>Sumber data: Data Warehouse Kelompok (<code>cabai_pusat</code>)</span>
</div>
""", unsafe_allow_html=True)
