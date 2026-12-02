import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px


# ==========================================
# 1. KONFIGURASI WEBSITE
# ==========================================

st.set_page_config(
    page_title="SIMONICA-SU",
    page_icon="🌶️",
    layout="wide"
)

st.markdown("""
<style>
.main {
    background-color: #f5f7fa;
}

[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}
</style>
""", unsafe_allow_html=True)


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

            columns = [
                description[0]
                for description in cur.description
            ]

            rows = cur.fetchall()

            df = pd.DataFrame(
                rows,
                columns=columns
            )

        return df

    except psycopg2.Error as e:
        st.error(
            f"Database Error: {type(e).__name__}: {e}"
        )
        raise

    except Exception as e:
        st.error(
            f"Application Error: {type(e).__name__}: {e}"
        )
        raise

    finally:
        if conn is not None:
            conn.close()


# ==========================================
# 3. HEADER WEBSITE
# ==========================================

st.title("🌶️ SIMONICA-SU")

st.markdown("""
### Sistem Monitoring Cabai Sumatera Utara

Platform informasi terintegrasi yang menyajikan
data produksi, harga produsen, dan harga konsumen
cabai merah serta cabai rawit berdasarkan kabupaten
di Provinsi Sumatera Utara.
""")

st.divider()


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
                WHEN kode_cabai LIKE 'CMK%'
                    THEN 'Cabai Merah Keriting'
                WHEN kode_cabai LIKE 'CR%'
                    THEN 'Cabai Rawit'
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
    df[kolom] = pd.to_numeric(
        df[kolom],
        errors="coerce"
    )


# ==========================================
# 6. SIDEBAR FILTER
# ==========================================

st.sidebar.title("🌶️ Filter Data")

tahun_options = sorted(
    df["tahun"].dropna().unique().tolist()
)

kabupaten_options = sorted(
    df["kabupaten"].dropna().unique().tolist()
)

komoditas_options = sorted(
    df["komoditas"].dropna().unique().tolist()
)


selected_tahun = st.sidebar.multiselect(
    "Pilih Tahun",
    tahun_options,
    default=tahun_options
)

