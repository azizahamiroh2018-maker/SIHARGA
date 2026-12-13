import re
from io import BytesIO
from pathlib import Path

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

NAVY = "#08264B"
NAVY2 = "#103D70"
BLUE = "#1769C2"
BLUE2 = "#2D8CE5"
RED = "#E65353"
BG = "#F4F7FC"
TEXT = "#142D50"
GREY = "#687C98"
BORDER = "#DCE6F3"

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
# 2. DESAIN APLIKASI
# =========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

.stApp {
    background: #F4F7FC;
    color: #142D50;
}

.block-container {
    max-width: 1550px;
    padding-top: 1.3rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #061D3B 0%, #103D70 100%);
}

[data-testid="stSidebar"] * {
    color: white;
}

[data-testid="stSidebar"] hr {
    border-color: #49617D;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 7px 5px;
    border-radius: 8px;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #ffffff18;
}

.brand {
    display: flex;
    align-items: center;
    gap: 12px;
    margin: 5px 0 18px;
}

.brand img {
    width: 55px;
    height: 55px;
    object-fit: contain;
    background: white;
    border-radius: 9px;
    padding: 4px;
}

.brand-name {
    font-size: 12px;
    font-weight: 800;
    line-height: 1.4;
    letter-spacing: .4px;
}

.brand-city {
    font-size: 13px;
    font-style: italic;
}

.side-logo {
    font-size: 29px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-top: 10px;
}

.side-caption {
    color: #D6E8FA;
    font-size: 12px;
}

.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(115deg, #061E40 0%, #0C3970 60%, #1479C9 100%);
    padding: 34px;
    border-radius: 21px;
    color: white;
    margin: 5px 0 24px;
    min-height: 265px;
    box-shadow: 0 12px 30px #0b37651c;
}

.hero-content {
    position: relative;
    z-index: 2;
    max-width: 720px;
}

.hero-label {
    color: #8FD4FF;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 12px;
}

.hero h1 {
    color: white;
    font-size: clamp(34px, 4vw, 51px);
    line-height: 1.15;
    font-weight: 800;
    margin: 0 0 12px;
}

.hero p {
    color: #E2F1FF;
    font-size: 14px;
    line-height: 1.8;
    max-width: 650px;
    margin: 0;
}

.hero-art {
    position: absolute;
    right: 25px;
    top: 10px;
    width: 34%;
    max-width: 390px;
    opacity: .95;
}

.section-title {
    font-size: 21px;
    font-weight: 800;
    color: #08264B;
    margin: 24px 0 13px;
}

