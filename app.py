import re
from io import BytesIO

import pandas as pd
import streamlit as st
import altair as alt


# =========================================================
# 1. PENGATURAN HALAMAN
# =========================================================
st.set_page_config(
    page_title="SIHARGA | BPS Kota Bengkulu",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# 2. WARNA DAN DESAIN
# =========================================================
BROWN = "#493326"
BROWN_LIGHT = "#795B45"
GREEN = "#6F8061"
RED = "#B86B55"
BG = "#F7F2EA"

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
    margin: 15px 0;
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
# 3. KONFIGURASI KOLOM DATA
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
# 4. FUNGSI PEMBANTU
# =========================================================
def norm_col(value):
    return re.sub(r"\s+", " ", str(value).strip()).lower()


def to_number(value):
    """
    Mengubah angka yang mungkin menggunakan koma atau titik
    menjadi angka numerik.
    """
    if pd.isna(value):
        return float("nan")

    if isinstance(value, (int, float)):
        return float(value)

    text = str(value).strip()

    if text in ["", "-", "—", "nan", "None"]:
        return float("nan")

    text = text.replace("%", "").replace(" ", "")

    # Jika ada titik dan koma, tentukan pemisah desimal
    if "," in text and "." in text:
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "")
            text = text.replace(",", ".")
        else:
            text = text.replace(",", "")

    # Jika hanya koma, anggap koma sebagai desimal
    elif "," in text:
        text = text.replace(",", ".")

    try:
        return float(text)
    except (ValueError, TypeError):
        return float("nan")


def clean_numeric_columns(data):
    data = data.copy()

    for col in NUMERIC:
        if col in data.columns:
            data[col] = data[col].apply(to_number)

    if "Tahun" in data.columns:
        data["Tahun"] = pd.to_numeric(
            data["Tahun"], errors="coerce"
        )

    if "Bulan" in data.columns:
        data["Bulan"] = pd.to_numeric(
            data["Bulan"], errors="coerce"
        )

    if "Flag" in data.columns:
        data["Flag"] = pd.to_numeric(
            data["Flag"], errors="coerce"
        )

    return data


def prepare_data(data):
    """
    Memastikan kolom angka dan tanggal memiliki tipe data
    yang benar sebelum dipakai oleh halaman SIHARGA.
    """
    if data.empty:
        return data.copy()

    data = data.copy()

    data = clean_numeric_columns(data)

    if "Periode" in data.columns:
        data["Periode"] = pd.to_datetime(
            data["Periode"],
            errors="coerce"
        )

    if "Tahun" in data.columns and "Bulan" in data.columns:
        valid = (
            data["Tahun"].notna()
            & data["Bulan"].notna()
            & data["Bulan"].between(1, 12)
        )

        data.loc[valid, "Periode"] = pd.to_datetime(
            dict(
                year=data.loc[valid, "Tahun"].astype(int),
                month=data.loc[valid, "Bulan"].astype(int),
                day=1
            ),
            errors="coerce"
        )

    if "Periode" in data.columns:
        data["Periode"] = pd.to_datetime(
            data["Periode"],
            errors="coerce"
        )

        data["Periode Label"] = data["Periode"].dt.strftime(
            "%B %Y"
        )

    return data


