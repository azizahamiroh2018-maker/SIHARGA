import os
import re
import base64
from urllib.parse import quote
import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="SiHarga | BPS Kota Bengkulu", page_icon="🌿",
                   layout="wide", initial_sidebar_state="expanded")

# Warna identitas BPS: biru, oranye, hijau (sesuai logo)
NAVY, NAVY2, BIRU = "#0B4DA2", "#072F66", "#2F6FD6"
LATAR, GARIS, ABU = "#F2F6FC", "#E1E9F5", "#64748B"
HIJAU, MERAH, ORANYE, UNGU = "#16A36A", "#E5484D", "#F7941D", "#7C3AED"

KELOMPOK = [
    ("Makanan, Minuman dan Tembakau", "Beras, daging ayam, telur, ikan, cabai, bawang, sayuran, buah, gula, kopi, teh, rokok", "🌾"),
    ("Pakaian dan Alas Kaki", "Baju, celana, kemeja, pakaian anak, sepatu, sandal", "👕"),
    ("Perumahan, Air, Listrik, Gas dan Bahan Bakar Lainnya", "Sewa rumah, kontrak rumah, listrik, air, LPG, bahan bakar rumah tangga", "🏠"),
    ("Perlengkapan, Peralatan dan Pemeliharaan Rutin Rumah Tangga", "Meja, kursi, kasur, lemari, peralatan dapur, sabun cuci, deterjen", "🛋️"),
    ("Kesehatan", "Obat-obatan, vitamin, biaya dokter, pemeriksaan kesehatan, rawat inap", "💊"),
    ("Transportasi", "Sepeda motor, mobil, bensin, solar, tarif angkutan, transportasi online", "🚗"),
    ("Informasi, Komunikasi dan Jasa Keuangan", "Telepon seluler, pulsa, paket internet, layanan komunikasi, jasa keuangan", "📱"),
    ("Rekreasi, Olahraga dan Budaya", "Peralatan olahraga, tiket rekreasi, buku, koran, perlengkapan hiburan", "⚽"),
    ("Pendidikan", "Biaya PAUD, TK, SD, SMP, SMA, perguruan tinggi, pendidikan lainnya", "🎓"),
    ("Penyediaan Makanan dan Minuman/Restoran", "Nasi dengan lauk, makanan siap saji, minuman di restoran, makanan di warung", "🍽️"),
    ("Perawatan Pribadi dan Jasa Lainnya", "Sabun mandi, sampo, pasta gigi, kosmetik, parfum, jasa potong rambut", "🧴"),
]
WARNA_KEL = [HIJAU, BIRU, ORANYE, UNGU, MERAH, "#0EA5A4", "#6366F1", "#F97316", NAVY, "#CA8A04", "#DB2777"]

# Isi data resmi di sini. Format: "TAHUN-BULAN": nilai IHK. Bisa juga lewat menu "Upload Data Excel".
IHK_UMUM = {}
IHK_NASIONAL = {}   # opsional, untuk pembanding di grafik
IHK_CONTOH = {f"{2024 + (m - 1) // 12}-{(m - 1) % 12 + 1:02d}": round(104 + m * 0.28 + (m % 4) * 0.15, 2)
              for m in range(1, 25)}
BULAN_ID = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def label_bulan(p):
    return f"{BULAN_ID[p.month - 1]} {p.year}"


def jadi_seri(d):
    s = pd.Series({pd.Period(k, "M"): float(v) for k, v in d.items()}).sort_index()
    return s.reindex(pd.period_range(s.index.min(), s.index.max(), freq="M"))


def hitung_inflasi():
    unggah = st.session_state.get("ihk_unggah")
    sumber = unggah or IHK_UMUM
    contoh = not sumber
    ser = jadi_seri(IHK_CONTOH if contoh else sumber)
    df = pd.DataFrame({"IHK": ser})
    df["m-to-m (%)"] = (ser / ser.shift(1) - 1) * 100
    df["y-on-y (%)"] = (ser / ser.shift(12) - 1) * 100
    df["Bulan"] = [label_bulan(p) for p in df.index]
    if IHK_NASIONAL:
        df["Nasional"] = jadi_seri(IHK_NASIONAL).reindex(df.index)
    elif contoh:
        df["Nasional"] = (ser * 0.985 + [(-1) ** i * 0.25 for i in range(len(ser))]).round(2)
    return df, contoh


def persen(v, tanda=True):
    if pd.isna(v):
        return "—"
    return (f"{v:+.2f}" if tanda else f"{v:.2f}").replace(".", ",") + "%"


def status(v):
    return "Belum ada data" if pd.isna(v) else ("Inflasi" if v > 0 else ("Deflasi" if v < 0 else "Stabil"))


def warna_status(v):
    return ABU if pd.isna(v) or v == 0 else (MERAH if v > 0 else HIJAU)


def angka(v):
    return "—" if pd.isna(v) else f"{v:.2f}".replace(".", ",")


def ke_base64(path):
    ext = path.rsplit(".", 1)[-1].lower()
    with open(path, "rb") as f:
        return f"data:image/{'jpeg' if ext in ('jpg', 'jpeg') else ext};base64," + base64.b64encode(f.read()).decode()


def logo_file(path):
    return ke_base64(path) if os.path.exists(path) else None


def cari_gambar(nama, folder="foto"):
    for ext in ("jpg", "jpeg", "png", "webp"):
        p = os.path.join(folder, f"{nama}.{ext}")
        if os.path.exists(p):
            return ke_base64(p)


def html(s):
    return "\n".join(l.strip() for l in s.strip().splitlines())


HERO_FOTO = cari_gambar("hero")
LOGO_BPS = logo_file("logo bps.webp") or logo_file("logo bps.png")
LOGO = logo_file("logo siharga.png")
foto = f", url('{HERO_FOTO}') right center / cover no-repeat" if HERO_FOTO else ""

# ============ IKON MENU (garis, seperti desain) ============
def svg(isi):
    return ("data:image/svg+xml," + quote("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' "
            "stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'>" + isi + "</svg>"))


MENU = [
    ("Beranda", "<path d='M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z'/><polyline points='9 22 9 12 15 12 15 22'/>"),
    ("Upload Data Excel", "<path d='M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4'/><polyline points='17 8 12 3 7 8'/><line x1='12' y1='3' x2='12' y2='15'/>"),
    ("Data IHK", "<ellipse cx='12' cy='5' rx='9' ry='3'/><path d='M21 12c0 1.66-4 3-9 3s-9-1.34-9-3'/><path d='M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5'/>"),
    ("Rilis Bulanan", "<rect x='3' y='4' width='18' height='18' rx='2'/><line x1='16' y1='2' x2='16' y2='6'/><line x1='8' y1='2' x2='8' y2='6'/><line x1='3' y1='10' x2='21' y2='10'/>"),
    ("Inflasi", "<line x1='7' y1='17' x2='17' y2='7'/><polyline points='7 7 17 7 17 17'/>"),
    ("Deflasi", "<line x1='7' y1='7' x2='17' y2='17'/><polyline points='17 7 17 17 7 17'/>"),
    ("Visualisasi Data", "<line x1='12' y1='20' x2='12' y2='10'/><line x1='18' y1='20' x2='18' y2='4'/><line x1='6' y1='20' x2='6' y2='16'/>"),
    ("Analisis Harga", "<polyline points='22 7 13.5 15.5 8.5 10.5 2 17'/><polyline points='16 7 22 7 22 13'/>"),
    ("Laporan", "<path d='M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4'/><polyline points='7 10 12 15 17 10'/><line x1='12' y1='15' x2='12' y2='3'/>"),
]
NAMA = [m[0] for m in MENU]
ikon_css = "".join(f'.st-key-nav{i} button::before {{ -webkit-mask-image:url("{svg(p)}"); mask-image:url("{svg(p)}"); }}\n'
                   for i, (_, p) in enumerate(MENU))


