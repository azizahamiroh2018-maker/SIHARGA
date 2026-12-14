import base64
import re
from io import BytesIO
from pathlib import Path
from urllib.parse import quote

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
BLUE = "#1769C2"
BLUE2 = "#2D8CE5"
RED = "#E65353"
GREY = "#687C98"

MONTHS = [
    "Januari", "Februari", "Maret", "April",
    "Mei", "Juni", "Juli", "Agustus",
    "September", "Oktober", "November", "Desember"
]

MONTHS_SHORT = [
    "Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
    "Jul", "Agu", "Sep", "Okt", "Nov", "Des"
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

RATE_COLS = ["Inflasi MtM", "Inflasi YtD", "Inflasi YoY"]

# Nama menu (urutan = urutan di sidebar)
M_HOME = "Beranda"
M_UPLOAD = "Upload & Gabung Data Excel"
M_SEARCH = "Pencarian Seluruh Data"
M_IHK = "Data IHK"
M_RATE = "Inflasi dan Deflasi"
M_ANALYSIS = "Analisis Harga"
M_VISUAL = "Visualisasi Data"
M_REPORT = "Laporan & Unduhan Excel"

MENU = [M_HOME, M_UPLOAD, M_SEARCH, M_IHK, M_RATE, M_ANALYSIS, M_VISUAL, M_REPORT]

# Daftar kemungkinan nama file logo (taruh di folder yang sama dengan app.py)
LOGO_CANDIDATES = [
    "logo_bps.webp",
    "logo bps.webp",
    "Lambang_Badan_Pusat_Statistik__BPS__Indonesia_svg.webp",
]


# =========================================================
# 2. IKON SVG
# =========================================================
def svg(inner, size=22, color="white", sw=2):
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" '
        f'stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">{inner}</svg>'
    )


I_HOME = "<path d='M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z'/><polyline points='9 22 9 12 15 12 15 22'/>"
I_UPLOAD = "<polyline points='16 16 12 12 8 16'/><line x1='12' y1='12' x2='12' y2='21'/><path d='M20.39 18.39A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 3 16.3'/>"
I_SEARCH = "<circle cx='11' cy='11' r='8'/><line x1='21' y1='21' x2='16.65' y2='16.65'/>"
I_BARS = "<line x1='18' y1='20' x2='18' y2='10'/><line x1='12' y1='20' x2='12' y2='4'/><line x1='6' y1='20' x2='6' y2='14'/>"
I_TREND = "<polyline points='23 6 13.5 15.5 8.5 10.5 1 18'/><polyline points='17 6 23 6 23 12'/>"
I_PIE = "<path d='M21.21 15.89A10 10 0 1 1 8 2.83'/><path d='M22 12A10 10 0 0 0 12 2v10z'/>"
I_MONITOR = "<rect x='2' y='3' width='20' height='14' rx='2' ry='2'/><line x1='8' y1='21' x2='16' y2='21'/><line x1='12' y1='17' x2='12' y2='21'/>"
I_DOWNLOAD = "<path d='M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4'/><polyline points='7 10 12 15 17 10'/><line x1='12' y1='15' x2='12' y2='3'/>"
I_CAL = "<rect x='3' y='4' width='18' height='18' rx='2' ry='2'/><line x1='16' y1='2' x2='16' y2='6'/><line x1='8' y1='2' x2='8' y2='6'/><line x1='3' y1='10' x2='21' y2='10'/>"
I_BOX = "<path d='M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z'/><polyline points='3.27 6.96 12 12.01 20.73 6.96'/><line x1='12' y1='22.08' x2='12' y2='12'/>"
I_USER = "<path d='M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2'/><circle cx='12' cy='7' r='4'/>"
I_DOWN = "<line x1='12' y1='5' x2='12' y2='19'/><polyline points='19 12 12 19 5 12'/>"
I_RIGHT = "<line x1='5' y1='12' x2='19' y2='12'/><polyline points='12 5 19 12 12 19'/>"
I_BULB = "<path d='M9 18h6'/><path d='M10 22h4'/><path d='M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.3 1 2.1V17h6v-.2c0-.8.4-1.6 1-2.1A7 7 0 0 0 12 2z'/>"

# Ikon menu sidebar (urutan sama dengan MENU)
NAV_ICONS = [I_HOME, I_UPLOAD, I_SEARCH, I_BARS, I_TREND, I_PIE, I_MONITOR, I_DOWNLOAD]


def nav_icon_css():
    rules = []
    for i, inner in enumerate(NAV_ICONS, start=1):
        icon = (
            "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' "
            "stroke='black' stroke-width='2' stroke-linecap='round' "
            "stroke-linejoin='round'>" + inner + "</svg>"
        )
        url = "data:image/svg+xml," + quote(icon)
        rules.append(
            '[data-testid="stSidebar"] [role="radiogroup"] > :nth-child('
            + str(i)
            + ') p::before{-webkit-mask-image:url("' + url
            + '");mask-image:url("' + url + '");}'
        )
    return "<style>" + "\n".join(rules) + "</style>"


# =========================================================
# 3. DESAIN APLIKASI (CSS)
# =========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:ital,wght@0,400;0,500;0,600;0,700;0,800;1,700;1,800&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Dancing+Script:wght@600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

.stApp {
    background: #F1F5FB;
    color: #142D50;
}

[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }

.block-container {
    max-width: 1500px;
    padding-top: 1rem;
    padding-bottom: 2.5rem;
}

