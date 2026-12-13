import re
from io import BytesIO

import pandas as pd
import streamlit as st
import altair as alt

# =========================================================
# PENGATURAN HALAMAN
# =========================================================
st.set_page_config(
    page_title="SIHARGA | BPS Kota Bengkulu",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# TEMA DAN DESAIN
# =========================================================
BG = "#F7F2EA"
BROWN = "#493326"
BROWN_LIGHT = "#795B45"
GREEN = "#6F8061"
RED = "#B86B55"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

.stApp {
    background: #F7F2EA;
    color: #493326;
}

.block-container {
    padding-top: 1.5rem;
    max-width: 1500px;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #493326, #76563F);
}

[data-testid="stSidebar"] * {
    color: #FFF9F1;
}

.hero {
    background: linear-gradient(110deg, #493326, #8A674C);
    padding: 30px 34px;
    border-radius: 18px;
    color: #FFF9F1;
    margin-bottom: 20px;
    box-shadow: 0 8px 22px #49332618;
}

.hero h1 {
    color: #FFF9F1;
    font-size: 38px;
    margin: 0;
}

.hero p {
    color: #F0E4D5;
    margin-top: 8px;
}

.section {
    font-size: 19px;
    font-weight: 800;
    color: #493326;
    margin: 12px 0;
}

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E5D7C5;
    padding: 14px;
    border-radius: 14px;
}

div[data-testid="stMetric"] label {
    color: #76685B;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #493326;
}

.stButton button,
.stDownloadButton button {
    border-radius: 9px;
    font-weight: 700;
    border: 1px solid #795B45;
    color: #493326;
    background: #F1E7DA;
}

.stButton button:hover,
.stDownloadButton button:hover {
    border-color: #493326;
    color: #FFFFFF;
    background: #795B45;
}

[data-testid="stFileUploader"] {
    background: #FFFFFF;
    border: 1px dashed #CDBBA6;
    border-radius: 14px;
    padding: 12px;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# KONFIGURASI KOLOM DATA BPS
# =========================================================
REQUIRED = [
    "Tahun",
    "Bulan",
    "Kode Kota",
    "Nama Kota",
    "Kode Komoditas",
    "Nama Komoditas",
    "Flag",
    "NK",
    "IHK",
    "Inflasi MtM",
    "Inflasi YtD",
    "Inflasi YoY",
    "Andil MtM",
    "Andil YtD",
    "Andil YoY"
]

NUMERIC = [
    "Tahun",
    "Bulan",
    "Flag",
    "NK",
    "IHK",
    "Inflasi MtM",
    "Inflasi YtD",
    "Inflasi YoY",
    "Andil MtM",
    "Andil YtD",
    "Andil YoY"
]

RATE_COLS = [
    "Inflasi MtM",
    "Inflasi YtD",
    "Inflasi YoY"
]

MONTHS = [
    "Januari", "Februari", "Maret", "April",
    "Mei", "Juni", "Juli", "Agustus",
    "September", "Oktober", "November", "Desember"
]


# =========================================================
# FUNGSI PEMBACAAN EXCEL
# =========================================================
def norm_col(value):
    return re.sub(r"\s+", " ", str(value).strip()).lower()


def parse_workbook(file):
    book = pd.ExcelFile(file)
    frames = []
    errors = []

    for sheet in book.sheet_names:
        raw = pd.read_excel(
            book,
            sheet_name=sheet,
            header=None
        )

        header_row = None

        for i in range(min(40, len(raw))):
            vals = [norm_col(x) for x in raw.iloc[i].tolist()]

            if (
                "tahun" in vals
                and "nama komoditas" in vals
                and "flag" in vals
            ):
                header_row = i
                break

        if header_row is None:
            errors.append(
                f"Sheet '{sheet}': baris judul kolom tidak ditemukan."
            )
            continue

        data = pd.read_excel(
            book,
            sheet_name=sheet,
            header=header_row
        )

        data.columns = [str(c).strip() for c in data.columns]

        lookup = {
            norm_col(c): c
            for c in data.columns
        }

        missing = [
            c for c in REQUIRED
            if norm_col(c) not in lookup
        ]

        if missing:
            errors.append(
                f"Sheet '{sheet}': kolom tidak ditemukan: "
                + ", ".join(missing)
            )
            continue

        data = data[
            [lookup[norm_col(c)] for c in REQUIRED]
        ].copy()

        data.columns = REQUIRED

        data = data.dropna(
            subset=["Tahun", "Bulan", "Nama Komoditas"]
        )

        for col in NUMERIC:
            data[col] = pd.to_numeric(
                data[col],
                errors="coerce"
            )

        data["Nama Kota"] = (
            data["Nama Kota"].astype(str).str.strip()
        )

        data["Nama Komoditas"] = (
            data["Nama Komoditas"].astype(str).str.strip()
        )

        data["Kode Komoditas"] = (
            data["Kode Komoditas"]
            .astype(str)
            .str.replace(r"\.0$", "", regex=True)
            .str.strip()
        )

        data = data.dropna(
            subset=["Tahun", "Bulan"]
        )

        data["Periode"] = pd.to_datetime(
            dict(
                year=data["Tahun"].astype(int),
                month=data["Bulan"].astype(int),
                day=1
            ),
            errors="coerce"
        )

        data = data.dropna(subset=["Periode"])

        data["Periode Label"] = (
            data["Periode"].dt.strftime("%B %Y")
        )

        frames.append(data)

    if not frames:
        detail = " ".join(errors)
        raise ValueError(
            "Tidak ditemukan tabel Excel dengan format BPS yang sesuai. "
            + detail
        )

    return pd.concat(frames, ignore_index=True), errors


# =========================================================
# FUNGSI EKSPOR EXCEL
# =========================================================
def dataframe_to_excel(df, sheet_name="Data SIHARGA"):
    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            index=False,
            sheet_name=sheet_name
        )

        worksheet = writer.sheets[sheet_name]

        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions

        for column_cells in worksheet.columns:
            max_length = 0
            column_letter = column_cells[0].column_letter

            for cell in column_cells:
                value = cell.value

                if value is not None:
                    max_length = max(
                        max_length,
                        len(str(value))
                    )

            worksheet.column_dimensions[
                column_letter
            ].width = min(max(max_length + 2, 12), 35)

    return output.getvalue()


# =========================================================
# FUNGSI FORMAT ANGKA
# =========================================================
def fmt_num(x, digits=2):
    if pd.isna(x):
        return "—"

    return (
        f"{x:,.{digits}f}"
        .replace(",", "_")
        .replace(".", ",")
        .replace("_", ".")
    )


def fmt_pct(x):
    if pd.isna(x):
        return "—"

    return fmt_num(x, 2) + "%"


def status_rate(x):
    if pd.isna(x):
        return "Tidak tersedia"

    if x > 0:
        return "Inflasi"

    if x < 0:
        return "Deflasi"

    return "Stabil"


def period_name(row):
    if row is None or pd.isna(row["Periode"]):
        return "Periode tidak diketahui"

    month = int(row["Bulan"])
    year = int(row["Tahun"])

    return f"{MONTHS[month - 1]} {year}"


# =========================================================
# FUNGSI DATA UMUM
# =========================================================
def get_general(data):
    general = data[data["Flag"] == 0].copy()

    if general.empty:
        general = data[
            data["Kode Komoditas"].astype(str) == "0"
        ].copy()

    return general.sort_values("Periode")


def get_latest(data):
    general = get_general(data)

    if general.empty:
        return None

    return general.iloc[-1]


# =========================================================
# FUNGSI ANALISIS OTOMATIS
# =========================================================
def analysis_text(data, selected_period=None):
    general = get_general(data)

    if general.empty:
        return [
            "Data umum dengan Flag 0 tidak ditemukan. "
            "Silakan periksa kembali file Excel."
        ]

    if selected_period is None:
        row = general.iloc[-1]
    else:
        found = general[
            general["Periode"] == selected_period
        ]

        if found.empty:
            return [
                "Data umum untuk periode yang dipilih tidak tersedia."
            ]

        row = found.iloc[-1]

    month = period_name(row)
    statements = []

    comparisons = [
        ("Inflasi MtM", "bulanan (MtM)", "bulan sebelumnya"),
        ("Inflasi YtD", "tahun kalender (YtD)", "Desember tahun sebelumnya"),
        ("Inflasi YoY", "tahunan (YoY)", "bulan yang sama tahun sebelumnya")
    ]

    for col, label, compare in comparisons:
        val = row[col]

        if pd.isna(val):
            statements.append(
                f"Data {label} untuk {month} belum tersedia."
            )

        elif val > 0:
            statements.append(
                f"Pada {month}, Kota Bengkulu mengalami inflasi "
                f"{label} sebesar {fmt_pct(val)} dibanding {compare}."
            )

        elif val < 0:
            statements.append(
                f"Pada {month}, Kota Bengkulu mengalami deflasi "
                f"{label} sebesar {fmt_pct(abs(val))} dibanding {compare}."
            )

        else:
            statements.append(
                f"Pada {month}, perkembangan harga {label} tercatat stabil."
            )

    mm = row["Inflasi MtM"]

    if pd.notna(mm):
        if mm > 0:
            statements.append(
                "Kesimpulan: terjadi kenaikan harga secara bulanan."
            )

        elif mm < 0:
            statements.append(
                "Kesimpulan: terjadi penurunan harga secara bulanan."
            )

        else:
            statements.append(
                "Kesimpulan: tidak terdapat perubahan inflasi bulanan."
            )

    return statements


# =========================================================
# SESSION STATE
# =========================================================
if "all_data" not in st.session_state:
    st.session_state.all_data = pd.DataFrame(
        columns=REQUIRED + ["Periode", "Periode Label"]
    )

if "loaded_files" not in st.session_state:
    st.session_state.loaded_files = []


# =========================================================
# MENU SAMPING
# =========================================================
with st.sidebar:
    st.markdown("## 🏛️ BPS KOTA BENGKULU")
    st.markdown("# SIHARGA")
    st.caption("Sistem Informasi Harga")
    st.divider()

    menu = st.radio(
        "MENU UTAMA",
        [
            "Beranda",
            "Upload Data Excel",
            "Data IHK",
            "Inflasi",
            "Deflasi",
            "Analisis Harga",
            "Visualisasi Data",
            "Laporan"
        ]
    )

    st.divider()
    st.caption("Data bersumber dari file Excel BPS yang diunggah.")


data = st.session_state.all_data.copy()
has_data = not data.empty
latest = get_latest(data) if has_data else None


# =========================================================
# BERANDA
# =========================================================
if menu == "Beranda":

    st.markdown("""
    <div class="hero">
        <div style="font-weight:700;color:#E7C9A5;">
            SISTEM INFORMASI HARGA
        </div>
        <h1>SIHARGA</h1>
        <p>
        Pengolahan, pemantauan, dan analisis
        Indeks Harga Konsumen Kota Bengkulu.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if not has_data:
        st.info(
            "Belum ada data. Silakan buka menu "
            "**Upload Data Excel** untuk mengunggah data."
        )

        st.markdown("### Alur penggunaan")

        a, b, c = st.columns(3)

        a.markdown("""
        **1. Unggah Data**

        Pilih file Excel bahan rilis BPS.
        """)

        b.markdown("""
        **2. Proses Otomatis**

        Sistem membaca data IHK, inflasi, deflasi,
        andil, dan komoditas.
        """)

        c.markdown("""
        **3. Lihat Hasil**

        Lihat dashboard, grafik, analisis,
        dan laporan.
        """)

    else:
        st.caption(
            f"Wilayah: {latest['Nama Kota']} | "
            f"Periode terbaru: {period_name(latest)}"
        )

        k1, k2, k3, k4 = st.columns(4)

        k1.metric(
            "IHK Umum",
            fmt_num(latest["IHK"]),
            period_name(latest)
        )

        k2.metric(
            "Inflasi / Deflasi MtM",
            fmt_pct(latest["Inflasi MtM"]),
            status_rate(latest["Inflasi MtM"])
        )

        k3.metric(
            "Inflasi YtD",
            fmt_pct(latest["Inflasi YtD"])
        )

        k4.metric(
            "Inflasi YoY",
            fmt_pct(latest["Inflasi YoY"])
        )

        st.markdown(
            '<div class="section">Analisis otomatis periode terbaru</div>',
            unsafe_allow_html=True
        )

        with st.container(border=True):
            for i, sentence in enumerate(analysis_text(data)):
                st.write(f"{i + 1}. {sentence}")

        st.markdown("### Ringkasan komoditas")

        latest_rows = data[
            data["Periode"] == latest["Periode"]
        ]

        commodities = latest_rows[
            latest_rows["Flag"] == 3
        ].copy()

        if not commodities.empty:
            positive = commodities.sort_values(
                "Andil MtM",
                ascending=False
            ).head(5)

            negative = commodities.sort_values(
                "Andil MtM",
                ascending=True
            ).head(5)

            left, right = st.columns(2)

            with left:
                st.markdown("**Andil inflasi terbesar**")

                st.dataframe(
                    positive[
                        ["Nama Komoditas", "Inflasi MtM", "Andil MtM"]
                    ],
                    hide_index=True,
                    use_container_width=True
                )

            with right:
                st.markdown("**Andil deflasi terbesar**")

                st.dataframe(
                    negative[
                        ["Nama Komoditas", "Inflasi MtM", "Andil MtM"]
                    ],
                    hide_index=True,
                    use_container_width=True
                )


# =========================================================
# UPLOAD DATA EXCEL
# =========================================================
elif menu == "Upload Data Excel":

    st.markdown("""
    <div class="hero">
        <h1>Upload Data Excel</h1>
        <p>
        Unggah file bahan rilis inflasi BPS
        untuk diproses secara otomatis.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Cara mengunggah")

    st.write("1. Pilih file Excel berformat .xlsx atau .xls.")
    st.write("2. Sistem mencari judul kolom secara otomatis.")
    st.write("3. Data akan dibaca dan ditampilkan.")
    st.write("4. Unggah beberapa bulan untuk membangun riwayat data.")

    files = st.file_uploader(
        "Pilih satu atau beberapa file Excel",
        type=["xlsx", "xls"],
        accept_multiple_files=True
    )

    if files:
        for uploaded in files:

            if uploaded.name in st.session_state.loaded_files:
                st.warning(
                    f"{uploaded.name} sudah pernah dimasukkan."
                )
                continue

            try:
                parsed, warnings = parse_workbook(
                    BytesIO(uploaded.getvalue())
                )

                st.session_state.all_data = pd.concat(
                    [
                        st.session_state.all_data,
                        parsed
                    ],
                    ignore_index=True
                )

                st.session_state.loaded_files.append(
                    uploaded.name
                )

                st.success(
                    f"{uploaded.name}: {len(parsed)} baris berhasil dibaca."
                )

                for warning in warnings:
                    st.warning(warning)

            except Exception as exc:
                st.error(
                    f"Gagal membaca {uploaded.name}: {exc}"
                )

    if not st.session_state.all_data.empty:

        combined = st.session_state.all_data.copy()

        combined = combined.drop_duplicates(
            subset=[
                "Periode",
                "Kode Kota",
                "Kode Komoditas"
            ],
            keep="last"
        )

        combined = combined.sort_values(
            ["Periode", "Flag", "Kode Komoditas"]
        )

        st.session_state.all_data = combined

        st.markdown("### Data yang sudah masuk")

        col1, col2 = st.columns(2)

        col1.metric(
            "Jumlah Periode",
            combined["Periode"].nunique()
        )

        col2.metric(
            "Jumlah Baris Data",
            len(combined)
        )

        st.dataframe(
            combined[
                [
                    "Tahun",
                    "Bulan",
                    "Nama Kota",
                    "Kode Komoditas",
                    "Nama Komoditas",
                    "Flag",
                    "IHK",
                    "Inflasi MtM",
                    "Inflasi YtD",
                    "Inflasi YoY"
                ]
            ].tail(30),
            hide_index=True,
            use_container_width=True
        )

        st.markdown("### Unduh dan pengelolaan data")

        c1, c2 = st.columns(2)

        with c1:
            if st.button("Hapus seluruh data unggahan"):

                st.session_state.all_data = pd.DataFrame(
                    columns=REQUIRED + ["Periode", "Periode Label"]
                )

                st.session_state.loaded_files = []

                st.rerun()

        with c2:
            excel_data = dataframe_to_excel(
                combined,
                "Data Gabungan"
            )

            st.download_button(
                "Unduh gabungan data Excel",
                data=excel_data,
                file_name="data_siharga_gabungan.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

    else:
        st.info("Belum ada file yang diunggah.")


# =========================================================
# DATA IHK
# =========================================================
elif menu == "Data IHK":

    st.markdown("""
    <div class="hero">
        <h1>Data IHK</h1>
        <p>
        Data indeks harga konsumen menurut kelompok
        dan komoditas.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if not has_data:
        st.info("Unggah file Excel terlebih dahulu.")

    else:
        periods = sorted(
            data["Periode"].dropna().unique()
        )

        chosen = st.selectbox(
            "Pilih periode",
            periods,
            format_func=lambda x: pd.Timestamp(x).strftime("%B %Y")
        )

        subset = data[
            data["Periode"] == chosen
        ].copy()

        general = subset[subset["Flag"] == 0]
        groups = subset[subset["Flag"] == 1]
        subgroups = subset[subset["Flag"] == 2]
        items = subset[subset["Flag"] == 3]

        st.write(
            f"**{len(groups)} kelompok pengeluaran** • "
            f"**{len(subgroups)} subkelompok** • "
            f"**{len(items)} komoditas**"
        )

        if not general.empty:
            st.markdown("#### IHK Umum")

            st.dataframe(
                general[
                    [
                        "Nama Komoditas",
                        "IHK",
                        "Inflasi MtM",
                        "Inflasi YtD",
                        "Inflasi YoY",
                        "Andil MtM"
                    ]
                ],
                hide_index=True,
                use_container_width=True
            )

        st.markdown("#### Kelompok Pengeluaran")

        st.dataframe(
            groups[
                [
                    "Kode Komoditas",
                    "Nama Komoditas",
                    "IHK",
                    "Inflasi MtM",
                    "Inflasi YtD",
                    "Inflasi YoY",
                    "Andil MtM"
                ]
            ],
            hide_index=True,
            use_container_width=True
        )

        st.markdown("#### Rincian Komoditas")

        search = st.text_input(
            "Cari nama komoditas",
            placeholder="Contoh: beras, cabai, daging ayam"
        )

        if search:
            items = items[
                items["Nama Komoditas"].str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]

        st.dataframe(
            items[
                [
                    "Kode Komoditas",
                    "Nama Komoditas",
                    "IHK",
                    "Inflasi MtM",
                    "Inflasi YtD",
                    "Inflasi YoY",
                    "Andil MtM"
                ]
            ],
            hide_index=True,
            use_container_width=True
        )


# =========================================================
# INFLASI DAN DEFLASI
# =========================================================
elif menu in ["Inflasi", "Deflasi"]:

    is_inflation = menu == "Inflasi"

    st.markdown(
        f"""
        <div class="hero">
            <h1>{menu}</h1>
            <p>
            Perkembangan harga konsumen Kota Bengkulu
            berdasarkan data yang diunggah.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if not has_data:
        st.info("Unggah file Excel terlebih dahulu.")

    else:
        general = get_general(data)

        periods = sorted(
            general["Periode"].dropna().unique()
        )

        chosen = st.selectbox(
            "Pilih periode",
            periods,
            index=len(periods) - 1,
            format_func=lambda x: pd.Timestamp(x).strftime("%B %Y")
        )

        row = general[
            general["Periode"] == chosen
        ].iloc[-1]

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "MtM",
            fmt_pct(row["Inflasi MtM"]),
            status_rate(row["Inflasi MtM"])
        )

        col2.metric(
            "YtD",
            fmt_pct(row["Inflasi YtD"]),
            status_rate(row["Inflasi YtD"])
        )

        col3.metric(
            "YoY",
            fmt_pct(row["Inflasi YoY"]),
            status_rate(row["Inflasi YoY"])
        )

        st.markdown("### Penjelasan")

        for sentence in analysis_text(data, chosen):
            st.write("• " + sentence)

        month_data = data[
            data["Periode"] == chosen
        ]

        items = month_data[
            month_data["Flag"] == 3
        ].copy()

        if not items.empty:

            if is_inflation:
                result = items[
                    items["Andil MtM"] > 0
                ].sort_values(
                    "Andil MtM",
                    ascending=False
                )

                title = "Komoditas dengan Andil Positif"

            else:
                result = items[
                    items["Andil MtM"] < 0
                ].sort_values(
                    "Andil MtM",
                    ascending=True
                )

                title = "Komoditas dengan Andil Negatif"

            st.markdown(f"### {title}")

            if result.empty:
                st.info(
                    "Tidak ada komoditas dengan andil "
                    "sesuai kategori pada periode ini."
                )

            else:
                st.dataframe(
                    result[
                        [
                            "Nama Komoditas",
                            "IHK",
                            "Inflasi MtM",
                            "Andil MtM"
                        ]
                    ],
                    hide_index=True,
                    use_container_width=True
                )


# =========================================================
# ANALISIS HARGA
# =========================================================
elif menu == "Analisis Harga":

    st.markdown("""
    <div class="hero">
        <h1>Analisis Harga</h1>
        <p>
        Identifikasi komoditas dan kelompok yang
        berkontribusi terhadap perubahan harga.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if not has_data:
        st.info("Unggah file Excel terlebih dahulu.")

    else:
        periods = sorted(
            data["Periode"].dropna().unique()
        )

        chosen = st.selectbox(
            "Periode analisis",
            periods,
            index=len(periods) - 1,
            format_func=lambda x: pd.Timestamp(x).strftime("%B %Y")
        )

        subset = data[
            data["Periode"] == chosen
        ]

        groups = subset[
            subset["Flag"] == 1
        ].copy()

        items = subset[
            subset["Flag"] == 3
        ].copy()

        if not groups.empty:

            st.markdown("### Analisis Kelompok Pengeluaran")

            group_sort = groups.sort_values(
                "Andil MtM",
                ascending=False
            )

            st.dataframe(
                group_sort[
                    [
                        "Nama Komoditas",
                        "IHK",
                        "Inflasi MtM",
                        "Andil MtM"
                    ]
                ],
                hide_index=True,
                use_container_width=True
            )

            chart = alt.Chart(group_sort).mark_bar().encode(
                x=alt.X(
                    "Andil MtM:Q",
                    title="Andil MtM"
                ),
                y=alt.Y(
                    "Nama Komoditas:N",
                    sort="-x",
                    title=None
                ),
                color=alt.condition(
                    alt.datum["Andil MtM"] >= 0,
                    alt.value(RED),
                    alt.value(GREEN)
                ),
                tooltip=[
                    "Nama Komoditas",
                    "Inflasi MtM",
                    "Andil MtM"
                ]
            ).properties(height=360)

            st.altair_chart(
                chart,
                use_container_width=True
            )

        if not items.empty:

            st.markdown(
                "### Komoditas dengan Perubahan Andil Terbesar"
            )

            top = pd.concat([
                items.nlargest(10, "Andil MtM"),
                items.nsmallest(10, "Andil MtM")
            ]).drop_duplicates(
                subset=["Kode Komoditas"]
            )

            st.dataframe(
                top[
                    [
                        "Kode Komoditas",
                        "Nama Komoditas",
                        "IHK",
                        "Inflasi MtM",
                        "Andil MtM"
                    ]
                ],
                hide_index=True,
                use_container_width=True
            )

        st.markdown("### Narasi Analisis")

        for sentence in analysis_text(data, chosen):
            st.write("• " + sentence)


# =========================================================
# VISUALISASI DATA
# =========================================================
elif menu == "Visualisasi Data":

    st.markdown("""
    <div class="hero">
        <h1>Visualisasi Data</h1>
        <p>
        Grafik perkembangan IHK dan inflasi
        Kota Bengkulu.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if not has_data:
        st.info("Unggah file Excel terlebih dahulu.")

    else:
        general = get_general(data).sort_values("Periode")

        if general.empty:
            st.warning("Data umum Flag 0 tidak ditemukan.")

        else:
            chart_data = general.copy()

            chart_data["Periode"] = (
                chart_data["Periode"].dt.strftime("%b %Y")
            )

            st.markdown("### Perkembangan IHK")

            chart = alt.Chart(chart_data).mark_line(
                point=True,
                strokeWidth=3
            ).encode(
                x=alt.X(
                    "Periode:N",
                    sort=None,
                    axis=alt.Axis(labelAngle=-35),
                    title=None
                ),
                y=alt.Y(
                    "IHK:Q",
                    title="Indeks",
                    scale=alt.Scale(zero=False)
                ),
                tooltip=["Periode", "IHK"]
            ).properties(height=300)

            st.altair_chart(
                chart,
                use_container_width=True
            )

            st.markdown("### Inflasi MtM, YtD, dan YoY")

            long = chart_data.melt(
                id_vars=["Periode"],
                value_vars=RATE_COLS,
                var_name="Ukuran",
                value_name="Persentase"
            )

            chart2 = alt.Chart(long).mark_line(
                point=True,
                strokeWidth=2.5
            ).encode(
                x=alt.X(
                    "Periode:N",
                    sort=None,
                    axis=alt.Axis(labelAngle=-35),
                    title=None
                ),
                y=alt.Y(
                    "Persentase:Q",
                    title="Persen (%)"
                ),
                color=alt.Color("Ukuran:N"),
                tooltip=[
                    "Periode",
                    "Ukuran",
                    "Persentase"
                ]
            ).properties(height=330)

            zero = alt.Chart(
                pd.DataFrame({"y": [0]})
            ).mark_rule(
                color="#94A3B8",
                strokeDash=[5, 4]
            ).encode(
                y="y:Q"
            )

            st.altair_chart(
                chart2 + zero,
                use_container_width=True
            )


# =========================================================
# LAPORAN
# =========================================================
elif menu == "Laporan":

    st.markdown("""
    <div class="hero">
        <h1>Laporan</h1>
        <p>
        Unduh ringkasan IHK, inflasi, deflasi,
        dan rincian komoditas.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if not has_data:
        st.info("Unggah file Excel terlebih dahulu.")

    else:
        general = get_general(data).sort_values(
            "Periode",
            ascending=False
        )

        report = general[
            [
                "Tahun",
                "Bulan",
                "Nama Kota",
                "IHK",
                "Inflasi MtM",
                "Inflasi YtD",
                "Inflasi YoY",
                "Andil MtM",
                "Andil YtD",
                "Andil YoY"
            ]
        ].copy()

        st.markdown("### Ringkasan Bulanan")

        st.dataframe(
            report,
            hide_index=True,
            use_container_width=True
        )

        report_excel = dataframe_to_excel(
            report,
            "Ringkasan IHK"
        )

        st.download_button(
            "Unduh Ringkasan IHK Excel",
            data=report_excel,
            file_name="laporan_siharga_ihk.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        st.markdown("### Laporan Analisis")

        periods = sorted(
            general["Periode"].dropna().unique()
        )

        chosen = st.selectbox(
            "Periode untuk laporan analisis",
            periods,
            index=len(periods) - 1,
            format_func=lambda x: pd.Timestamp(x).strftime("%B %Y")
        )

        narratives = analysis_text(data, chosen)

        report_text = (
            "LAPORAN ANALISIS SIHARGA - BPS KOTA BENGKULU\n\n"
            + "\n".join(
                f"{i + 1}. {line}"
                for i, line in enumerate(narratives)
            )
        )

        for line in narratives:
            st.write("• " + line)

        st.download_button(
            "Unduh Analisis TXT",
            data=report_text.encode("utf-8"),
            file_name="analisis_siharga.txt",
            mime="text/plain"
        )


# =========================================================
# FOOTER
# =========================================================
st.markdown("""
<div style="
    text-align:center;
    color:#76685B;
    font-size:12px;
    padding:25px 0 10px;
">
    © 2026 SIHARGA · BPS Kota Bengkulu
    · Pengolahan berdasarkan file Excel yang diunggah
</div>
""", unsafe_allow_html=True)
