import streamlit as st
import plotly.express as px
import pandas as pd

st.set_page_config(
    page_title="SIHARGA | BPS Kota Bengkulu",
    page_icon="📊",
    layout="wide"
)

# WARNA DAN TAMPILAN
st.markdown("""
<style>
.stApp {
    background: #F7F2EA;
    color: #493326;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    padding-left: 3rem;
    padding-right: 3rem;
    max-width: 100%;
}

h1, h2, h3 {
    color: #493326;
}

p {
    color: #665345;
}

[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E5D7C5;
    padding: 20px;
    border-radius: 15px;
}

[data-testid="stMetricValue"] {
    color: #493326;
}

div.stButton > button {
    background: #795B45;
    color: white;
    border-radius: 10px;
    border: none;
}

/* HEADER BPS */
.bps-header {
    display: flex;
    align-items: center;
    gap: 18px;
    width: 100%;
    padding: 10px 0;
}

.bps-header img {
    width: 85px;
    height: auto;
    object-fit: contain;
}

.bps-title {
    font-size: clamp(16px, 2.5vw, 25px);
    font-weight: 800;
    color: #493326;
    line-height: 1.3;
    overflow-wrap: break-word;
}

.bps-subtitle {
    font-size: 16px;
    color: #795B45;
    margin-top: 4px;
}
</style>
""", unsafe_allow_html=True)

# HEADER BPS
logo, identitas = st.columns([1, 8], gap="small")

with logo:
    st.image("logo bps.webp", width=85)

with identitas:
    st.markdown("""
    <div style="padding: 10px 0;">
        <div class="bps-title">BADAN PUSAT STATISTIK</div>
        <div class="bps-subtitle">KOTA BENGKULU</div>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# MENU
menu = st.radio(
    "Navigasi",
    ["Beranda", "Data IHK", "Inflasi", "Deflasi", "Analisis Harga"],
    horizontal=True,
    label_visibility="collapsed"
)

st.divider()

# BERANDA
if menu == "Beranda":

    st.markdown("""
    <div style="
        background:linear-gradient(110deg,#493326,#795B45);
        padding:45px;
        border-radius:22px;
        color:white;">
        <p style="color:#E9DDCC;letter-spacing:3px;">
        SISTEM INFORMASI HARGA DAN ANALISIS
        </p>
        <h1 style="color:white;font-size:44px;">
        Selamat Datang di SIHARGA
        </h1>
        <p style="color:#F7F2EA;font-size:17px;">
        Mengenal perkembangan Indeks Harga Konsumen,
        inflasi, deflasi, dan perubahan harga di Kota Bengkulu.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    st.image(
        "https://images.unsplash.com/photo-1460925895917-afdab827c52f",
        use_container_width=True
    )

    st.markdown("## Ringkasan Informasi Statistik")

    a, b, c = st.columns(3)

    a.metric("📊 Indeks Harga Konsumen", "Data BPS")
    b.metric("📈 Inflasi", "Data BPS")
    c.metric("📉 Deflasi", "Data BPS")

    st.markdown("## Perkembangan Inflasi dan Deflasi")

    data = pd.DataFrame({
        "Bulan": ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun"],
        "Inflasi": [0, 0, 0, 0, 0, 0],
        "Deflasi": [0, 0, 0, 0, 0, 0]
    })

    fig = px.line(
        data,
        x="Bulan",
        y=["Inflasi", "Deflasi"],
        markers=True,
        title="Contoh Tampilan Grafik Bulanan"
    )

    fig.update_layout(
        paper_bgcolor="#F7F2EA",
        plot_bgcolor="#FFFFFF",
        font_color="#493326"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("## Mengenal Komoditas Pangan")

    x, y, z = st.columns(3)

    with x:
        st.image(
            "https://images.unsplash.com/photo-1586201375761-83865001e31c",
            use_container_width=True
        )
        st.markdown("*Beras*")

    with y:
        st.image(
            "https://images.unsplash.com/photo-1588252303782-cb80119abd6d",
            use_container_width=True
        )
        st.markdown("*Cabai*")

    with z:
        st.image(
            "https://images.unsplash.com/photo-1508747703725-719777637510",
            use_container_width=True
        )
        st.markdown("*Bahan Pangan*")

    st.markdown("## Tentang SIHARGA")

    st.write("""
    SIHARGA merupakan media informasi statistik yang
    menyajikan perkembangan Indeks Harga Konsumen,
    inflasi, deflasi, dan analisis harga di Kota Bengkulu.
    Informasi disusun berdasarkan publikasi resmi
    Badan Pusat Statistik.
    """)

# HALAMAN LAIN
elif menu == "Data IHK":
    st.title("📊 Data Indeks Harga Konsumen")
    st.info("Data IHK resmi BPS Kota Bengkulu akan ditampilkan di sini.")

elif menu == "Inflasi":
    st.title("📈 Informasi Inflasi")
    st.info("Informasi inflasi akan ditampilkan di sini.")

elif menu == "Deflasi":
    st.title("📉 Informasi Deflasi")
    st.info("Informasi deflasi akan ditampilkan di sini.")

elif menu == "Analisis Harga":
    st.title("🔎 Analisis Harga Komoditas")
    st.info("Analisis harga akan ditampilkan di sini.")

# FOOTER
st.markdown("""
<hr>
<div style="background:#493326;padding:25px;border-radius:15px;
text-align:center;">
<h3 style="color:#F7F2EA;">BADAN PUSAT STATISTIK</h3>
<p style="color:#E9DDCC;">KOTA BENGKULU</p>
<p style="color:#E9DDCC;">
SIHARGA | Sistem Informasi Harga dan Analisis
</p>
</div>
""", unsafe_allow_html=True)