/* ---------------- SIDEBAR ---------------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #05193A 0%, #0A3068 100%);
}
[data-testid="stSidebar"] * { color: white; }
[data-testid="stSidebar"] hr { border-color: #ffffff2b; }
[data-testid="stSidebarUserContent"] { padding-top: 1.2rem; }

.brand {
    display: flex;
    flex-direction: row;
    align-items: center;
    gap: 11px;
    margin: 0 0 26px;
}
.brand img {
    width: 56px;
    height: auto;
    object-fit: contain;
    flex-shrink: 0;
}
.brand-name {
    font-size: 12px;
    font-weight: 800;
    line-height: 1.35;
    letter-spacing: .3px;
}
.brand-city {
    font-size: 13px;
    font-style: italic;
    font-weight: 500;
}
.side-title { margin-bottom: 26px; }
.side-logo {
    font-size: 27px;
    font-weight: 800;
    letter-spacing: 1.5px;
    line-height: 1.2;
}
.side-caption {
    color: #D6E8FA;
    font-size: 12.5px;
    margin-bottom: 4px;
}

[data-testid="stSidebar"] [role="radiogroup"] { gap: 4px; }

/* item menu (Streamlit baru: stRadioOption, versi lama: label baseweb) */
[data-testid="stSidebar"] [data-testid="stRadioOption"],
[data-testid="stSidebar"] label[data-baseweb="radio"] {
    width: 100%;
    margin: 0;
    padding: 11px 13px;
    border-radius: 10px;
    cursor: pointer;
    transition: background .15s;
    display: flex;
    align-items: center;
    box-sizing: border-box;
}

/* sembunyikan lingkaran radio */
[data-testid="stSidebar"] [data-testid="stRadioOption"] div:not(:has([data-testid="stMarkdownContainer"])):not([data-testid="stMarkdownContainer"]) {
    display: none !important;
}
[data-testid="stSidebar"] label[data-baseweb="radio"] > div:first-child:not(:has([data-testid="stMarkdownContainer"])) {
    display: none !important;
}

