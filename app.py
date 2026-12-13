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
html, body, [class*="css"] {font-family:'Plus Jakarta Sans',sans-serif;}
.stApp {background:#F7F2EA;color:#493326;}
.block-container {padding-top:1.5rem;max-width:1500px;}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#493326,#76563F);}
[data-testid="stSidebar"] * {color:#FFF9F1;}
[data-testid="stSidebar"] .stRadio label {padding:7px 0;}
.hero {background:linear-gradient(110deg,#493326,#8A674C);padding:30px 34px;border-radius:18px;color:#FFF9F1;margin-bottom:20px;box-shadow:0 8px 22px #49332618;}
.hero h1 {color:#FFF9F1;font-size:38px;margin:0;}
.hero p {color:#F0E4D5;margin:8px 0 0 0;}
.section {font-size:19px;font-weight:800;color:#493326;margin:12px 0;}
.kpi {background:#FFFFFF;border:1px solid #E5D7C5;border-radius:15px;padding:18px 20px;box-shadow:0 5px 16px #49332610;min-height:115px;}
.kpi .label {font-size:13px;color:#76685B;font-weight:700;}
.kpi .value {font-size:28px;font-weight:800;color:#493326;margin-top:5px;}
.kpi .note {font-size:12px;color:#76685B;margin-top:4px;}
.panel {background:#FFFFFF;border:1px solid #E5D7C5;border-radius:16px;padding:18px 20px;margin-bottom:14px;}
.small-note {font-size:12px;color:#76685B;}
div[data-testid="stMetric"] {background:#FFFFFF;border:1px solid #E5D7C5;padding:14px;border-radius:14px;}
div[data-testid="stMetric"] label {color:#76685B;}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {color:#493326;}
.stButton button,.stDownloadButton button {border-radius:9px;font-weight:700;border:1px solid #795B45;color:#493326;background:#F1E7DA;}
.stButton button:hover,.stDownloadButton button:hover {border-color:#493326;color:#FFFFFF;background:#795B45;}
[data-testid="stFileUploader"] {background:#FFFFFF;border:1px dashed #CDBBA6;border-radius:14px;padding:12px;}
</style>
""", unsafe_allow_html=True)

# =========================================================
# KONFIGURASI DATA EXCEL BPS
# =========================================================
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
CONTRIB_COLS = ["Andil MtM", "Andil YtD", "Andil YoY"]

MONTHS = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember"
]


def norm_col(value):
    return re.sub(r"\s+", " ", str(value).strip()).lower()


def parse_workbook(file):
    """Cari baris header secara otomatis pada setiap sheet Excel."""
    book = pd.ExcelFile(file)
    frames = []
    errors = []

    for sheet in book.sheet_names:
        raw = pd.read_excel(book, sheet_name=sheet, header=None)
        header_row = None

        for i in range(min(30, len(raw))):
            vals = [norm_col(x) for x in raw.iloc[i].tolist()]
            if "tahun" in vals and "nama komoditas" in vals and "flag" in vals:
                header_row = i
                break

        if header_row is None:
            errors.append(f"Sheet '{sheet}': baris header tidak ditemukan.")
            continue

        data = pd.read_excel(book, sheet_name=sheet, header=header_row)
        data.columns = [str(c).strip() for c in data.columns]
        lookup = {norm_col(c): c for c in data.columns}

        missing = [c for c in REQUIRED if norm_col(c) not in lookup]

        if missing:
            errors.append(
                f"Sheet '{sheet}': kolom tidak ditemukan: {', '.join(missing)}"
            )
            continue

        data = data[[lookup[norm_col(c)] for c in REQUIRED]].copy()
        data.columns = REQUIRED
        data = data.dropna(subset=["Tahun", "Bulan", "Nama Komoditas"])

        for col in NUMERIC:
            data[col] = pd.to_numeric(data[col], errors="coerce")

        data["Nama Kota"] = data["Nama Kota"].astype(str).str.strip()
        data["Nama Komoditas"] = data["Nama Komoditas"].astype(str).str.strip()

        data["Kode Komoditas"] = (
            data["Kode Komoditas"]
            .astype(str)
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
            "Tidak ditemukan sheet dengan format tabel BPS yang sesuai. "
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
    if pd.isna(x):
        return "—"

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
        return "periode tidak diketahui"

    return f"{MONTHS[int(row['Bulan']) - 1]} {int(row['Tahun'])}"


def get_general(data):
    general = data[data["Flag"] == 0].copy()

    if general.empty:
        general = data[
            data["Kode Komoditas"].str.replace(
                r"\.0$", "", regex=True
            ) == "0"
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
        return [
            "Baris data umum (Flag 0) tidak ditemukan. "
            "Periksa kembali file Excel."
        ]

    if selected_period is None:
        row = general.iloc[-1]
    else:
        found = general[general["Periode"] == selected_period]

        if found.empty:
            return ["Data umum untuk periode yang dipilih tidak tersedia."]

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
                f"Data {label} untuk {month} belum tersedia pada file."
            )
        elif val > 0:
            statements.append(
                f"Pada {month}, Kota Bengkulu mengalami inflasi {label} "
                f"sebesar {fmt_pct(val)} dibanding {compare}."
            )
        elif val < 0:
            statements.append(
                f"Pada {month}, Kota Bengkulu mengalami deflasi {label} "
                f"sebesar {fmt_pct(abs(val))} dibanding {compare}."
            )
        else:
            statements.append(
                f"Pada {month}, perkembangan harga {label} "
                "tercatat stabil (0,00%)."
            )

    mm = row["Inflasi MtM"]

    if pd.notna(mm):
        if mm > 0:
            statements.append(
                "Kesimpulan: terjadi kenaikan harga secara bulanan. "
                "Komoditas dengan andil positif terbesar dapat dilihat "
                "pada bagian pendorong inflasi."
            )
        elif mm < 0:
            statements.append(
                "Kesimpulan: terjadi penurunan harga secara bulanan. "
                "Komoditas dengan andil negatif terbesar dapat dilihat "
                "pada bagian pendorong deflasi."
            )
        else:
            statements.append(
                "Kesimpulan: tidak terdapat perubahan inflasi bulanan "
                "pada periode ini."
            )

    return statements


# =========================================================
# SESSION STATE DAN NAVIGASI
# =========================================================
if "all_data" not in st.session_state:
    st.session_state.all_data = pd.DataFrame(
        columns=REQUIRED + ["Periode", "Periode Label"]
    )

if "loaded_files" not in st.session_state:
    st.session_state.loaded_files = []

with st.sidebar:
    st.markdown("## 🏛️ BPS KOTA BENGKULU")
    st.markdown("# SIHARGA")
    st.caption("Sistem Informasi Harga")
    st.divider()

    menu = st.radio(
        "MENU UTAMA",
        [
            "Beranda",
            "Upload Data Excel",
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
    st.caption("Data bersumber dari file Excel yang diunggah pengguna.")

data = st.session_state.all_data.copy()
has_data = not data.empty
latest = get_latest(data) if has_data else None


# =========================================================
# BERANDA
# =========================================================
if menu == "Beranda":

    st.markdown("""
    <div class="hero">
      <div style="font-weight:700;color:#E7C9A5;">
        SISTEM INFORMASI HARGA
      </div>
      <h1>SIHARGA</h1>
      <p>
        Pengolahan, pemantauan, dan analisis Indeks Harga Konsumen
        Kota Bengkulu.
      </p>
    </div>
    """, unsafe_allow_html=True)

    if not has_data:
        st.info(
            "Belum ada data. Buka menu **Upload Data Excel** "
            "untuk mengunggah file bahan rilis BPS."
        )

        st.markdown("### Alur penggunaan")

        a, b, c = st.columns(3)

        a.markdown(
            "**1. Unggah**\n\n"
            "Pilih file Excel dengan format bahan rilis BPS."
        )

        b.markdown(
            "**2. Proses otomatis**\n\n"
            "SIHARGA membaca IHK, inflasi, deflasi, andil, dan komoditas."
        )

        c.markdown(
            "**3. Lihat hasil**\n\n"
            "Dashboard, grafik, analisis, dan laporan akan tersedia."
        )

    else:
        city = str(latest["Nama Kota"])
        period = period_name(latest)

        st.caption(f"Wilayah: {city}  •  Periode terbaru: {period}")

        k1, k2, k3, k4 = st.columns(4)

        k1.metric("IHK Umum", fmt_num(latest["IHK"]), period)
        k2.metric(
            "Inflasi / Deflasi MtM",
            fmt_pct(latest["Inflasi MtM"]),
            status_rate(latest["Inflasi MtM"])
        )
        k3.metric("Inflasi YtD", fmt_pct(latest["Inflasi YtD"]))
        k4.metric("Inflasi YoY", fmt_pct(latest["Inflasi YoY"]))

        st.markdown(
            '<div class="section">Analisis otomatis periode terbaru</div>',
            unsafe_allow_html=True
        )

        with st.container(border=True):
            for i, sentence in enumerate(analysis_text(data)):
                st.write(f"{i+1}. {sentence}")

        st.markdown(
            '<div class="section">Ringkasan komoditas</div>',
            unsafe_allow_html=True
        )

        latest_rows = data[data["Periode"] == latest["Periode"]]
        commodities = latest_rows[latest_rows["Flag"] == 3].copy()

        if not commodities.empty:
            positive = commodities.sort_values(
                "Andil MtM", ascending=False
            ).head(5)

            negative = commodities.sort_values(
                "Andil MtM", ascending=True
            ).head(5)

            left, right = st.columns(2)

            with left:
                st.markdown("**Andil inflasi terbesar (positif)**")

                st.dataframe(
                    positive[
                        ["Nama Komoditas", "Inflasi MtM", "Andil MtM"]
                    ].rename(columns={"Nama Komoditas": "Komoditas"}).round(4),
                    hide_index=True,
                    use_container_width=True
                )

            with right:
                st.markdown("**Andil deflasi terbesar (negatif)**")

                st.dataframe(
                    negative[
                        ["Nama Komoditas", "Inflasi MtM", "Andil MtM"]
                    ].rename(columns={"Nama Komoditas": "Komoditas"}).round(4),
                    hide_index=True,
                    use_container_width=True
                )


# =========================================================
# UPLOAD DATA
# =========================================================
elif menu == "Upload Data Excel":

    st.markdown(
        '<div class="hero"><h1>Upload Data Excel</h1>'
        '<p>Unggah file bahan rilis inflasi BPS tanpa mengubah '
        'susunan kolom Excel.</p></div>',
        unsafe_allow_html=True
    )

    st.markdown("### Cara mengunggah")
    st.write("1. Pilih file Excel bahan rilis BPS (`.xlsx` atau `.xls`).")
    st.write(
        "2. Sistem mencari baris header secara otomatis, "
        "termasuk jika terdapat judul di atas tabel."
    )
    st.write(
        "3. Data IHK, inflasi, deflasi, andil, dan komoditas "
        "akan ditampilkan."
    )
    st.write(
        "4. Untuk membangun riwayat bulanan, unggah file "
        "untuk bulan-bulan sebelumnya juga."
    )

    files = st.file_uploader(
        "Pilih satu atau beberapa file Excel",
        type=["xlsx", "xls"],
        accept_multiple_files=True
    )

    if files:
        for uploaded in files:

            if uploaded.name in st.session_state.loaded_files:
                st.warning(
                    f"{uploaded.name} sudah pernah dimasukkan pada sesi ini."
                )
                continue

            try:
                parsed, warnings = parse_workbook(
                    BytesIO(uploaded.getvalue())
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

            except Exception as exc:
                st.error(f"Gagal membaca {uploaded.name}: {exc}")

    if not st.session_state.all_data.empty:

        combined = st.session_state.all_data.copy()

        combined = combined.drop_duplicates(
            subset=["Periode", "Kode Kota", "Kode Komoditas"],
            keep="last"
        ).sort_values(["Periode", "Flag", "Kode Komoditas"])

        st.session_state.all_data = combined

        st.markdown("### Data yang sudah masuk")

        st.write(
            f"Jumlah periode: **{combined['Periode'].nunique()}** "
            f"| Jumlah baris: **{len(combined)}**"
        )

        st.dataframe(
            combined[
                [
                    "Tahun", "Bulan", "Nama Kota", "Kode Komoditas",
                    "Nama Komoditas", "Flag", "IHK", "Inflasi MtM",
                    "Inflasi YtD", "Inflasi YoY"
                ]
            ].tail(30),
            hide_index=True,
            use_container_width=True
        )

        c1, c2 = st.columns(2)

        with c1:
            if st.button("Hapus seluruh data unggahan", type="secondary"):
                st.session_state.all_data = pd.DataFrame(
                    columns=REQUIRED + ["Periode", "Periode Label"]
                )
                st.session_state.loaded_files = []
                st.rerun()

        with c2:
            st.download_button(
                "Unduh gabungan data yang dibaca (CSV)",
                combined.to_csv(index=False).encode("utf-8-sig"),
                "data_siharga_gabungan.csv",
                "text/csv"
            )

    else:
        st.info("Belum ada file yang diunggah.")


# =========================================================
# DATA IHK
# =========================================================
elif menu == "Data IHK":

    st.markdown(
        '<div class="hero"><h1>Data IHK</h1>'
        '<p>Data indeks harga konsumen menurut kelompok dan komoditas '
        'dari file Excel BPS.</p></div>',
        unsafe_allow_html=True
    )

    if not has_data:
        st.info("Unggah file Excel terlebih dahulu.")

    else:
        periods = sorted(data["Periode"].dropna().unique())

        chosen = st.selectbox(
            "Pilih periode",
            periods,
            format_func=lambda x: pd.Timestamp(x).strftime("%B %Y")
        )

        subset = data[data["Periode"] == chosen].copy()

        general = subset[subset["Flag"] == 0]
        groups = subset[subset["Flag"] == 1]
        subgroups = subset[subset["Flag"] == 2]
        items = subset[subset["Flag"] == 3]

        st.write(
            f"**{len(groups)} kelompok pengeluaran** • "
            f"**{len(subgroups)} subkelompok** • "
            f"**{len(items)} komoditas**"
        )

        if not general.empty:
            st.markdown("#### IHK umum")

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

        st.markdown("#### Kelompok pengeluaran")

        st.dataframe(
            groups[
                [
                    "Kode Komoditas", "Nama Komoditas", "IHK",
                    "Inflasi MtM", "Inflasi YtD", "Inflasi YoY",
                    "Andil MtM"
                ]
            ].round(4),
            hide_index=True,
            use_container_width=True
        )

        st.markdown("#### Rincian komoditas")

        search = st.text_input(
            "Cari nama komoditas",
            placeholder="Contoh: beras, cabai, daging ayam"
        )

        if search:
            items = items[
                items["Nama Komoditas"].str.contains(
                    search, case=False, na=False
                )
            ]

        st.dataframe(
            items[
                [
                    "Kode Komoditas", "Nama Komoditas", "IHK",
                    "Inflasi MtM", "Inflasi YtD", "Inflasi YoY",
                    "Andil MtM"
                ]
            ].round(4),
            hide_index=True,
            use_container_width=True
        )


# =========================================================
# INFLASI DAN DEFLASI
# =========================================================
elif menu in ["Inflasi", "Deflasi"]:

    is_inflation = menu == "Inflasi"

    st.markdown(
        f'<div class="hero"><h1>{menu}</h1>'
        '<p>Perkembangan harga konsumen Kota Bengkulu '
        'berdasarkan data resmi yang diunggah.</p></div>',
        unsafe_allow_html=True
    )

    if not has_data:
        st.info("Unggah file Excel terlebih dahulu.")

    else:
        general = get_general(data)
        periods = sorted(general["Periode"].dropna().unique())

        chosen = st.selectbox(
            "Pilih periode",
            periods,
            index=len(periods)-1,
            format_func=lambda x: pd.Timestamp(x).strftime("%B %Y")
        )

        row = general[general["Periode"] == chosen].iloc[-1]

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "MtM",
            fmt_pct(row["Inflasi MtM"]),
            status_rate(row["Inflasi MtM"])
        )

        col2.metric(
            "YtD",
            fmt_pct(row["Inflasi YtD"]),
            status_rate(row["Inflasi YtD"])
        )

        col3.metric(
            "YoY",
            fmt_pct(row["Inflasi YoY"]),
            status_rate(row["Inflasi YoY"])
        )

        st.markdown("### Penjelasan")

        for sentence in analysis_text(data, chosen):
            st.write("• " + sentence)

        month_data = data[data["Periode"] == chosen]
        items = month_data[month_data["Flag"] == 3].copy()

        if not items.empty:

            if is_inflation:
                result = items[
                    items["Andil MtM"] > 0
                ].sort_values("Andil MtM", ascending=False)

                title = "Komoditas dengan andil positif"

            else:
                result = items[
                    items["Andil MtM"] < 0
                ].sort_values("Andil MtM")

                title = "Komoditas dengan andil negatif"

            st.markdown(f"### {title}")

            if result.empty:
                st.info(
                    "Tidak ada komoditas dengan andil sesuai kategori "
                    "pada periode ini."
                )

            else:
                st.dataframe(
                    result[
                        ["Nama Komoditas", "IHK", "Inflasi MtM", "Andil MtM"]
                    ].round(4),
                    hide_index=True,
                    use_container_width=True
                )


# =========================================================
# ANALISIS HARGA
# =========================================================
elif menu == "Analisis Harga":

    st.markdown(
        '<div class="hero"><h1>Analisis Harga</h1>'
        '<p>Identifikasi komoditas dan kelompok yang berkontribusi '
        'terhadap perubahan harga.</p></div>',
        unsafe_allow_html=True
    )

    if not has_data:
        st.info("Unggah file Excel terlebih dahulu.")

    else:
        periods = sorted(data["Periode"].dropna().unique())

        chosen = st.selectbox(
            "Periode analisis",
            periods,
            index=len(periods)-1,
            format_func=lambda x: pd.Timestamp(x).strftime("%B %Y")
        )

        subset = data[data["Periode"] == chosen]

        groups = subset[subset["Flag"] == 1].copy()
        items = subset[subset["Flag"] == 3].copy()

        if not groups.empty:

            st.markdown("### Analisis kelompok pengeluaran")

            group_sort = groups.sort_values(
                "Andil MtM", ascending=False
            )

            st.dataframe(
                group_sort[
                    ["Nama Komoditas", "IHK", "Inflasi MtM", "Andil MtM"]
                ].round(4),
                hide_index=True,
                use_container_width=True
            )

            chart = alt.Chart(group_sort).mark_bar().encode(
                x=alt.X("Andil MtM:Q", title="Andil MtM"),
                y=alt.Y("Nama Komoditas:N", sort="-x", title=None),
                color=alt.condition(
                    alt.datum["Andil MtM"] >= 0,
                    alt.value(RED),
                    alt.value(GREEN)
                ),
                tooltip=[
                    "Nama Komoditas", "Inflasi MtM", "Andil MtM"
                ]
            ).properties(height=360)

            st.altair_chart(chart, use_container_width=True)

        if not items.empty:

            st.markdown(
                "### Komoditas dengan perubahan andil terbesar"
            )

            top = pd.concat([
                items.nlargest(10, "Andil MtM"),
                items.nsmallest(10, "Andil MtM")
            ]).drop_duplicates(subset=["Kode Komoditas"])

            st.dataframe(
                top[
                    [
                        "Kode Komoditas", "Nama Komoditas", "IHK",
                        "Inflasi MtM", "Andil MtM"
                    ]
                ].round(4),
                hide_index=True,
                use_container_width=True
            )

        st.markdown("### Narasi analisis")

        for sentence in analysis_text(data, chosen):
            st.write("• " + sentence)


# =========================================================
# VISUALISASI
# =========================================================
elif menu == "Visualisasi Data":

    st.markdown(
        '<div class="hero"><h1>Visualisasi Data</h1>'
        '<p>Grafik perkembangan IHK dan inflasi Kota Bengkulu.</p></div>',
        unsafe_allow_html=True
    )

    if not has_data:
        st.info("Unggah file Excel terlebih dahulu.")

    else:
        general = get_general(data).sort_values("Periode")

        if general.empty:
            st.warning("Data umum Flag 0 tidak ditemukan.")

        else:
            chart_data = general.copy()
            chart_data["Periode"] = chart_data["Periode"].dt.strftime("%b %Y")

            st.markdown("### Perkembangan IHK")

            chart = alt.Chart(chart_data).mark_line(
                point=True, strokeWidth=3
            ).encode(
                x=alt.X(
                    "Periode:N",
                    sort=None,
                    axis=alt.Axis(labelAngle=-35),
                    title=None
                ),
                y=alt.Y(
                    "IHK:Q",
                    title="Indeks",
                    scale=alt.Scale(zero=False)
                ),
                tooltip=["Periode", "IHK"]
            ).properties(height=300)

            st.altair_chart(chart, use_container_width=True)

            st.markdown("### Inflasi MtM, YtD, dan YoY")

            long = chart_data.melt(
                id_vars=["Periode"],
                value_vars=RATE_COLS,
                var_name="Ukuran",
                value_name="Persentase"
            )

            chart2 = alt.Chart(long).mark_line(
                point=True, strokeWidth=2.5
            ).encode(
                x=alt.X(
                    "Periode:N",
                    sort=None,
                    axis=alt.Axis(labelAngle=-35),
                    title=None
                ),
                y=alt.Y(
                    "Persentase:Q",
                    title="Persen (%)"
                ),
                color=alt.Color("Ukuran:N"),
                tooltip=["Periode", "Ukuran", "Persentase"]
            ).properties(height=330)

            zero = alt.Chart(
                pd.DataFrame({"y": [0]})
            ).mark_rule(
                color="#94A3B8",
                strokeDash=[5, 4]
            ).encode(y="y:Q")

            st.altair_chart(
                chart2 + zero,
                use_container_width=True
            )


# =========================================================
# LAPORAN
# =========================================================
elif menu == "Laporan":

    st.markdown(
        '<div class="hero"><h1>Laporan</h1>'
        '<p>Unduh ringkasan IHK, inflasi, deflasi, dan rincian komoditas.</p></div>',
        unsafe_allow_html=True
    )

    if not has_data:
        st.info("Unggah file Excel terlebih dahulu.")

    else:
        general = get_general(data).sort_values(
            "Periode", ascending=False
        )

        report = general[
            [
                "Tahun", "Bulan", "Nama Kota", "IHK",
                "Inflasi MtM", "Inflasi YtD", "Inflasi YoY",
                "Andil MtM", "Andil YtD", "Andil YoY"
            ]
        ].copy()

        st.markdown("### Ringkasan bulanan")

        st.dataframe(
            report.round(4),
            hide_index=True,
            use_container_width=True
        )

        st.download_button(
            "Unduh ringkasan IHK (CSV)",
            report.to_csv(index=False).encode("utf-8-sig"),
            "laporan_siharga_ihk.csv",
            "text/csv"
        )

        chosen = st.selectbox(
            "Periode untuk laporan analisis",
            sorted(general["Periode"].unique()),
            index=len(general["Periode"].unique())-1,
            format_func=lambda x: pd.Timestamp(x).strftime("%B %Y")
        )

        narratives = analysis_text(data, chosen)

        report_text = (
            "LAPORAN ANALISIS SIHARGA - BPS KOTA BENGKULU\n\n"
            + "\n".join(
                f"{i+1}. {line}"
                for i, line in enumerate(narratives)
            )
        )

        st.markdown("### Narasi analisis")

        for line in narratives:
            st.write("• " + line)

        st.download_button(
            "Unduh analisis (TXT)",
            report_text.encode("utf-8"),
            "analisis_siharga.txt",
            "text/plain"
        )


st.markdown(
    '<div style="text-align:center;color:#76685B;font-size:12px;padding:25px 0 10px;">'
    '© 2026 SIHARGA · BPS Kota Bengkulu · Pengolahan berdasarkan file Excel yang diunggah'
    '</div>',
    unsafe_allow_html=True
)