selected_kabupaten = st.sidebar.multiselect(
    "Pilih Kabupaten",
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
    st.warning(
        "Tidak ada data sesuai filter yang dipilih."
    )
    st.stop()


# ==========================================
# 8. MENU NAVIGASI
# ==========================================

menu = st.sidebar.radio(
    "MENU NAVIGASI",
    [
        "Dashboard Utama",
        "Statistik Produksi",
        "Statistik Harga",
        "Data Cabai"
    ]
)


# ==========================================
# 9. DASHBOARD UTAMA
# ==========================================

if menu == "Dashboard Utama":
    st.subheader("Ringkasan Data Cabai")

    total_produksi = filtered_df[
        "produksi_kw"
    ].sum(min_count=1)

    rata_produsen = filtered_df[
        "harga_produsen_per_kg"
    ].mean()

    rata_konsumen = filtered_df[
        "harga_konsumen_per_kg"
    ].mean()

    total_kabupaten = filtered_df[
        "kabupaten"
    ].nunique()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Produksi",
        f"{total_produksi:,.2f} kw"
        if pd.notna(total_produksi) else "-"
    )

    c2.metric(
        "Rata-rata Harga Produsen",
        f"Rp {rata_produsen:,.0f}"
        if pd.notna(rata_produsen) else "-"
    )

    c3.metric(
        "Rata-rata Harga Konsumen",
        f"Rp {rata_konsumen:,.0f}"
        if pd.notna(rata_konsumen) else "-"
    )

    c4.metric(
        "Jumlah Kabupaten",
        total_kabupaten
    )

    st.divider()

    st.subheader("Produksi Cabai Berdasarkan Komoditas")

    produksi_komoditas = (
        filtered_df.groupby("komoditas", as_index=False)
        ["produksi_kw"].sum()
    )

    fig = px.bar(
        produksi_komoditas,
        x="komoditas",
        y="produksi_kw",
        color="komoditas",
        text_auto=".2s",
        labels={
            "komoditas": "Jenis Cabai",
            "produksi_kw": "Produksi (kw)"
        }
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==========================================
# 10. STATISTIK PRODUKSI
# ==========================================

elif menu == "Statistik Produksi":
    st.subheader("Statistik Produksi Cabai")

    produksi_tahun = (
        filtered_df.groupby(
            ["tahun", "komoditas"],
            as_index=False
        )["produksi_kw"].sum()
    )

    fig = px.line(
        produksi_tahun,
        x="tahun",
        y="produksi_kw",
        color="komoditas",
        markers=True,
        title="Perkembangan Produksi Cabai"
    )

    fig.update_layout(
        xaxis_title="Tahun",
        yaxis_title="Produksi (kw)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Produksi Berdasarkan Kabupaten")

    produksi_kabupaten = (
        filtered_df.groupby(
            ["kabupaten", "komoditas"],
            as_index=False
        )["produksi_kw"].sum()
    )

    fig2 = px.bar(
        produksi_kabupaten,
        x="kabupaten",
        y="produksi_kw",
        color="komoditas",
        barmode="group",
        title="Produksi Cabai per Kabupaten"
    )

    fig2.update_layout(
        xaxis_title="Kabupaten",
        yaxis_title="Produksi (kw)",
        xaxis_tickangle=-45
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )


# ==========================================
# 11. STATISTIK HARGA
# ==========================================

elif menu == "Statistik Harga":
    st.subheader("Statistik Harga Cabai")

    harga_tahun = (
        filtered_df.groupby(
            ["tahun", "komoditas"],
            as_index=False
        )[
            [
                "harga_produsen_per_kg",
                "harga_konsumen_per_kg"
            ]
        ].mean()
    )

    jenis_harga = st.selectbox(
        "Pilih Jenis Harga",
        [
            "Harga Produsen",
            "Harga Konsumen"
        ]
    )

    if jenis_harga == "Harga Produsen":
        kolom_harga = "harga_produsen_per_kg"
    else:
        kolom_harga = "harga_konsumen_per_kg"

    fig = px.line(
        harga_tahun,
        x="tahun",
        y=kolom_harga,
        color="komoditas",
        markers=True,
        title=f"Perkembangan {jenis_harga} Cabai"
    )

    fig.update_layout(
        xaxis_title="Tahun",
        yaxis_title="Harga (Rp/kg)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Perbandingan Harga per Kabupaten")

    harga_kabupaten = (
        filtered_df.groupby(
            ["kabupaten", "komoditas"],
            as_index=False
        )[
            [
                "harga_produsen_per_kg",
                "harga_konsumen_per_kg"
            ]
        ].mean()
    )

    fig2 = px.bar(
        harga_kabupaten,
        x="kabupaten",
        y=kolom_harga,
        color="komoditas",
        barmode="group",
        title=f"{jenis_harga} Berdasarkan Kabupaten"
    )

    fig2.update_layout(
        xaxis_title="Kabupaten",
        yaxis_title="Harga (Rp/kg)",
        xaxis_tickangle=-45
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )


# ==========================================
# 12. DATA CABAI
# ==========================================

elif menu == "Data Cabai":
    st.subheader("Tabel Data Produksi dan Harga Cabai")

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
        "Kabupaten",
        "Komoditas",
        "Produksi (kw)",
        "Harga Produsen (Rp/kg)",
        "Harga Konsumen (Rp/kg)"
    ]

    st.dataframe(
        tabel,
        use_container_width=True,
        hide_index=True
    )

    csv = tabel.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="📥 Download Data CSV",
        data=csv,
        file_name="data_cabai_sumatera_utara.csv",
        mime="text/csv"
    )


# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.caption(
    "SIMONICA-SU | Sistem Monitoring Cabai Sumatera Utara"
)

st.caption(
    "Sumber data: Database kelompok"
)
