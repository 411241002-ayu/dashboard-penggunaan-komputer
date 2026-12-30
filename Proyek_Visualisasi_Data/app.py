
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# =====================================================
# 1. KONFIGURASI DASHBOARD
# =====================================================

st.set_page_config(
    page_title="Dashboard Penggunaan Komputer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

sns.set_theme(style="whitegrid")

# =====================================================
# 2. DESAIN DASHBOARD
# =====================================================

st.markdown("""
<style>
.stApp {
    background-color: #F4F6F9;
}

.block-container {
    padding-top: 2rem;
    max-width: 1600px;
}

section[data-testid="stSidebar"] {
    background-color: white;
    border-right: 1px solid #E8ECF1;
}

h1, h2, h3 {
    color: #24344D !important;
}

div[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #E8ECF1;
    padding: 18px;
    border-radius: 14px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: white;
    border-radius: 15px;
    border: 1px solid #E8ECF1;
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# 3. MEMBACA DATASET
# =====================================================

@st.cache_data
def load_data():

    data = pd.read_csv(
        "dataset_penggunaan_komputer_bersih.csv"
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
        subset=["Tahun", "Persentase", "Wilayah"]
    )

    return data


df = load_data()

# =====================================================
# 4. HEADER DASHBOARD
# =====================================================

st.markdown("### DATA ANALYTICS")

st.title("Dashboard Penggunaan Komputer di Indonesia")

st.write(
    "Analisis persentase penduduk yang menggunakan komputer "
    "berdasarkan provinsi dan klasifikasi daerah "
    "periode 2015–2025."
)

st.divider()

# =====================================================
# 5. FILTER DASHBOARD
# =====================================================

st.sidebar.title("Filter Dashboard")

st.sidebar.caption(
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

# Filter klasifikasi daerah
klasifikasi_list = sorted(
    df["Klasifikasi_Daerah"].dropna().unique()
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
    "Sumber: Badan Pusat Statistik (BPS)"
)

# =====================================================
# 6. PERSIAPAN DATA
# =====================================================

# Data berdasarkan tahun
data_tahun = df[
    df["Tahun"] == tahun_pilihan
].copy()

# Data berdasarkan klasifikasi
data_filter = data_tahun[
    data_tahun["Klasifikasi_Daerah"] == klasifikasi_pilihan
].copy()

# Mengeluarkan data Indonesia dari perbandingan provinsi
data_provinsi = data_filter[
    data_filter["Wilayah"].str.upper() != "INDONESIA"
].copy()

# Filter provinsi
if provinsi_pilihan != "Semua Provinsi":

    data_provinsi = data_provinsi[
        data_provinsi["Wilayah"] == provinsi_pilihan
    ].copy()

# Data nasional untuk grafik tren
data_nasional = df[
    df["Wilayah"].str.upper() == "INDONESIA"
].copy()

# Data perkotaan dan perdesaan untuk analisis hubungan
# Tidak mengikuti filter klasifikasi daerah

data_kota_desa = data_tahun[
    data_tahun["Klasifikasi_Daerah"].isin(
        ["Perkotaan", "Perdesaan"]
    )
].copy()

data_kota_desa = data_kota_desa[
    data_kota_desa["Wilayah"].str.upper() != "INDONESIA"
]

# Filter provinsi tetap berlaku
if provinsi_pilihan != "Semua Provinsi":

    data_kota_desa = data_kota_desa[
        data_kota_desa["Wilayah"] == provinsi_pilihan
    ]

pivot_kota_desa = data_kota_desa.pivot_table(
    index="Wilayah",
    columns="Klasifikasi_Daerah",
    values="Persentase",
    aggfunc="mean"
)

# =====================================================
# 7. RINGKASAN STATISTIK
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
        f"{rata_rata:.2f}%" if pd.notna(rata_rata) else "-"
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
# 8. GRAFIK 1: PERBANDINGAN PROVINSI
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
                color="#527DAA"
            )

            ax.set_xlabel("Persentase (%)")
            ax.set_ylabel("Provinsi")

            ax.set_title(
                f"Tahun {int(tahun_pilihan)}"
            )

            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)

            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        else:

            st.warning(
                "Data provinsi tidak tersedia."
            )

# =====================================================
# 9. GRAFIK 2: TREN NASIONAL
# =====================================================

with kanan:

    with st.container(border=True):

        st.markdown(
            "#### 2. Tren Penggunaan Komputer Nasional"
        )

        fig, ax = plt.subplots(figsize=(8, 7))

        warna = {
            "Perkotaan": "#527DAA",
            "Perdesaan": "#8FCF70",
            "Perkotaan + Perdesaan": "#D6A65C"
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
                    label=klasifikasi,
                    color=warna.get(
                        klasifikasi,
                        "#527DAA"
                    )
                )

        ax.set_xlabel("Tahun")
        ax.set_ylabel("Persentase (%)")
        ax.set_title("Tren Tahun 2015–2025")

        ax.legend(fontsize=8)

        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

# =====================================================
# 10. GRAFIK 3: DISTRIBUSI DATA
# =====================================================

st.divider()

st.subheader(
    "Distribusi dan Perbandingan Wilayah"
)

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
                kde=True,
                color="#527DAA",
                ax=ax
            )

            ax.set_xlabel("Persentase (%)")
            ax.set_ylabel("Jumlah Provinsi")

            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        else:

            st.warning(
                "Data distribusi tidak tersedia."
            )

# =====================================================
# 11. GRAFIK 4: PERKOTAAN DAN PERDESAAN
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
                color=["#527DAA", "#8FCF70"][
                    :len(kolom_daerah)
                ]
            )

            ax.set_xlabel("Provinsi")
            ax.set_ylabel("Persentase (%)")

            ax.legend(
                title="Klasifikasi Daerah"
            )

            plt.xticks(rotation=90)

            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        else:

            st.warning(
                "Data perbandingan tidak tersedia."
            )

# =====================================================
# 12. GRAFIK 5: HUBUNGAN PERKOTAAN DAN PERDESAAN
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
                    color="#527DAA",
                    ax=ax
                )

                ax.set_xlabel("Perkotaan (%)")
                ax.set_ylabel("Perdesaan (%)")

                ax.set_title(
                    f"Tahun {int(tahun_pilihan)}"
                )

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
                    "Nilai korelasi menunjukkan arah dan "
                    "kekuatan hubungan antara kedua klasifikasi."
                )

            else:

                st.warning(
                    "Data belum cukup untuk membandingkan "
                    "Perkotaan dan Perdesaan. "
                    "Pilih Semua Provinsi."
                )

        else:

            st.warning(
                "Data Perkotaan dan Perdesaan tidak tersedia "
                "secara bersamaan."
            )

# =====================================================
# 13. GRAFIK 6: HEATMAP KORELASI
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
                ax=ax
            )

            ax.set_title(
                "Korelasi Antar Klasifikasi Daerah"
            )

            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        else:

            st.warning(
                "Data belum cukup untuk heatmap."
            )

# =====================================================
# 14. TABEL DATA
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
# 15. FOOTER
# =====================================================

st.divider()

st.caption(
    "Dashboard Penggunaan Komputer di Indonesia | "
    "Sumber: Badan Pusat Statistik (BPS) | "
    "Data diolah menggunakan Python."
)
