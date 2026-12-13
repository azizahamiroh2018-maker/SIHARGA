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
    initial_sidebar_state="expanded",
)

NAVY = "#08264B"
NAVY2 = "#103D70"
BLUE = "#1769C2"
BLUE2 = "#2D8CE5"
PALE = "#EAF2FC"
BG = "#F4F7FC"
TEXT = "#142D50"
GREY = "#687C98"
RED = "#E65353"
GREEN = "#16845B"
BORDER = "#DCE6F3"

MONTHS = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember"
]

REQUIRED = [
    "Tahun", "Bulan", "Kode Kota", "Nama Kota", "Kode Komoditas",
    "Nama Komoditas", "Flag", "NK", "IHK", "Inflasi MtM",
    "Inflasi YtD", "Inflasi YoY", "Andil MtM", "Andil YtD", "Andil YoY"
]

NUMERIC = [
    "Tahun", "Bulan", "Flag", "NK", "IHK", "Inflasi MtM",
    "Inflasi YtD", "Inflasi YoY", "Andil MtM", "Andil YtD", "Andil YoY"
]

RATE_COLS = ["Inflasi MtM", "Inflasi YtD", "Inflasi YoY"]

# =========================================================
# 2. CSS / DESAIN DASHBOARD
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
    max-width: 1580px;
    padding-top: 1.1rem;
    padding-bottom: 2.5rem;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #061D3B 0%, #0D3768 100%);
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

[data-testid="stSidebar"] hr {
    border-color: #365477;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 7px 5px;
    border-radius: 9px;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #ffffff18;
}

.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(110deg, #061E40 0%, #0C3970 58%, #1479C9 100%);
    border-radius: 22px;
    padding: 32px 36px;
    color: #fff;
    margin: 4px 0 22px;
    box-shadow: 0 12px 30px #0b37651c;
    min-height: 275px;
}

.hero:before {
    content: "";
    position: absolute;
    width: 420px;
    height: 420px;
    border: 1px solid #8fd8ff44;
    border-radius: 50%;
    right: 8%;
    top: -230px;
    box-shadow: 0 0 0 35px #8fd8ff0c, 0 0 0 75px #8fd8ff0a;
}

