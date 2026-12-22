"""Sub menu halaman Data IHK. Letakkan satu folder dengan app.py."""
import pandas as pd
import streamlit as st

BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]
BATAS = 0.01  # ambang warna andil
KUNING = "background-color: #FFF1A8; color: #142D50"
HIJAU = "background-color: #C6EFCE; color: #142D50"
URUTAN = ["Terbesar → terkecil (descending)", "Terkecil → terbesar (ascending)"]


def _angka(digit):
    return lambda v: "—" if pd.isna(v) else f"{v:.{digit}f}".replace(".", ",")


def _tabel(df, kolom, warna=None):
    """Tampilkan tabel; baris diberi warna menurut kolom andil `warna`."""
    if df.empty:
        st.info("Data tidak tersedia.")
        return

    view = df[kolom].reset_index(drop=True)
    formats = {
        c: _angka(4 if c.startswith("Andil") else 2)
        for c in kolom
        if c == "IHK" or c.startswith(("Inflasi", "Andil"))
    }
    styler = view.style.format(formats)

    if warna:
        def gaya(row):
            nilai = round(row[warna], 4) if pd.notna(row[warna]) else 0
            css = KUNING if nilai >= BATAS else HIJAU if nilai <= -BATAS else ""
            return [css] * len(row)

        styler = styler.apply(gaya, axis=1)

    st.dataframe(styler, hide_index=True, use_container_width=True)


def _urut(df, kolom, key):
    arah = st.radio("Urutan", URUTAN, horizontal=True, key=key)
    return df.sort_values(kolom, ascending=arah == URUTAN[1], na_position="last")


def _keterangan(df, kolom):
    nilai = df[kolom].round(4)
    st.caption(
        f"🟨 {kolom} ≥ +0,01: {(nilai >= BATAS).sum()} komoditas · "
        f"🟩 {kolom} ≤ −0,01: {(nilai <= -BATAS).sum()} komoditas · "
        f"total {len(df)} komoditas"
    )


def render_ihk(data):
    periode = sorted(data["Periode"].dropna().unique())
    pilih = st.selectbox(
        "Pilih Periode", periode, index=len(periode) - 1,
        format_func=lambda p: f"{BULAN[pd.Timestamp(p).month - 1]} {pd.Timestamp(p).year}",
        key="ihk_periode",
    )
    df = data[data["Periode"] == pilih].copy()

    # Kode kelompok: subkelompok = kode tanpa 1 digit akhir,
    # komoditas = kode tanpa 5 digit akhir (contoh 1011002 -> 10).
    kode = df["Kode Komoditas"].astype(str).str.lstrip("0")
    potong = {1: 0, 2: 1, 3: 5}
    df["_kode"] = kode
    df["_grup"] = [
        k[:len(k) - potong[int(f)]] if f in potong else ""
        for k, f in zip(kode, df["Flag"])
    ]
    df["_no"] = pd.to_numeric(df["_grup"], errors="coerce")

    nama_grup = dict(
        df[df["Flag"] == 1].sort_values("_no")[["_grup", "Nama Komoditas"]].values
    )
    komoditas = df[df["Flag"] == 3]

    tab_umum, tab_kelompok = st.tabs(
        ["IHK Umum", f"Kelompok Pengeluaran ({len(nama_grup)})"]
    )

    # ---------------- SUB MENU 1: IHK UMUM ----------------
    with tab_umum:
        st.subheader("Tabel 1. IHK Umum")
        _tabel(df[df["Flag"] == 0], [
            "Nama Komoditas", "IHK", "Inflasi MtM", "Inflasi YtD",
            "Inflasi YoY", "Andil MtM", "Andil YtD", "Andil YoY",
        ])

        st.subheader("Tabel 2. Andil Komoditas y-on-y dan m-to-m")
        acuan = st.radio(
            "Urutkan dan warnai berdasarkan", ["Andil YoY", "Andil MtM"],
            horizontal=True, key="umum_acuan",
        )
        hasil = _urut(komoditas, acuan, "umum_urut")
        _keterangan(hasil, acuan)
        _tabel(hasil, [
            "Kode Komoditas", "Nama Komoditas", "IHK", "Inflasi MtM",
            "Andil MtM", "Inflasi YoY", "Andil YoY",
        ], warna=acuan)

    # ---------------- SUB MENU 2: KELOMPOK ----------------
    with tab_kelompok:
        grup = st.selectbox(
            "Pilih Kelompok", ["semua"] + list(nama_grup),
            format_func=lambda g: "Semua Kelompok" if g == "semua"
            else f"{g}. {nama_grup[g]}",
            key="kel_pilih",
        )
        kelompok = df[df["Flag"].isin([1, 2])]
        rinci = komoditas
        if grup != "semua":
            kelompok = kelompok[kelompok["_grup"] == grup]
            rinci = rinci[rinci["_grup"] == grup]

        st.subheader("Tabel 1. Kelompok dan Subkelompok")
        _tabel(kelompok.sort_values(["_no", "Flag", "_kode"]), [
            "Kode Komoditas", "Nama Komoditas", "Flag", "IHK", "Inflasi MtM",
            "Inflasi YoY", "Andil MtM", "Andil YoY",
        ])

        for nomor, judul, jenis, key in [
            (2, "y-on-y", "YoY", "kel_yoy"),
            (3, "m-to-m", "MtM", "kel_mtm"),
        ]:
            st.subheader(f"Tabel {nomor}. Komoditas menurut Andil {judul}")
            hasil = _urut(rinci, f"Andil {jenis}", key)
            _keterangan(hasil, f"Andil {jenis}")
            _tabel(hasil, [
                "Kode Komoditas", "Nama Komoditas", "IHK",
                f"Inflasi {jenis}", f"Andil {jenis}",
            ], warna=f"Andil {jenis}")
