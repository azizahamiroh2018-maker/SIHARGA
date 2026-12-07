import os
import base64
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="SIHARGA | BPS Kota Bengkulu",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============ WARNA ============
KOPI, KREM, KUNYIT = "#4A3326", "#F7F2EA", "#E0A526"
AKTIF, SAGE, BATA, GARIS = "#795B45", "#5E8C6A", "#B5483A", "#E5D7C5"

# ============ FUNGSI BANTU ============
def ke_base64(path):
    ext = path.rsplit(".", 1)[-1].lower()
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    with open(path, "rb") as f:
        return f"data:image/{mime};base64," + base64.b64encode(f.read()).decode()

def logo_html(path="logo bps.webp"):
    if not os.path.exists(path):
        return ""
    return f'<div class="sb-logo"><img src="{ke_base64(path)}" alt="Logo BPS"></div>'

def foto(nama, url=None):
    """Pakai foto lokal (foto/beras.jpg dst) jika ada, kalau tidak pakai URL."""
    for ext in ("jpg", "jpeg", "png", "webp"):
        p = os.path.join("foto", f"{nama.lower()}.{ext}")
        if os.path.exists(p):
            return ke_base64(p)
    return url

# ============ CSS ============
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,800&family=Plus+Jakarta+Sans:wght@400;500;700&display=swap');

