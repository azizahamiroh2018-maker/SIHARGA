import re
from io import BytesIO

import pandas as pd
import streamlit as st
import altair as alt


# =========================================================
# 1. PENGATURAN APLIKASI
# =========================================================
st.set_page_config(
    page_title="SIHARGA | BPS Kota Bengkulu",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

NAVY = "#102746"
NAVY2 = "#173B63"
BLUE = "#2878B8"
LIGHT_BLUE = "#DCEBFA"
BG = "#F3F6FA"
WHITE = "#FFFFFF"
TEXT = "#23364D"
GREY = "#718096"
GREEN = "#25845C"
RED = "#C65353"
BORDER = "#DFE7F0"

MONTHS = [
    "Januari", "Februari", "Maret", "April",
    "Mei", "Juni", "Juli", "Agustus",
    "September", "Oktober", "November", "Desember"
]

REQUIRED = [
    "Tahun", "Bulan", "Kode Kota", "Nama Kota",
    "Kode Komoditas", "Nama Komoditas", "Flag",
    "NK", "IHK", "Inflasi MtM", "Inflasi YtD",
    "Inflasi YoY", "Andil MtM", "Andil YtD", "Andil YoY"
]

NUMERIC = [
    "Tahun", "Bulan", "Flag", "NK", "IHK",
    "Inflasi MtM", "Inflasi YtD", "Inflasi YoY",
    "Andil MtM", "Andil YtD", "Andil YoY"
]

RATE_COLS = [
    "Inflasi MtM", "Inflasi YtD", "Inflasi YoY"
]


# =========================================================
# 2. DESAIN NAVY PROFESSIONAL
# =========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

.stApp {
    background: #F3F6FA;
    color: #23364D;
}

.block-container {
    padding-top: 1.5rem;
    max-width: 1500px;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #102746 0%, #173B63 100%);
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 7px 2px;
}

[data-testid="stSidebar"] hr {
    border-color: #49617D;
}

.hero {
    background: linear-gradient(115deg, #102746 0%, #1D4E7A 100%);
    padding: 32px;
    border-radius: 18px;
    color: #FFFFFF;
    margin-bottom: 24px;
    box-shadow: 0 8px 25px #10274620;
}

.hero h1 {
    color: #FFFFFF;
    font-size: 38px;
    font-weight: 800;
    margin: 0;
}

.hero p {
    color: #DCEBFA;
    margin-top: 9px;
    margin-bottom: 0;
}

.hero-label {
    color: #A9D3FA;
    font-weight: 700;
    letter-spacing: 2px;
    font-size: 12px;
    margin-bottom: 8px;
}

.section-title {
    font-size: 20px;
    font-weight: 800;
    color: #102746;
    margin: 20px 0 12px 0;
}

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #DFE7F0;
    padding: 16px;
    border-radius: 14px;
    box-shadow: 0 4px 14px #10274608;
}

div[data-testid="stMetric"] label {
    color: #718096;
    font-weight: 600;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #102746;
    font-weight: 800;
}

.stButton button,
.stDownloadButton button {
    border-radius: 9px;
    font-weight: 700;
    border: 1px solid #173B63;
    color: #FFFFFF;
    background: #173B63;
    min-height: 42px;
}

.stButton button:hover,
.stDownloadButton button:hover {
    border-color: #2878B8;
    background: #2878B8;
    color: #FFFFFF;
}

[data-testid="stFileUploader"] {
    background: #FFFFFF;
    border: 1px dashed #9CB7D3;
    border-radius: 14px;
    padding: 14px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #DFE7F0;
    border-radius: 12px;
}

input, textarea {
    border-radius: 8px !important;
}

div[data-baseweb="select"] {
    border-radius: 8px;
}

.info-panel {
    background: #FFFFFF;
    border: 1px solid #DFE7F0;
    border-left: 4px solid #2878B8;
    padding: 18px;
    border-radius: 12px;
    margin-bottom: 15px;
}

.footer {
    text-align: center;
    color: #718096;
    font-size: 12px;
    padding: 30px 0 10px;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. FUNGSI PENGOLAHAN DATA
# =========================================================
def norm_col(value):
    return re.sub(r"\s+", " ", str(value).strip()).lower()


def to_number(value):
    if pd.isna(value):
        return float("nan")

    if isinstance(value, (int, float)):
        return float(value)

    text = str(value).strip()

    if text in ["", "-", "—", "nan", "None"]:
        return float("nan")

    text = text.replace("%", "").replace(" ", "")

    if "," in text and "." in text:
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "")
            text = text.replace(",", ".")
        else:
            text = text.replace(",", "")

    elif "," in text:
        text = text.replace(",", ".")

    try:
        return float(text)
    except (ValueError, TypeError):
        return float("nan")


def clean_numeric(data):
    data = data.copy()

    for col in NUMERIC:
        if col in data.columns:
            data[col] = data[col].apply(to_number)

    return data


def prepare_data(data):
    data = data.copy()

    if data.empty:
        return data

    data = clean_numeric(data)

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

        data["Periode Label"] = (
            data["Periode"].dt.strftime("%B %Y")
        )

    return data


# =========================================================
# 4. MEMBACA EXCEL BPS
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
                f"Sheet {sheet}: header tidak ditemukan."
            )
            continue

        df = pd.read_excel(
            book,
            sheet_name=sheet,
            header=header_row
        )

        df.columns = [
            str(c).strip()
            for c in df.columns
        ]

        lookup = {
            norm_col(c): c
            for c in df.columns
        }

        missing = [
            c for c in REQUIRED
            if norm_col(c) not in lookup
        ]

        if missing:
            errors.append(
                f"Sheet {sheet}: kolom tidak ditemukan: "
                + ", ".join(missing)
            )
            continue

        df = df[
            [lookup[norm_col(c)] for c in REQUIRED]
        ].copy()

        df.columns = REQUIRED

        df = df.dropna(
            subset=[
                "Tahun",
                "Bulan",
                "Nama Komoditas"
            ]
        )

        df = clean_numeric(df)

        df = df.dropna(
            subset=["Tahun", "Bulan"]
        )

        df = df[
            df["Bulan"].between(1, 12)
        ]

        df["Nama Kota"] = (
            df["Nama Kota"]
            .astype(str)
            .str.strip()
        )

        df["Nama Komoditas"] = (
            df["Nama Komoditas"]
            .astype(str)
            .str.strip()
        )

        df["Kode Komoditas"] = (
            df["Kode Komoditas"]
            .astype(str)
            .str.replace(r"\.0$", "", regex=True)
            .str.strip()
        )

        df["Periode"] = pd.to_datetime(
            dict(
                year=df["Tahun"].astype(int),
                month=df["Bulan"].astype(int),
                day=1
            ),
            errors="coerce"
        )

        df = df.dropna(
            subset=["Periode"]
        )

        df["Periode Label"] = (
            df["Periode"].dt.strftime("%B %Y")
        )

        frames.append(df)

    if not frames:
        raise ValueError(
            "Tidak ditemukan tabel Excel BPS yang sesuai. "
            + " ".join(errors)
        )

    return pd.concat(
        frames,
        ignore_index=True
    ), errors