.service-card {
    min-height: 120px;
    padding: 19px;
    border-radius: 15px;
    color: white;
    background: linear-gradient(135deg, #103D70, #1769C2);
    box-shadow: 0 7px 18px #0a326018;
}

.service-card h3 {
    color: white;
    font-size: 16px;
    font-weight: 800;
    margin: 0 0 8px;
}

.service-card p {
    color: #E6F2FF;
    font-size: 12px;
    margin: 0;
    line-height: 1.6;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #DCE6F3;
    border-radius: 15px;
    padding: 16px;
    box-shadow: 0 5px 15px #0b32600a;
}

div[data-testid="stMetric"] label {
    color: #687C98;
    font-weight: 600;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #08264B;
    font-weight: 800;
}

.stButton button,
.stDownloadButton button {
    border-radius: 9px;
    font-weight: 700;
    background: #123F73;
    color: white;
    border: 1px solid #123F73;
    min-height: 42px;
}

.stButton button:hover,
.stDownloadButton button:hover {
    background: #1769C2;
    border-color: #1769C2;
    color: white;
}

[data-testid="stFileUploader"] {
    background: white;
    border: 1px dashed #9DB9D9;
    border-radius: 14px;
    padding: 13px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #DCE6F3;
    border-radius: 12px;
}

.footer {
    text-align: center;
    color: #71839B;
    font-size: 11px;
    padding: 30px 0 8px;
}

@media(max-width: 800px) {
    .hero {
        padding: 25px 21px;
    }
    .hero-art {
        display: none;
    }
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. FUNGSI UMUM
# =========================================================
def norm_col(value):
    return re.sub(r"\s+", " ", str(value).strip()).lower()


def to_number(value):
    if pd.isna(value):
        return float("nan")

    if isinstance(value, (int, float)):
        return float(value)

    value = str(value).strip()

    if value in ["", "-", "—", "nan", "None"]:
        return float("nan")

    value = value.replace("%", "").replace(" ", "")

    if "," in value and "." in value:
        if value.rfind(",") > value.rfind("."):
            value = value.replace(".", "").replace(",", ".")
        else:
            value = value.replace(",", "")
    elif "," in value:
        value = value.replace(",", ".")

    try:
        return float(value)
    except (ValueError, TypeError):
        return float("nan")


def clean_numeric(df):
    df = df.copy()

    for col in NUMERIC:
        if col in df.columns:
            df[col] = df[col].apply(to_number)

    return df


def prepare_data(df):
    df = df.copy()

    if df.empty:
        return df

    df = clean_numeric(df)

    if "Periode" not in df.columns:
        df["Periode"] = pd.NaT

    valid = (
        df["Tahun"].notna()
        & df["Bulan"].notna()
        & df["Bulan"].between(1, 12)
    )

    if valid.any():
        df.loc[valid, "Periode"] = pd.to_datetime(
            dict(
                year=df.loc[valid, "Tahun"].astype(int),
                month=df.loc[valid, "Bulan"].astype(int),
                day=1
            ),
            errors="coerce"
        )

    df["Periode"] = pd.to_datetime(
        df["Periode"], errors="coerce"
    )

    df["Periode Label"] = df["Periode"].dt.strftime("%B %Y")

    return df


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


def get_general(df):
    if df.empty:
        return df.copy()

    general = df[df["Flag"] == 0].copy()

    if general.empty:
        general = df[
            df["Kode Komoditas"].astype(str) == "0"
        ].copy()

    return general.sort_values("Periode")


def get_latest(df):
    general = get_general(df)

    if general.empty:
        return None

    return general.iloc[-1]


def analysis_text(df, chosen=None):
    general = get_general(df)

    if general.empty:
        return ["Data IHK Umum tidak ditemukan."]

    if chosen is None:
        row = general.iloc[-1]
    else:
        found = general[
            general["Periode"] == pd.to_datetime(chosen)
        ]

        if found.empty:
            return ["Data umum pada periode tersebut tidak tersedia."]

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
                f"Pada {month}, terjadi inflasi {label} sebesar {fmt_pct(value)}."
            )
        elif value < 0:
            result.append(
                f"Pada {month}, terjadi deflasi {label} sebesar {fmt_pct(abs(value))}."
            )
        else:
            result.append(
                f"Pada {month}, perubahan harga {label} stabil."
            )

    return result


# =========================================================
# 4. MEMBACA FILE EXCEL BPS
# =========================================================
def parse_workbook(file_bytes):
    book = pd.ExcelFile(BytesIO(file_bytes))

    frames = []
    errors = []

    for sheet in book.sheet_names:
        raw = pd.read_excel(
            book,
            sheet_name=sheet,
            header=None
        )

        header_row = None

        for i in range(min(50, len(raw))):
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

        df.columns = [str(c).strip() for c in df.columns]

        lookup = {
            norm_col(c): c for c in df.columns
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
            subset=["Tahun", "Bulan", "Nama Komoditas"]
        )

        df = clean_numeric(df)

        df = df.dropna(
            subset=["Tahun", "Bulan"]
        )

        df = df[df["Bulan"].between(1, 12)]

        for col in ["Nama Kota", "Nama Komoditas"]:
            df[col] = df[col].astype(str).str.strip()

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

        df = df.dropna(subset=["Periode"])

        df["Periode Label"] = df["Periode"].dt.strftime("%B %Y")

        frames.append(df)

    if not frames:
        raise ValueError(
            "Tidak ditemukan tabel Excel BPS yang sesuai. "
            + " ".join(errors)
        )

    return pd.concat(frames, ignore_index=True), errors


# =========================================================
# 5. EKSPOR EXCEL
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
                max_length + 2, 35
            )

    output.seek(0)
    return output.getvalue()


