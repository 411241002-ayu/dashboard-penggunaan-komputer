
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# =====================================================
# 1. KONFIGURASI DASHBOARD
# =====================================================

st.set_page_config(
    page_title="Dashboard Penggunaan Komputer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Tema grafik
sns.set_theme(style="whitegrid")

NAVY = "#17365D"
BLUE = "#2878B5"
LIGHT_BLUE = "#77AADD"
GREEN = "#45A879"
ORANGE = "#E69A45"
PURPLE = "#8874B8"
DARK = "#26364A"
GREY = "#64748B"

# =====================================================
# 2. DESAIN DASHBOARD
# =====================================================

st.markdown("""
<style>

/* Background */
.stApp {
    background-color: #F1F5F9;
    color: #26364A;
}

/* Area utama */
.block-container {
    padding-top: 2rem;
    max-width: 1600px;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #D8E1EB;
}

section[data-testid="stSidebar"] * {
    color: #26364A !important;
}

/* Judul */
h1, h2, h3, h4 {
    color: #17365D !important;
    font-weight: 700 !important;
}

/* Paragraf */
.stApp p,
.stApp label,
.stApp li {
    color: #334155;
}

/* Kartu statistik */
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #D8E1EB;
    padding: 20px;
    border-radius: 14px;
}

/* Label statistik */
div[data-testid="stMetricLabel"] {
    color: #475569 !important;
}

/* Angka statistik */
div[data-testid="stMetricValue"] {
    color: #17365D !important;
    font-weight: 700 !important;
}

/* Kotak grafik */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border: 1px solid #D8E1EB;
    border-radius: 15px;
}

/* Dropdown */
div[data-baseweb="select"] {
    background-color: #FFFFFF;
}

/* Garis pembatas */
hr {
    border-color: #D8E1EB;
}

/* Caption */
.stCaption {
    color: #64748B !important;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. FUNGSI MEMBACA DATASET
# =====================================================

@st.cache_data
def load_data():

    folder_aplikasi = Path(__file__).resolve().parent

    lokasi_dataset = (
        folder_aplikasi /
        "dataset_penggunaan_komputer_bersih.csv"
    )

    if not lokasi_dataset.exists():
        raise FileNotFoundError(
            "Dataset tidak ditemukan. Pastikan file "
            "dataset_penggunaan_komputer_bersih.csv "
            "berada satu folder dengan app.py."
        )

    data = pd.read_csv(lokasi_dataset)

    kolom_wajib = [
        "Tahun",
        "Wilayah",
        "Klasifikasi_Daerah",
        "Persentase"
    ]

    kolom_hilang = [
        kolom for kolom in kolom_wajib
        if kolom not in data.columns
    ]

    if kolom_hilang:
        raise ValueError(
            f"Kolom dataset tidak ditemukan: {kolom_hilang}"
        )

    data["Tahun"] = pd.to_numeric(
        data["Tahun"],
        errors="coerce"
    )

    data["Persentase"] = pd.to_numeric(
        data["Persentase"],
        errors="coerce"
    )

    data["Wilayah"] = (
        data["Wilayah"].astype(str).str.strip()
    )

    data["Klasifikasi_Daerah"] = (
        data["Klasifikasi_Daerah"].astype(str).str.strip()
    )

    data = data.dropna(
        subset=[
            "Tahun",
            "Wilayah",
            "Klasifikasi_Daerah",
            "Persentase"
        ]
    )

    return data


df = load_data()


# =====================================================
# 4. FUNGSI FORMAT GRAFIK
# =====================================================

def atur_grafik(ax):

    ax.set_facecolor("#FFFFFF")

    ax.tick_params(
        axis="both",
        colors=DARK,
        labelsize=9
    )

    ax.xaxis.label.set_color(DARK)
    ax.yaxis.label.set_color(DARK)
    ax.title.set_color(NAVY)

    ax.title.set_fontweight("bold")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")

    ax.grid(
        axis="both",
        color="#E8EEF5",
        linewidth=0.8
    )


# =====================================================
# 5. HEADER DASHBOARD
# =====================================================

st.markdown(
    "<p style='color:#2878B5; font-weight:bold;'>"
    "DATA ANALYTICS"
    "</p>",
    unsafe_allow_html=True
)

st.title(
    "Dashboard Penggunaan Komputer di Indonesia"
)

st.markdown(
    "Analisis persentase penduduk yang menggunakan komputer "
    "berdasarkan provinsi dan klasifikasi daerah "
    "periode 2015–2025."
)

st.divider()


# =====================================================
# 6. FILTER DASHBOARD
# =====================================================

st.sidebar.title("Filter Dashboard")

st.sidebar.write(
    "Pilih data yang ingin dianalisis."
)

# Filter tahun
tahun_list = sorted(
    df["Tahun"].unique()
)

tahun_pilihan = st.sidebar.selectbox(
    "Tahun Pengamatan",
    tahun_list,
    index=len(tahun_list) - 1,
    format_func=lambda x: str(int(x))
)

# Filter klasifikasi
klasifikasi_list = sorted(
    df["Klasifikasi_Daerah"].unique()
)

klasifikasi_pilihan = st.sidebar.selectbox(
    "Klasifikasi Daerah",
    klasifikasi_list
)

# Filter provinsi
provinsi_list = sorted(
    df.loc[
        df["Wilayah"].str.upper() != "INDONESIA",
        "Wilayah"
    ].unique()
)

pilihan_provinsi = [
    "Semua Provinsi"
] + provinsi_list

provinsi_pilihan = st.sidebar.selectbox(
    "Pilih Provinsi",
    pilihan_provinsi
)

st.sidebar.divider()

st.sidebar.caption(
    "Sumber data: Badan Pusat Statistik (BPS)"
)


# =====================================================
# 7. PERSIAPAN DATA
# =====================================================

# Data tahun terpilih
data_tahun = df[
    df["Tahun"] == tahun_pilihan
].copy()

# Data berdasarkan filter klasifikasi
data_filter = data_tahun[
    data_tahun["Klasifikasi_Daerah"] == klasifikasi_pilihan
].copy()

# Mengeluarkan Indonesia dari perbandingan provinsi
data_provinsi = data_filter[
    data_filter["Wilayah"].str.upper() != "INDONESIA"
].copy()

# Filter provinsi
if provinsi_pilihan != "Semua Provinsi":

    data_provinsi = data_provinsi[
        data_provinsi["Wilayah"] == provinsi_pilihan
    ].copy()

# Data nasional
data_nasional = df[
    df["Wilayah"].str.upper() == "INDONESIA"
].copy()

# Data Perkotaan dan Perdesaan
# Tidak mengikuti filter klasifikasi sidebar

data_kota_desa = data_tahun[
    data_tahun["Klasifikasi_Daerah"].isin(
        ["Perkotaan", "Perdesaan"]
    )
].copy()

data_kota_desa = data_kota_desa[
    data_kota_desa["Wilayah"].str.upper() != "INDONESIA"
].copy()

if provinsi_pilihan != "Semua Provinsi":

    data_kota_desa = data_kota_desa[
        data_kota_desa["Wilayah"] == provinsi_pilihan
    ].copy()

pivot_kota_desa = data_kota_desa.pivot_table(
    index="Wilayah",
    columns="Klasifikasi_Daerah",
    values="Persentase",
    aggfunc="mean"
)


# =====================================================
# 8. RINGKASAN STATISTIK
# =====================================================

st.subheader("Ringkasan Statistik")

col1, col2, col3, col4 = st.columns(4)

jumlah_provinsi = data_provinsi["Wilayah"].nunique()

rata_rata = data_provinsi["Persentase"].mean()

if not data_provinsi.empty:

    tertinggi = data_provinsi.loc[
        data_provinsi["Persentase"].idxmax()
    ]

    nama_tertinggi = tertinggi["Wilayah"]
    nilai_tertinggi = tertinggi["Persentase"]

else:

    nama_tertinggi = "-"
    nilai_tertinggi = None

with col1:
    st.metric(
        "Tahun Pengamatan",
        int(tahun_pilihan)
    )

with col2:
    st.metric(
        "Jumlah Provinsi",
        jumlah_provinsi
    )

with col3:
    st.metric(
        "Rata-rata Persentase",
        f"{rata_rata:.2f}%"
        if pd.notna(rata_rata) else "-"
    )

with col4:
    st.metric(
        "Persentase Tertinggi",
        f"{nilai_tertinggi:.2f}%"
        if nilai_tertinggi is not None else "-"
    )

    st.caption(nama_tertinggi)

st.divider()


# =====================================================
# 9. GRAFIK 1: PERBANDINGAN PROVINSI
# =====================================================

st.subheader("Analisis Utama")

kiri, kanan = st.columns(2)

with kiri:

    with st.container(border=True):

        st.markdown(
            "#### 1. Penggunaan Komputer Antarprovinsi"
        )

        if not data_provinsi.empty:

            data_grafik = data_provinsi.sort_values(
                "Persentase",
                ascending=True
            )

            fig, ax = plt.subplots(figsize=(8, 7))

            ax.barh(
                data_grafik["Wilayah"],
                data_grafik["Persentase"],
                color=BLUE
            )

            ax.set_xlabel("Persentase (%)")
            ax.set_ylabel("Provinsi")

            ax.set_title(
                f"Tahun {int(tahun_pilihan)}"
            )

            atur_grafik(ax)

            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        else:

            st.warning(
                "Data provinsi tidak tersedia."
            )


# =====================================================
# 10. GRAFIK 2: TREN NASIONAL
# =====================================================

with kanan:

    with st.container(border=True):

        st.markdown(
            "#### 2. Tren Penggunaan Komputer Nasional"
        )

        fig, ax = plt.subplots(figsize=(8, 7))

        warna = {
            "Perkotaan": BLUE,
            "Perdesaan": GREEN,
            "Perkotaan + Perdesaan": ORANGE
        }

        for klasifikasi in klasifikasi_list:

            data_garis = data_nasional[
                data_nasional["Klasifikasi_Daerah"] == klasifikasi
            ].sort_values("Tahun")

            if not data_garis.empty:

                ax.plot(
                    data_garis["Tahun"],
                    data_garis["Persentase"],
                    marker="o",
                    linewidth=2.5,
                    markersize=6,
                    label=klasifikasi,
                    color=warna.get(klasifikasi, BLUE)
                )

        ax.set_xlabel("Tahun")
        ax.set_ylabel("Persentase (%)")

        ax.set_title(
            "Tren Penggunaan Komputer 2015–2025"
        )

        atur_grafik(ax)

        ax.legend(
            facecolor="white",
            edgecolor="#CBD5E1",
            labelcolor=DARK
        )

        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)


# =====================================================
# 11. GRAFIK 3: DISTRIBUSI DATA
# =====================================================

st.divider()

st.subheader("Distribusi dan Perbandingan Wilayah")

kiri, kanan = st.columns(2)

with kiri:

    with st.container(border=True):

        st.markdown(
            "#### 3. Distribusi Persentase Antarprovinsi"
        )

        if not data_provinsi.empty:

            fig, ax = plt.subplots(figsize=(8, 5))

            sns.histplot(
                data=data_provinsi,
                x="Persentase",
                bins=10,
                kde=len(data_provinsi) >= 3,
                color=BLUE,
                ax=ax
            )

            ax.set_xlabel("Persentase (%)")
            ax.set_ylabel("Jumlah Provinsi")

            ax.set_title(
                "Distribusi Persentase Penggunaan Komputer"
            )

            atur_grafik(ax)

            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        else:

            st.warning(
                "Data distribusi tidak tersedia."
            )


# =====================================================
# 12. GRAFIK 4: PERKOTAAN DAN PERDESAAN
# =====================================================

with kanan:

    with st.container(border=True):

        st.markdown(
            "#### 4. Perbandingan Perkotaan dan Perdesaan"
        )

        kolom_daerah = [
            kolom for kolom in [
                "Perkotaan",
                "Perdesaan"
            ]
            if kolom in pivot_kota_desa.columns
        ]

        if not pivot_kota_desa.empty and kolom_daerah:

            data_plot = pivot_kota_desa[
                kolom_daerah
            ].sort_values(
                by=kolom_daerah[0],
                ascending=False
            )

            fig, ax = plt.subplots(figsize=(8, 5))

            data_plot.plot(
                kind="bar",
                ax=ax,
                color=[
                    BLUE,
                    GREEN
                ][:len(kolom_daerah)]
            )

            ax.set_xlabel("Provinsi")
            ax.set_ylabel("Persentase (%)")

            ax.set_title(
                "Perkotaan dan Perdesaan"
            )

            atur_grafik(ax)

            ax.tick_params(
                axis="x",
                rotation=90
            )

            ax.legend(
                title="Klasifikasi Daerah",
                facecolor="white",
                edgecolor="#CBD5E1",
                labelcolor=DARK
            )

            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        else:

            st.warning(
                "Data perbandingan tidak tersedia."
            )


# =====================================================
# 13. GRAFIK 5: SCATTER PLOT
# =====================================================

st.divider()

st.subheader("Analisis Hubungan Data")

kiri, kanan = st.columns(2)

with kiri:

    with st.container(border=True):

        st.markdown(
            "#### 5. Hubungan Perkotaan dan Perdesaan"
        )

        if {
            "Perkotaan",
            "Perdesaan"
        }.issubset(pivot_kota_desa.columns):

            data_hubungan = pivot_kota_desa.dropna(
                subset=[
                    "Perkotaan",
                    "Perdesaan"
                ]
            ).reset_index()

            if len(data_hubungan) >= 2:

                fig, ax = plt.subplots(figsize=(8, 5))

                sns.scatterplot(
                    data=data_hubungan,
                    x="Perkotaan",
                    y="Perdesaan",
                    s=100,
                    color=BLUE,
                    ax=ax
                )

                ax.set_xlabel("Perkotaan (%)")
                ax.set_ylabel("Perdesaan (%)")

                ax.set_title(
                    f"Hubungan Tahun {int(tahun_pilihan)}"
                )

                atur_grafik(ax)

                plt.tight_layout()
                st.pyplot(fig)
                plt.close(fig)

                korelasi = data_hubungan[
                    "Perkotaan"
                ].corr(
                    data_hubungan["Perdesaan"]
                )

                st.metric(
                    "Nilai Korelasi",
                    f"{korelasi:.3f}"
                    if pd.notna(korelasi) else "-"
                )

                st.caption(
                    "Korelasi menunjukkan arah dan kekuatan "
                    "hubungan antara kedua klasifikasi."
                )

            else:

                st.warning(
                    "Data belum cukup untuk menghitung korelasi. "
                    "Pilih Semua Provinsi."
                )

        else:

            st.warning(
                "Data Perkotaan dan Perdesaan tidak tersedia "
                "secara bersamaan."
            )


# =====================================================
# 14. GRAFIK 6: HEATMAP
# =====================================================

with kanan:

    with st.container(border=True):

        st.markdown(
            "#### 6. Heatmap Korelasi"
        )

        data_heatmap = data_tahun[
            data_tahun["Wilayah"].str.upper() != "INDONESIA"
        ].pivot_table(
            index="Wilayah",
            columns="Klasifikasi_Daerah",
            values="Persentase",
            aggfunc="mean"
        )

        if data_heatmap.shape[1] >= 2:

            matriks_korelasi = data_heatmap.corr()

            fig, ax = plt.subplots(figsize=(8, 5))

            sns.heatmap(
                matriks_korelasi,
                annot=True,
                cmap="Blues",
                fmt=".2f",
                annot_kws={
                    "color": "#17365D",
                    "weight": "bold",
                    "size": 11
                },
                linewidths=1,
                linecolor="white",
                ax=ax
            )

            ax.set_title(
                "Korelasi Antar Klasifikasi Daerah",
                color=NAVY,
                fontweight="bold"
            )

            ax.tick_params(
                colors=DARK
            )

            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        else:

            st.warning(
                "Data belum cukup untuk heatmap."
            )


# =====================================================
# 15. TABEL DATA
# =====================================================

st.divider()

st.subheader(
    "Detail Data Penggunaan Komputer"
)

st.caption(
    f"Tahun: {int(tahun_pilihan)} | "
    f"Klasifikasi: {klasifikasi_pilihan} | "
    f"Provinsi: {provinsi_pilihan}"
)

tabel_data = data_provinsi.sort_values(
    "Persentase",
    ascending=False
)

st.dataframe(
    tabel_data,
    use_container_width=True,
    hide_index=True
)


# =====================================================
# 16. FOOTER
# =====================================================

st.divider()

st.markdown(
    """
    <div style="
        background-color:#FFFFFF;
        padding:18px;
        border-radius:12px;
        border:1px solid #D8E1EB;
        text-align:center;
    ">
        <p style="color:#17365D; font-weight:bold;">
            Dashboard Penggunaan Komputer di Indonesia
        </p>
        <p style="color:#64748B; font-size:13px;">
            Sumber: Badan Pusat Statistik (BPS) |
            Data diolah menggunakan Python.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