def _uri(raw):
    return "data:image/svg+xml," + quote(raw)


def _gedung(fill, op, win, wop):
    b = [(10, 50, 90), (65, 40, 140), (110, 60, 110), (175, 45, 170), (225, 70, 120),
         (300, 40, 150), (345, 60, 100), (410, 50, 160), (465, 45, 130), (515, 70, 95)]
    o = ""
    for x, bw, bh in b:
        y = 200 - bh
        o += f"<rect x='{x}' y='{y}' width='{bw}' height='{bh}' fill='{fill}' fill-opacity='{op}'/>"
        for ry in range(y + 10, 192, 18):
            for rx in range(x + 8, x + bw - 10, 14):
                o += f"<rect x='{rx}' y='{ry}' width='6' height='9' fill='{win}' fill-opacity='{wop}'/>"
    return o


def _bungkus(isi):
    return _uri("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 200'>" + isi + "</svg>")


_tren = ("<polyline points='20,150 110,128 200,138 290,96 380,106 470,64 565,34' fill='none' stroke='#F7941D' "
         "stroke-width='4' stroke-linecap='round' stroke-linejoin='round'/>"
         "<circle cx='565' cy='34' r='7' fill='#F7941D'/><circle cx='470' cy='64' r='5' fill='#F7941D'/>")
HERO_ART = _bungkus("<circle cx='500' cy='60' r='52' fill='#F8C98B' fill-opacity='.6'/>" + _gedung("#2F6FD6", .20, "#ffffff", .7) + _tren)
SKY_W = _bungkus(_gedung("#ffffff", .10, "#ffffff", .20))
SKY_SB = _bungkus(_gedung("#ffffff", .08, "#ffffff", .28))
art_layer = "" if HERO_FOTO else f'url("{HERO_ART}") right bottom/58% auto no-repeat,'


def spark(vals, color=BIRU, w=110, h=38):
    v = [x for x in vals if not pd.isna(x)]
    if len(v) < 2:
        return ""
    lo, hi = min(v), max(v)
    rng = (hi - lo) or 1
    pts = [(i * (w - 4) / (len(v) - 1) + 2, h - 4 - (x - lo) / rng * (h - 8)) for i, x in enumerate(v)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}"><polygon points="2,{h} {line} {w - 2},{h}" '
            f'fill="{color}" fill-opacity=".14"/><polyline points="{line}" fill="none" stroke="{color}" stroke-width="2.4" '
            f'stroke-linecap="round" stroke-linejoin="round"/><circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="3.4" fill="{color}"/></svg>')