# =========================================================
# 5. FUNGSI FORMAT
# =========================================================
def fmt_num(value, digits=2):
    if pd.isna(value):
        return "—"

    return (
        f"{float(value):,.{digits}f}"
        .replace(",", "_")
        .replace(".", ",")
        .replace("_", ".")
    )


def fmt_pct(value):
    if pd.isna(value):
        return "—"

    return fmt_num(value) + "%"


def period_name(row):
    if row is None or pd.isna(row["Periode"]):
        return "Periode tidak diketahui"

    month = int(row["Bulan"])
    year = int(row["Tahun"])

    if not 1 <= month <= 12:
        return "Periode tidak diketahui"

    return f"{MONTHS[month - 1]} {year}"


def get_general(data):
    general = data[
        data["Flag"] == 0
    ].copy()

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


def analysis_text(data, chosen=None):
    general = get_general(data)

    if general.empty:
        return [
            "Data IHK Umum tidak ditemukan."
        ]

    if chosen is None:
        row = general.iloc[-1]
    else:
        found = general[
            general["Periode"] == pd.to_datetime(chosen)
        ]

        if found.empty:
            return [
                "Data umum pada periode tersebut tidak tersedia."
            ]

        row = found.iloc[-1]

    month = period_name(row)
    result = []

    for col, label in [
        ("Inflasi MtM", "bulanan"),
        ("Inflasi YtD", "tahun kalender"),
        ("Inflasi YoY", "tahunan")
    ]:
        value = to_number(row[col])

        if pd.isna(value):
            result.append(
                f"Data inflasi {label} {month} belum tersedia."
            )
        elif value > 0:
            result.append(
                f"Pada {month}, terjadi inflasi {label} "
                f"sebesar {fmt_pct(value)}."
            )
        elif value < 0:
            result.append(
                f"Pada {month}, terjadi deflasi {label} "
                f"sebesar {fmt_pct(abs(value))}."
            )
        else:
            result.append(
                f"Pada {month}, perubahan harga {label} stabil."
            )

    return result


