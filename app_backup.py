import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="SIHARGA | BPS Kota Bengkulu",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #FAF7F1;
    color: #493326;
}
header {
    background-color: transparent;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}
h1, h2, h3 {
    color: #493326;
}
div.stButton > button {
    background-color: #795B45;
    color: white;
    border-radius: 10px;
    border: none;
    padding: 10px 22px;
}
div.stButton > button:hover {
    background-color: #493326;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# HEADER BPS
kiri, kanan = st.columns([1, 7])

with kiri:
    st.image("logo bps.webp", width=75)

with kanan:
    st.markdown("""
    <h3 style="margin-bottom:0;">BADAN PUSAT STATISTIK</h3>
    <p style="color:#795B45;">KOTA BENGKULU</p>
    """, unsafe_allow_html=True)

st.divider()

# MENU NAVIGASI
menu = st.radio(
    "MENU UTAMA",
    ["Beranda", "Data IHK", "Inflasi", "Deflasi", "Analisis Harga"],
    horizontal=True
)

st.divider()

# BERANDA
if menu == "Beranda":

    st.markdown("""
    <div style="
        background:linear-gradient(120deg,#493326,#795B45);
        padding:45px;
        border-radius:20px;
        color:white;">
        <p style="color:#E9DDCC;letter-spacing:3px;">
        SISTEM INFORMASI HARGA DAN ANALISIS
        </p>
        <h1 style="color:white;font-size:48px;">
        Selamat Datang di SIHARGA
        </h1>
        <p style="color:#F5EBDD;font-size:18px;">
        Pusat informasi perkembangan Indeks Harga Konsumen,
        inflasi, deflasi, dan analisis harga Kota Bengkulu.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    st.image(
        "https://images.unsplash.com/photo-1460925895917-afdab827c52f",
        use_container_width=True
    )

    st.markdown("## Jelajahi Informasi")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("### 📊 Data IHK")
        st.write("Informasi perkembangan Indeks Harga Konsumen.")

    with c2:
        st.markdown("### 📈 Inflasi")
        st.write("Informasi perubahan kenaikan harga.")

    with c3:
        st.markdown("### 📉 Deflasi")
        st.write("Informasi perubahan penurunan harga.")

    st.markdown("## Mengenal SIHARGA")

    st.write("""
    SIHARGA merupakan media informasi statistik yang
    menyajikan perkembangan harga dan indikator IHK
    di Kota Bengkulu berdasarkan publikasi Badan Pusat Statistik.
    """)

# HALAMAN LAIN
elif menu == "Data IHK":
    st.title("Data Indeks Harga Konsumen")
    st.info("Halaman data IHK akan kita buat berikutnya.")

elif menu == "Inflasi":
    st.title("Informasi Inflasi")
    st.info("Halaman inflasi akan kita buat berikutnya.")

elif menu == "Deflasi":
    st.title("Informasi Deflasi")
    st.info("Halaman deflasi akan kita buat berikutnya.")

elif menu == "Analisis Harga":
    st.title("Analisis Harga Komoditas")
    st.info("Halaman analisis harga akan kita buat berikutnya.")

st.markdown("""
<hr>
<center style="color:#795B45;">
Badan Pusat Statistik Kota Bengkulu<br>
SIHARGA | Sistem Informasi Harga dan Analisis
</center>
""", unsafe_allow_html=True)