# =========================================================
# 6. KOMPONEN TAMPILAN
# =========================================================
def hero(title, description, label="SISTEM INFORMASI HARGA"):
    art = """
    <svg viewBox="0 0 420 260" xmlns="http://www.w3.org/2000/svg">
      <circle cx="220" cy="125" r="100" fill="#ffffff" opacity=".07"/>
      <circle cx="220" cy="125" r="75" fill="none" stroke="#8FD4FF" stroke-width="2" opacity=".4"/>
      <rect x="85" y="70" width="240" height="145" rx="13" fill="#ffffff" opacity=".13" stroke="#B8E5FF" stroke-width="2"/>
      <rect x="105" y="90" width="200" height="105" rx="7" fill="#08264B" opacity=".8"/>
      <path d="M120 170 L155 145 L185 157 L220 120 L250 133 L288 102" fill="none" stroke="#59C8FF" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="155" cy="145" r="5" fill="#ffffff"/>
      <circle cx="220" cy="120" r="5" fill="#ffffff"/>
      <circle cx="288" cy="102" r="5" fill="#ffffff"/>
      <rect x="122" y="175" width="12" height="10" rx="2" fill="#59C8FF"/>
      <rect x="143" y="163" width="12" height="22" rx="2" fill="#2D8CE5"/>
      <rect x="164" y="151" width="12" height="34" rx="2" fill="#59C8FF"/>
      <rect x="185" y="158" width="12" height="27" rx="2" fill="#2D8CE5"/>
      <rect x="206" y="140" width="12" height="45" rx="2" fill="#59C8FF"/>
      <rect x="227" y="148" width="12" height="37" rx="2" fill="#2D8CE5"/>
      <rect x="248" y="128" width="12" height="57" rx="2" fill="#59C8FF"/>
      <rect x="269" y="116" width="12" height="69" rx="2" fill="#2D8CE5"/>
      <circle cx="330" cy="65" r="22" fill="#59C8FF" opacity=".8"/>
      <path d="M320 65 L328 73 L342 56" fill="none" stroke="#08264B" stroke-width="4" stroke-linecap="round"/>
      <circle cx="75" cy="180" r="13" fill="#ffffff" opacity=".2"/>
      <circle cx="350" cy="190" r="9" fill="#ffffff" opacity=".4"/>
      <path d="M40 220 Q120 180 190 225 T370 215" fill="none" stroke="#8FD4FF" stroke-width="2" opacity=".5"/>
    </svg>
    """

    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-content">
                <div class="hero-label">{label}</div>
                <h1>{title}</h1>
                <p>{description}</p>
            </div>
            <div class="hero-art">{art}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def section(title):
    st.markdown(
        f'<div class="section-title">{title}</div>',
        unsafe_allow_html=True
    )


def empty_message():
    st.info(
        "Belum ada data. Silakan unggah file Excel melalui menu Upload Data Excel."
    )


def period_options(df):
    return sorted(df["Periode"].dropna().unique())


# =========================================================
# 7. SESSION STATE
# =========================================================
if "all_data" not in st.session_state:
    st.session_state.all_data = pd.DataFrame(
        columns=REQUIRED + ["Periode", "Periode Label"]
    )

if "loaded_files" not in st.session_state:
    st.session_state.loaded_files = []


# =========================================================
# 8. SIDEBAR DAN NAVIGASI
# =========================================================
with st.sidebar:

    logo_path = Path("logo bps.webp")

    if logo_path.exists():
        st.markdown(
            f"""
            <div class="brand">
                <img src="data:image/webp;base64;{__import__('base64').b64encode(logo_path.read_bytes()).decode()}">
                <div>
                    <div class="brand-name">BADAN PUSAT STATISTIK</div>
                    <div class="brand-city">Kota Bengkulu</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            """
            <div class="brand">
                <div>
                    <div class="brand-name">BADAN PUSAT STATISTIK</div>
                    <div class="brand-city">Kota Bengkulu</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown('<div class="side-logo">SIHARGA</div>', unsafe_allow_html=True)
    st.markdown('<div class="side-caption">Sistem Informasi Harga</div>', unsafe_allow_html=True)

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
        ],
        label_visibility="visible"
    )

    st.divider()
    st.caption("Sumber data: Excel BPS yang diunggah.")


data = prepare_data(st.session_state.all_data.copy())
has_data = not data.empty
latest = get_latest(data) if has_data else None