# =========================================================
# 6. EKSPOR EXCEL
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

        ws = writer.sheets[sheet_name]

        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions

        for cells in ws.columns:
            letter = cells[0].column_letter

            max_length = max(
                [
                    len(str(c.value))
                    for c in cells
                    if c.value is not None
                ] + [12]
            )

            ws.column_dimensions[letter].width = min(
                max_length + 2,
                35
            )

    return output.getvalue()


# =========================================================
# 7. SESSION STATE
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
# 8. NAVIGASI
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
            "Pencarian Data",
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
        "Sumber data: Excel BPS yang diunggah."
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
# 9. BERANDA
# =========================================================
if menu == "Beranda":

    st.markdown("""
    <div class="hero">
        <div class="hero-label">
            SISTEM INFORMASI HARGA
        </div>
        <h1>SIHARGA</h1>
        <p>
        Dashboard informasi Indeks Harga Konsumen,
        inflasi, dan perkembangan harga Kota Bengkulu.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if not has_data:

        st.info(
            "Belum ada data. Silakan unggah file Excel "
            "melalui menu Upload Data Excel."
        )

        c1, c2, c3 = st.columns(3)

        c1.markdown(
            "### 📂 Upload Data\n"
            "Unggah file Excel BPS."
        )

        c2.markdown(
            "### 🔎 Cari Data\n"
            "Cari komoditas dan indikator harga."
        )

        c3.markdown(
            "### 📊 Analisis\n"
            "Lihat grafik dan laporan."
        )

    else:

        st.caption(
            f"Wilayah: {latest['Nama Kota']} | "
            f"Periode terbaru: {period_name(latest)}"
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "IHK Umum",
            fmt_num(latest["IHK"])
        )

        c2.metric(
            "Inflasi MtM",
            fmt_pct(latest["Inflasi MtM"])
        )

        c3.metric(
            "Inflasi YtD",
            fmt_pct(latest["Inflasi YtD"])
        )

        c4.metric(
            "Inflasi YoY",
            fmt_pct(latest["Inflasi YoY"])
        )

        st.markdown(
            '<div class="section-title">Analisis Periode Terbaru</div>',
            unsafe_allow_html=True
        )

        with st.container(border=True):
            for sentence in analysis_text(data):
                st.write("• " + sentence)

        st.markdown(
            '<div class="section-title">Komoditas dengan Andil Terbesar</div>',
            unsafe_allow_html=True
        )

        latest_rows = data[
            data["Periode"] == latest["Periode"]
        ].copy()

        items = latest_rows[
            latest_rows["Flag"] == 3
        ].copy()

        if not items.empty:

            items["Andil MtM"] = pd.to_numeric(
                items["Andil MtM"],
                errors="coerce"
            )

            items = items.dropna(
                subset=["Andil MtM"]
            )

            left, right = st.columns(2)

            positive = items[
                items["Andil MtM"] > 0
            ].nlargest(5, "Andil MtM")

            negative = items[
                items["Andil MtM"] < 0
            ].nsmallest(5, "Andil MtM")

            with left:
                st.markdown("**Pendorong inflasi**")
                st.dataframe(
                    positive[
                        [
                            "Nama Komoditas",
                            "Inflasi MtM",
                            "Andil MtM"
                        ]
                    ],
                    hide_index=True,
                    use_container_width=True
                )

            with right:
                st.markdown("**Pendorong deflasi**")
                st.dataframe(
                    negative[
                        [
                            "Nama Komoditas",
                            "Inflasi MtM",
                            "Andil MtM"
                        ]
                    ],
                    hide_index=True,
                    use_container_width=True
                )


# =========================================================
# 10. UPLOAD DATA EXCEL
# =========================================================
elif menu == "Upload Data Excel":

    st.markdown("""
    <div class="hero">
        <h1>Upload Data Excel</h1>
        <p>
        Unggah data bahan rilis BPS untuk diproses
        menjadi informasi SIHARGA.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Pilih file Excel")

    files = st.file_uploader(
        "Unggah file Excel (.xlsx atau .xls)",
        type=["xlsx", "xls"],
        accept_multiple_files=True
    )

    if files:

        for uploaded in files:

            if uploaded.name in st.session_state.loaded_files:
                st.warning(
                    f"{uploaded.name} sudah diunggah."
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
                    f"Gagal membaca file: {error}"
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
            ["Periode", "Flag", "Kode Komoditas"]
        )

        st.session_state.all_data = combined

        st.markdown("### Data yang sudah masuk")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Jumlah Periode",
            combined["Periode"].nunique()
        )

        c2.metric(
            "Jumlah Baris",
            len(combined)
        )

        c3.metric(
            "Jumlah Komoditas",
            combined["Nama Komoditas"].nunique()
        )

        st.dataframe(
            combined.tail(30),
            hide_index=True,
            use_container_width=True
        )

        left, right = st.columns(2)

        with left:

            if st.button("Hapus Seluruh Data Unggahan"):

                st.session_state.all_data = pd.DataFrame(
                    columns=REQUIRED + [
                        "Periode",
                        "Periode Label"
                    ]
                )

                st.session_state.loaded_files = []

                st.rerun()

        with right:

            st.download_button(
                "Unduh Gabungan Excel",
                data=dataframe_to_excel(
                    combined,
                    "Data Gabungan"
                ),
                file_name="data_siharga_gabungan.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )


# =========================================================
# 11. PENCARIAN SELURUH DATA
# =========================================================
elif menu == "Pencarian Data":

    st.markdown("""
    <div class="hero">
        <h1>Pencarian Data SIHARGA</h1>
        <p>
        Temukan informasi komoditas, kelompok pengeluaran,
        kode, periode, IHK, inflasi, dan andil.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if not has_data:

        st.info(
            "Silakan unggah data Excel terlebih dahulu."
        )

    else:

        st.markdown("### Cari informasi")

        query = st.text_input(
            "Ketik kata kunci pencarian",
            placeholder="Contoh: beras, cabai, makanan, kode, atau periode..."
        )

        col1, col2 = st.columns(2)

        with col1:
            period_options = ["Semua Periode"] + [
                pd.Timestamp(x).strftime("%B %Y")
                for x in sorted(data["Periode"].dropna().unique())
            ]

            chosen_period = st.selectbox(
                "Filter Periode",
                period_options
            )

        with col2:
            category_options = [
                "Semua Jenis Data",
                "IHK Umum",
                "Kelompok Pengeluaran",
                "Subkelompok",
                "Rincian Komoditas"
            ]

            chosen_category = st.selectbox(
                "Jenis Data",
                category_options
            )

        result = data.copy()

        # Filter periode
        if chosen_period != "Semua Periode":

            result = result[
                result["Periode"].dt.strftime("%B %Y")
                == chosen_period
            ]

        # Filter jenis data
        flag_map = {
            "IHK Umum": 0,
            "Kelompok Pengeluaran": 1,
            "Subkelompok": 2,
            "Rincian Komoditas": 3
        }

        if chosen_category in flag_map:

            result = result[
                result["Flag"] == flag_map[chosen_category]
            ]

        # Cari kata kunci pada semua kolom penting
        if query.strip():

            search_columns = [
                "Nama Komoditas",
                "Kode Komoditas",
                "Nama Kota",
                "Kode Kota",
                "Periode Label"
            ]

            mask = pd.Series(
                False,
                index=result.index
            )

            for col in search_columns:

                if col in result.columns:

                    mask = mask | result[col].astype(
                        str
                    ).str.contains(
                        query.strip(),
                        case=False,
                        na=False,
                        regex=False
                    )

            result = result[mask]

        st.markdown("### Hasil pencarian")

        st.write(
            f"Ditemukan **{len(result)} baris data**."
        )

        if result.empty:

            st.warning(
                "Data yang dicari tidak ditemukan. "
                "Coba kata kunci lain."
            )

        else:

            display_cols = [
                "Periode Label",
                "Kode Komoditas",
                "Nama Komoditas",
                "Flag",
                "IHK",
                "Inflasi MtM",
                "Inflasi YtD",
                "Inflasi YoY",
                "Andil MtM"
            ]

            st.dataframe(
                result[display_cols],
                hide_index=True,
                use_container_width=True
            )

            st.download_button(
                "Unduh Hasil Pencarian Excel",
                data=dataframe_to_excel(
                    result,
                    "Hasil Pencarian"
                ),
                file_name="hasil_pencarian_siharga.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )


# =========================================================
# 12. DATA IHK
# =========================================================
elif menu == "Data IHK":

    st.markdown("""
    <div class="hero">
        <h1>Data IHK</h1>
        <p>
        Informasi IHK umum, kelompok pengeluaran,
        subkelompok, dan rincian komoditas.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if not has_data:

        st.info("Unggah Excel terlebih dahulu.")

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

        st.markdown("### Subkelompok")

        st.dataframe(
            subgroups[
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

        st.markdown("### Rincian Komoditas")

        search = st.text_input(
            "Cari komoditas",
            placeholder="Contoh: beras atau minyak goreng"
        )

        if search:

            items = items[
                items["Nama Komoditas"].str.contains(
                    search,
                    case=False,
                    na=False,
                    regex=False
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
# 13. INFLASI DAN DEFLASI
# =========================================================
elif menu in ["Inflasi", "Deflasi"]:

    is_inflation = menu == "Inflasi"

    st.markdown(
        f"""
        <div class="hero">
            <h1>{menu}</h1>
            <p>Perkembangan harga konsumen Kota Bengkulu.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if not has_data:

        st.info("Unggah Excel terlebih dahulu.")

    else:

        general = get_general(data)

        if general.empty:

            st.warning("Data IHK Umum tidak ditemukan.")

        else:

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

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Inflasi MtM",
                fmt_pct(row["Inflasi MtM"])
            )

            c2.metric(
                "Inflasi YtD",
                fmt_pct(row["Inflasi YtD"])
            )

            c3.metric(
                "Inflasi YoY",
                fmt_pct(row["Inflasi YoY"])
            )

            st.markdown("### Penjelasan")

            for sentence in analysis_text(data, chosen):
                st.write("• " + sentence)

            items = data[
                (data["Periode"] == chosen)
                & (data["Flag"] == 3)
            ].copy()

            items["Andil MtM"] = pd.to_numeric(
                items["Andil MtM"],
                errors="coerce"
            )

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
                    "Tidak ada komoditas pada kategori ini."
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
# 14. ANALISIS HARGA
# =========================================================
elif menu == "Analisis Harga":

    st.markdown("""
    <div class="hero">
        <h1>Analisis Harga</h1>
        <p>
        Analisis kelompok pengeluaran dan komoditas
        berdasarkan perubahan andil.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if not has_data:

        st.info("Unggah Excel terlebih dahulu.")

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
        ].copy()

        groups = subset[
            subset["Flag"] == 1
        ].copy()

        items = subset[
            subset["Flag"] == 3
        ].copy()

        for col in [
            "IHK",
            "Inflasi MtM",
            "Andil MtM"
        ]:

            groups[col] = pd.to_numeric(
                groups[col],
                errors="coerce"
            )

            items[col] = pd.to_numeric(
                items[col],
                errors="coerce"
            )

        st.markdown("### Analisis Kelompok Pengeluaran")

        groups = groups.dropna(
            subset=["Andil MtM"]
        )

        if groups.empty:

            st.info("Data andil kelompok belum tersedia.")

        else:

            groups = groups.sort_values(
                "Andil MtM",
                ascending=False
            )

            st.dataframe(
                groups[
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

            group_chart = alt.Chart(
                groups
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
                color=alt.condition(
                    alt.datum["Andil MtM"] >= 0,
                    alt.value(BLUE),
                    alt.value(RED)
                ),
                tooltip=[
                    "Nama Komoditas",
                    "Inflasi MtM",
                    "Andil MtM"
                ]
            ).properties(height=350)

            st.altair_chart(
                group_chart,
                use_container_width=True
            )

        st.markdown(
            "### Komoditas dengan Perubahan Andil Terbesar"
        )

        items = items.dropna(
            subset=["Andil MtM"]
        )

        if items.empty:

            st.info(
                "Nilai andil komoditas belum tersedia."
            )

        else:

            positive = items[
                items["Andil MtM"] > 0
            ].nlargest(
                10,
                "Andil MtM"
            )

            negative = items[
                items["Andil MtM"] < 0
            ].nsmallest(
                10,
                "Andil MtM"
            )

            top = pd.concat(
                [positive, negative],
                ignore_index=True
            ).drop_duplicates(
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

            st.markdown("### Hasil Analisis")

            if not positive.empty:

                p = positive.iloc[0]

                st.write(
                    f"Komoditas dengan andil positif terbesar "
                    f"adalah **{p['Nama Komoditas']}**, "
                    f"dengan andil sebesar "
                    f"**{fmt_num(p['Andil MtM'], 4)}**."
                )

            if not negative.empty:

                n = negative.iloc[0]

                st.write(
                    f"Komoditas dengan andil negatif terbesar "
                    f"adalah **{n['Nama Komoditas']}**, "
                    f"dengan andil sebesar "
                    f"**{fmt_num(n['Andil MtM'], 4)}**."
                )

            if positive.empty and negative.empty:

                st.info(
                    "Tidak ditemukan andil positif atau negatif."
                )

        st.markdown("### Analisis Inflasi Umum")

        for sentence in analysis_text(data, chosen):
            st.write("• " + sentence)


# =========================================================
# 15. VISUALISASI DATA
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

        st.info("Unggah Excel terlebih dahulu.")

    else:

        general = get_general(data).copy()

        general["Periode"] = pd.to_datetime(
            general["Periode"],
            errors="coerce"
        )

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
        ).sort_values("Periode")

        if general.empty:

            st.warning(
                "Data IHK Umum tidak tersedia."
            )

        else:

            chart_data = general.copy()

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
                    strokeWidth=3,
                    color=BLUE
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
                ).properties(height=320)

                st.altair_chart(
                    chart_ihk,
                    use_container_width=True
                )

            else:

                st.info("Data IHK tidak tersedia.")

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
                        title="Indikator"
                    ),
                    tooltip=[
                        "Periode Label",
                        "Ukuran",
                        "Persentase"
                    ]
                ).properties(height=340)

                st.altair_chart(
                    chart_inflasi,
                    use_container_width=True
                )

            else:

                st.info("Data inflasi belum tersedia.")


# =========================================================
# 16. LAPORAN
# =========================================================
elif menu == "Laporan":

    st.markdown("""
    <div class="hero">
        <h1>Laporan SIHARGA</h1>
        <p>
        Ringkasan IHK, inflasi, deflasi,
        dan hasil analisis komoditas.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if not has_data:

        st.info("Unggah Excel terlebih dahulu.")

    else:

        general = get_general(data).copy()

        if general.empty:

            st.warning("Data IHK Umum tidak ditemukan.")

        else:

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
            ].sort_values(
                ["Tahun", "Bulan"],
                ascending=False
            )

            st.markdown("### Ringkasan Bulanan")

            st.dataframe(
                report,
                hide_index=True,
                use_container_width=True
            )

            st.download_button(
                "Unduh Ringkasan IHK Excel",
                data=dataframe_to_excel(
                    report,
                    "Ringkasan IHK"
                ),
                file_name="laporan_siharga_ihk.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

            periods = sorted(
                general["Periode"].dropna().unique()
            )

            chosen = st.selectbox(
                "Pilih periode laporan",
                periods,
                index=len(periods) - 1,
                format_func=lambda x: pd.Timestamp(x).strftime("%B %Y")
            )

            st.markdown("### Narasi Analisis")

            narratives = analysis_text(
                data,
                chosen
            )

            for sentence in narratives:
                st.write("• " + sentence)

            selected_items = data[
                (data["Periode"] == chosen)
                & (data["Flag"] == 3)
            ].copy()

            selected_items["Andil MtM"] = pd.to_numeric(
                selected_items["Andil MtM"],
                errors="coerce"
            )

            selected_items = selected_items.dropna(
                subset=["Andil MtM"]
            )

            if not selected_items.empty:

                top = pd.concat(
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

                st.markdown(
                    "### Komoditas dengan Andil Terbesar"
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

                st.download_button(
                    "Unduh Rincian Komoditas Excel",
                    data=dataframe_to_excel(
                        top,
                        "Rincian Komoditas"
                    ),
                    file_name="rincian_komoditas_siharga.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

            report_text = (
                "LAPORAN ANALISIS SIHARGA\n"
                "BPS KOTA BENGKULU\n\n"
                + "\n".join(
                    f"{i+1}. {x}"
                    for i, x in enumerate(narratives)
                )
            )

            st.download_button(
                "Unduh Narasi Laporan TXT",
                data=report_text.encode("utf-8"),
                file_name="analisis_siharga.txt",
                mime="text/plain"
            )


# =========================================================
# 17. FOOTER
# =========================================================
st.markdown("""
<div class="footer">
    © 2026 SIHARGA · BPS Kota Bengkulu
    <br>
    Sistem Informasi Harga dan Analisis IHK
</div>
""", unsafe_allow_html=True)
