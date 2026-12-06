import os
import base64
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="SIHARGA | BPS Kota Bengkulu",
    page_icon="📊",
    layout="wide",
)

# ============ PALET WARNA ============
# kopi tua, krem, kuning kunyit (aksen), hijau sage (deflasi), merah bata (inflasi)
KOPI, KREM, KUNYIT = "#3B2A20", "#FBF8F3", "#E0A526"
SAGE, BATA, GARIS = "#5E8C6A", "#B5483A", "#E8DDCC"

# ============ CSS ============
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,800&family=Plus+Jakarta+Sans:wght@400;500;700&display=swap');

html, body, .stApp {{ font-family:'Plus Jakarta Sans',sans-serif; }}
.stApp {{ background:{KREM}; color:{KOPI}; }}
#MainMenu, footer, header {{ visibility:hidden; }}
.block-container {{ padding:4.5rem 3rem 3rem; max-width:1250px; }}

h1,h2,h3 {{ font-family:'Fraunces',serif; color:{KOPI}; letter-spacing:-0.5px; }}
p, li {{ color:#6B5849; line-height:1.7; }}

/* ---------- Header ---------- */
.brand {{ display:flex; align-items:center; gap:16px; padding:6px 0 2px; overflow:visible; }}
.brand img {{ height:60px; width:auto; flex-shrink:0; display:block; }}
.brand .nama {{ font-family:'Fraunces',serif; font-weight:800; font-size:22px; color:{KOPI}; line-height:1.1; }}
.brand .kota {{ font-size:13px; color:#8A6F58; letter-spacing:.5px; }}

/* ---------- Menu pill ---------- */
div[role="radiogroup"] {{ gap:8px; flex-wrap:wrap; }}
div[role="radiogroup"] > label {{
    background:#fff; border:1px solid {GARIS}; border-radius:999px;
    padding:8px 22px; cursor:pointer; transition:.2s;
}}
div[role="radiogroup"] > label:hover {{ border-color:{KUNYIT}; }}
div[role="radiogroup"] > label > div:first-child {{ display:none; }}
div[role="radiogroup"] > label p {{ color:{KOPI}; font-weight:600; font-size:14px; margin:0; }}
div[role="radiogroup"] > label:has(input:checked) {{ background:{KOPI}; border-color:{KOPI}; }}
div[role="radiogroup"] > label:has(input:checked) p {{ color:{KREM}; }}

/* ---------- Hero ---------- */
.hero {{
    position:relative; overflow:hidden; border-radius:28px; padding:64px 56px 56px;
    background:
        radial-gradient(circle at 88% 15%, rgba(224,165,38,.35), transparent 38%),
        linear-gradient(135deg,{KOPI} 0%,#5A4030 100%);
}}
.hero::after {{
    content:"Rp"; position:absolute; right:40px; bottom:-60px;
    font-family:'Fraunces',serif; font-weight:800; font-size:260px;
    color:rgba(255,255,255,.05); line-height:1;
}}
.hero .tag {{
    display:inline-block; background:rgba(224,165,38,.18); color:{KUNYIT};
    padding:6px 14px; border-radius:999px; font-size:13px; font-weight:700; margin-bottom:18px;
}}
.hero h1 {{ color:#fff; font-size:clamp(34px,5vw,58px); line-height:1.08; margin:0 0 16px; max-width:760px; }}
.hero p {{ color:#E6D9C7; font-size:17px; max-width:600px; margin:0; }}

/* ---------- Ticker komoditas ---------- */
.ticker {{ overflow:hidden; margin:22px 0 6px; border-block:1px solid {GARIS}; padding:12px 0; background:#fff; border-radius:14px; }}
.ticker-track {{ display:flex; gap:44px; width:max-content; animation:geser 32s linear infinite; }}
.ticker-track span {{ font-weight:600; font-size:14px; color:{KOPI}; white-space:nowrap; }}
.ticker-track b {{ color:{KUNYIT}; margin-right:8px; }}
@keyframes geser {{ to {{ transform:translateX(-50%); }} }}
@media (prefers-reduced-motion: reduce) {{ .ticker-track {{ animation:none; }} }}

/* ---------- Kartu angka ---------- */
.kartu {{
    background:#fff; border:1px solid {GARIS}; border-radius:20px; padding:26px 26px 22px;
    border-top:5px solid {KUNYIT}; height:100%;
}}
.kartu.naik {{ border-top-color:{BATA}; }}
.kartu.turun {{ border-top-color:{SAGE}; }}
.kartu .label {{ font-size:14px; color:#8A6F58; font-weight:600; }}
.kartu .nilai {{ font-family:'Fraunces',serif; font-size:40px; font-weight:800; color:{KOPI}; margin:6px 0 2px; }}
.kartu .ket {{ font-size:13px; color:#8A6F58; }}

/* ---------- Komoditas ---------- */
.komo {{
    background:#fff; border:1px solid {GARIS}; border-radius:18px; padding:22px; text-align:center;
}}
.komo .ikon {{ font-size:40px; }}
.komo .nm {{ font-weight:700; color:{KOPI}; margin-top:6px; }}
.komo .hg {{ font-size:13px; color:#8A6F58; }}

/* ---------- Tentang ---------- */
.tentang {{
    background:#F3EADB; border-radius:22px; padding:34px 38px; border-left:6px solid {KUNYIT};
}}
.tentang h3 {{ margin-top:0; }}

/* ---------- Footer ---------- */
.foot {{ background:{KOPI}; border-radius:22px; padding:30px; text-align:center; margin-top:48px; }}
.foot .a {{ font-family:'Fraunces',serif; color:{KREM}; font-size:20px; font-weight:800; }}
.foot .b {{ color:#CDBBA5; font-size:14px; margin-top:4px; }}

.judul-halaman {{ margin:26px 0 6px; }}
</style>
""", unsafe_allow_html=True)

# ============ HEADER ============
def logo_html(path="logo bps.webp"):
    if not os.path.exists(path):
        return ""
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    return f'<img src="data:image/webp;base64,{b64}" alt="Logo BPS">'

st.markdown(f"""
<div class="brand">
    {logo_html()}
    <div>
        <div class="nama">SIHARGA</div>
        <div class="kota">Badan Pusat Statistik Kota Bengkulu</div>
    </div>
</div>
""", unsafe_allow_html=True)

st.write("")
menu = st.radio(
    "Navigasi",
    ["Beranda", "Data IHK", "Inflasi", "Deflasi", "Analisis Harga"],
    horizontal=True,
    label_visibility="collapsed",
)

# ============ BERANDA ============
if menu == "Beranda":
    st.markdown("""
    <div class="hero">
        <span class="tag">Sistem Informasi Harga dan Analisis</span>
        <h1>Pantau harga di Kota Bengkulu, dengan data resmi BPS.</h1>
        <p>Lihat perkembangan Indeks Harga Konsumen, inflasi, deflasi,
        dan perubahan harga komoditas dalam satu tempat.</p>
    </div>
    """, unsafe_allow_html=True)

    # Ticker komoditas
    item = ["Beras", "Cabai Merah", "Cabai Rawit", "Bawang Merah", "Minyak Goreng",
            "Telur Ayam", "Daging Ayam", "Gula Pasir"]
    isi = "".join(f"<span><b>●</b>{i}</span>" for i in item) * 2
    st.markdown(f'<div class="ticker"><div class="ticker-track">{isi}</div></div>',
                unsafe_allow_html=True)

    # Kartu ringkasan
    st.markdown("## Ringkasan statistik")
    a, b, c = st.columns(3, gap="large")
    a.markdown("""<div class="kartu">
        <div class="label">Indeks Harga Konsumen</div>
        <div class="nilai">—</div>
        <div class="ket">Isi dengan angka IHK terbaru</div></div>""", unsafe_allow_html=True)
    b.markdown("""<div class="kartu naik">
        <div class="label">Inflasi</div>
        <div class="nilai">— %</div>
        <div class="ket">Kenaikan harga bulan ini</div></div>""", unsafe_allow_html=True)
    c.markdown("""<div class="kartu turun">
        <div class="label">Deflasi</div>
        <div class="nilai">— %</div>
        <div class="ket">Penurunan harga bulan ini</div></div>""", unsafe_allow_html=True)

    # Grafik
    st.markdown("## Perkembangan inflasi dan deflasi")
    data = pd.DataFrame({
        "Bulan": ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun"],
        "Inflasi": [0, 0, 0, 0, 0, 0],
        "Deflasi": [0, 0, 0, 0, 0, 0],
    }).set_index("Bulan")

    st.area_chart(data, color=[BATA, SAGE], height=320)
    st.caption("Grafik masih contoh tampilan. Angka nol akan diganti dengan data resmi BPS.")

    # Komoditas
    st.markdown("## Komoditas yang dipantau")
    daftar = [("🍚", "Beras"), ("🌶️", "Cabai"), ("🧅", "Bawang"), ("🥚", "Telur")]
    for kolom, (ikon, nama) in zip(st.columns(4, gap="medium"), daftar):
        kolom.markdown(f"""<div class="komo">
            <div class="ikon">{ikon}</div>
            <div class="nm">{nama}</div>
            <div class="hg">Harga: —</div></div>""", unsafe_allow_html=True)

    # Tentang
    st.write("")
    st.markdown("""
    <div class="tentang">
        <h3>Tentang SIHARGA</h3>
        <p style="max-width:760px;margin:0;">
        SIHARGA menyajikan perkembangan Indeks Harga Konsumen, inflasi, deflasi,
        dan analisis harga di Kota Bengkulu. Seluruh informasi disusun dari
        publikasi resmi Badan Pusat Statistik.</p>
    </div>
    """, unsafe_allow_html=True)

# ============ HALAMAN LAIN ============
elif menu == "Data IHK":
    st.markdown("<h1 class='judul-halaman'>Data Indeks Harga Konsumen</h1>", unsafe_allow_html=True)
    st.info("Data IHK resmi BPS Kota Bengkulu akan ditampilkan di sini.")

elif menu == "Inflasi":
    st.markdown("<h1 class='judul-halaman'>Informasi Inflasi</h1>", unsafe_allow_html=True)
    st.info("Informasi inflasi akan ditampilkan di sini.")

elif menu == "Deflasi":
    st.markdown("<h1 class='judul-halaman'>Informasi Deflasi</h1>", unsafe_allow_html=True)
    st.info("Informasi deflasi akan ditampilkan di sini.")

elif menu == "Analisis Harga":
    st.markdown("<h1 class='judul-halaman'>Analisis Harga Komoditas</h1>", unsafe_allow_html=True)
    st.info("Analisis harga akan ditampilkan di sini.")

# ============ FOOTER ============
st.markdown("""
<div class="foot">
    <div class="a">BADAN PUSAT STATISTIK KOTA BENGKULU</div>
    <div class="b">SIHARGA | Sistem Informasi Harga dan Analisis</div>
</div>
""", unsafe_allow_html=True)