# =========================================================
# 9. BERANDA
# =========================================================
if menu == "Beranda":

    hero(
        "Memahami Perkembangan Harga",
        "Membangun informasi yang akurat. Akses informasi Indeks Harga Konsumen, inflasi, deflasi, dan perkembangan harga komoditas Kota Bengkulu dalam satu platform."
    )

    if not has_data:

        st.info(
            "Selamat datang di SIHARGA. Silakan unggah data Excel untuk mulai menggunakan layanan."
        )

        section("Layanan SIHARGA")

        a, b, c, d = st.columns(4)

        with a:
            st.markdown(
                '<div class="service-card"><h3>📊 Data IHK</h3><p>Informasi indeks harga konsumen.</p></div>',
                unsafe_allow_html=True
            )

        with b:
            st.markdown(
                '<div class="service-card"><h3>📈 Inflasi</h3><p>Informasi perkembangan inflasi.</p></div>',
                unsafe_allow_html=True
            )

        with c:
            st.markdown(
                '<div class="service-card"><h3>📉 Deflasi</h3><p>Informasi perkembangan deflasi.</p></div>',
                unsafe_allow_html=True
            )

        with d:
            st.markdown(
                '<div class="service-card"><h3>🔎 Analisis</h3><p>Informasi perubahan andil komoditas.</p></div>',
                unsafe_allow_html=True
            )

        section("Mulai Menggunakan SIHARGA")
        st.write(
            "Unggah file Excel BPS melalui menu **Upload Data Excel** untuk menampilkan informasi dan visualisasi data."
        )

    else:

        st.caption(
            f"Wilayah: {latest['Nama Kota']} | Periode terbaru: {period_name(latest)}"
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("IHK Umum", fmt_num(latest["IHK"]))
        c2.metric("Inflasi MtM", fmt_pct(latest["Inflasi MtM"]))
        c3.metric("Inflasi YtD", fmt_pct(latest["Inflasi YtD"]))
        c4.metric("Inflasi YoY", fmt_pct(latest["Inflasi YoY"]))

        section("Ringkasan Data")

        x1, x2, x3 = st.columns(3)

        x1.metric("Jumlah Periode", data["Periode"].nunique())
        x2.metric("Jumlah Baris Data", len(data))
        x3.metric("Jumlah Komoditas", data["Nama Komoditas"].nunique())

        section("Analisis Periode Terbaru")

        with st.container(border=True):
            for sentence in analysis_text(data):
                st.write("• " + sentence)

        section("Komoditas dengan Andil Terbesar")

        latest_rows = data[
            (data["Periode"] == latest["Periode"])
            & (data["Flag"] == 3)
        ].copy()

        latest_rows["Andil MtM"] = pd.to_numeric(
            latest_rows["Andil MtM"], errors="coerce"
        )

        latest_rows = latest_rows.dropna(subset=["Andil MtM"])

        positive = latest_rows[
            latest_rows["Andil MtM"] > 0
        ].nlargest(5, "Andil MtM")

        negative = latest_rows[
            latest_rows["Andil MtM"] < 0
        ].nsmallest(5, "Andil MtM")

        left, right = st.columns(2)

        with left:
            st.markdown("**Pendorong inflasi**")
            st.dataframe(
                positive[["Nama Komoditas", "Inflasi MtM", "Andil MtM"]],
                hide_index=True,
                use_container_width=True
            )

        with right:
            st.markdown("**Pendorong deflasi**")
            st.dataframe(
                negative[["Nama Komoditas", "Inflasi MtM", "Andil MtM"]],
                hide_index=True,
                use_container_width=True
            )


# =========================================================
# 10. UPLOAD DATA EXCEL
# =========================================================
elif menu == "Upload Data Excel":

    hero(
        "Upload Data Excel",
        "Unggah file Excel BPS untuk mengolah dan menampilkan informasi IHK, inflasi, deflasi, serta analisis komoditas."
    )

    st.markdown("### Pilih file Excel")

    files = st.file_uploader(
        "Unggah file Excel (.xlsx atau .xls)",
        type=["xlsx", "xls"],
        accept_multiple_files=True
    )

    if files:

        for uploaded in files:

            if uploaded.name in st.session_state.loaded_files:
                st.warning(f"{uploaded.name} sudah pernah diunggah.")
                continue

            try:
                parsed, warnings = parse_workbook(
                    uploaded.getvalue()
                )

                st.session_state.all_data = pd.concat(
                    [st.session_state.all_data, parsed],
                    ignore_index=True
                )

                st.session_state.loaded_files.append(uploaded.name)

                st.success(
                    f"{uploaded.name}: {len(parsed)} baris berhasil dibaca."
                )

                for warning in warnings:
                    st.warning(warning)

            except Exception as error:
                st.error(f"Gagal membaca {uploaded.name}: {error}")

    if not st.session_state.all_data.empty:

        combined = prepare_data(
            st.session_state.all_data.copy()
        )

        # Hanya menghapus baris yang benar-benar identik.
        combined = combined.drop_duplicates()

        combined = combined.sort_values(
            ["Periode", "Flag", "Kode Komoditas"],
            na_position="last"
        )

        st.session_state.all_data = combined

        section("Data yang Sudah Masuk")

        c1, c2, c3 = st.columns(3)

        c1.metric("Jumlah Periode", combined["Periode"].nunique())
        c2.metric("Jumlah Baris", len(combined))
        c3.metric("Jumlah Komoditas", combined["Nama Komoditas"].nunique())

        st.dataframe(
            combined.tail(30),
            hide_index=True,
            use_container_width=True
        )

        left, right = st.columns(2)

        with left:
            if st.button("Hapus Seluruh Data Unggahan", use_container_width=True):
                st.session_state.all_data = pd.DataFrame(
                    columns=REQUIRED + ["Periode", "Periode Label"]
                )
                st.session_state.loaded_files = []
                st.rerun()

        with right:
            st.download_button(
                "Unduh Gabungan Excel",
                data=dataframe_to_excel(combined, "Data Gabungan"),
                file_name="data_siharga_gabungan.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )


# =========================================================
# 11. PENCARIAN DATA
# =========================================================
elif menu == "Pencarian Data":

    hero(
        "Pencarian Data SIHARGA",
        "Temukan informasi komoditas, kelompok pengeluaran, kode, periode, IHK, inflasi, dan andil."
    )

    if not has_data:
        empty_message()

    else:

        query = st.text_input(
            "Ketik kata kunci pencarian",
            placeholder="Contoh: beras, cabai, makanan, atau periode..."
        )

        col1, col2 = st.columns(2)

        periods = period_options(data)

        period_labels = {
            pd.Timestamp(p).strftime("%B %Y"): p
            for p in periods
        }

        with col1:
            chosen_period = st.selectbox(
                "Filter Periode",
                ["Semua Periode"] + list(period_labels.keys())
            )

        with col2:
            chosen_category = st.selectbox(
                "Jenis Data",
                [
                    "Semua Jenis Data",
                    "IHK Umum",
                    "Kelompok Pengeluaran",
                    "Subkelompok",
                    "Rincian Komoditas"
                ]
            )

        result = data.copy()

        if chosen_period != "Semua Periode":
            result = result[
                result["Periode"] == period_labels[chosen_period]
            ]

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

        if query.strip():

            search_columns = [
                "Nama Komoditas", "Kode Komoditas",
                "Nama Kota", "Kode Kota", "Periode Label"
            ] + NUMERIC

            mask = pd.Series(False, index=result.index)

            for col in search_columns:
                if col in result.columns:
                    mask |= result[col].astype(str).str.contains(
                        query.strip(),
                        case=False,
                        na=False,
                        regex=False
                    )

            result = result[mask]

        section("Hasil Pencarian")
        st.write(f"Ditemukan **{len(result)} baris data**.")

        if result.empty:
            st.warning("Data tidak ditemukan. Coba kata kunci lain.")

        else:
            display_cols = [
                "Periode Label", "Kode Komoditas",
                "Nama Komoditas", "Flag", "IHK",
                "Inflasi MtM", "Inflasi YtD",
                "Inflasi YoY", "Andil MtM"
            ]

            st.dataframe(
                result[display_cols],
                hide_index=True,
                use_container_width=True
            )

            st.download_button(
                "Unduh Hasil Pencarian Excel",
                data=dataframe_to_excel(result, "Hasil Pencarian"),
                file_name="hasil_pencarian_siharga.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )


# =========================================================
# 12. DATA IHK
# =========================================================
elif menu == "Data IHK":

    hero(
        "Data Indeks Harga Konsumen",
        "Informasi IHK umum, kelompok pengeluaran, subkelompok, dan rincian komoditas."
    )

    if not has_data:
        empty_message()

    else:

        periods = period_options(data)

        chosen = st.selectbox(
            "Pilih Periode",
            periods,
            format_func=lambda x: pd.Timestamp(x).strftime("%B %Y")
        )

        subset = data[data["Periode"] == chosen].copy()

        general = subset[subset["Flag"] == 0]
        groups = subset[subset["Flag"] == 1]
        subgroups = subset[subset["Flag"] == 2]
        items = subset[subset["Flag"] == 3]

        section("IHK Umum")

        st.dataframe(
            general[
                [
                    "Nama Komoditas", "IHK", "Inflasi MtM",
                    "Inflasi YtD", "Inflasi YoY", "Andil MtM"
                ]
            ],
            hide_index=True,
            use_container_width=True
        )

        section("Kelompok Pengeluaran")

        st.dataframe(
            groups[
                [
                    "Kode Komoditas", "Nama Komoditas",
                    "IHK", "Inflasi MtM", "Inflasi YtD",
                    "Inflasi YoY", "Andil MtM"
                ]
            ],
            hide_index=True,
            use_container_width=True
        )

        section("Subkelompok")

        st.dataframe(
            subgroups[
                [
                    "Kode Komoditas", "Nama Komoditas",
                    "IHK", "Inflasi MtM", "Andil MtM"
                ]
            ],
            hide_index=True,
            use_container_width=True
        )

        section("Rincian Komoditas")

        search = st.text_input(
            "Cari nama komoditas",
            key="ihk_search"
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
                    "Kode Komoditas", "Nama Komoditas",
                    "IHK", "Inflasi MtM", "Inflasi YtD",
                    "Inflasi YoY", "Andil MtM"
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

    hero(
        menu,
        "Informasi perkembangan harga konsumen Kota Bengkulu."
    )

    if not has_data:
        empty_message()

    else:

        general = get_general(data)

        if general.empty:
            st.warning("Data IHK Umum tidak ditemukan.")

        else:

            periods = period_options(general)

            chosen = st.selectbox(
                "Pilih Periode",
                periods,
                index=len(periods) - 1,
                format_func=lambda x: pd.Timestamp(x).strftime("%B %Y")
            )

            row = general[general["Periode"] == chosen].iloc[-1]

            c1, c2, c3 = st.columns(3)

            c1.metric("Inflasi MtM", fmt_pct(row["Inflasi MtM"]))
            c2.metric("Inflasi YtD", fmt_pct(row["Inflasi YtD"]))
            c3.metric("Inflasi YoY", fmt_pct(row["Inflasi YoY"]))

            section("Penjelasan")

            for sentence in analysis_text(data, chosen):
                st.write("• " + sentence)

            items = data[
                (data["Periode"] == chosen)
                & (data["Flag"] == 3)
            ].copy()

            items["Andil MtM"] = pd.to_numeric(
                items["Andil MtM"], errors="coerce"
            )

            if is_inflation:
                result = items[items["Andil MtM"] > 0].sort_values(
                    "Andil MtM", ascending=False
                )
                title = "Komoditas dengan Andil Positif"
            else:
                result = items[items["Andil MtM"] < 0].sort_values(
                    "Andil MtM", ascending=True
                )
                title = "Komoditas dengan Andil Negatif"

            section(title)

            if result.empty:
                st.info("Tidak ada komoditas pada kategori ini.")
            else:
                st.dataframe(
                    result[
                        ["Nama Komoditas", "IHK", "Inflasi MtM", "Andil MtM"]
                    ],
                    hide_index=True,
                    use_container_width=True
                )


# =========================================================
# 14. ANALISIS HARGA
# =========================================================
elif menu == "Analisis Harga":

    hero(
        "Analisis Harga",
        "Analisis kelompok pengeluaran dan komoditas berdasarkan perubahan andil."
    )

    if not has_data:
        empty_message()

    else:

        periods = period_options(data)

        chosen = st.selectbox(
            "Periode Analisis",
            periods,
            index=len(periods) - 1,
            format_func=lambda x: pd.Timestamp(x).strftime("%B %Y")
        )

        subset = data[data["Periode"] == chosen].copy()

        groups = subset[subset["Flag"] == 1].copy()
        items = subset[subset["Flag"] == 3].copy()

        for frame in [groups, items]:
            for col in ["IHK", "Inflasi MtM", "Andil MtM"]:
                frame[col] = pd.to_numeric(frame[col], errors="coerce")

        section("Analisis Kelompok Pengeluaran")

        groups = groups.dropna(subset=["Andil MtM"])

        if groups.empty:
            st.info("Data andil kelompok belum tersedia.")

        else:

            st.dataframe(
                groups[
                    ["Nama Komoditas", "IHK", "Inflasi MtM", "Andil MtM"]
                ],
                hide_index=True,
                use_container_width=True
            )

            group_chart_data = groups.copy()
            group_chart_data["Arah"] = group_chart_data["Andil MtM"].apply(
                lambda x: "Positif" if x >= 0 else "Negatif"
            )

            group_chart = alt.Chart(group_chart_data).mark_bar(
                cornerRadiusEnd=5
            ).encode(
                x=alt.X("Andil MtM:Q", title="Andil MtM"),
                y=alt.Y(
                    "Nama Komoditas:N",
                    sort="-x",
                    title=None
                ),
                color=alt.Color(
                    "Arah:N",
                    scale=alt.Scale(
                        domain=["Positif", "Negatif"],
                        range=[BLUE, RED]
                    ),
                    legend=None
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

        section("Komoditas dengan Andil Terbesar")

        items = items.dropna(subset=["Andil MtM"])

        if items.empty:
            st.info("Nilai andil komoditas belum tersedia.")

        else:

            positive = items[items["Andil MtM"] > 0].nlargest(
                10, "Andil MtM"
            )

            negative = items[items["Andil MtM"] < 0].nsmallest(
                10, "Andil MtM"
            )

            top = pd.concat(
                [positive, negative],
                ignore_index=True
            ).drop_duplicates(subset=["Kode Komoditas"])

            st.dataframe(
                top[
                    [
                        "Kode Komoditas", "Nama Komoditas",
                        "IHK", "Inflasi MtM", "Andil MtM"
                    ]
                ],
                hide_index=True,
                use_container_width=True
            )

            chart_data = pd.concat(
                [positive, negative],
                ignore_index=True
            )

            chart_data["Arah"] = chart_data["Andil MtM"].apply(
                lambda x: "Inflasi" if x > 0 else "Deflasi"
            )

            section("Visualisasi Andil Komoditas")

            bar_chart = alt.Chart(chart_data).mark_bar(
                cornerRadiusEnd=5
            ).encode(
                x=alt.X(
                    "Andil MtM:Q",
                    title="Andil MtM",
                    axis=alt.Axis(format=".4f")
                ),
                y=alt.Y(
                    "Nama Komoditas:N",
                    sort="-x",
                    title=None
                ),
                color=alt.Color(
                    "Arah:N",
                    scale=alt.Scale(
                        domain=["Inflasi", "Deflasi"],
                        range=[BLUE, RED]
                    ),
                    legend=alt.Legend(title="Kategori")
                ),
                tooltip=[
                    "Nama Komoditas",
                    "Inflasi MtM",
                    "Andil MtM",
                    "Arah"
                ]
            ).properties(height=max(300, len(chart_data) * 27))

            st.altair_chart(
                bar_chart,
                use_container_width=True
            )

            section("Hasil Analisis")

            if not positive.empty:
                p = positive.iloc[0]
                st.write(
                    f"Komoditas dengan andil positif terbesar adalah "
                    f"**{p['Nama Komoditas']}**, dengan andil "
                    f"**{fmt_num(p['Andil MtM'], 4)}**."
                )

            if not negative.empty:
                n = negative.iloc[0]
                st.write(
                    f"Komoditas dengan andil negatif terbesar adalah "
                    f"**{n['Nama Komoditas']}**, dengan andil "
                    f"**{fmt_num(n['Andil MtM'], 4)}**."
                )

        section("Analisis Inflasi Umum")

        for sentence in analysis_text(data, chosen):
            st.write("• " + sentence)


# =========================================================
# 15. VISUALISASI DATA
# =========================================================
elif menu == "Visualisasi Data":

    hero(
        "Visualisasi Data",
        "Grafik perkembangan IHK, inflasi, deflasi, dan andil komoditas Kota Bengkulu."
    )

    if not has_data:
        empty_message()

    else:

        general = get_general(data).copy()

        general["Periode"] = pd.to_datetime(
            general["Periode"], errors="coerce"
        )

        for col in [
            "IHK", "Inflasi MtM", "Inflasi YtD", "Inflasi YoY"
        ]:
            general[col] = pd.to_numeric(
                general[col], errors="coerce"
            )

        general = general.dropna(
            subset=["Periode"]
        ).sort_values("Periode")

        if general.empty:
            st.warning("Data IHK Umum tidak tersedia.")

        else:

            chart_data = general.copy()
            chart_data["Periode Label"] = chart_data["Periode"].dt.strftime("%b %Y")

            section("Perkembangan IHK")

            ihk_data = chart_data.dropna(subset=["IHK"])

            if not ihk_data.empty:

                chart_ihk = alt.Chart(ihk_data).mark_line(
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
                    tooltip=["Periode Label", "IHK"]
                ).properties(height=320)

                st.altair_chart(
                    chart_ihk,
                    use_container_width=True
                )

            else:
                st.info("Data IHK tidak tersedia.")

            section("Perkembangan Inflasi MtM, YtD, dan YoY")

            long_data = chart_data.melt(
                id_vars=["Periode Label"],
                value_vars=RATE_COLS,
                var_name="Ukuran",
                value_name="Persentase"
            )

            long_data["Persentase"] = pd.to_numeric(
                long_data["Persentase"], errors="coerce"
            )

            long_data = long_data.dropna(subset=["Persentase"])

            if not long_data.empty:

                chart_inflasi = alt.Chart(long_data).mark_line(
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

            section("Andil Komoditas Periode Terbaru")

            latest_period = chart_data["Periode"].max()

            items = data[
                (data["Periode"] == latest_period)
                & (data["Flag"] == 3)
            ].copy()

            items["Andil MtM"] = pd.to_numeric(
                items["Andil MtM"], errors="coerce"
            )

            items = items.dropna(subset=["Andil MtM"])

            if items.empty:
                st.info("Data andil komoditas belum tersedia.")

            else:

                positive = items[items["Andil MtM"] > 0].nlargest(
                    10, "Andil MtM"
                )

                negative = items[items["Andil MtM"] < 0].nsmallest(
                    10, "Andil MtM"
                )

                visual = pd.concat(
                    [positive, negative],
                    ignore_index=True
                )

                visual["Arah"] = visual["Andil MtM"].apply(
                    lambda x: "Inflasi" if x > 0 else "Deflasi"
                )

                visual["Periode Label"] = pd.Timestamp(
                    latest_period
                ).strftime("%B %Y")

                st.caption(
                    f"Periode: {pd.Timestamp(latest_period).strftime('%B %Y')}"
                )

                chart = alt.Chart(visual).mark_bar(
                    cornerRadiusEnd=5
                ).encode(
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
                        "Arah:N",
                        scale=alt.Scale(
                            domain=["Inflasi", "Deflasi"],
                            range=[BLUE, RED]
                        ),
                        title="Kategori"
                    ),
                    tooltip=[
                        "Nama Komoditas",
                        "Andil MtM",
                        "Arah"
                    ]
                ).properties(height=max(300, len(visual) * 27))

                st.altair_chart(
                    chart,
                    use_container_width=True
                )


# =========================================================
# 16. LAPORAN
# =========================================================
elif menu == "Laporan":

    hero(
        "Laporan SIHARGA",
        "Ringkasan IHK, inflasi, deflasi, dan hasil analisis komoditas."
    )

    if not has_data:
        empty_message()

    else:

        general = get_general(data).copy()

        if general.empty:
            st.warning("Data IHK Umum tidak ditemukan.")

        else:

            report = general[
                [
                    "Tahun", "Bulan", "Nama Kota", "IHK",
                    "Inflasi MtM", "Inflasi YtD",
                    "Inflasi YoY", "Andil MtM",
                    "Andil YtD", "Andil YoY"
                ]
            ].sort_values(
                ["Tahun", "Bulan"],
                ascending=False
            )

            section("Ringkasan Bulanan")

            st.dataframe(
                report,
                hide_index=True,
                use_container_width=True
            )

            st.download_button(
                "Unduh Ringkasan IHK Excel",
                data=dataframe_to_excel(report, "Ringkasan IHK"),
                file_name="laporan_siharga_ihk.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

            periods = period_options(general)

            chosen = st.selectbox(
                "Pilih Periode Laporan",
                periods,
                index=len(periods) - 1,
                format_func=lambda x: pd.Timestamp(x).strftime("%B %Y")
            )

            section("Narasi Analisis")

            narratives = analysis_text(data, chosen)

            for sentence in narratives:
                st.write("• " + sentence)

            selected_items = data[
                (data["Periode"] == chosen)
                & (data["Flag"] == 3)
            ].copy()

            selected_items["Andil MtM"] = pd.to_numeric(
                selected_items["Andil MtM"], errors="coerce"
            )

            selected_items = selected_items.dropna(
                subset=["Andil MtM"]
            )

            if not selected_items.empty:

                top_positive = selected_items.nlargest(
                    10, "Andil MtM"
                )

                top_negative = selected_items.nsmallest(
                    10, "Andil MtM"
                )

                top = pd.concat(
                    [top_positive, top_negative],
                    ignore_index=True
                ).drop_duplicates(
                    subset=["Kode Komoditas"]
                )

                section("Komoditas dengan Andil Terbesar")

                st.dataframe(
                    top[
                        [
                            "Kode Komoditas", "Nama Komoditas",
                            "IHK", "Inflasi MtM", "Andil MtM"
                        ]
                    ],
                    hide_index=True,
                    use_container_width=True
                )

                st.download_button(
                    "Unduh Rincian Komoditas Excel",
                    data=dataframe_to_excel(top, "Rincian Komoditas"),
                    file_name="rincian_komoditas_siharga.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

            report_text = (
                "LAPORAN ANALISIS SIHARGA\n"
                "BPS KOTA BENGKULU\n\n"
                + "\n".join(
                    f"{i + 1}. {sentence}"
                    for i, sentence in enumerate(narratives)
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