html, body, .stApp {{ font-family:'Plus Jakarta Sans',sans-serif; }}
.stApp {{ background:{KREM}; color:{KOPI}; }}
#MainMenu, footer {{ visibility:hidden; }}
header[data-testid="stHeader"] {{ background:transparent; }}
.block-container {{ padding:3rem 3rem 3rem; max-width:1200px; }}
h1,h2,h3 {{ font-family:'Fraunces',serif; color:{KOPI}; letter-spacing:-0.5px; }}
p {{ color:#665345; line-height:1.7; }}

/* ================= SIDEBAR KIRI ================= */
[data-testid="stSidebar"] {{ background:{KOPI}; min-width:270px; max-width:270px; }}
[data-testid="stSidebar"] > div:first-child {{ padding-top:1rem; }}
[data-testid="stSidebarCollapseButton"] {{ display:none; }}

.sb-brand {{ padding:8px 6px 18px; }}
.sb-logo {{ display:inline-block; background:{KREM}; border-radius:14px; padding:8px; margin-bottom:14px; }}
.sb-logo img {{ height:54px; width:auto; display:block; }}
.sb-nama {{ font-family:'Fraunces',serif; font-weight:800; font-size:30px; color:{KREM}; line-height:1.1; }}
.sb-kota {{ font-size:14px; color:#D9C6AE; margin-top:8px; line-height:1.5; letter-spacing:.5px; }}
.sb-garis {{ border:none; border-top:1px solid #8A6F58; margin:6px 0 18px; }}

[data-testid="stSidebar"] div[role="radiogroup"] {{ flex-direction:column; gap:8px; align-items:stretch; }}
[data-testid="stSidebar"] div[role="radiogroup"] > label {{
    width:100%; padding:13px 18px; border-radius:14px; cursor:pointer;
    background:transparent; transition:.2s; margin:0;
}}
[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {{ display:none; }}
[data-testid="stSidebar"] div[role="radiogroup"] > label p {{
    color:#EADFCF; font-size:16px; font-weight:500; margin:0;
}}
[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {{ background:rgba(255,255,255,.08); }}
[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {{ background:{AKTIF}; }}
[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p {{ color:#fff; font-weight:700; }}

.sb-foot {{ margin-top:30px; font-size:12px; color:#BBA68E; padding:0 6px; line-height:1.6; }}

/* ================= KONTEN ================= */
.salam h1 {{ font-size:clamp(30px,4vw,44px); margin:0 0 6px; }}
.salam p {{ color:#8A6F58; font-size:18px; margin:0 0 24px; max-width:620px; }}

.kartu {{ background:#fff; border:1px solid {GARIS}; border-top:5px solid {KUNYIT};
    border-radius:18px; padding:22px 24px; height:100%; }}
.kartu.naik {{ border-top-color:{BATA}; }}
.kartu.turun {{ border-top-color:{SAGE}; }}
.kartu .label {{ font-size:14px; color:#8A6F58; font-weight:600; }}
.kartu .nilai {{ font-family:'Fraunces',serif; font-size:38px; font-weight:800; color:{KOPI}; margin:4px 0 0; }}
.kartu .ket {{ font-size:13px; color:#8A6F58; }}

.galeri {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:22px; }}
.galeri .foto {{ width:100%; height:210px; object-fit:cover; border-radius:22px; display:block; background:#EADFCF; }}
.galeri .kosong {{ width:100%; height:210px; border-radius:22px; background:#EADFCF; color:#8A6F58;
    display:flex; align-items:center; justify-content:center; font-size:14px; text-align:center; padding:10px; }}
.galeri .nama {{ font-size:18px; font-weight:600; color:{KOPI}; margin-top:10px; }}

.tentang {{ background:#F0E6D5; border-left:6px solid {KUNYIT}; border-radius:18px; padding:28px 32px; margin-top:8px; }}
.tentang h3 {{ margin:0 0 6px; }}
.tentang p {{ margin:0; max-width:760px; }}

.foot {{ background:{KOPI}; border-radius:20px; padding:26px; text-align:center; margin-top:44px; }}
.foot .a {{ font-family:'Fraunces',serif; color:{KREM}; font-size:19px; font-weight:800; }}
.foot .b {{ color:#CDBBA5; font-size:14px; margin-top:4px; }}
</style>
""", unsafe_allow_html=True)

# ============ SIDEBAR (MENU DI KIRI) ============
MENU = ["Beranda", "Data IHK", "Inflasi", "Deflasi", "Analisis Harga"]
IKON = {"Beranda": "⌂", "Data IHK": "▦", "Inflasi": "↗", "Deflasi": "↘", "Analisis Harga": "⌕"}

with st.sidebar:
    st.markdown(f"""
    <div class="sb-brand">
        {logo_html()}
        <div class="sb-nama">SIHARGA</div>
        <div class="sb-kota">BPS KOTA<br>BENGKULU</div>
    </div>
    <hr class="sb-garis">
    """, unsafe_allow_html=True)

    menu = st.radio(
        "Navigasi",
        MENU,
        format_func=lambda m: f"{IKON[m]}  {m}",
        label_visibility="collapsed",
    )

    st.markdown('<div class="sb-foot">Sistem Informasi Harga dan Analisis</div>',
                unsafe_allow_html=True)

# ============ BERANDA ============
if menu == "Beranda":
    st.markdown("""
    <div class="salam">
        <h1>Selamat Datang di SIHARGA</h1>
        <p>Informasi harga dan perkembangan Indeks Harga Konsumen, inflasi,
        dan deflasi di Kota Bengkulu.</p>
    </div>
    """, unsafe_allow_html=True)

    # Kartu ringkasan
    a, b, c = st.columns(3, gap="large")
    a.markdown("""<div class="kartu"><div class="label">Indeks Harga Konsumen</div>
        <div class="nilai">—</div><div class="ket">Isi dengan angka IHK terbaru</div></div>""",
        unsafe_allow_html=True)
    b.markdown("""<div class="kartu naik"><div class="label">Inflasi</div>
        <div class="nilai">— %</div><div class="ket">Kenaikan harga bulan ini</div></div>""",
        unsafe_allow_html=True)
    c.markdown("""<div class="kartu turun"><div class="label">Deflasi</div>
        <div class="nilai">— %</div><div class="ket">Penurunan harga bulan ini</div></div>""",
        unsafe_allow_html=True)

    # Foto komoditas
    st.markdown("## Mengenal komoditas pangan")
    komoditas = [
        ("Beras",   "https://images.unsplash.com/photo-1586201375761-83865001e31c?auto=format&fit=crop&w=800&q=80"),
        ("Cabai",   "https://images.unsplash.com/photo-1588252303782-cb80119abd6d?auto=format&fit=crop&w=800&q=80"),
        ("Bawang",  None),   # simpan fotonya di foto/bawang.jpg
        ("Sayuran", "https://images.unsplash.com/photo-1508747703725-719777637510?auto=format&fit=crop&w=800&q=80"),
    ]
    html = '<div class="galeri">'
    for nama, url in komoditas:
        src = foto(nama, url)
        gambar = (f'<img class="foto" src="{src}" alt="{nama}">' if src
                  else f'<div class="kosong">Taruh foto di<br>foto/{nama.lower()}.jpg</div>')
        html += f'<div>{gambar}<div class="nama">{nama}</div></div>'
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)

    # Grafik
    st.markdown("## Perkembangan inflasi dan deflasi")
    data = pd.DataFrame({
        "Bulan": ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun"],
        "Inflasi": [0, 0, 0, 0, 0, 0],
        "Deflasi": [0, 0, 0, 0, 0, 0],
    }).set_index("Bulan")
    st.area_chart(data, color=[BATA, SAGE], height=300)
    st.caption("Grafik masih contoh tampilan. Angka nol akan diganti dengan data resmi BPS.")

    # Tentang
    st.markdown("""
    <div class="tentang">
        <h3>Tentang SIHARGA</h3>
        <p>SIHARGA menyajikan perkembangan Indeks Harga Konsumen, inflasi, deflasi,
        dan analisis harga di Kota Bengkulu. Seluruh informasi disusun dari
        publikasi resmi Badan Pusat Statistik.</p>
    </div>
    """, unsafe_allow_html=True)

# ============ HALAMAN LAIN ============
elif menu == "Data IHK":
    st.title("Data Indeks Harga Konsumen")
    st.info("Data IHK resmi BPS Kota Bengkulu akan ditampilkan di sini.")

elif menu == "Inflasi":
    st.title("Informasi Inflasi")
    st.info("Informasi inflasi akan ditampilkan di sini.")

elif menu == "Deflasi":
    st.title("Informasi Deflasi")
    st.info("Informasi deflasi akan ditampilkan di sini.")

elif menu == "Analisis Harga":
    st.title("Analisis Harga Komoditas")
    st.info("Analisis harga akan ditampilkan di sini.")

# ============ FOOTER ============
st.markdown("""
<div class="foot">
    <div class="a">BADAN PUSAT STATISTIK KOTA BENGKULU</div>
    <div class="b">SIHARGA | Sistem Informasi Harga dan Analisis</div>
</div>
""", unsafe_allow_html=True)