.hero:after {
    content: "";
    position: absolute;
    width: 48%;
    height: 2px;
    right: 0;
    bottom: 55px;
    background: linear-gradient(90deg, transparent, #49c8ff, transparent);
    transform: rotate(-12deg);
}

.hero-inner {
    position: relative;
    z-index: 2;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
}

.hero-copy {
    max-width: 670px;
}

.hero-label {
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2.2px;
    color: #8FD4FF;
    margin-bottom: 10px;
}

.hero h1 {
    font-size: clamp(36px, 4vw, 56px);
    line-height: 1.05;
    font-weight: 800;
    color: #fff;
    margin: 0 0 8px;
}

.hero h2 {
    font-size: 19px;
    color: #fff;
    font-weight: 700;
    margin: 0 0 13px;
}

.hero p {
    font-size: 14px;
    line-height: 1.8;
    color: #E2F1FF;
    margin: 0;
    max-width: 620px;
}

.hero-art {
    width: 36%;
    min-width: 230px;
    max-width: 390px;
    position: relative;
    z-index: 1;
}

.hero-art svg {
    width: 100%;
    height: auto;
    filter: drop-shadow(0 12px 18px #00152e55);
}

.brandline {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 4px 2px 15px;
}

.brandline img {
    width: 54px;
    height: 54px;
    object-fit: contain;
    background: #fff;
    border-radius: 9px;
    padding: 4px;
}

.brand-name {
    font-size: 13px;
    font-weight: 800;
    line-height: 1.35;
    letter-spacing: .35px;
}

.brand-city {
    font-size: 13px;
    font-style: italic;
    opacity: .9;
}

.side-title {
    font-size: 29px;
    font-weight: 800;
    letter-spacing: 1px;
    margin: 14px 0 0;
}

.side-sub {
    font-size: 12px;
    color: #D4E6FA;
    margin-top: 0;
}

.section-heading {
    font-size: 21px;
    font-weight: 800;
    color: #08264B;
    margin: 23px 0 12px;
}

.service-card {
    height: 112px;
    border-radius: 15px;
    padding: 18px;
    color: #fff;
    display: flex;
    flex-direction: column;
    justify-content: center;
    box-shadow: 0 7px 18px #0a326018;
}

.service-card h3 {
    font-size: 16px;
    color: #fff;
    margin: 0 0 5px;
    font-weight: 800;
}

.service-card p {
    font-size: 12px;
    color: #eff7ff;
    margin: 0;
}

.panel {
    background: #fff;
    border: 1px solid #DCE6F3;
    border-radius: 16px;
    padding: 18px 20px;
}

.small-muted {
    font-size: 12px;
    color: #687C98;
}

div[data-testid="stMetric"] {
    background: #fff;
    border: 1px solid #DCE6F3;
    border-radius: 15px;
    padding: 15px 17px;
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
    border-radius: 10px;
    font-weight: 700;
    border: 1px solid #123F73;
    background: #123F73;
    color: #fff;
    min-height: 42px;
}

.stButton button:hover,
.stDownloadButton button:hover {
    background: #1769C2;
    border-color: #1769C2;
    color: #fff;
}

[data-testid="stFileUploader"] {
    background: #fff;
    border: 1px dashed #9DB9D9;
    border-radius: 14px;
    padding: 12px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #DCE6F3;
    border-radius: 12px;
}

.footer {
    text-align: center;
    color: #71839B;
    font-size: 11px;
    padding: 28px 0 8px;
}

@media(max-width:850px) {
    .hero {
        padding: 25px 22px;
    }
    .hero-art {
        display: none;
    }
    .hero-copy {
        max-width: 100%;
    }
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
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    elif "," in text:
        text = text.replace(",", ".")

    try:
        return float(text)
    except (ValueError, TypeError):
        return float("nan")


def clean_numeric(frame):
    frame = frame.copy()

    for col in NUMERIC:
        if col in frame.columns:
            frame[col] = frame[col].apply(to_number)

    return frame


def prepare_data(frame):
    frame = frame.copy()

    if frame.empty:
        return frame

    frame = clean_numeric(frame)

    if "Periode" not in frame.columns:
        frame["Periode"] = pd.NaT

    valid = (
        frame["Tahun"].notna()
        & frame["Bulan"].notna()
        & frame["Bulan"].between(1, 12)
    )

    if valid.any():
        frame.loc[valid, "Periode"] = pd.to_datetime(
            dict(
                year=frame.loc[valid, "Tahun"].astype(int),
                month=frame.loc[valid, "Bulan"].astype(int),
                day=1
            ),
            errors="coerce"
        )

    frame["Periode"] = pd.to_datetime(
        frame["Periode"],
        errors="coerce"
    )

    frame["Periode Label"] = (
        frame["Periode"].dt.strftime("%B %Y")
    )

    return frame


# =========================================================
# 4. MEMBACA FILE EXCEL BPS
# =========================================================
def parse_workbook(file_bytes):
    book = pd.ExcelFile(BytesIO(file_bytes))
    frames, errors = [], []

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
                f"Sheet {sheet}: baris judul kolom tidak ditemukan."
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
            subset=["Tahun", "Bulan", "Nama Komoditas"]
        )

        df = clean_numeric(df).dropna(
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

        df["Periode Label"] = (
            df["Periode"].dt.strftime("%B %Y")
        )

        frames.append(df)

    if not frames:
        raise ValueError(
            "Tidak ditemukan tabel Excel BPS yang sesuai. "
            + " ".join(errors)
        )

    return pd.concat(frames, ignore_index=True), errors