# ============ CSS ============
# Catatan: jangan beri baris kosong di dalam blok <style> ini (Streamlit akan menampilkannya sebagai teks).
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:ital,wght@0,400;0,500;0,600;0,700;0,800;1,800&family=Sora:wght@500;600;700;800&display=swap');
:root {{ --bps-biru:#0B4DA2; --bps-tua:#072F66; --bps-oranye:#F7941D; --bps-hijau:#4CAF50;
    --pita:linear-gradient(90deg,#0B4DA2 0 50%,#F7941D 50% 75%,#4CAF50 75% 100%); }}
html, body, .stApp {{ font-family:'Plus Jakarta Sans',sans-serif; }}
.stApp {{ background:{LATAR}; color:{NAVY}; }}
#MainMenu, footer, header[data-testid="stHeader"] {{ display:none !important; }}
.block-container {{ padding:1.4rem 2.2rem 2.5rem !important; max-width:1500px; }}
h1,h2,h3,h4 {{ font-family:'Plus Jakarta Sans',sans-serif; color:{NAVY}; }}
/* SIDEBAR */
[data-testid="stSidebar"] {{ background:linear-gradient(185deg,{NAVY} 0%,{NAVY2} 70%); min-width:270px; max-width:270px; }}
[data-testid="stSidebar"] > div:first-child {{ padding-top:0; }}
[data-testid="stSidebarCollapseButton"] {{ display:none; }}
.brand {{ display:grid; grid-template-columns:auto 1fr; align-items:center; column-gap:10px; text-align:left; padding:24px 14px 20px; }}
.brand > img, .brand > div:first-child:not(.bps) {{ grid-column:1; grid-row:1; height:46px; margin:0; }}
.brand .bps {{ grid-column:2; grid-row:1; text-align:left; white-space:nowrap; }}
.brand .bps .b1 {{ display:block; font-size:11px; font-weight:800; color:#fff; letter-spacing:.2px; line-height:1.3; }}
.brand .bps .b2 {{ display:block; font-size:12.5px; font-style:italic; font-weight:500; color:#BBD3F7; line-height:1.4; margin-top:1px; }}
.brand .t {{ grid-column:1 / -1; text-align:center; font-family:'Sora','Plus Jakarta Sans',sans-serif; font-size:26px; font-weight:800; color:#fff;
    margin-top:20px; padding-top:16px; border-top:1px solid rgba(255,255,255,.18); letter-spacing:.06em; }}
.brand .s {{ grid-column:1 / -1; text-align:center; font-size:12px; color:#BBD3F7; font-style:italic; margin-top:2px; }}
.sb-quote {{ margin-top:34px; text-align:center; color:#BBD3F7; font-size:12px; font-style:italic; line-height:1.6;
    padding-top:190px; background:url("{SKY_SB}") center top/100% auto no-repeat; }}
[data-testid="stSidebar"] .stButton {{ margin-bottom:4px; }}
[data-testid="stSidebar"] .stButton > button {{ width:100%; display:flex; align-items:center; justify-content:flex-start; gap:14px;
    padding:12px 16px; background:transparent; border:1px solid transparent; color:#DCE8F8;
    font-size:15px; font-weight:500; border-radius:12px; box-shadow:none; transition:background .15s, padding-left .15s; }}
[data-testid="stSidebar"] .stButton > button::before {{ content:""; width:20px; height:20px; background:currentColor;
    -webkit-mask-size:contain; mask-size:contain; -webkit-mask-repeat:no-repeat; mask-repeat:no-repeat;
    -webkit-mask-position:center; mask-position:center; flex-shrink:0; }}
[data-testid="stSidebar"] .stButton > button p {{ margin:0; text-align:left; width:100%; }}
[data-testid="stSidebar"] .stButton > button:hover {{ background:rgba(255,255,255,.10); color:#fff; border-color:transparent; padding-left:20px; }}
[data-testid="stSidebar"] .stButton > button[kind="primary"] {{ background:#fff; color:{NAVY}; font-weight:700; border:none;
    box-shadow:inset 5px 0 0 var(--bps-oranye), 0 6px 16px rgba(0,0,0,.18); }}
{ikon_css}
/* HERO */
.hero {{ border-radius:18px; padding:44px 48px 48px; margin-bottom:18px; border:none; min-height:250px; position:relative; overflow:hidden;
    background:{art_layer}radial-gradient(circle at 88% 12%,rgba(247,148,29,.25),transparent 38%),linear-gradient(90deg,#E6F0FC 0%,#EEF5FD 45%,rgba(255,240,220,.78) 100%){foto};
    box-shadow:0 18px 40px rgba(11,77,162,.12); }}
.hero .a {{ font-family:'Sora',sans-serif; font-size:20px; font-weight:600; color:var(--bps-biru); }}
.hero .b {{ font-family:'Sora',sans-serif; font-size:68px; font-weight:800; color:{NAVY}; line-height:1.05; letter-spacing:-.03em; }}
.hero .d {{ font-size:15.5px; color:#1F3F73; margin-top:14px; max-width:540px; line-height:1.7; }}
.st-key-mulai {{ margin-top:-70px; position:relative; z-index:3; padding-left:48px; margin-bottom:30px; }}
.st-key-mulai .stButton > button {{ width:auto; background:var(--bps-oranye); color:#2B1A00; border:none; border-radius:12px;
    padding:13px 28px; font-weight:800; box-shadow:0 8px 20px rgba(247,148,29,.35); }}
.st-key-mulai .stButton > button:hover {{ background:#FFA73D; color:#2B1A00; }}
/* PITA TIGA WARNA BPS */
.stApp::before {{ content:""; position:fixed; inset:0 0 auto 0; height:5px; background:var(--pita); z-index:9999; }}
.hero::after, .phead::after, .rl::after, .gb::after {{ content:""; position:absolute; left:0; right:0; bottom:0; height:6px; background:var(--pita); }}
.ft::before {{ content:""; display:block; width:96px; height:4px; margin:0 auto 14px; border-radius:4px; background:var(--pita); }}
/* KARTU */
[data-testid="stVerticalBlockBorderWrapper"] {{ background:#fff; border:1px solid {GARIS} !important; border-radius:18px;
    box-shadow:0 8px 24px rgba(11,77,162,.07); }}
.jdl {{ font-family:'Sora','Plus Jakarta Sans',sans-serif; font-size:17px; font-weight:700; color:{NAVY}; margin:0 0 10px; padding-bottom:8px;
    border-bottom:2px solid #EEF3FA; display:flex; align-items:center; gap:10px; }}
.jdl .i {{ color:{NAVY}; }}
.kpi {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(250px,1fr)); gap:16px; margin-bottom:18px; }}
.kpi .k {{ border-radius:18px; padding:20px 22px; display:flex; gap:16px; align-items:center; border:1px solid var(--bd); background:var(--bg);
    border-top:5px solid var(--bps-biru); box-shadow:0 10px 26px rgba(11,77,162,.09); }}
.kpi .k:nth-child(2) {{ border-top-color:var(--bps-oranye); }}
.kpi .k:nth-child(3) {{ border-top-color:var(--bps-hijau); }}
.kpi .ic {{ width:54px; height:54px; border-radius:50%; background:linear-gradient(140deg,var(--bps-biru),var(--bps-tua)); color:#fff; display:flex;
    align-items:center; justify-content:center; font-size:23px; flex-shrink:0; box-shadow:0 6px 14px rgba(11,77,162,.3); }}
.kpi .k:nth-child(2) .ic {{ background:linear-gradient(140deg,#FFB44D,var(--bps-oranye)); }}
.kpi .k:nth-child(3) .ic {{ background:linear-gradient(140deg,#7BCB7F,var(--bps-hijau)); }}
.kpi .l {{ font-size:14px; font-weight:700; color:{NAVY}; }}
.kpi .v {{ font-family:'Sora',sans-serif; font-size:34px; font-weight:800; color:{NAVY}; line-height:1.15; }}
.kpi .s {{ font-size:12.5px; color:#4B648C; }}
.kpi .d {{ font-size:12px; font-weight:700; margin-left:6px; }}
.kpi .sp {{ margin-left:auto; }}
.info {{ display:flex; gap:16px; align-items:center; }}
.info .im {{ width:96px; height:84px; border-radius:12px; background:linear-gradient(135deg,#DCE9FB,#F7E3C8);
    display:flex; align-items:center; justify-content:center; font-size:38px; flex-shrink:0; }}
.info .tt {{ font-size:15px; font-weight:700; color:{NAVY}; line-height:1.4; }}
.info .tx {{ font-size:13px; color:{ABU}; margin-top:6px; line-height:1.6; }}
.info .tg {{ font-size:12px; color:{ABU}; margin-top:8px; }}
.row {{ display:flex; align-items:center; gap:12px; padding:9px 0; border-bottom:1px solid #EEF3FA; font-size:13.5px; font-weight:600; }}
.row:last-child {{ border-bottom:none; }}
.row .p {{ width:32px; height:32px; border-radius:10px; display:flex; align-items:center; justify-content:center; background:var(--bg); }}
.grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(300px,1fr)); gap:16px; }}
.card {{ background:#fff; border:1px solid {GARIS}; border-top:4px solid var(--bg); border-radius:18px; padding:20px; box-shadow:0 4px 14px rgba(11,77,162,.05); transition:box-shadow .2s; }}
.card:hover {{ box-shadow:0 8px 20px rgba(11,77,162,.10); }}
.card .ic {{ width:46px; height:46px; border-radius:12px; display:flex; align-items:center; justify-content:center;
    font-size:23px; background:var(--bg); margin-bottom:12px; }}
.card h4 {{ font-size:15px; font-weight:700; margin:0 0 6px; line-height:1.4; }}
.card p {{ font-size:13px; color:{ABU}; line-height:1.65; margin:0; }}
.stButton > button, .stDownloadButton > button {{ border-radius:10px; font-weight:700; }}
.stDownloadButton > button {{ background:var(--bps-biru); color:#fff; border:none; }}
.stDownloadButton > button:hover {{ background:var(--bps-tua); color:#fff; }}
[data-testid="stDataFrame"] {{ border:1px solid {GARIS}; border-radius:14px; overflow:hidden; box-shadow:0 4px 14px rgba(11,77,162,.06); }}
[data-baseweb="select"] > div, .stTextInput input, .stNumberInput input {{ border-radius:10px !important; }}
.st2 {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:16px; margin-bottom:18px; }}
.st2 .k {{ border-radius:18px; padding:22px 26px; border:1px solid var(--bd); background:var(--bg); border-left:6px solid var(--w); box-shadow:0 10px 26px rgba(11,77,162,.08); }}
.st2 .l {{ font-size:14px; font-weight:700; color:{NAVY}; }}
.st2 .v {{ font-family:'Sora',sans-serif; font-size:44px; font-weight:800; line-height:1.15; margin:4px 0 8px; color:var(--w); }}
.st2 .b {{ display:inline-block; font-size:12.5px; font-weight:700; padding:4px 14px; border-radius:20px; color:#fff; background:var(--w); }}
.st2 .s {{ font-size:12.5px; color:#4B648C; margin-top:10px; }}
.mini {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:14px; margin-bottom:18px; }}
.mini .m {{ background:#fff; border:1px solid {GARIS}; border-left:4px solid var(--bps-biru); border-radius:14px; padding:16px 18px; }}
.mini .m:nth-child(2) {{ border-left-color:var(--bps-oranye); }}
.mini .m:nth-child(3) {{ border-left-color:var(--bps-hijau); }}
.mini .m span {{ font-size:12.5px; color:{ABU}; font-weight:600; }}
.mini .m b {{ display:block; font-family:'Sora',sans-serif; font-size:22px; color:{NAVY}; margin-top:2px; }}
.an {{ display:flex; gap:14px; align-items:flex-start; padding:12px 0; border-bottom:1px solid #EEF3FA; font-size:14px; line-height:1.7; color:#1E3A66; }}
.an:last-child {{ border-bottom:none; }}
.an .p {{ width:36px; height:36px; border-radius:10px; display:flex; align-items:center; justify-content:center; background:#E7F0FE; flex-shrink:0; font-size:17px; }}
.an b {{ color:{NAVY}; }}
.pbar {{ display:flex; height:14px; border-radius:8px; overflow:hidden; background:#E2E8F0; margin:8px 0 6px; }}
.plg {{ display:flex; gap:18px; font-size:12.5px; color:{ABU}; flex-wrap:wrap; }}
.plg i {{ display:inline-block; width:10px; height:10px; border-radius:3px; margin-right:6px; }}
.fl {{ position:absolute; right:40px; top:34px; width:235px; background:#fff; border-radius:16px; padding:16px 20px;
    box-shadow:0 18px 42px rgba(11,77,162,.20); border:1px solid {GARIS}; border-top:4px solid var(--bps-oranye); }}
.fl .a1 {{ font-size:12.5px; font-weight:600; color:{ABU}; }} .fl .a2 {{ font-family:'Sora',sans-serif; font-size:30px; font-weight:800; color:{NAVY}; line-height:1.2; }}
.fl .a3 {{ font-size:12px; color:{ABU}; margin-top:4px; }}
@media (max-width:1100px) {{ .fl {{ display:none; }} }}
.phead {{ display:flex; align-items:center; gap:22px; border:none; color:#fff; padding:34px 40px 38px; border-radius:18px; margin-bottom:18px; position:relative; overflow:hidden;
    background:url("{SKY_W}") right bottom/50% auto no-repeat, radial-gradient(circle at 92% 0%,rgba(247,148,29,.30),transparent 40%), linear-gradient(110deg,{NAVY2},{NAVY} 60%,{BIRU});
    box-shadow:0 14px 34px rgba(11,77,162,.22); }}
.phead .ti {{ width:68px; height:68px; border-radius:16px; background:rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.3);
    display:flex; align-items:center; justify-content:center; font-size:32px; flex-shrink:0; }}
.phead h1 {{ font-family:'Sora',sans-serif; color:#fff; font-size:30px; font-weight:700; margin:0 0 6px; }}
.phead p {{ color:#C9DAF5; margin:0; font-size:14.5px; max-width:620px; line-height:1.7; }}
.phead .cr {{ font-size:12.5px; color:#BCD3F3; margin-bottom:4px; }}
.gb {{ display:flex; gap:20px; align-items:center; padding:28px 32px 34px; border-radius:18px; color:#fff; margin:16px 0; position:relative; overflow:hidden;
    background:url("{SKY_W}") right bottom/45% auto no-repeat, linear-gradient(110deg,var(--w),{NAVY}); box-shadow:0 14px 34px rgba(11,77,162,.2); }}
.gb .gi {{ width:72px; height:72px; border-radius:18px; background:rgba(255,255,255,.2); display:flex; align-items:center;
    justify-content:center; font-size:36px; flex-shrink:0; }}
.gb .gn {{ font-size:13px; color:rgba(255,255,255,.8); }} .gb h2 {{ font-family:'Sora',sans-serif; color:#fff; font-size:24px; font-weight:800; margin:2px 0 0; }}
.chips {{ display:flex; flex-wrap:wrap; gap:10px; padding:6px 0 4px; }}
.chip {{ padding:8px 16px; border-radius:20px; background:var(--bg); color:{NAVY}; font-weight:600; font-size:13.5px; border:1px solid var(--w); }}
.ft {{ text-align:center; color:{ABU}; font-size:12.5px; margin-top:36px; padding-top:18px; border-top:1px solid {GARIS}; }}
.rl {{ border-radius:18px; padding:34px 40px 38px; color:#fff; margin:16px 0; position:relative; overflow:hidden;
    background:url("{SKY_W}") right bottom/45% auto no-repeat, radial-gradient(circle at 90% 0%,rgba(247,148,29,.32),transparent 42%), linear-gradient(110deg,{NAVY2},{NAVY});
    box-shadow:0 14px 34px rgba(11,77,162,.22); }}
.rl .t1 {{ font-size:12.5px; font-weight:700; color:#FFD7A0; }}
.rl h2 {{ font-family:'Sora',sans-serif; color:#fff; font-size:25px; font-weight:700; margin:8px 0; max-width:720px; line-height:1.35; }}
.rl .t3 {{ font-size:13.5px; color:#DCE8F8; }}
.arcg {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(235px,1fr)); gap:14px; }}
.arcg .a {{ background:#fff; border:1px solid {GARIS}; border-left:5px solid var(--w); border-radius:14px; padding:16px 18px;
    box-shadow:0 6px 18px rgba(11,77,162,.06); }}
.arcg .a .bl {{ font-weight:800; color:{NAVY}; font-size:16px; display:flex; justify-content:space-between; align-items:center; }}
.arcg .a .bg {{ font-size:11px; font-weight:700; color:#fff; background:var(--w); padding:2px 10px; border-radius:20px; }}
.arcg .a .ln {{ font-size:12.5px; color:{ABU}; margin-top:7px; display:flex; justify-content:space-between; }}
.arcg .a .ln b {{ color:{NAVY}; }}
:focus-visible {{ outline:3px solid var(--bps-oranye) !important; outline-offset:2px; }}
@media (prefers-reduced-motion: reduce) {{ * {{ transition:none !important; animation:none !important; }} }}
@media (max-width:760px) {{ .block-container {{ padding:1rem 1rem 2rem !important; }}
    .hero {{ padding:28px 22px 34px; }} .hero .b {{ font-size:44px; }} .st-key-mulai {{ padding-left:22px; }}
    .phead, .rl, .gb {{ padding:24px 22px 30px; }} }}
</style>
""", unsafe_allow_html=True)

# ============ NAVIGASI ============
if "menu" not in st.session_state:
    st.session_state.menu = "Beranda"


def pindah(t):
    st.session_state.menu = t


with st.sidebar:
    logo = f'<img src="{LOGO_BPS or LOGO}">' if (LOGO_BPS or LOGO) else '<div style="font-size:40px">🌿</div>'
    st.markdown(html(f"""<div class="brand">{logo}
        <div class="bps"><span class="b1">BADAN PUSAT STATISTIK</span><span class="b2">Kota Bengkulu</span></div>
        <div class="t">SIHARGA</div><div class="s">Sistem Informasi Harga</div></div>"""), unsafe_allow_html=True)
    for i, nama in enumerate(NAMA):
        st.button(nama, key=f"nav{i}", on_click=pindah, args=(nama,),
                  type="primary" if st.session_state.menu == nama else "secondary")
    st.markdown('<div class="sb-quote">"Data Berkualitas<br>untuk Indonesia Maju"</div>', unsafe_allow_html=True)
menu = st.session_state.menu

df, contoh = hitung_inflasi()
ada = df.dropna(subset=["IHK"])
last, prev = ada.iloc[-1], (ada.iloc[-2] if len(ada) > 1 else None)
P = last.name


def sel(kol):
    if prev is None or pd.isna(last[kol]) or pd.isna(prev[kol]):
        return ""
    d = last[kol] - prev[kol]
    w = MERAH if d > 0 else HIJAU
    return f'<span class="d" style="color:{w}">{"▲" if d > 0 else "▼"} {d:+.2f}'.replace(".", ",") + "</span>"


def kpi():
    k = [("📈", "Inflasi Bulanan", persen(last["m-to-m (%)"], False), "Bulan ke Bulan (MoM)", sel("m-to-m (%)"), "#E7F0FE", "#CFE0FB", df["m-to-m (%)"], NAVY),
         ("📅", "Inflasi Tahunan", persen(last["y-on-y (%)"], False), "Tahun ke Tahun (YoY)", sel("y-on-y (%)"), "#FFF1DE", "#F8DDB8", df["y-on-y (%)"], ORANYE),
         ("🛒", "IHK Kota Bengkulu", angka(last["IHK"]), f"({label_bulan(P)})", sel("IHK"), "#E6F6EE", "#C5E8D6", df["IHK"], HIJAU)]
    o = "".join(f'<div class="k" style="--bg:{bg};--bd:{bd}"><div class="ic">{ic}</div><div><div class="l">{j}</div>'
                f'<div class="v">{v}</div><div class="s">{t}{d}</div></div><div class="sp">{spark(sr.tail(12).tolist(), c)}</div></div>'
                for ic, j, v, t, d, bg, bd, sr, c in k)
    st.markdown(f'<div class="kpi">{o}</div>', unsafe_allow_html=True)
    if contoh:
        st.caption("Data contoh. Unggah data resmi di menu Upload Data Excel.")


def analisis(r=None, pr=None):
    """Buat analisis otomatis dari bulan terakhir dan seluruh data."""
    if r is None:
        r, pr = last, prev
    Pm = r.name
    mm, yy, p = r["m-to-m (%)"], r["y-on-y (%)"], label_bulan(Pm)

    def kalimat(v, nama, banding):
        if pd.isna(v):
            return f"Data {nama} belum bisa dihitung karena data {banding} belum tersedia."
        if v == 0:
            return f"Secara {nama}, harga pada <b>{p}</b> <b>stabil (0,00%)</b> dibanding {banding}."
        kata, arah = ("inflasi", "naik") if v > 0 else ("deflasi", "turun")
        return (f"Secara {nama}, Kota Bengkulu pada <b>{p}</b> mengalami <b>{kata} sebesar {persen(abs(v), False)}</b> "
                f"dibanding {banding}, artinya harga rata-rata {arah}.")

    baris = [("📅", kalimat(mm, "bulanan (m-to-m)", label_bulan(Pm - 1))),
             ("📆", kalimat(yy, "tahunan (y-on-y)", label_bulan(Pm - 12)))]
    if pr is not None and not pd.isna(mm) and not pd.isna(pr["m-to-m (%)"]):
        pm = pr["m-to-m (%)"]
        lebih = "lebih tinggi" if mm > pm else ("lebih rendah" if mm < pm else "sama")
        baris.append(("📊", f"Angka m-to-m {p} ({persen(mm)}) <b>{lebih}</b> dibanding bulan sebelumnya ({persen(pm)})."))
    if not pd.isna(mm) and not pd.isna(yy):
        if mm > 0 and yy > 0:
            k = "Harga naik secara bulanan maupun tahunan. Perlu dicermati komoditas pendorong inflasi."
        elif mm < 0 and yy < 0:
            k = "Harga turun secara bulanan maupun tahunan, tanda melemahnya tekanan harga."
        elif mm < 0 < yy:
            k = "Harga turun dibanding bulan lalu, tetapi masih lebih tinggi dibanding tahun lalu."
        elif yy < 0 < mm:
            k = "Harga naik dibanding bulan lalu, tetapi masih lebih rendah dibanding tahun lalu."
        else:
            k = "Harga relatif stabil."
        baris.append(("💡", f"<b>Kesimpulan:</b> {k}"))
    seri = df.loc[:Pm, "m-to-m (%)"].dropna()
    if len(seri):
        n, ni, nd = len(seri), int((seri > 0).sum()), int((seri < 0).sum())
        pi, pd_ = ni / n * 100, nd / n * 100
        bar = (f'<div class="pbar"><div style="width:{pi:.1f}%;background:{MERAH}"></div>'
               f'<div style="width:{pd_:.1f}%;background:{HIJAU}"></div></div>'
               f'<div class="plg"><span><i style="background:{MERAH}"></i>Inflasi {pi:.0f}% ({ni} bulan)</span>'
               f'<span><i style="background:{HIJAU}"></i>Deflasi {pd_:.0f}% ({nd} bulan)</span>'
               f'<span><i style="background:#E2E8F0"></i>Stabil {100 - pi - pd_:.0f}%</span></div>')
        baris.append(("🧮", f"Dari <b>{n} bulan</b> data (m-to-m), <b>{ni} bulan inflasi</b> dan <b>{nd} bulan deflasi</b>.{bar}"))
    return "".join(f'<div class="an"><div class="p">{i}</div><div>{t}</div></div>' for i, t in baris)


def kartu_analisis():
    with st.container(border=True):
        judul("🧠", "Analisis Inflasi dan Deflasi")
        st.markdown(analisis(), unsafe_allow_html=True)


def judul(ikon, teks):
    st.markdown(f'<div class="jdl"><span class="i">{ikon}</span>{teks}</div>', unsafe_allow_html=True)


def grafik_ihk(tinggi=300, data=None):
    df = globals()["df"] if data is None else data
    kolom = ["IHK"] + (["Nasional"] if "Nasional" in df else [])
    d = df.reset_index(drop=True).rename(columns={"IHK": "Kota Bengkulu"}).melt(
        id_vars="Bulan", value_vars=[("Kota Bengkulu" if c == "IHK" else c) for c in kolom], var_name="Seri", value_name="Nilai").dropna()
    c = alt.Chart(d).encode(
        x=alt.X("Bulan:N", sort=list(df["Bulan"]), axis=alt.Axis(labelAngle=0, title=None, grid=False, labelOverlap=True)),
        y=alt.Y("Nilai:Q", title=None, scale=alt.Scale(zero=False)),
        color=alt.Color("Seri:N", scale=alt.Scale(domain=["Kota Bengkulu", "Nasional"], range=[NAVY, ORANYE]),
                        legend=alt.Legend(orient="top-right", title=None, direction="horizontal")),
        tooltip=["Bulan", "Seri", alt.Tooltip("Nilai:Q", format=".2f")])
    st.altair_chart((c.mark_line(strokeWidth=2.5) + c.mark_point(size=46, filled=True)).properties(height=tinggi)
                    .configure_view(strokeWidth=0).configure_axis(labelColor=ABU, gridColor="#EDF2F8"), use_container_width=True)


def grafik_inflasi(tinggi=300):
    d = df.reset_index(drop=True).melt(id_vars="Bulan", value_vars=["m-to-m (%)", "y-on-y (%)"],
                                       var_name="Ukuran", value_name="Nilai").dropna()
    c = alt.Chart(d).encode(
        x=alt.X("Bulan:N", sort=list(df["Bulan"]), axis=alt.Axis(labelAngle=-40, title=None, grid=False)),
        y=alt.Y("Nilai:Q", title="Persen (%)"),
        color=alt.Color("Ukuran:N", scale=alt.Scale(domain=["m-to-m (%)", "y-on-y (%)"], range=[NAVY, ORANYE]),
                        legend=alt.Legend(orient="top-right", title=None, direction="horizontal")),
        tooltip=["Bulan", "Ukuran", alt.Tooltip("Nilai:Q", format=".2f")])
    nol = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(color="#CBD5E1", strokeDash=[4, 4]).encode(y="y:Q")
    st.altair_chart((c.mark_line(strokeWidth=2.5) + c.mark_point(size=40, filled=True) + nol).properties(height=tinggi)
                    .configure_view(strokeWidth=0).configure_axis(labelColor=ABU, gridColor="#EDF2F8"), use_container_width=True)


def grafik_batang(kolom, tinggi=260):
    d = df.reset_index(drop=True)[["Bulan", kolom]].dropna().rename(columns={kolom: "Nilai"})
    d["Status"] = ["Inflasi" if v > 0 else ("Deflasi" if v < 0 else "Stabil") for v in d["Nilai"]]
    c = alt.Chart(d).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
        x=alt.X("Bulan:N", sort=list(df["Bulan"]), axis=alt.Axis(labelAngle=-45, title=None)),
        y=alt.Y("Nilai:Q", title="Persen (%)"),
        color=alt.Color("Status:N", scale=alt.Scale(domain=["Inflasi", "Deflasi", "Stabil"], range=[MERAH, HIJAU, ABU]),
                        legend=alt.Legend(orient="top-right", title=None, direction="horizontal")),
        tooltip=["Bulan", "Status", alt.Tooltip("Nilai:Q", format=".2f")])
    st.altair_chart(c.properties(height=tinggi).configure_view(strokeWidth=0)
                    .configure_axis(labelColor=ABU, gridColor="#EDF2F8"), use_container_width=True)


def header(h, p):
    ik = {"Upload Data Excel": "📤", "Data IHK": "🏷️", "Rilis Bulanan": "🗓️", "Inflasi": "📈", "Deflasi": "📉",
          "Visualisasi Data": "📊", "Analisis Harga": "🔍", "Laporan": "📄"}.get(h, "📊")
    st.markdown(f'<div class="phead"><div class="ti">{ik}</div><div><div class="cr">SiHarga &nbsp;/&nbsp; {h}</div>'
                f'<h1>{h}</h1><p>{p}</p></div></div>', unsafe_allow_html=True)


def mini(item):
    st.markdown('<div class="mini">' + "".join(f'<div class="m"><span>{a}</span><b>{b}</b></div>' for a, b in item) + '</div>',
                unsafe_allow_html=True)


def footer():
    st.markdown('<div class="ft">© 2026 BPS Kota Bengkulu · SiHarga, Sistem Informasi Harga dan Analisis</div>', unsafe_allow_html=True)


def kartu(i, n, c, ic):
    w = WARNA_KEL[(i - 1) % len(WARNA_KEL)]
    return f'<div class="card" style="--bg:{w}1A"><div class="ic">{ic}</div><h4>{i}. {n}</h4><p>{c}</p></div>'


# ============ BERANDA ============
if menu == "Beranda":
    st.markdown(html(f"""<div class="hero"><div class="a">Selamat Datang di</div><div class="b">SIHARGA</div>
        <div class="d">Platform pengolahan dan analisis Indeks Harga Konsumen untuk mendukung pengambilan
        keputusan di Kota Bengkulu.</div>
        <div class="fl"><div class="a1">IHK Kota Bengkulu</div><div class="a2">{angka(last["IHK"])}</div>
        {spark(df["IHK"].tail(12).tolist(), HIJAU, 190, 44)}<div class="a3">Periode {label_bulan(P)}</div></div></div>"""),
        unsafe_allow_html=True)
    with st.container(key="mulai"):
        st.button("Mulai Analisis  →", on_click=pindah, args=("Analisis Harga",), key="mulai_btn")
    kpi()
    kartu_analisis()
    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        judul("📊", "Tren IHK Kota Bengkulu")
        grafik_ihk(300)
    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
    a, b = st.columns([1.5, 1], gap="medium")
    with a:
        with st.container(border=True):
            judul("💡", "Informasi Penting")
            y = last["y-on-y (%)"]
            ket = (f"Inflasi Kota Bengkulu pada {label_bulan(P)} sebesar {persen(y, False)} (YoY)"
                   if not pd.isna(y) else f"IHK Kota Bengkulu pada {label_bulan(P)} sebesar {angka(last['IHK'])}")
            st.markdown(html(f"""<div class="info"><div class="im">🔍</div><div><div class="tt">{ket}</div>
                <div class="tx">BPS Kota Bengkulu mencatat perkembangan harga konsumen berdasarkan survei di 11 kelompok pengeluaran.</div>
                <div class="tg">📅 Periode {label_bulan(P)}</div></div></div>"""), unsafe_allow_html=True)
            st.button("Lihat rilis bulanan  →", on_click=pindah, args=("Rilis Bulanan",), key="rilis_btn")
    with b:
        with st.container(border=True):
            judul("🗂️", "Kelompok Pengeluaran")
            st.markdown("".join(f'<div class="row" style="--bg:{WARNA_KEL[i]}1A"><div class="p">{ic}</div>{n[:34]}{"…" if len(n) > 34 else ""}</div>'
                                for i, (n, _, ic) in enumerate(KELOMPOK[:4])), unsafe_allow_html=True)
            st.button("Lihat semua  →", on_click=pindah, args=("Data IHK",), key="semua")

# ============ UPLOAD ============
elif menu == "Upload Data Excel":
    header("Upload Data Excel", "Unggah data IHK bulanan. File harus punya kolom Bulan (contoh 2025-11) dan IHK.")
    st.markdown('''<div class="grid" style="margin:18px 0">
      <div class="card" style="--bg:#E7F0FE"><div class="ic">📝</div><h4>1. Siapkan file</h4><p>Buat file Excel atau CSV dengan dua kolom: <b>Bulan</b> (contoh 2025-11) dan <b>IHK</b>.</p></div>
      <div class="card" style="--bg:#FFF1DE"><div class="ic">📤</div><h4>2. Unggah file</h4><p>Tarik file ke kotak unggah atau klik untuk memilih file dari komputer.</p></div>
      <div class="card" style="--bg:#E6F6EE"><div class="ic">✅</div><h4>3. Lihat hasil</h4><p>Inflasi m-to-m, y-on-y, grafik, dan analisis dihitung otomatis.</p></div></div>''', unsafe_allow_html=True)
    with st.container(border=True):
        judul("🗓️", "Tambah data IHK bulan rilis")
        st.caption("Isi satu bulan setiap kali BPS merilis IHK. Y-on-Y butuh data 12 bulan sebelumnya, jadi unggah riwayat dulu jika belum ada.")
        nxt = P + 1
        c1, c2, c3, c4 = st.columns(4, vertical_alignment="bottom")
        th = c1.number_input("Tahun", 2015, 2050, int(nxt.year), step=1)
        bl = c2.selectbox("Bulan", list(range(1, 13)), index=nxt.month - 1, format_func=lambda m: BULAN_ID[m - 1])
        nl = c3.number_input("IHK", 0.0, 1000.0, float(last["IHK"]), step=0.01, format="%.2f")
        if c4.button("Simpan data bulan ini"):
            dasar = dict(st.session_state.get("ihk_unggah") or IHK_UMUM or {})
            dasar[f"{int(th)}-{bl:02d}"] = float(nl)
            st.session_state.ihk_unggah = dasar
            st.success(f"IHK {BULAN_ID[bl - 1]} {int(th)} tersimpan. Buka menu Rilis Bulanan untuk melihat rilisnya.")
    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
    a, b = st.columns([1.6, 1], gap="medium")
    with a:
        with st.container(border=True):
            judul("📤", "Unggah data IHK")
            f = st.file_uploader("Pilih file Excel atau CSV", type=["xlsx", "xls", "csv"])
            if f is not None:
                try:
                    d = pd.read_csv(f) if f.name.lower().endswith(".csv") else pd.read_excel(f)
                    d.columns = [str(c).strip().lower() for c in d.columns]
                    per = pd.to_datetime(d["bulan"]).dt.to_period("M")
                    st.session_state.ihk_unggah = {str(p): float(v) for p, v in zip(per, d["ihk"])}
                    st.success(f"Data berhasil dimuat: {len(d)} bulan. Buka menu Beranda untuk melihat hasilnya.")
                    st.dataframe(d.head(12), hide_index=True, use_container_width=True)
                except Exception:
                    st.error("File tidak bisa dibaca. Pastikan ada kolom Bulan dan IHK.")
            if st.session_state.get("ihk_unggah") and st.button("Hapus data unggahan"):
                st.session_state.ihk_unggah = None
                st.rerun()
    with b:
        with st.container(border=True):
            judul("📋", "Contoh format")
            cdf = pd.DataFrame({"Bulan": ["2025-10", "2025-11", "2025-12"], "IHK": [108.12, 108.40, 108.75]})
            st.dataframe(cdf, hide_index=True, use_container_width=True)
            st.download_button("Unduh template CSV", cdf.to_csv(index=False).encode("utf-8"), "template_ihk.csv", "text/csv")
            sumber = "Data unggahan" if st.session_state.get("ihk_unggah") else ("IHK_UMUM di app.py" if IHK_UMUM else "Data contoh")
            st.caption(f"Sumber data saat ini: **{sumber}**. Y-on-Y butuh data 12 bulan sebelumnya.")

# ============ DATA IHK ============
elif menu == "Data IHK":
    header("Data IHK", "11 kelompok pengeluaran yang harganya dipantau untuk menghitung IHK Kota Bengkulu.")
    st.markdown('<div style="height:18px"></div>', unsafe_allow_html=True)
    mini([("Kelompok pengeluaran", "11 kelompok"),
          ("Jenis barang/jasa dipantau", f"{sum(len(c.split(',')) for _, c, _ in KELOMPOK)} item"),
          ("Periode data", f"{label_bulan(df.index.min())} – {label_bulan(P)}")])
    st.markdown('<div class="grid">' + "".join(kartu(i, n, c, ic) for i, (n, c, ic) in enumerate(KELOMPOK, 1)) + '</div>',
                unsafe_allow_html=True)
    st.markdown('<div style="height:18px"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        judul("🔎", "Cari barang atau jasa")
        cari = st.text_input("Cari", placeholder="Contoh: beras, listrik, pulsa", label_visibility="collapsed")
        t = pd.DataFrame([(i, n, c) for i, (n, c, _) in enumerate(KELOMPOK, 1)], columns=["No.", "Kelompok pengeluaran", "Contoh barang/jasa"])
        if cari:
            t = t[t.apply(lambda r: cari.lower() in " ".join(map(str, r)).lower(), axis=1)]
        st.dataframe(t, hide_index=True, use_container_width=True)

# ============ RILIS BULANAN ============
elif menu == "Rilis Bulanan":
    header("Rilis Bulanan", "Berita resmi statistik IHK Kota Bengkulu yang dirilis setiap bulan. Pilih bulan untuk melihat rilisnya.")
    st.markdown('<div style="height:18px"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        pilih = st.selectbox("Pilih bulan rilis", list(ada.index[::-1]), format_func=label_bulan)
    r = df.loc[pilih]
    pr = df.loc[pilih - 1] if (pilih - 1) in df.index else None
    bln = label_bulan(pilih)
    mm_, yy_ = r["m-to-m (%)"], r["y-on-y (%)"]
    utama = yy_ if not pd.isna(yy_) else mm_
    ket_u = "tahunan (y-on-y)" if not pd.isna(yy_) else "bulanan (m-to-m)"
    judul_rilis = (f"Kota Bengkulu {bln}: {status(utama).lower()} {persen(abs(utama), False)} secara {ket_u}"
                   if not pd.isna(utama) else f"Indeks Harga Konsumen Kota Bengkulu {bln} sebesar {angka(r['IHK'])}")
    st.markdown(html(f"""<div class="rl"><div class="t1">BERITA RESMI STATISTIK · BPS KOTA BENGKULU</div>
        <h2>{judul_rilis}</h2><div class="t3">Perkembangan Indeks Harga Konsumen (IHK) Kota Bengkulu, {bln}</div></div>"""),
        unsafe_allow_html=True)

    pal = {"Inflasi": ("#FDECEC", "#F7CACB"), "Deflasi": ("#E6F6EE", "#C5E8D6"), "Stabil": ("#E7F0FE", "#CFE0FB"),
           "Belum ada data": ("#F1F5F9", "#E2E8F0")}
    kartu3 = [("Month-to-Month (m-to-m)", persen(mm_), status(mm_), f"{bln} terhadap {label_bulan(pilih - 1)}", warna_status(mm_), pal[status(mm_)]),
              ("Year-on-Year (y-on-y)", persen(yy_), status(yy_), f"{bln} terhadap {label_bulan(pilih - 12)}", warna_status(yy_), pal[status(yy_)]),
              ("IHK Umum", angka(r["IHK"]), "Indeks", f"Periode {bln}", BIRU, pal["Stabil"])]
    st.markdown('<div class="st2" style="margin-top:6px">' + "".join(
        f'<div class="k" style="--bg:{p[0]};--bd:{p[1]};--w:{w}"><div class="l">{j}</div><div class="v">{v}</div>'
        f'<span class="b">{b}</span><div class="s">{ket}</div></div>' for j, v, b, ket, w, p in kartu3) + '</div>', unsafe_allow_html=True)

    a, b = st.columns([1.1, 1], gap="medium")
    with a:
        with st.container(border=True):
            judul("🧠", f"Analisis rilis {bln}")
            st.markdown(analisis(r, pr), unsafe_allow_html=True)
            baris = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p)).strip() for p in analisis(r, pr).split('<div class="an">')[1:]]
            teks = f"BERITA RESMI STATISTIK - BPS KOTA BENGKULU\n{judul_rilis}\n\n" + "\n\n".join(baris)
            st.download_button("Unduh rilis (TXT)", teks.encode("utf-8"), f"rilis_ihk_{pilih}.txt", "text/plain")
    with b:
        with st.container(border=True):
            judul("📊", "Tren IHK sampai bulan ini")
            grafik_ihk(300, df.loc[:pilih].tail(12))
    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        judul("🗓️", "Perbandingan 6 bulan terakhir")
        st.dataframe(df.loc[:pilih].tail(6)[["Bulan", "IHK", "m-to-m (%)", "y-on-y (%)"]].iloc[::-1].round(2),
                     hide_index=True, use_container_width=True)

    st.markdown('<div class="sec-t" style="margin:26px 0 12px"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        judul("📚", "Arsip rilis bulanan")
        kt = ""
        for p in ada.index[::-1][:24]:
            x = df.loc[p]
            w = warna_status(x["m-to-m (%)"])
            kt += (f'<div class="a" style="--w:{w}"><div class="bl">{label_bulan(p)}<span class="bg">{status(x["m-to-m (%)"])}</span></div>'
                   f'<div class="ln"><span>IHK</span><b>{angka(x["IHK"])}</b></div>'
                   f'<div class="ln"><span>m-to-m</span><b>{persen(x["m-to-m (%)"])}</b></div>'
                   f'<div class="ln"><span>y-on-y</span><b>{persen(x["y-on-y (%)"])}</b></div></div>')
        st.markdown(f'<div class="arcg">{kt}</div>', unsafe_allow_html=True)
    if contoh:
        st.caption("Data contoh. Tambahkan data resmi lewat menu Upload Data Excel.")

# ============ INFLASI / DEFLASI ============
elif menu in ("Inflasi", "Deflasi"):
    inf = menu == "Inflasi"
    header(menu, f"Persentase {'kenaikan' if inf else 'penurunan'} harga Kota Bengkulu secara bulanan (m-to-m) dan tahunan (y-on-y).")
    pal = {"Inflasi": ("#FDECEC", "#F7CACB"), "Deflasi": ("#E6F6EE", "#C5E8D6"), "Stabil": ("#E7F0FE", "#CFE0FB"),
           "Belum ada data": ("#F1F5F9", "#E2E8F0")}
    k = [("Month-to-Month (m-to-m)", last["m-to-m (%)"], f"{label_bulan(P)} terhadap {label_bulan(P - 1)}"),
         ("Year-on-Year (y-on-y)", last["y-on-y (%)"], f"{label_bulan(P)} terhadap {label_bulan(P - 12)}")]
    st.markdown('<div class="st2">' + "".join(
        f'<div class="k" style="--bg:{pal[status(v)][0]};--bd:{pal[status(v)][1]};--w:{warna_status(v)}">'
        f'<div class="l">{j}</div><div class="v">{persen(v)}</div><span class="b">{status(v)}</span>'
        f'<div class="s">{ket}</div></div>' for j, v, ket in k) + '</div>', unsafe_allow_html=True)
    if contoh:
        st.caption("Data contoh. Unggah data resmi di menu Upload Data Excel.")

    kartu_analisis()
    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
    d = df.reset_index(drop=True)
    mm, yy = d["m-to-m (%)"], d["y-on-y (%)"]
    arah = (lambda x: x > 0) if inf else (lambda x: x < 0)
    pilih_ekstrem = (lambda x: x.idxmax()) if inf else (lambda x: x.idxmin())
    ringkas = [(f"Bulan {menu.lower()} (m-to-m)", f"{int(arah(mm).sum())} bulan")]
    ringkas.append((f"Bulan {menu.lower()} (y-on-y)", f"{int(arah(yy).sum())} bulan"))
    if mm.notna().any():
        ringkas.append((("Kenaikan" if inf else "Penurunan") + " m-to-m terbesar", f"{persen(mm[pilih_ekstrem(mm)])} · {d['Bulan'][pilih_ekstrem(mm)]}"))
    st.markdown('<div class="mini">' + "".join(f'<div class="m"><span>{a}</span><b>{b}</b></div>' for a, b in ringkas) + '</div>',
                unsafe_allow_html=True)

    with st.container(border=True):
        judul("📈", "Perkembangan m-to-m dan y-on-y")
        grafik_inflasi(300)
    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        judul("🗓️", f"Bulan yang mengalami {menu.lower()}")
        t = d[arah(mm) | arah(yy)][["Bulan", "IHK", "m-to-m (%)", "y-on-y (%)"]].iloc[::-1].round(2)
        t["Status m-to-m"] = [status(v) for v in d.loc[t.index, "m-to-m (%)"]]
        t["Status y-on-y"] = [status(v) for v in d.loc[t.index, "y-on-y (%)"]]
        if t.empty:
            st.info(f"Belum ada bulan yang mengalami {menu.lower()} pada data ini.")
        else:
            st.dataframe(t, hide_index=True, use_container_width=True)

# ============ VISUALISASI ============
elif menu == "Visualisasi Data":
    header("Visualisasi Data", "Grafik perkembangan IHK, inflasi bulanan (m-to-m), dan inflasi tahunan (y-on-y).")
    st.markdown('<div style="height:18px"></div>', unsafe_allow_html=True)
    kpi()
    with st.container(border=True):
        judul("📊", "Tren IHK Kota Bengkulu")
        grafik_ihk(280)
    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
    a, b = st.columns(2, gap="medium")
    with a:
        with st.container(border=True):
            judul("📅", "Inflasi bulanan (m-to-m)")
            grafik_batang("m-to-m (%)", 260)
    with b:
        with st.container(border=True):
            judul("📆", "Inflasi tahunan (y-on-y)")
            grafik_batang("y-on-y (%)", 260)
    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        judul("📈", "Perbandingan m-to-m dan y-on-y")
        grafik_inflasi(300)

# ============ ANALISIS ============
elif menu == "Analisis Harga":
    header("Analisis Harga", "Pilih kelompok pengeluaran untuk melihat barang dan jasa yang dipantau.")
    st.markdown('<div style="height:18px"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        pilih = st.selectbox("Kelompok pengeluaran", [f"{i}. {n}" for i, (n, _, _) in enumerate(KELOMPOK, 1)])
    i = int(pilih.split(".")[0])
    n, c, ic = KELOMPOK[i - 1]
    w = WARNA_KEL[i - 1]
    item = [x.strip().capitalize() for x in c.split(",")]
    st.markdown(f'<div class="gb" style="--w:{w}"><div class="gi">{ic}</div><div><div class="gn">Kelompok {i} dari 11</div><h2>{n}</h2></div></div>',
                unsafe_allow_html=True)
    mini([("Barang/jasa dipantau", f"{len(item)} item"), ("IHK Umum terakhir", angka(last["IHK"])), ("Periode", label_bulan(P))])
    with st.container(border=True):
        judul("🧺", "Barang dan jasa yang dipantau")
        st.markdown('<div class="chips">' + "".join(f'<span class="chip" style="--w:{w};--bg:{w}14">{x}</span>' for x in item) + '</div>',
                    unsafe_allow_html=True)
    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        judul("📈", "Grafik dan analisis kelompok")
        st.info("Grafik dan analisis harga untuk kelompok ini akan ditampilkan di sini setelah data per kelompok tersedia.")

# ============ LAPORAN ============
else:
    header("Laporan", "Unduh ringkasan data IHK, inflasi bulanan, dan analisisnya.")
    st.markdown('<div style="height:18px"></div>', unsafe_allow_html=True)
    mini([("Jumlah data", f"{len(ada)} bulan"), ("Periode", f"{label_bulan(df.index.min())} – {label_bulan(P)}"),
          ("IHK terakhir", angka(last["IHK"]))])
    tabel = df[["Bulan", "IHK", "m-to-m (%)", "y-on-y (%)"]].iloc[::-1].round(2)
    with st.container(border=True):
        judul("📄", "Data bulanan IHK dan inflasi")
        st.dataframe(tabel, hide_index=True, use_container_width=True)
        a, b, _ = st.columns([1, 1, 2])
        a.download_button("Unduh data (CSV)", tabel.to_csv(index=False).encode("utf-8"), "laporan_ihk_bengkulu.csv", "text/csv")
        baris = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p)).strip() for p in analisis().split('<div class="an">')[1:]]
        b.download_button("Unduh analisis (TXT)", "\n\n".join(baris).encode("utf-8"), "analisis_inflasi.txt", "text/plain")
    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
    kartu_analisis()

footer()