[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover,
[data-testid="stSidebar"] label[data-baseweb="radio"]:hover {
    background: #ffffff1a;
}

/* item aktif */
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] {
    background: linear-gradient(90deg, #1769E0, #2D8CE5);
    box-shadow: 0 6px 16px #1769e04d;
}
[data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) {
    background: linear-gradient(90deg, #1769E0, #2D8CE5);
    box-shadow: 0 6px 16px #1769e04d;
}

[data-testid="stSidebar"] [role="radiogroup"] p {
    font-size: 13px;
    font-weight: 600;
    display: flex;
    align-items: center;
    line-height: 1.3;
    margin: 0;
}
[data-testid="stSidebar"] [role="radiogroup"] p::before {
    content: "";
    display: inline-block;
    width: 18px;
    height: 18px;
    margin-right: 12px;
    background-color: #ffffff;
    -webkit-mask-repeat: no-repeat;
    mask-repeat: no-repeat;
    -webkit-mask-position: center;
    mask-position: center;
    -webkit-mask-size: contain;
    mask-size: contain;
    flex-shrink: 0;
}

/* lebar sidebar tetap saat terbuka */
[data-testid="stSidebar"][aria-expanded="true"] {
    min-width: 270px;
    max-width: 270px;
    width: 270px;
}
[data-testid="stSidebarUserContent"] {
    padding-top: 1.4rem;
    padding-bottom: 0;
    overflow-x: hidden;
}
/* bungkus sidebar: footer menempel di bawah */
.st-key-side_wrap {
    min-height: calc(100vh - 6rem);
    display: flex;
    flex-direction: column;
}
.st-key-side_foot { margin-top: auto; }
.slogan {
    font-family: 'Dancing Script', cursive;
    font-size: 23px;
    font-weight: 700;
    line-height: 1.2;
    color: #ffffff;
    padding-left: 2px;
}
.swoosh { display: block; width: 205px; height: auto; margin: 2px 0 0 0; }
.side-bld {
    display: block;
    width: calc(100% + 3rem);
    max-width: none;
    height: auto;
    margin: 6px -1.5rem 0;
}

/* ---------------- TOP BAR ---------------- */
.st-key-top_search [data-baseweb="input"] {
    border-radius: 999px;
    background: white;
    border: 1px solid #DCE6F3;
    box-shadow: 0 4px 14px #0b32600d;
}
.st-key-top_search [data-baseweb="base-input"] {
    background: transparent;
}
.st-key-top_search input {
    padding-left: 20px;
    font-size: 13px;
    color: #142D50;
}
.period-badge {
    background: #DCEBFF;
    border-radius: 14px;
    padding: 9px 16px;
    display: flex;
    align-items: center;
    gap: 11px;
    font-size: 11px;
    color: #2A4C7C;
    line-height: 1.3;
}
.period-badge b {
    display: block;
    font-size: 13px;
    color: #08264B;
}
.avatar {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: #2D6FD3;
    display: flex;
    align-items: center;
    justify-content: center;
}

/* ---------------- HERO BERANDA ---------------- */
.home-hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(110deg, #061E40 0%, #0A3268 52%, #1479C9 100%);
    border-radius: 18px;
    padding: 26px 34px;
    color: white;
    min-height: 310px;
    margin: 4px 0 18px;
    box-shadow: 0 12px 30px #0b37651f;
}
.hh-content {
    position: relative;
    z-index: 2;
    max-width: 52%;
}
.hh-brand {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 14px;
}
.hh-brand img { height: 40px; width: auto; }
.hh-brand b {
    display: block;
    font-size: 10px;
    letter-spacing: .3px;
    line-height: 1.3;
}
.hh-brand i { font-size: 11px; }
.hh-title {
    font-size: clamp(44px, 5.2vw, 66px);
    font-weight: 800;
    font-style: italic;
    letter-spacing: 1px;
    line-height: 1;
    color: white;
}
.hh-sub {
    font-size: 19px;
    font-weight: 500;
    margin: 6px 0 20px;
    color: #E7F3FF;
}
.hh-tag {
    font-size: clamp(17px, 1.7vw, 23px);
    font-weight: 800;
    line-height: 1.35;
    margin-bottom: 12px;
}
.hh-tag span { color: #5DB8FF; }
.home-hero p {
    font-size: 12.5px;
    color: #D6E9FB;
    line-height: 1.75;
    max-width: 500px;
    margin: 0;
}
.hh-art {
    position: absolute;
    right: 0;
    top: 0;
    width: 56%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: flex-end;
}
.hh-art svg { width: 100%; height: 100%; }

/* ---------------- HERO HALAMAN LAIN ---------------- */
.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(115deg, #061E40 0%, #0C3970 60%, #1479C9 100%);
    padding: 30px 34px;
    border-radius: 18px;
    color: white;
    margin: 4px 0 22px;
    min-height: 190px;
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
    margin-bottom: 10px;
}
.hero h1 {
    color: white;
    font-size: clamp(30px, 3.6vw, 44px);
    line-height: 1.15;
    font-weight: 800;
    margin: 0 0 10px;
    padding: 0;
}
.hero p {
    color: #E2F1FF;
    font-size: 13.5px;
    line-height: 1.8;
    max-width: 620px;
    margin: 0;
}
.hero-art {
    position: absolute;
    right: 25px;
    top: 0;
    width: 32%;
    max-width: 360px;
    opacity: .95;
}

/* ---------------- KARTU STATISTIK ---------------- */
.stat-card {
    background: white;
    border: 1px solid #E1EAF6;
    border-radius: 14px;
    padding: 16px 20px;
    display: flex;
    align-items: center;
    gap: 16px;
    box-shadow: 0 4px 14px #0b32600a;
}
.stat-icon {
    width: 50px;
    height: 50px;
    border-radius: 50%;
    background: linear-gradient(135deg, #1E6FD9, #3AA0F5);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}
.stat-label {
    font-size: 12px;
    color: #506583;
    font-weight: 600;
}
.stat-value {
    font-size: 26px;
    font-weight: 800;
    color: #08264B;
    line-height: 1.2;
}
.stat-value span {
    font-size: 12px;
    font-weight: 500;
    color: #687C98;
}

/* ---------------- LAYANAN ---------------- */
.st-key-svc_wrap {
    background: white;
    border: 1px solid #E1EAF6;
    border-radius: 14px;
    padding: 14px 18px 18px;
    box-shadow: 0 4px 14px #0b32600a;
    margin-top: 6px;
}
.svc-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 4px;
}
.svc-title {
    display: flex;
    align-items: center;
    gap: 9px;
    font-size: 16px;
    font-weight: 800;
    color: #08264B;
}
.svc-title .dot {
    width: 11px;
    height: 11px;
    border-radius: 3px;
    background: #1769C2;
}
.svc-note { font-size: 11px; color: #687C98; }

.svc-card {
    border-radius: 11px;
    padding: 16px;
    display: flex;
    align-items: center;
    gap: 12px;
    color: white;
    min-height: 80px;
    transition: transform .18s, box-shadow .18s;
}
.svc-card.c1 { background: linear-gradient(135deg, #0E3A73, #1C56A5); }
.svc-card.c2 { background: linear-gradient(135deg, #1769C8, #2B8AE8); }
.svc-card.c3 { background: linear-gradient(135deg, #2C8FEA, #52AEF7); }
.svc-card.c4 { background: linear-gradient(135deg, #5B5BD6, #8269E6); }
.svc-text b {
    display: block;
    font-size: 14px;
    font-weight: 800;
    color: white;
}
.svc-text small {
    font-size: 11px;
    color: #ffffffe6;
}
.svc-arrow {
    margin-left: auto;
    width: 25px;
    height: 25px;
    border-radius: 50%;
    background: white;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

/* tombol transparan menutupi seluruh kartu layanan */
[class*="st-key-svc_card"] { position: relative; }
[class*="st-key-svc_card"] div[data-testid="stButton"] {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    z-index: 5;
}
[class*="st-key-svc_card"] div[data-testid="stButton"] button {
    width: 100% !important;
    height: 100% !important;
    opacity: 0 !important;
    cursor: pointer;
}
[class*="st-key-svc_card"]:hover .svc-card {
    transform: translateY(-3px);
    box-shadow: 0 10px 22px #0a32602e;
}

/* ---------------- PANEL BAWAH ---------------- */
.st-key-card_chart, .st-key-card_about {
    background: white;
    border: 1px solid #E1EAF6;
    border-radius: 14px;
    padding: 16px 20px 12px;
    box-shadow: 0 4px 14px #0b32600a;
}
.st-key-card_about {
    background: linear-gradient(135deg, #ffffff 45%, #EAF3FF 100%);
}
.panel-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 6px;
}
.panel-title {
    display: flex;
    align-items: center;
    gap: 9px;
    font-size: 15px;
    font-weight: 800;
    color: #08264B;
}
.legend {
    display: flex;
    gap: 14px;
    font-size: 11px;
    color: #506583;
}
.legend i {
    display: inline-block;
    width: 9px;
    height: 9px;
    border-radius: 2px;
    margin-right: 5px;
}
.about-text {
    font-size: 12.5px;
    line-height: 1.85;
    color: #3A4F6E;
    margin: 10px 0 14px;
}
.st-key-card_about [data-testid="stPopover"] button {
    background: #0B2A57;
    color: white;
    border-radius: 999px;
    border: 1px solid #0B2A57;
    font-weight: 700;
    font-size: 12.5px;
    padding: 6px 18px;
}

/* ---------------- UMUM ---------------- */
.section-title {
    font-size: 20px;
    font-weight: 800;
    color: #08264B;
    margin: 24px 0 12px;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #DCE6F3;
    border-radius: 14px;
    padding: 16px;
    box-shadow: 0 4px 14px #0b32600a;
}
div[data-testid="stMetric"] label { color: #687C98; font-weight: 600; }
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

@media (max-width: 900px) {
    .hh-content { max-width: 100%; }
    .hh-art, .hero-art { display: none; }
    .home-hero, .hero { padding: 24px 20px; }
    .svc-head { flex-direction: column; align-items: flex-start; gap: 4px; }
}
</style>
""", unsafe_allow_html=True)

st.markdown(nav_icon_css(), unsafe_allow_html=True)


# =========================================================
# 4. FUNGSI UMUM
# =========================================================
def get_logo_base64():
    """Cari file logo di folder aplikasi lalu ubah menjadi base64."""
    base_dir = Path(__file__).parent

    for name in LOGO_CANDIDATES:
        path = base_dir / name
        if path.exists():
            return base64.b64encode(path.read_bytes()).decode()

    return None


LOGO_B64 = get_logo_base64()


def logo_img(alt_text="Logo BPS"):
    if not LOGO_B64:
        return ""
    return f'<img src="data:image/webp;base64,{LOGO_B64}" alt="{alt_text}">'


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


def label_series(periods):
    """Label periode berbahasa Indonesia, mis. 'Juli 2025'."""
    p = pd.to_datetime(periods, errors="coerce")
    names = p.dt.month.map(
        lambda m: MONTHS[int(m) - 1] if pd.notna(m) else ""
    )
    years = p.dt.year.astype("Int64").astype(str)
    return (names + " " + years).where(p.notna(), "")


def fmt_period(value):
    ts = pd.Timestamp(value)
    return f"{MONTHS[ts.month - 1]} {ts.year}"


def short_label(value):
    ts = pd.Timestamp(value)
    return f"{MONTHS_SHORT[ts.month - 1]} {ts.year}"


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

    df["Periode"] = pd.to_datetime(df["Periode"], errors="coerce")
    df["Periode Label"] = label_series(df["Periode"])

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
        general = df[df["Kode Komoditas"].astype(str) == "0"].copy()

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
        found = general[general["Periode"] == pd.to_datetime(chosen)]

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
            result.append(f"Data inflasi {label} {month} belum tersedia.")
        elif value > 0:
            result.append(
                f"Pada {month}, terjadi inflasi {label} sebesar {fmt_pct(value)}."
            )
        elif value < 0:
            result.append(
                f"Pada {month}, terjadi deflasi {label} sebesar {fmt_pct(abs(value))}."
            )
        else:
            result.append(f"Pada {month}, perubahan harga {label} stabil.")

    return result


def finish_chart(chart):
    return (
        chart
        .configure_view(stroke=None)
        .configure_axis(
            labelColor=GREY,
            titleColor=GREY,
            gridColor="#E8EEF7",
            domain=False,
            tickColor="#E8EEF7"
        )
        .configure_legend(labelColor=GREY, titleColor=GREY)
    )


# =========================================================
# 5. MEMBACA FILE EXCEL BPS
# =========================================================
def parse_workbook(file_bytes):
    book = pd.ExcelFile(BytesIO(file_bytes))

    frames = []
    errors = []

    for sheet in book.sheet_names:
        raw = pd.read_excel(book, sheet_name=sheet, header=None)

        header_row = None

        for i in range(min(50, len(raw))):
            values = [norm_col(x) for x in raw.iloc[i].tolist()]

            if (
                "tahun" in values
                and "nama komoditas" in values
                and "flag" in values
            ):
                header_row = i
                break

        if header_row is None:
            errors.append(f"Sheet {sheet}: header tidak ditemukan.")
            continue

        df = pd.read_excel(book, sheet_name=sheet, header=header_row)
        df.columns = [str(c).strip() for c in df.columns]

        lookup = {norm_col(c): c for c in df.columns}

        missing = [c for c in REQUIRED if norm_col(c) not in lookup]

        if missing:
            errors.append(
                f"Sheet {sheet}: kolom tidak ditemukan: " + ", ".join(missing)
            )
            continue

        df = df[[lookup[norm_col(c)] for c in REQUIRED]].copy()
        df.columns = REQUIRED

        df = df.dropna(subset=["Tahun", "Bulan", "Nama Komoditas"])
        df = clean_numeric(df)
        df = df.dropna(subset=["Tahun", "Bulan"])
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
        df["Periode Label"] = label_series(df["Periode"])

        frames.append(df)

    if not frames:
        raise ValueError(
            "Tidak ditemukan tabel Excel BPS yang sesuai. " + " ".join(errors)
        )

    return pd.concat(frames, ignore_index=True), errors


# =========================================================
# 6. EKSPOR EXCEL
# =========================================================
def dataframe_to_excel(df, sheet_name="Data SIHARGA"):
    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:

        df.to_excel(writer, index=False, sheet_name=sheet_name)

        ws = writer.sheets[sheet_name]
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions

        for cells in ws.columns:
            letter = cells[0].column_letter

            max_length = max(
                [len(str(c.value)) for c in cells if c.value is not None] + [12]
            )

            ws.column_dimensions[letter].width = min(max_length + 2, 35)

    output.seek(0)
    return output.getvalue()


# =========================================================
# 7. KOMPONEN TAMPILAN
# =========================================================
def build_home_art():
    bars = ""
    heights = [48, 72, 98, 128, 158, 190, 226]
    for i, h in enumerate(heights):
        x = 215 + i * 36
        bars += (
            f'<rect x="{x}" y="{282 - h}" width="26" height="{h}" rx="3" '
            f'fill="url(#gb)" opacity="{0.78 + i * 0.03:.2f}"/>'
        )

    mini = ""
    for i, h in enumerate([18, 26, 22, 34, 30, 42]):
        mini += (
            f'<rect x="{92 + i * 14}" y="{250 - h}" width="9" height="{h}" '
            f'rx="1.5" fill="#59C8FF"/>'
        )

    tower_windows = "".join(
        f'<rect x="{531 + (i % 2) * 9}" y="{132 + (i // 2) * 22}" width="5" height="11" fill="#7FB0E0"/>'
        for i in range(8)
    )
    base_windows = "".join(
        f'<rect x="{480 + i * 16}" y="248" width="8" height="22" fill="#3E78B8"/>'
        for i in range(8)
    )

    return f"""
    <svg viewBox="0 0 620 320" preserveAspectRatio="xMaxYMid meet" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="gb" x1="0" y1="1" x2="0" y2="0">
          <stop offset="0" stop-color="#1769C2"/>
          <stop offset="1" stop-color="#6CCBFF"/>
        </linearGradient>
        <linearGradient id="ga" x1="0" y1="1" x2="1" y2="0">
          <stop offset="0" stop-color="#58B8FF" stop-opacity=".15"/>
          <stop offset="1" stop-color="#EAF6FF"/>
        </linearGradient>
      </defs>
      <path d="M110 60 C150 30 210 40 245 70 C275 95 320 80 350 110 C380 140 360 190 320 215 C280 240 250 230 215 250 C175 272 120 250 95 215 C70 180 90 150 85 120 C80 95 90 75 110 60Z"
            fill="#ffffff" opacity=".07" stroke="#7CC4FF" stroke-opacity=".35" stroke-width="1.5"/>
      {bars}
      <path d="M170 235 C270 205 360 135 478 62" fill="none" stroke="url(#ga)" stroke-width="9" stroke-linecap="round"/>
      <polygon points="506,45 488.4,73.5 472.6,48" fill="#EAF6FF"/>

      <rect x="70" y="150" width="200" height="120" rx="8" fill="#0A2A55" stroke="#CFE6FF" stroke-width="3"/>
      <rect x="82" y="162" width="176" height="96" rx="4" fill="#0E3B73"/>
      <rect x="90" y="170" width="50" height="5" rx="2" fill="#7CC4FF"/>
      {mini}
      <circle cx="222" cy="208" r="22" fill="#2D8CE5"/>
      <path d="M222 208 L222 186 A22 22 0 0 1 242 217 Z" fill="#F5A53C"/>
      <path d="M222 208 L242 217 A22 22 0 0 1 208 227 Z" fill="#59C8FF"/>
      <polygon points="50,274 292,274 278,288 64,288" fill="#D5E6F7"/>
      <rect x="150" y="274" width="60" height="4" rx="2" fill="#9FB9D6"/>

      <rect x="470" y="235" width="140" height="55" fill="#A9CBEA" opacity=".92"/>
      <rect x="466" y="228" width="148" height="8" fill="#6FA3D6"/>
      {base_windows}
      <rect x="525" y="120" width="24" height="112" fill="#D9ECFB"/>
      <rect x="521" y="170" width="32" height="5" fill="#B7D6F0"/>
      <polygon points="523,120 537,84 551,120" fill="#F2F9FF"/>
      <rect x="536" y="62" width="2" height="24" fill="#D9ECFB"/>
      {tower_windows}
    </svg>
    """


def home_hero():
    st.markdown(
        f"""
        <div class="home-hero">
            <div class="hh-content">
                <div class="hh-brand">
                    {logo_img()}
                    <div>
                        <b>BADAN PUSAT STATISTIK</b>
                        <i>Kota Bengkulu</i>
                    </div>
                </div>
                <div class="hh-title">SIHARGA</div>
                <div class="hh-sub">Sistem Informasi Harga</div>
                <div class="hh-tag">
                    Memahami Perkembangan <span>Harga</span>,<br>
                    Membangun Informasi yang <span>Akurat</span>.
                </div>
                <p>Akses informasi Indeks Harga Konsumen, inflasi, deflasi,
                dan perkembangan harga komoditas di Kota Bengkulu dalam satu platform.</p>
            </div>
            <div class="hh-art">{build_home_art()}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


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
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)


def empty_message():
    st.info(
        "Belum ada data. Silakan unggah file Excel melalui menu Upload & Gabung Data Excel."
    )


def period_options(df):
    return sorted(df["Periode"].dropna().unique())


def stat_card(icon_inner, label, value, unit=""):
    unit_html = f" <span>{unit}</span>" if unit else ""
    return f"""
    <div class="stat-card">
        <div class="stat-icon">{svg(icon_inner, 24)}</div>
        <div>
            <div class="stat-label">{label}</div>
            <div class="stat-value">{value}{unit_html}</div>
        </div>
    </div>
    """


def go_to(target):
    st.session_state.menu = target


def on_top_search():
    if st.session_state.get("top_search", "").strip():
        st.session_state.menu = M_SEARCH


def show_andil_table(items, positive=True):
    if positive:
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
            result[["Nama Komoditas", "IHK", "Inflasi MtM", "Andil MtM"]],
            hide_index=True,
            use_container_width=True
        )


# =========================================================
# 8. SESSION STATE
# =========================================================
if "all_data" not in st.session_state:
    st.session_state.all_data = pd.DataFrame(
        columns=REQUIRED + ["Periode", "Periode Label"]
    )

if "loaded_files" not in st.session_state:
    st.session_state.loaded_files = []

if "menu" not in st.session_state:
    st.session_state.menu = M_HOME


# =========================================================
# 9. SIDEBAR DAN NAVIGASI
# =========================================================
def build_side_building():
    wins = ""
    for row in range(4):
        for col in range(14):
            x = 18 + col * 20
            y = 56 + row * 14
            wins += f'<rect x="{x}" y="{y}" width="9" height="7" fill="#1B4F9C" opacity=".55"/>'

    tower = ""
    for row in range(5):
        tower += f'<rect x="136" y="{24 + row * 13}" width="8" height="7" fill="#1B4F9C" opacity=".55"/>'
        tower += f'<rect x="156" y="{24 + row * 13}" width="8" height="7" fill="#1B4F9C" opacity=".55"/>'

    return f"""
    <svg class="side-bld" viewBox="0 0 300 120" preserveAspectRatio="xMidYMax slice" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="fadeTop" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stop-color="#0A3068" stop-opacity="1"/>
          <stop offset="0.55" stop-color="#0A3068" stop-opacity="0"/>
        </linearGradient>
      </defs>
      <g fill="#9CC3EE" opacity=".6">
        <rect x="0" y="52" width="300" height="68"/>
        <rect x="124" y="14" width="52" height="106"/>
        <polygon points="120,14 150,2 180,14"/>
        <rect x="8" y="46" width="284" height="8"/>
      </g>
      {wins}
      {tower}
      <rect x="0" y="0" width="300" height="70" fill="url(#fadeTop)"/>
    </svg>
    """


with st.sidebar:

    with st.container(key="side_wrap"):

        st.markdown(
            f"""
            <div class="brand">
                {logo_img()}
                <div>
                    <div class="brand-name">BADAN PUSAT STATISTIK</div>
                    <div class="brand-city">Kota Bengkulu</div>
                </div>
            </div>
            <div class="side-title">
                <div class="side-logo">SIHARGA</div>
                <div class="side-caption">Sistem Informasi Harga</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        menu = st.radio(
            "MENU UTAMA",
            MENU,
            key="menu",
            label_visibility="collapsed"
        )

        with st.container(key="side_foot"):
            st.markdown(
                f"""
                <div class="slogan">Data Berkualitas<br>untuk Indonesia Maju</div>
                <svg class="swoosh" viewBox="0 0 240 26" xmlns="http://www.w3.org/2000/svg">
                  <defs>
                    <linearGradient id="sw" x1="0" y1="0" x2="1" y2="0">
                      <stop offset="0" stop-color="#F5A53C"/>
                      <stop offset="1" stop-color="#FFD36E"/>
                    </linearGradient>
                  </defs>
                  <path d="M4 22 C60 5 150 0 236 10 C150 9 62 15 4 22 Z" fill="url(#sw)"/>
                </svg>
                {build_side_building()}
                """,
                unsafe_allow_html=True
            )


data = prepare_data(st.session_state.all_data.copy())
has_data = not data.empty
latest = get_latest(data) if has_data else None


# =========================================================
# 10. BAR ATAS (PENCARIAN, PERIODE, AVATAR)
# =========================================================
top1, top2, top3 = st.columns([6, 2.4, 0.6], vertical_alignment="center")

with top1:
    st.text_input(
        "Pencarian",
        key="top_search",
        placeholder="Cari data harga, komoditas, atau periode...",
        label_visibility="collapsed",
        on_change=on_top_search
    )

with top2:
    badge_value = period_name(latest) if latest is not None else "Belum ada data"
    st.markdown(
        f"""
        <div class="period-badge">
            {svg(I_CAL, 22, "#1B4F9C")}
            <div>Periode Terbaru:<b>{badge_value}</b></div>
        </div>
        """,
        unsafe_allow_html=True
    )

with top3:
    st.markdown(
        f'<div class="avatar">{svg(I_USER, 20)}</div>',
        unsafe_allow_html=True
    )


# =========================================================
# 11. BERANDA
# =========================================================
if menu == M_HOME:

    home_hero()

    if has_data:
        n_period = data["Periode"].nunique()
        items_only = data[data["Flag"] == 3]
        n_items = (
            items_only["Nama Komoditas"].nunique()
            if not items_only.empty
            else data["Nama Komoditas"].nunique()
        )
        latest_text = period_name(latest) if latest is not None else "—"
    else:
        n_period, n_items, latest_text = 0, 0, "—"

    s1, s2, s3 = st.columns(3)
    s1.markdown(stat_card(I_BARS, "Jumlah Periode", n_period, "Periode"), unsafe_allow_html=True)
    s2.markdown(stat_card(I_BOX, "Jumlah Komoditas", n_items, "Komoditas"), unsafe_allow_html=True)
    s3.markdown(stat_card(I_CAL, "Periode Terbaru", latest_text), unsafe_allow_html=True)

    if not has_data:
        st.info(
            "Selamat datang di SIHARGA. Silakan unggah data Excel melalui menu "
            "Upload & Gabung Data Excel untuk mulai menggunakan layanan."
        )

    # ---------- Layanan SIHARGA ----------
    services = [
        ("c1", I_TREND, "Data IHK", "Indeks Harga Konsumen", M_IHK),
        ("c2", I_TREND, "Inflasi", "Perkembangan Inflasi", M_RATE),
        ("c3", I_DOWN, "Deflasi", "Perkembangan Deflasi", M_RATE),
        ("c4", I_PIE, "Analisis Harga", "Analisis dan Insight", M_ANALYSIS),
    ]

    with st.container(key="svc_wrap"):

        st.markdown(
            """
            <div class="svc-head">
                <div class="svc-title"><span class="dot"></span>Layanan SIHARGA</div>
                <div class="svc-note">Akses cepat untuk informasi harga terkini</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        cols = st.columns(4)

        for i, (cls, icon, title, sub, target) in enumerate(services):
            with cols[i]:
                with st.container(key=f"svc_card_{i}"):
                    st.markdown(
                        f"""
                        <div class="svc-card {cls}">
                            {svg(icon, 30)}
                            <div class="svc-text"><b>{title}</b><small>{sub}</small></div>
                            <div class="svc-arrow">{svg(I_RIGHT, 14, "#0B2A57", 2.6)}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    st.button(
                        f"Buka {title}",
                        key=f"go_{i}",
                        on_click=go_to,
                        args=(target,)
                    )

    st.write("")

    # ---------- Grafik + Tentang ----------
    left, right = st.columns([1.35, 1])

    with left:
        with st.container(key="card_chart"):

            st.markdown(
                f"""
                <div class="panel-head">
                    <div class="panel-title">{svg(I_BARS, 18, BLUE, 2.4)}Inflasi dan Deflasi Kota Bengkulu</div>
                    <div class="legend">
                        <span><i style="background:{BLUE}"></i>Inflasi</span>
                        <span><i style="background:{RED}"></i>Deflasi</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            chart_src = pd.DataFrame()

            if has_data:
                g = get_general(data).copy()
                g["Inflasi MtM"] = pd.to_numeric(g["Inflasi MtM"], errors="coerce")
                chart_src = g.dropna(subset=["Periode", "Inflasi MtM"]).tail(12)

            if chart_src.empty:
                st.info("Grafik akan tampil setelah data Excel diunggah.")
            else:
                chart_src = chart_src.copy()
                multi_year = chart_src["Tahun"].nunique() > 1

                chart_src["Label"] = chart_src["Periode"].apply(
                    short_label if multi_year
                    else (lambda x: MONTHS_SHORT[pd.Timestamp(x).month - 1])
                )
                chart_src["Arah"] = chart_src["Inflasi MtM"].apply(
                    lambda x: "Inflasi" if x >= 0 else "Deflasi"
                )

                bars = alt.Chart(chart_src).mark_bar(
                    size=26,
                    cornerRadiusTopLeft=4,
                    cornerRadiusTopRight=4
                ).encode(
                    x=alt.X(
                        "Label:N",
                        sort=list(chart_src["Label"]),
                        title=None,
                        axis=alt.Axis(labelAngle=0, ticks=False)
                    ),
                    y=alt.Y("Inflasi MtM:Q", title=None),
                    color=alt.Color(
                        "Arah:N",
                        scale=alt.Scale(
                            domain=["Inflasi", "Deflasi"],
                            range=[BLUE, RED]
                        ),
                        legend=None
                    ),
                    tooltip=[
                        alt.Tooltip("Periode Label:N", title="Periode"),
                        alt.Tooltip("Inflasi MtM:Q", title="Inflasi MtM (%)", format=".2f")
                    ]
                )

                zero = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(
                    color="#9FB0C8"
                ).encode(y="y:Q")

                st.altair_chart(
                    finish_chart(alt.layer(bars, zero).properties(height=240)),
                    use_container_width=True
                )

    with right:
        with st.container(key="card_about"):

            st.markdown(
                f"""
                <div class="panel-title">{svg(I_BULB, 20, "#F2A81D", 2.2)}Tentang SIHARGA</div>
                <div class="about-text">
                    SIHARGA adalah aplikasi informasi harga yang dikembangkan oleh
                    Badan Pusat Statistik (BPS) Kota Bengkulu untuk memberikan data
                    yang akurat, terkini, dan mudah diakses oleh masyarakat,
                    pemerintah, dan pemangku kepentingan.
                </div>
                """,
                unsafe_allow_html=True
            )

            with st.popover("Pelajari Lebih Lanjut  →"):
                st.markdown(
                    """
**Apa yang bisa dilakukan di SIHARGA?**

- Mengunggah dan menggabungkan file Excel IHK dari BPS.
- Mencari komoditas, kelompok pengeluaran, dan periode tertentu.
- Melihat IHK, inflasi (MtM, YtD, YoY), dan deflasi.
- Menganalisis andil komoditas terhadap inflasi dan deflasi.
- Mengunduh laporan dan hasil pencarian dalam format Excel.

**Istilah singkat**

- **MtM**: perubahan dibanding bulan sebelumnya.
- **YtD**: perubahan dibanding Desember tahun sebelumnya.
- **YoY**: perubahan dibanding bulan yang sama tahun sebelumnya.
- **Andil**: sumbangan suatu komoditas terhadap inflasi atau deflasi.
                    """
                )

    # ---------- Ringkasan (jika data tersedia) ----------
    if has_data and latest is not None:

        section("Ringkasan Periode Terbaru")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("IHK Umum", fmt_num(latest["IHK"]))
        c2.metric("Inflasi MtM", fmt_pct(latest["Inflasi MtM"]))
        c3.metric("Inflasi YtD", fmt_pct(latest["Inflasi YtD"]))
        c4.metric("Inflasi YoY", fmt_pct(latest["Inflasi YoY"]))

        with st.container(border=True):
            for sentence in analysis_text(data):
                st.write("• " + sentence)

        section("Komoditas dengan Andil Terbesar")

        latest_rows = data[
            (data["Periode"] == latest["Periode"]) & (data["Flag"] == 3)
        ].copy()

        latest_rows["Andil MtM"] = pd.to_numeric(
            latest_rows["Andil MtM"], errors="coerce"
        )
        latest_rows = latest_rows.dropna(subset=["Andil MtM"])

        positive = latest_rows[latest_rows["Andil MtM"] > 0].nlargest(5, "Andil MtM")
        negative = latest_rows[latest_rows["Andil MtM"] < 0].nsmallest(5, "Andil MtM")

        a, b = st.columns(2)

        with a:
            st.markdown("**Pendorong inflasi**")
            st.dataframe(
                positive[["Nama Komoditas", "Inflasi MtM", "Andil MtM"]],
                hide_index=True,
                use_container_width=True
            )

        with b:
            st.markdown("**Pendorong deflasi**")
            st.dataframe(
                negative[["Nama Komoditas", "Inflasi MtM", "Andil MtM"]],
                hide_index=True,
                use_container_width=True
            )


# =========================================================
# 12. UPLOAD & GABUNG DATA EXCEL
# =========================================================
elif menu == M_UPLOAD:

    hero(
        "Upload & Gabung Data Excel",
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
                parsed, warnings = parse_workbook(uploaded.getvalue())

                st.session_state.all_data = pd.concat(
                    [st.session_state.all_data, parsed],
                    ignore_index=True
                )

                st.session_state.loaded_files.append(uploaded.name)

                st.success(f"{uploaded.name}: {len(parsed)} baris berhasil dibaca.")

                for warning in warnings:
                    st.warning(warning)

            except Exception as error:
                st.error(f"Gagal membaca {uploaded.name}: {error}")

    if not st.session_state.all_data.empty:

        combined = prepare_data(st.session_state.all_data.copy())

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
# 13. PENCARIAN SELURUH DATA
# =========================================================
elif menu == M_SEARCH:

    hero(
        "Pencarian Seluruh Data",
        "Temukan informasi komoditas, kelompok pengeluaran, kode, periode, IHK, inflasi, dan andil."
    )

    if not has_data:
        empty_message()

    else:

        query = st.session_state.get("top_search", "").strip()

        if query:
            st.caption(f"Kata kunci dari kolom pencarian di atas: **{query}**")
        else:
            st.caption(
                "Ketik kata kunci di kolom pencarian bagian atas, "
                "atau gunakan filter di bawah."
            )

        col1, col2 = st.columns(2)

        periods = period_options(data)

        period_labels = {fmt_period(p): p for p in periods}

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
            result = result[result["Periode"] == period_labels[chosen_period]]

        flag_map = {
            "IHK Umum": 0,
            "Kelompok Pengeluaran": 1,
            "Subkelompok": 2,
            "Rincian Komoditas": 3
        }

        if chosen_category in flag_map:
            result = result[result["Flag"] == flag_map[chosen_category]]

        if query:

            search_columns = [
                "Nama Komoditas", "Kode Komoditas",
                "Nama Kota", "Kode Kota", "Periode Label"
            ] + NUMERIC

            mask = pd.Series(False, index=result.index)

            for col in search_columns:
                if col in result.columns:
                    mask |= result[col].astype(str).str.contains(
                        query,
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
# 14. DATA IHK
# =========================================================
elif menu == M_IHK:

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
            index=len(periods) - 1,
            format_func=fmt_period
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

        search = st.text_input("Cari nama komoditas", key="ihk_search")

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
# 15. INFLASI DAN DEFLASI
# =========================================================
elif menu == M_RATE:

    hero(
        "Inflasi dan Deflasi",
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
                format_func=fmt_period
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
                (data["Periode"] == chosen) & (data["Flag"] == 3)
            ].copy()

            items["Andil MtM"] = pd.to_numeric(items["Andil MtM"], errors="coerce")

            tab_in, tab_de = st.tabs(["📈 Inflasi", "📉 Deflasi"])

            with tab_in:
                show_andil_table(items, positive=True)

            with tab_de:
                show_andil_table(items, positive=False)


# =========================================================
# 16. ANALISIS HARGA
# =========================================================
elif menu == M_ANALYSIS:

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
            format_func=fmt_period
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
                groups[["Nama Komoditas", "IHK", "Inflasi MtM", "Andil MtM"]],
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
                y=alt.Y("Nama Komoditas:N", sort="-x", title=None),
                color=alt.Color(
                    "Arah:N",
                    scale=alt.Scale(
                        domain=["Positif", "Negatif"],
                        range=[BLUE, RED]
                    ),
                    legend=None
                ),
                tooltip=["Nama Komoditas", "Inflasi MtM", "Andil MtM"]
            ).properties(height=350)

            st.altair_chart(finish_chart(group_chart), use_container_width=True)

        section("Komoditas dengan Andil Terbesar")

        items = items.dropna(subset=["Andil MtM"])

        if items.empty:
            st.info("Nilai andil komoditas belum tersedia.")

        else:

            positive = items[items["Andil MtM"] > 0].nlargest(10, "Andil MtM")
            negative = items[items["Andil MtM"] < 0].nsmallest(10, "Andil MtM")

            top = pd.concat(
                [positive, negative], ignore_index=True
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

            chart_data = pd.concat([positive, negative], ignore_index=True)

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
                y=alt.Y("Nama Komoditas:N", sort="-x", title=None),
                color=alt.Color(
                    "Arah:N",
                    scale=alt.Scale(
                        domain=["Inflasi", "Deflasi"],
                        range=[BLUE, RED]
                    ),
                    legend=alt.Legend(title="Kategori")
                ),
                tooltip=["Nama Komoditas", "Inflasi MtM", "Andil MtM", "Arah"]
            ).properties(height=max(300, len(chart_data) * 27))

            st.altair_chart(finish_chart(bar_chart), use_container_width=True)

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
# 17. VISUALISASI DATA
# =========================================================
elif menu == M_VISUAL:

    hero(
        "Visualisasi Data",
        "Grafik perkembangan IHK, inflasi, deflasi, dan andil komoditas Kota Bengkulu."
    )

    if not has_data:
        empty_message()

    else:

        general = get_general(data).copy()

        general["Periode"] = pd.to_datetime(general["Periode"], errors="coerce")

        for col in ["IHK", "Inflasi MtM", "Inflasi YtD", "Inflasi YoY"]:
            general[col] = pd.to_numeric(general[col], errors="coerce")

        general = general.dropna(subset=["Periode"]).sort_values("Periode")

        if general.empty:
            st.warning("Data IHK Umum tidak tersedia.")

        else:

            chart_data = general.copy()
            chart_data["Periode Label"] = chart_data["Periode"].apply(short_label)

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

                st.altair_chart(finish_chart(chart_ihk), use_container_width=True)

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
                    y=alt.Y("Persentase:Q", title="Persentase (%)"),
                    color=alt.Color("Ukuran:N", title="Indikator"),
                    tooltip=["Periode Label", "Ukuran", "Persentase"]
                ).properties(height=340)

                st.altair_chart(finish_chart(chart_inflasi), use_container_width=True)

            else:
                st.info("Data inflasi belum tersedia.")

            section("Andil Komoditas Periode Terbaru")

            latest_period = chart_data["Periode"].max()

            items = data[
                (data["Periode"] == latest_period) & (data["Flag"] == 3)
            ].copy()

            items["Andil MtM"] = pd.to_numeric(items["Andil MtM"], errors="coerce")
            items = items.dropna(subset=["Andil MtM"])

            if items.empty:
                st.info("Data andil komoditas belum tersedia.")

            else:

                positive = items[items["Andil MtM"] > 0].nlargest(10, "Andil MtM")
                negative = items[items["Andil MtM"] < 0].nsmallest(10, "Andil MtM")

                visual = pd.concat([positive, negative], ignore_index=True)

                visual["Arah"] = visual["Andil MtM"].apply(
                    lambda x: "Inflasi" if x > 0 else "Deflasi"
                )

                st.caption(f"Periode: {fmt_period(latest_period)}")

                chart = alt.Chart(visual).mark_bar(
                    cornerRadiusEnd=5
                ).encode(
                    x=alt.X("Andil MtM:Q", title="Andil MtM"),
                    y=alt.Y("Nama Komoditas:N", sort="-x", title=None),
                    color=alt.Color(
                        "Arah:N",
                        scale=alt.Scale(
                            domain=["Inflasi", "Deflasi"],
                            range=[BLUE, RED]
                        ),
                        title="Kategori"
                    ),
                    tooltip=["Nama Komoditas", "Andil MtM", "Arah"]
                ).properties(height=max(300, len(visual) * 27))

                st.altair_chart(finish_chart(chart), use_container_width=True)


# =========================================================
# 18. LAPORAN & UNDUHAN EXCEL
# =========================================================
elif menu == M_REPORT:

    hero(
        "Laporan & Unduhan Excel",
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
            ].sort_values(["Tahun", "Bulan"], ascending=False)

            section("Ringkasan Bulanan")

            st.dataframe(report, hide_index=True, use_container_width=True)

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
                format_func=fmt_period
            )

            section("Narasi Analisis")

            narratives = analysis_text(data, chosen)

            for sentence in narratives:
                st.write("• " + sentence)

            selected_items = data[
                (data["Periode"] == chosen) & (data["Flag"] == 3)
            ].copy()

            selected_items["Andil MtM"] = pd.to_numeric(
                selected_items["Andil MtM"], errors="coerce"
            )

            selected_items = selected_items.dropna(subset=["Andil MtM"])

            if not selected_items.empty:

                top_positive = selected_items.nlargest(10, "Andil MtM")
                top_negative = selected_items.nsmallest(10, "Andil MtM")

                top = pd.concat(
                    [top_positive, top_negative], ignore_index=True
                ).drop_duplicates(subset=["Kode Komoditas"])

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
# 19. FOOTER
# =========================================================
st.markdown("""
<div class="footer">
    © 2026 SIHARGA · BPS Kota Bengkulu · tampilan v2
    <br>
    Sistem Informasi Harga dan Analisis IHK
</div>
""", unsafe_allow_html=True)
