import re
from io import BytesIO
from datetime import datetime

import pandas as pd
import streamlit as st
import altair as alt

st.set_page_config(
    page_title="SIHARGA | BPS Kota Bengkulu",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# IDENTITAS DAN TAMPILAN
# =========================================================

NAVY = "#493326"
BLUE = "#795B45"
ORANGE = "#C49A6C"
GREEN = "#6F8061"
RED = "#B86B55"
BG = "#F7F2EA"
GREY = "#76685B"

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
    background: linear-gradient(180deg,#493326,#76563F);
}
[data-testid="stSidebar"] * {
    color: #FFF9F1;
}
.hero {
    background: linear-gradient(110deg,#493326,#8A674C);
    padding: 30px 34px;
    border-radius: 18px;
    color: #FFF9F1;
    margin-bottom: 20px;
}
.hero h1 {
    color: #FFF9F1;
    font-size: 38px;
    margin: 0;
}
.hero p {
    color: #F0E4D5;
}
.kpi {
    background: #FFFFFF;
    border: 1px solid #E5D7C5;
    border-radius: 15px;
    padding: 18px 20px;
}
.stButton button, .stDownloadButton button {
    border-radius: 9px;
    font-weight: 700;
    border: 1px solid #795B45;
    color: #493326;
    background: #F1E7DA;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# KONFIGURASI DATA
# =========================================================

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

RATE_COLS = ["Inflasi MtM", "Inflasi YtD", "Inflasi YoY"]

MONTHS = [
    "Januari", "Februari", "Maret", "April",
    "Mei", "Juni", "Juli", "Agustus",
    "September", "Oktober", "November", "Desember"
]

def norm_col(value):
    return re.sub(r"\s+", " ", str(value).strip()).lower()


def parse_workbook(file):
    book = pd.ExcelFile(file, engine="openpyxl")
    frames = []
    errors = []

    for sheet in book.sheet_names:
        raw = pd.read_excel(
            book, sheet_name=sheet, header=None, engine="openpyxl"
        )

        header_row = None

        for i in range(min(30, len(raw))):
            vals = [norm_col(x) for x in raw.iloc[i].tolist()]
            if (
                "tahun" in vals
                and "nama komoditas" in vals
                and "flag" in vals
            ):
                header_row = i
                break

        if header_row is None:
            errors.append(f"Header tidak ditemukan pada sheet {sheet}.")
            continue

        data = pd.read_excel(
            book, sheet_name=sheet,
            header=header_row, engine="openpyxl"
        )

        data.columns = [str(c).strip() for c in data.columns]
        lookup = {norm_col(c): c for c in data.columns}

        missing = [
            c for c in REQUIRED if norm_col(c) not in lookup
        ]

        if missing:
            errors.append(
                f"Kolom tidak ditemukan: {', '.join(missing)}"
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
                data[col], errors="coerce"
            )

        data["Nama Kota"] = data["Nama Kota"].astype(str).str.strip()
        data["Nama Komoditas"] = (
            data["Nama Komoditas"].astype(str).str.strip()
        )

        data["Kode Komoditas"] = (
            data["Kode Komoditas"].astype(str)
            .str.replace(r"\.0$", "", regex=True)
            .str.strip()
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
        data["Periode Label"] = data["Periode"].dt.strftime("%B %Y")

        frames.append(data)

    if not frames:
        raise ValueError(
            "Tidak ditemukan tabel Excel BPS yang sesuai. "
            + " ".join(errors)
        )

    return pd.concat(frames, ignore_index=True), errors


def fmt_num(x, digits=2, suffix=""):
    if pd.isna(x):
        return "—"
    return (
        f"{x:,.{digits}f}"
        .replace(",", "_")
        .replace(".", ",")
        .replace("_", ".")
        + suffix
    )


def fmt_pct(x):
    return fmt_num(x, 2, "%")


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
    return (
        f"{MONTHS[int(row['Bulan']) - 1]} "
        f"{int(row['Tahun'])}"
    )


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


def analysis_text(data, selected_period=None):
    general = get_general(data)

    if general.empty:
        return ["Data umum Flag 0 tidak ditemukan."]

    if selected_period is None:
        row = general.iloc[-1]
    else:
        found = general[
            general["Periode"] == selected_period
        ]
        if found.empty:
            return ["Data periode yang dipilih tidak tersedia."]
        row = found.iloc[-1]

    month = period_name(row)
    statements = []

    for col, label, compare in [
        ("Inflasi MtM", "bulanan (MtM)", "bulan sebelumnya"),
        ("Inflasi YtD", "tahun kalender (YtD)", "Desember tahun sebelumnya"),
        ("Inflasi YoY", "tahunan (YoY)", "bulan yang sama tahun sebelumnya"),
    ]:
        val = row[col]

        if pd.isna(val):
            statements.append(
                f"Data {label} untuk {month} belum tersedia."
            )
        elif val > 0:
            statements.append(
                f"Pada {month}, terjadi inflasi {label} "
                f"sebesar {fmt_pct(val)} dibanding {compare}."
            )
        elif val < 0:
            statements.append(
                f"Pada {month}, terjadi deflasi {label} "
                f"sebesar {fmt_pct(abs(val))} dibanding {compare}."
            )
        else:
            statements.append(
                f"Pada {month}, perkembangan harga {label} stabil."
            )

    return statements