# =========================================================
# 5. MEMBACA FILE EXCEL
# =========================================================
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

        # Mencari baris judul kolom
        for i in range(min(40, len(raw))):
            values = [
                norm_col(x)
                for x in raw.iloc[i].tolist()
            ]

            if (
                "tahun" in values
                and "nama komoditas" in values
                and "flag" in values
            ):
                header_row = i
                break

        if header_row is None:
            errors.append(
                f"Sheet {sheet}: judul kolom tidak ditemukan."
            )
            continue

        data = pd.read_excel(
            book,
            sheet_name=sheet,
            header=header_row
        )

        data.columns = [
            str(c).strip()
            for c in data.columns
        ]

        lookup = {
            norm_col(c): c
            for c in data.columns
        }

        missing = [
            col for col in REQUIRED
            if norm_col(col) not in lookup
        ]

        if missing:
            errors.append(
                f"Sheet {sheet}: kolom tidak ditemukan: "
                + ", ".join(missing)
            )
            continue

        data = data[
            [lookup[norm_col(col)] for col in REQUIRED]
        ].copy()

        data.columns = REQUIRED

        data = data.dropna(
            subset=[
                "Tahun",
                "Bulan",
                "Nama Komoditas"
            ]
        )

        data = clean_numeric_columns(data)

        data["Nama Kota"] = (
            data["Nama Kota"]
            .astype(str)
            .str.strip()
        )

        data["Nama Komoditas"] = (
            data["Nama Komoditas"]
            .astype(str)
            .str.strip()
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

        data = data[
            data["Bulan"].between(1, 12)
        ]

        data["Periode"] = pd.to_datetime(
            dict(
                year=data["Tahun"].astype(int),
                month=data["Bulan"].astype(int),
                day=1
            ),
            errors="coerce"
        )

        data = data.dropna(
            subset=["Periode"]
        )

        data["Periode Label"] = (
            data["Periode"].dt.strftime("%B %Y")
        )

        frames.append(data)

    if not frames:
        raise ValueError(
            "Tidak ditemukan tabel dengan format Excel BPS yang sesuai. "
            + " ".join(errors)
        )

    result = pd.concat(
        frames,
        ignore_index=True
    )

    result = prepare_data(result)

    return result, errors


# =========================================================
# 6. FUNGSI FORMAT ANGKA DAN PERIODE
# =========================================================
def fmt_num(value, digits=2):
    if pd.isna(value):
        return "—"

    value = float(value)

    return (
        f"{value:,.{digits}f}"
        .replace(",", "_")
        .replace(".", ",")
        .replace("_", ".")
    )


def fmt_pct(value):
    if pd.isna(value):
        return "—"

    return fmt_num(value, 2) + "%"


def status_rate(value):
    if pd.isna(value):
        return "Tidak tersedia"

    if value > 0:
        return "Inflasi"

    if value < 0:
        return "Deflasi"

    return "Stabil"


def period_name(row):
    if row is None:
        return "Periode tidak diketahui"

    month = int(row["Bulan"])
    year = int(row["Tahun"])

    if month < 1 or month > 12:
        return "Periode tidak diketahui"

    return f"{MONTHS[month - 1]} {year}"


def get_general(data):
    data = prepare_data(data)

    general = data[
        data["Flag"] == 0
    ].copy()

    if general.empty:
        general = data[
            data["Kode Komoditas"].astype(str) == "0"
        ].copy()

    return general.sort_values(
        "Periode"
    )


def get_latest(data):
    general = get_general(data)

    if general.empty:
        return None

    return general.iloc[-1]


# =========================================================
# 7. ANALISIS OTOMATIS
# =========================================================
def analysis_text(data, selected_period=None):
    general = get_general(data)

    if general.empty:
        return [
            "Data IHK Umum tidak ditemukan. Periksa kembali data Excel."
        ]

    if selected_period is None:
        row = general.iloc[-1]
    else:
        selected_period = pd.to_datetime(
            selected_period,
            errors="coerce"
        )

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

    for col, label, comparison in comparisons:
        value = to_number(row[col])

        if pd.isna(value):
            statements.append(
                f"Data {label} untuk {month} belum tersedia."
            )
        elif value > 0:
            statements.append(
                f"Pada {month}, Kota Bengkulu mengalami inflasi "
                f"{label} sebesar {fmt_pct(value)} dibanding {comparison}."
            )
        elif value < 0:
            statements.append(
                f"Pada {month}, Kota Bengkulu mengalami deflasi "
                f"{label} sebesar {fmt_pct(abs(value))} dibanding {comparison}."
            )
        else:
            statements.append(
                f"Pada {month}, perkembangan harga {label} tercatat stabil."
            )

    return statements


# =========================================================
# 8. FUNGSI EKSPOR EXCEL
# =========================================================
def dataframe_to_excel(data, sheet_name="Data SIHARGA"):
    output = BytesIO()

    export_data = data.copy()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        export_data.to_excel(
            writer,
            index=False,
            sheet_name=sheet_name
        )

        worksheet = writer.sheets[sheet_name]

        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions

        for cells in worksheet.columns:
            max_length = 0
            letter = cells[0].column_letter

            for cell in cells:
                if cell.value is not None:
                    max_length = max(
                        max_length,
                        len(str(cell.value))
                    )

            worksheet.column_dimensions[letter].width = min(
                max(max_length + 2, 12),
                35
            )

    return output.getvalue()


# =========================================================
# 9. SESSION STATE
# =========================================================
if "all_data" not in st.session_state:
    st.session_state.all_data = pd.DataFrame(
        columns=REQUIRED + [
            "Periode",
            "Periode Label"
        ]
    )

if "loaded_files" not in st.session_state:
    st.session_state.loaded_files = []


# =========================================================
# 10. MENU SAMPING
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
    st.caption(
        "Data bersumber dari file Excel BPS yang diunggah."
    )


data = prepare_data(
    st.session_state.all_data.copy()
)

has_data = not data.empty

latest = (
    get_latest(data)
    if has_data
    else None
)


# =========================================================
# 11. BERANDA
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

        st.markdown("### Alur Penggunaan")

        a, b, c = st.columns(3)

        a.markdown(
            "**1. Upload Data**\n\n"
            "Pilih file Excel bahan rilis BPS."
        )

        b.markdown(
            "**2. Proses Otomatis**\n\n"
            "Sistem membaca data IHK, inflasi, deflasi, "
            "andil, dan komoditas."
        )

        c.markdown(
            "**3. Lihat Hasil**\n\n"
            "Lihat dashboard, grafik, analisis, dan laporan."
        )

    else:
        st.caption(
            f"Wilayah: {latest['Nama Kota']} | "
            f"Periode terbaru: {period_name(latest)}"
        )

        k1, k2, k3, k4 = st.columns(4)

        k1.metric(
            "IHK Umum",
            fmt_num(latest["IHK"])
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
            '<div class="section">Analisis Otomatis Periode Terbaru</div>',
            unsafe_allow_html=True
        )

        with st.container(border=True):
            for i, sentence in enumerate(analysis_text(data)):
                st.write(f"{i + 1}. {sentence}")

        st.markdown("### Ringkasan Komoditas")

        latest_rows = data[
            data["Periode"] == latest["Periode"]
        ].copy()

        commodities = latest_rows[
            latest_rows["Flag"] == 3
        ].copy()

        if not commodities.empty:
            commodities["Andil MtM"] = pd.to_numeric(
                commodities["Andil MtM"],
                errors="coerce"
            )

            positive = commodities.nlargest(
                5,
                "Andil MtM"
            )

            negative = commodities.nsmallest(
                5,
                "Andil MtM"
            )

            left, right = st.columns(2)

            with left:
                st.markdown("**Andil Inflasi Terbesar**")

                st.dataframe(
                    positive[
                        [
                            "Nama Komoditas",
                            "Inflasi MtM",
                            "Andil MtM"
                        ]
                    ].rename(
                        columns={"Nama Komoditas": "Komoditas"}
                    ),
                    hide_index=True,
                    use_container_width=True
                )

            with right:
                st.markdown("**Andil Deflasi Terbesar**")

                st.dataframe(
                    negative[
                        [
                            "Nama Komoditas",
                            "Inflasi MtM",
                            "Andil MtM"
                        ]
                    ].rename(
                        columns={"Nama Komoditas": "Komoditas"}
                    ),
                    hide_index=True,
                    use_container_width=True
                )


# =========================================================
# 12. UPLOAD DATA EXCEL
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

    st.markdown("### Cara Mengunggah")

    st.write("1. Pilih file Excel berformat .xlsx atau .xls.")
    st.write("2. Sistem mencari baris judul kolom secara otomatis.")
    st.write("3. Data akan dibaca dan ditampilkan.")
    st.write("4. Unggah file bulan lain untuk menambah riwayat data.")

    files = st.file_uploader(
        "Pilih satu atau beberapa file Excel",
        type=["xlsx", "xls"],
        accept_multiple_files=True
    )

    if files:
        for uploaded in files:

            if uploaded.name in st.session_state.loaded_files:
                st.warning(
                    f"{uploaded.name} sudah pernah diunggah."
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

            except Exception as error:
                st.error(
                    f"Gagal membaca {uploaded.name}: {error}"
                )

    if not st.session_state.all_data.empty:

        combined = prepare_data(
            st.session_state.all_data.copy()
        )

        combined = combined.drop_duplicates(
            subset=[
                "Periode",
                "Kode Kota",
                "Kode Komoditas"
            ],
            keep="last"
        )

        combined = combined.sort_values(
            [
                "Periode",
                "Flag",
                "Kode Komoditas"
            ]
        )

        st.session_state.all_data = combined

        st.markdown("### Data yang Sudah Masuk")

        c1, c2 = st.columns(2)

        c1.metric(
            "Jumlah Periode",
            combined["Periode"].nunique()
        )

        c2.metric(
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

        st.markdown("### Unduh dan Pengelolaan Data")

        c1, c2 = st.columns(2)

        with c1:
            if st.button("Hapus Seluruh Data Unggahan"):
                st.session_state.all_data = pd.DataFrame(
                    columns=REQUIRED + [
                        "Periode",
                        "Periode Label"
                    ]
                )

                st.session_state.loaded_files = []

                st.rerun()

        with c2:
            excel_data = dataframe_to_excel(
                combined,
                "Data Gabungan"
            )

            st.download_button(
                "Unduh Gabungan Data Excel",
                data=excel_data,
                file_name="data_siharga_gabungan.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

    else:
        st.info("Belum ada file yang diunggah.")


# =========================================================
# 13. DATA IHK
# =========================================================
elif menu == "Data IHK":

    st.markdown("""
    <div class="hero">
        <h1>Data IHK</h1>
        <p>
        Data indeks harga konsumen menurut kelompok
        dan rincian komoditas.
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
            "Pilih Periode",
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
            st.markdown("### IHK Umum")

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

        st.markdown("### Kelompok Pengeluaran")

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

        st.markdown("### Rincian Komoditas")

        search = st.text_input(
            "Cari Nama Komoditas",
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
# 14. INFLASI DAN DEFLASI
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

        if general.empty:
            st.warning("Data IHK Umum tidak ditemukan.")

        else:
            periods = sorted(
                general["Periode"].dropna().unique()
            )

            chosen = st.selectbox(
                "Pilih Periode",
                periods,
                index=len(periods) - 1,
                format_func=lambda x: pd.Timestamp(x).strftime("%B %Y")
            )

            row = general[
                general["Periode"] == chosen
            ].iloc[-1]

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Inflasi MtM",
                fmt_pct(row["Inflasi MtM"]),
                status_rate(row["Inflasi MtM"])
            )

            c2.metric(
                "Inflasi YtD",
                fmt_pct(row["Inflasi YtD"]),
                status_rate(row["Inflasi YtD"])
            )

            c3.metric(
                "Inflasi YoY",
                fmt_pct(row["Inflasi YoY"]),
                status_rate(row["Inflasi YoY"])
            )

            st.markdown("### Penjelasan")

            for sentence in analysis_text(data, chosen):
                st.write("• " + sentence)

            month_data = data[
                data["Periode"] == chosen
            ].copy()

            items = month_data[
                month_data["Flag"] == 3
            ].copy()

            items["Andil MtM"] = pd.to_numeric(
                items["Andil MtM"],
                errors="coerce"
            )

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
                        "Tidak ada komoditas pada kategori ini "
                        "untuk periode yang dipilih."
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
# 15. ANALISIS HARGA
# =========================================================
elif menu == "Analisis Harga":

    st.markdown("""
    <div class="hero">
        <h1>Analisis Harga</h1>
        <p>
        Identifikasi kelompok dan komoditas
        yang berkontribusi terhadap perubahan harga.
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
            "Periode Analisis",
            periods,
            index=len(periods) - 1,
            format_func=lambda x: pd.Timestamp(x).strftime("%B %Y")
        )

        subset = data[
            data["Periode"] == chosen
        ].copy()

        # Pastikan kolom numerik sebelum pengurutan
        for col in [
            "IHK",
            "Inflasi MtM",
            "Andil MtM"
        ]:
            subset[col] = pd.to_numeric(
                subset[col],
                errors="coerce"
            )

        groups = subset[
            subset["Flag"] == 1
        ].copy()

        items = subset[
            subset["Flag"] == 3
        ].copy()

        # Analisis kelompok pengeluaran
        st.markdown("### Analisis Kelompok Pengeluaran")

        if groups.empty:
            st.info(
                "Data kelompok pengeluaran tidak ditemukan "
                "untuk periode ini."
            )

        else:
            groups = groups.dropna(
                subset=["Andil MtM"]
            )

            if groups.empty:
                st.info(
                    "Nilai andil kelompok pengeluaran belum tersedia."
                )
            else:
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

                group_sort["Kategori Andil"] = group_sort[
                    "Andil MtM"
                ].apply(
                    lambda x: (
                        "Andil Positif"
                        if x >= 0
                        else "Andil Negatif"
                    )
                )

                group_chart = alt.Chart(
                    group_sort
                ).mark_bar().encode(
                    x=alt.X(
                        "Andil MtM:Q",
                        title="Andil MtM"
                    ),
                    y=alt.Y(
                        "Nama Komoditas:N",
                        sort="-x",
                        title=None
                    ),
                    color=alt.Color(
                        "Kategori Andil:N",
                        scale=alt.Scale(
                            domain=[
                                "Andil Positif",
                                "Andil Negatif"
                            ],
                            range=[RED, GREEN]
                        ),
                        legend=None
                    ),
                    tooltip=[
                        "Nama Komoditas",
                        "Inflasi MtM",
                        "Andil MtM"
                    ]
                ).properties(height=360)

                st.altair_chart(
                    group_chart,
                    use_container_width=True
                )

        # Analisis komoditas
        st.markdown(
            "### Komoditas dengan Perubahan Andil Terbesar"
        )

        if items.empty:
            st.info(
                "Data komoditas tidak ditemukan untuk periode ini."
            )

        else:
            items["Andil MtM"] = pd.to_numeric(
                items["Andil MtM"],
                errors="coerce"
            )

            items["Inflasi MtM"] = pd.to_numeric(
                items["Inflasi MtM"],
                errors="coerce"
            )

            items["IHK"] = pd.to_numeric(
                items["IHK"],
                errors="coerce"
            )

            items = items.dropna(
                subset=["Andil MtM"]
            )

            if items.empty:
                st.info(
                    "Nilai Andil MtM pada data komoditas "
                    "belum tersedia atau belum terbaca sebagai angka."
                )

            else:
                positive = items.nlargest(
                    10,
                    "Andil MtM"
                )

                negative = items.nsmallest(
                    10,
                    "Andil MtM"
                )

                top = pd.concat(
                    [positive, negative],
                    ignore_index=True
                )

                top = top.drop_duplicates(
                    subset=["Kode Komoditas"]
                )

                top = top.sort_values(
                    "Andil MtM",
                    ascending=False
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

                # Narasi komoditas positif dan negatif
                positive_rows = items[
                    items["Andil MtM"] > 0
                ].sort_values(
                    "Andil MtM",
                    ascending=False
                )

                negative_rows = items[
                    items["Andil MtM"] < 0
                ].sort_values(
                    "Andil MtM",
                    ascending=True
                )

                st.markdown("### Hasil Analisis Komoditas")

                if not positive_rows.empty:
                    p = positive_rows.iloc[0]

                    st.write(
                        f"Komoditas dengan andil positif terbesar "
                        f"adalah **{p['Nama Komoditas']}**, "
                        f"dengan andil sebesar "
                        f"**{fmt_num(p['Andil MtM'], 4)}** "
                        f"dan inflasi komoditas sebesar "
                        f"**{fmt_pct(p['Inflasi MtM'])}**."
                    )

                if not negative_rows.empty:
                    n = negative_rows.iloc[0]

                    st.write(
                        f"Komoditas dengan andil negatif terbesar "
                        f"adalah **{n['Nama Komoditas']}**, "
                        f"dengan andil sebesar "
                        f"**{fmt_num(n['Andil MtM'], 4)}** "
                        f"dan perubahan harga sebesar "
                        f"**{fmt_pct(n['Inflasi MtM'])}**."
                    )

                if positive_rows.empty and negative_rows.empty:
                    st.info(
                        "Tidak ditemukan andil positif atau negatif "
                        "pada komoditas periode ini."
                    )

        st.markdown("### Narasi Analisis Umum")

        for sentence in analysis_text(data, chosen):
            st.write("• " + sentence)


# =========================================================
# 16. VISUALISASI DATA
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
        general = get_general(data).copy()

        # Perbaikan tipe data tanggal
        general["Periode"] = pd.to_datetime(
            general["Periode"],
            errors="coerce"
        )

        # Perbaikan tipe data angka
        for col in [
            "IHK",
            "Inflasi MtM",
            "Inflasi YtD",
            "Inflasi YoY"
        ]:
            general[col] = pd.to_numeric(
                general[col],
                errors="coerce"
            )

        general = general.dropna(
            subset=["Periode"]
        )

        general = general.sort_values(
            "Periode"
        )

        if general.empty:
            st.warning(
                "Data IHK Umum tidak tersedia untuk divisualisasikan."
            )

        else:
            chart_data = general.copy()

            # Format tanggal setelah dipastikan datetime
            chart_data["Periode Label"] = (
                chart_data["Periode"].dt.strftime("%b %Y")
            )

            st.markdown("### Perkembangan IHK")

            ihk_data = chart_data.dropna(
                subset=["IHK"]
            )

            if not ihk_data.empty:
                chart_ihk = alt.Chart(
                    ihk_data
                ).mark_line(
                    point=True,
                    strokeWidth=3
                ).encode(
                    x=alt.X(
                        "Periode Label:N",
                        sort=None,
                        axis=alt.Axis(labelAngle=-35),
                        title=None
                    ),
                    y=alt.Y(
                        "IHK:Q",
                        title="Indeks",
                        scale=alt.Scale(zero=False)
                    ),
                    tooltip=[
                        "Periode Label",
                        "IHK"
                    ]
                ).properties(height=300)

                st.altair_chart(
                    chart_ihk,
                    use_container_width=True
                )
            else:
                st.info("Nilai IHK belum tersedia.")

            st.markdown(
                "### Perkembangan Inflasi MtM, YtD, dan YoY"
            )

            long_data = chart_data.melt(
                id_vars=["Periode Label"],
                value_vars=RATE_COLS,
                var_name="Ukuran",
                value_name="Persentase"
            )

            long_data["Persentase"] = pd.to_numeric(
                long_data["Persentase"],
                errors="coerce"
            )

            long_data = long_data.dropna(
                subset=["Persentase"]
            )

            if not long_data.empty:
                chart_inflasi = alt.Chart(
                    long_data
                ).mark_line(
                    point=True,
                    strokeWidth=2.5
                ).encode(
                    x=alt.X(
                        "Periode Label:N",
                        sort=None,
                        axis=alt.Axis(labelAngle=-35),
                        title=None
                    ),
                    y=alt.Y(
                        "Persentase:Q",
                        title="Persentase (%)"
                    ),
                    color=alt.Color(
                        "Ukuran:N",
                        title="Jenis Inflasi"
                    ),
                    tooltip=[
                        "Periode Label",
                        "Ukuran",
                        "Persentase"
                    ]
                ).properties(height=330)

                st.altair_chart(
                    chart_inflasi,
                    use_container_width=True
                )
            else:
                st.info(
                    "Data inflasi belum tersedia untuk dibuat grafik."
                )


# =========================================================
# 17. LAPORAN
# =========================================================
elif menu == "Laporan":

    st.markdown("""
    <div class="hero">
        <h1>Laporan</h1>
        <p>
        Ringkasan IHK, inflasi, deflasi,
        dan hasil analisis komoditas.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if not has_data:
        st.info("Unggah file Excel terlebih dahulu.")

    else:
        general = get_general(data).copy()

        if general.empty:
            st.warning(
                "Data IHK Umum tidak ditemukan. "
                "Silakan periksa data yang diunggah."
            )

        else:
            general = general.sort_values(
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
                "Pilih Periode Laporan",
                periods,
                index=len(periods) - 1,
                format_func=lambda x: pd.Timestamp(x).strftime("%B %Y")
            )

            narratives = analysis_text(
                data,
                chosen
            )

            for sentence in narratives:
                st.write("• " + sentence)

            # Rincian komoditas untuk laporan
            selected_items = data[
                (data["Periode"] == chosen)
                & (data["Flag"] == 3)
            ].copy()

            selected_items["Andil MtM"] = pd.to_numeric(
                selected_items["Andil MtM"],
                errors="coerce"
            )

            if not selected_items.empty:
                st.markdown(
                    "### Komoditas dengan Andil Terbesar"
                )

                selected_items = selected_items.dropna(
                    subset=["Andil MtM"]
                )

                if not selected_items.empty:
                    top_items = pd.concat(
                        [
                            selected_items.nlargest(
                                10,
                                "Andil MtM"
                            ),
                            selected_items.nsmallest(
                                10,
                                "Andil MtM"
                            )
                        ],
                        ignore_index=True
                    ).drop_duplicates(
                        subset=["Kode Komoditas"]
                    )

                    st.dataframe(
                        top_items[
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

                    commodity_excel = dataframe_to_excel(
                        top_items,
                        "Komoditas"
                    )

                    st.download_button(
                        "Unduh Rincian Komoditas Excel",
                        data=commodity_excel,
                        file_name="rincian_komoditas_siharga.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )

            report_text = (
                "LAPORAN ANALISIS SIHARGA - BPS KOTA BENGKULU\n\n"
                + "\n".join(
                    f"{i + 1}. {line}"
                    for i, line in enumerate(narratives)
                )
            )

            st.download_button(
                "Unduh Narasi Analisis TXT",
                data=report_text.encode("utf-8"),
                file_name="analisis_siharga.txt",
                mime="text/plain"
            )


# =========================================================
# 18. FOOTER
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
