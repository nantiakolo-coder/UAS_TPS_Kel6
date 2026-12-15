import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from utils.core import validate_and_calculate
from utils.session import init_session_state


# ==========================================
# INISIALISASI
# ==========================================

init_session_state()

project = st.session_state.project
activities = st.session_state.activities.copy()


# ==========================================
# JUDUL HALAMAN
# ==========================================

st.header("Tahap 6 — Gantt Chart")

st.write(
    "Visualisasi jadwal pelaksanaan aktivitas "
    "budidaya kacang panjang berdasarkan hasil analisis CPM."
)


# ==========================================
# ANALISIS DATA
# ==========================================

try:
    analysis = validate_and_calculate(activities)
    cpm = analysis["cpm"].copy()

except Exception as exc:
    st.error(f"Data belum dapat dianalisis: {exc}")
    st.stop()


# ==========================================
# VALIDASI KOLOM
# ==========================================

kolom_wajib = [
    "Kode",
    "Aktivitas",
    "ES",
    "EF",
    "Durasi",
    "Kritis"
]

kolom_hilang = [
    kolom for kolom in kolom_wajib
    if kolom not in cpm.columns
]

if kolom_hilang:
    st.error(
        f"Kolom berikut tidak ditemukan: {kolom_hilang}"
    )
    st.stop()


for kolom in ["ES", "EF", "Durasi"]:
    cpm[kolom] = pd.to_numeric(
        cpm[kolom],
        errors="coerce"
    )

cpm = cpm.dropna(
    subset=["ES", "EF", "Durasi"]
)

if cpm.empty:
    st.warning("Belum ada data aktivitas untuk ditampilkan.")
    st.stop()


# ==========================================
# INFORMASI RINGKAS
# ==========================================

jumlah_aktivitas = len(cpm)

jumlah_kritis = (
    cpm["Kritis"].astype(str).str.strip().str.lower() == "ya"
).sum()

durasi_proyek = float(cpm["EF"].max())

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Aktivitas",
    jumlah_aktivitas
)

col2.metric(
    "Aktivitas Kritis",
    int(jumlah_kritis)
)

col3.metric(
    "Durasi Proyek",
    f"{durasi_proyek:.2f} Hari"
)


# ==========================================
# MEMBUAT GANTT CHART
# ==========================================

st.subheader("Jadwal Proyek Berdasarkan CPM")

WARNA_TEKS = "#1f2937"

warna = [
    "#ef4444"
    if str(status).strip().lower() == "ya"
    else "#3b82f6"
    for status in cpm["Kritis"]
]

fig = go.Figure()

fig.add_trace(
    go.Bar(
        x=cpm["Durasi"],
        y=cpm["Aktivitas"],
        base=cpm["ES"],
        orientation="h",
        marker=dict(
            color=warna,
            line=dict(
                color="white",
                width=1
            )
        ),
        # Teks di kanan batang (tidak berputar walau batangnya pendek)
        text=cpm["Durasi"].apply(
            lambda nilai: f"{nilai:g} hari"
        ),
        textposition="outside",
        textangle=0,
        textfont=dict(color=WARNA_TEKS, size=12),
        cliponaxis=False,
        customdata=cpm[
            ["Kode", "ES", "EF", "Kritis"]
        ],
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Kode: %{customdata[0]}<br>"
            "Mulai: Hari ke-%{customdata[1]}<br>"
            "Selesai: Hari ke-%{customdata[2]}<br>"
            "Durasi: %{x} hari<br>"
            "Status: %{customdata[3]}"
            "<extra></extra>"
        ),
        showlegend=False
    )
)


# ==========================================
# LEGENDA
# ==========================================

fig.add_trace(
    go.Scatter(
        x=[None],
        y=[None],
        mode="markers",
        marker=dict(
            size=12,
            color="#ef4444"
        ),
        name="Aktivitas Kritis"
    )
)

fig.add_trace(
    go.Scatter(
        x=[None],
        y=[None],
        mode="markers",
        marker=dict(
            size=12,
            color="#3b82f6"
        ),
        name="Aktivitas Nonkritis"
    )
)


# ==========================================
# PENGATURAN TAMPILAN GRAFIK
# ==========================================

fig.update_layout(
    height=max(500, jumlah_aktivitas * 42),

    title=dict(
        text="Gantt Chart — Budidaya Kacang Panjang",
        font=dict(
            size=20,
            color="#12304a"
        )
    ),

    xaxis=dict(
        title=dict(
            text="Waktu Pelaksanaan (Hari)",
            font=dict(color=WARNA_TEKS)
        ),
        tickfont=dict(color=WARNA_TEKS),
        rangemode="tozero",
        range=[
            0,
            max(1, durasi_proyek * 1.15)
        ],
        dtick=1,
        showgrid=True,
        gridcolor="#e5eaf0",
        zeroline=True
    ),

    # Judul sumbu-y dihapus (menimpa nama aktivitas) dan ruang kiri
    # dilebarkan agar nama aktivitas terbaca penuh.
    yaxis=dict(
        tickfont=dict(color=WARNA_TEKS, size=13),
        autorange="reversed",
        automargin=True
    ),

    plot_bgcolor="white",
    paper_bgcolor="white",

    font=dict(
        family="Arial",
        size=12,
        color=WARNA_TEKS
    ),

    margin=dict(
        l=260,
        r=40,
        t=80,
        b=60
    ),

    bargap=0.35,

    legend=dict(
        font=dict(color=WARNA_TEKS),
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1
    )
)

# theme=None agar Streamlit tidak menimpa warna grafik dengan tema gelap
st.plotly_chart(
    fig,
    width="stretch",
    theme=None
)


# ==========================================
# TABEL JADWAL AKTIVITAS
# ==========================================

st.subheader("Rincian Jadwal Aktivitas")

tabel = cpm[
    [
        "Kode",
        "Aktivitas",
        "ES",
        "EF",
        "Durasi",
        "Kritis"
    ]
].copy()

# Urutkan berdasarkan Kode (A, B, C, ...) hanya untuk tampilan tabel
tabel = tabel.sort_values("Kode").reset_index(drop=True)

tabel.columns = [
    "Kode Aktivitas",
    "Nama Aktivitas",
    "Mulai (ES)",
    "Selesai (EF)",
    "Durasi (Hari)",
    "Status"
]

st.dataframe(
    tabel,
    width="stretch",
    hide_index=True
)


# ==========================================
# KETERANGAN
# ==========================================

st.info(
    "Merah menunjukkan aktivitas kritis, sedangkan "
    "biru menunjukkan aktivitas nonkritis. "
    "Jadwal dihitung berdasarkan nilai ES dan EF "
    "dari analisis Critical Path Method (CPM)."
)

st.caption(
    f"Proyek: {project['name']} | "
    f"Total aktivitas: {jumlah_aktivitas} | "
    f"Durasi proyek: {durasi_proyek:.2f} hari"
)