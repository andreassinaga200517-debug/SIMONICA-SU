import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px


# ==========================================
# 1. KONFIGURASI WEBSITE & TEMA STIKER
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

    .hero-stickers {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 14px;
    }

    .sticker-chip {
        background: rgba(255, 255, 255, 0.14);
        border: 1px solid rgba(255, 255, 255, 0.22);
        color: #FFFFFF;
        font-size: 0.8rem;
        font-weight: 600;
        padding: 4px 11px;
        border-radius: 999px;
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

    .filter-pill.amber {
        background: #FFFBEB;
        color: #92400E;
        border-color: #FDE68A;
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
        margin-bottom: 14px;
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

    .filter-box-label {
        font-size: 0.86rem;
        font-weight: 700;
        color: #7F1D1D;
        margin-top: 6px;
        margin-bottom: 4px;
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


def ringkas_pilihan(selected_items, all_items, label_tunggal):
    if not selected_items:
        return f"{label_tunggal}: Belum dipilih"
    if len(selected_items) == len(all_items):
        return f"{label_tunggal}: Semua ({len(all_items)})"
    if len(selected_items) <= 2:
        return f"{label_tunggal}: {', '.join(str(x) for x in selected_items)}"
    return f"{label_tunggal}: {len(selected_items)} dari {len(all_items)} dipilih"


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
    <div class="hero-badge">🌶️ Provinsi Sumatera Utara · Agribisnis Komoditas Cabai</div>
    <h1 class="hero-title">🌶️ SIMONICA-SU</h1>
    <p class="hero-subtitle">
        Sistem Monitoring Cabai Sumatera Utara — platform informasi terintegrasi untuk
        memantau produksi, harga di tingkat produsen, dan harga di tingkat konsumen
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

st.markdown(
    f"""
    <div class="filter-summary-bar">
        <div class="filter-pill-group">
            <span style="font-size:0.84rem;font-weight:700;color:#334155;">🎯 Opsi Aktif:</span>
            <span class="filter-pill">{ringkas_pilihan(selected_tahun, tahun_options, "📅 Tahun")}</span>
            <span class="filter-pill">{ringkas_pilihan(selected_kabupaten, kabupaten_options, "📍 Kabupaten")}</span>
            <span class="filter-pill green">{ringkas_pilihan(selected_komoditas, komoditas_options, "🌶️ Komoditas")}</span>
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
# 12. FOOTER
# ==========================================

st.markdown("""
<div class="app-footer">
    <span>🌶️ <strong>SIMONICA-SU</strong> · Sistem Monitoring Cabai Sumatera Utara</span>
    <span>🗄️ Sumber data: Data Warehouse Kelompok (<code>cabai_pusat</code>)</span>
</div>
""", unsafe_allow_html=True)
