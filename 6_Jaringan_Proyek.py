import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go

from utils.core import validate_and_calculate
from utils.session import init_session_state


# ==========================================
# INISIALISASI
# ==========================================

init_session_state()

project = st.session_state.project
activities = st.session_state.activities.copy()

st.header("Tahap 5 — Jaringan Proyek (AON)")

st.write(
    "Diagram jaringan aktivitas menggunakan metode "
    "Activity on Node (AON) berdasarkan perhitungan CPM. "
    "Jaringan dibagi dua: jaringan maju (ES dan EF) "
    "dan jaringan mundur (LS dan LF)."
)


# ==========================================
# PERHITUNGAN CPM
# ==========================================

try:
    analysis = validate_and_calculate(activities)
    cpm = analysis["cpm"].copy()
    graph = analysis["graph"]

except Exception as exc:
    st.error(f"Data belum dapat dianalisis: {exc}")
    st.stop()


# ==========================================
# VALIDASI DATA
# ==========================================

kolom_wajib = [
    "Kode", "Aktivitas", "ES", "EF",
    "LS", "LF", "Durasi", "Kritis"
]

kolom_hilang = [
    kolom for kolom in kolom_wajib
    if kolom not in cpm.columns
]

if kolom_hilang:
    st.error(
        "Kolom perhitungan CPM belum lengkap: "
        + ", ".join(kolom_hilang)
    )
    st.stop()

for kolom in ["ES", "EF", "LS", "LF", "Durasi"]:
    cpm[kolom] = pd.to_numeric(
        cpm[kolom], errors="coerce"
    )

cpm = cpm.dropna(
    subset=["ES", "EF", "LS", "LF", "Durasi"]
)

if cpm.empty:
    st.warning("Belum ada aktivitas untuk ditampilkan.")
    st.stop()


# ==========================================
# MENGHITUNG SLACK
# ==========================================

if "Slack" in cpm.columns:
    cpm["Slack_Hitung"] = pd.to_numeric(
        cpm["Slack"], errors="coerce"
    )
else:
    cpm["Slack_Hitung"] = cpm["LS"] - cpm["ES"]

cpm["Slack_Hitung"] = cpm["Slack_Hitung"].fillna(0)


# ==========================================
# RINGKASAN PROYEK
# ==========================================

total_aktivitas = len(cpm)

jumlah_kritis = (
    cpm["Kritis"].astype(str).str.strip().str.lower() == "ya"
).sum()

durasi_proyek = analysis["cpm_total"]

col1, col2, col3 = st.columns(3)

col1.metric("Total Aktivitas", total_aktivitas)
col2.metric("Aktivitas Kritis", int(jumlah_kritis))
col3.metric(
    "Durasi Proyek",
    f"{durasi_proyek:.2f} {project['unit']}"
)


# ==========================================
# MEMBUAT POSISI JARINGAN (dipakai kedua diagram)
# ==========================================

if not isinstance(graph, nx.DiGraph):
    graph = nx.DiGraph(graph)


# ==========================================
# PERINGATAN: AKTIVITAS TANPA HUBUNGAN
# ==========================================

# Aktivitas yang tidak punya predecessor DAN tidak punya successor
# akan tampil sendirian di kolom paling kiri (ES = 0) tanpa panah.
# Biasanya ini terjadi karena kolom predecessor kosong atau
# penulisannya tidak cocok dengan kode aktivitas.

terisolasi = sorted(
    [node for node in graph.nodes if graph.degree(node) == 0],
    key=str
)

if terisolasi and graph.number_of_nodes() > 1:
    st.warning(
        "Aktivitas berikut tidak terhubung ke aktivitas lain "
        "(tidak punya predecessor maupun successor): "
        + ", ".join(str(n) for n in terisolasi)
        + ". Aktivitas ini dihitung mulai dari hari ke-0. "
        "Periksa kolom predecessor di menu Data Aktivitas "
        "(pastikan kode ditulis persis sama, misalnya `O`, "
        "bukan `o` atau `O `)."
    )

try:
    generations = list(nx.topological_generations(graph))
except nx.NetworkXUnfeasible:
    st.error("Jaringan aktivitas memiliki hubungan melingkar.")
    st.stop()

R = 1.0          # jari-jari node (satuan data)
JARAK_X = 3.4    # jarak antar kolom
JARAK_Y = 4.0    # jarak antar baris (ruang untuk durasi & slack)

pos = {}
gen_of = {}

for tingkat, nodes in enumerate(generations):
    nodes = sorted(nodes, key=str)
    jumlah = len(nodes)
    for indeks, node in enumerate(nodes):
        pos[node] = (
            tingkat * JARAK_X,
            ((jumlah - 1) / 2 - indeks) * JARAK_Y
        )
        gen_of[node] = tingkat

zoom = st.slider(
    "Zoom diagram",
    min_value=40,
    max_value=90,
    value=60,
    help="Perbesar jika teks terasa kecil. Diagram bisa digeser ke samping."
)

data_aktivitas = cpm.set_index("Kode").to_dict("index")

semua_x = [p[0] for p in pos.values()]
semua_y = [p[1] for p in pos.values()]

x_min, x_max = min(semua_x) - R - 0.8, max(semua_x) + R + 0.8
y_min, y_max = min(semua_y) - R - 1.2, max(semua_y) + R + 1.6

lebar = int((x_max - x_min) * zoom) + 40
tinggi = int((y_max - y_min) * zoom) + 100


# ==========================================
# FUNGSI MENGGAMBAR JARINGAN
# ==========================================

def buat_jaringan(mode, judul):
    """
    mode = "maju"  -> node menampilkan ES dan EF
    mode = "mundur" -> node menampilkan LS dan LF
    """
    if mode == "maju":
        kunci_kiri, kunci_kanan = "ES", "EF"
    else:
        kunci_kiri, kunci_kanan = "LS", "LF"

    fig = go.Figure()

    # ---------- Panah antaraktivitas ----------
    for sumber, tujuan in graph.edges():

        if sumber not in pos or tujuan not in pos:
            continue

        xs, ys = pos[sumber]
        xt, yt = pos[tujuan]

        if gen_of[tujuan] - gen_of[sumber] <= 1:
            dx, dy = xt - xs, yt - ys
            jarak = (dx ** 2 + dy ** 2) ** 0.5
            ux, uy = dx / jarak, dy / jarak

            fig.add_annotation(
                x=xt - R * ux, y=yt - R * uy,
                ax=xs + R * ux, ay=ys + R * uy,
                xref="x", yref="y", axref="x", ayref="y",
                showarrow=True, arrowhead=3, arrowsize=1.2,
                arrowwidth=1.8, arrowcolor="#64748b", text=""
            )
        else:
            naik = 0.8
            titik = [
                (xs, ys + R),
                (xs + 0.8, ys + R + naik),
                (xt - 0.8, yt + R + naik),
            ]
            fig.add_trace(
                go.Scatter(
                    x=[p[0] for p in titik],
                    y=[p[1] for p in titik],
                    mode="lines",
                    line=dict(color="#64748b", width=1.8, shape="spline"),
                    hoverinfo="skip",
                    showlegend=False
                )
            )
            fig.add_annotation(
                x=xt, y=yt + R,
                ax=titik[-1][0], ay=titik[-1][1],
                xref="x", yref="y", axref="x", ayref="y",
                showarrow=True, arrowhead=3, arrowsize=1.2,
                arrowwidth=1.8, arrowcolor="#64748b", text=""
            )

    # ---------- Node ----------
    for kode in cpm["Kode"]:

        if kode not in pos:
            continue

        data = data_aktivitas[kode]
        x, y = pos[kode]

        kritis = str(data["Kritis"]).strip().lower() == "ya"
        warna = "#ef4444" if kritis else "#1674e8"

        es, ef = data["ES"], data["EF"]
        ls, lf = data["LS"], data["LF"]
        durasi = data["Durasi"]
        slack = data["Slack_Hitung"]

        # Lingkaran node
        fig.add_shape(
            type="circle", xref="x", yref="y",
            x0=x - R, y0=y - R, x1=x + R, y1=y + R,
            fillcolor=warna,
            line=dict(color="white", width=3),
            layer="above"
        )

        # Garis pembagi: mendatar (di bawah kode) dan tegak (pemisah kiri/kanan)
        fig.add_shape(
            type="line", xref="x", yref="y",
            x0=x - 0.97, x1=x + 0.97, y0=y - 0.05, y1=y - 0.05,
            line=dict(color="white", width=1.5), layer="above"
        )
        fig.add_shape(
            type="line", xref="x", yref="y",
            x0=x, x1=x, y0=y - 0.05, y1=y - 0.95,
            line=dict(color="white", width=1.5), layer="above"
        )

        # Titik tak terlihat untuk tooltip (menampilkan semua nilai)
        fig.add_trace(
            go.Scatter(
                x=[x], y=[y], mode="markers",
                marker=dict(size=40, opacity=0),
                hovertemplate=(
                    f"<b>Aktivitas {kode}</b><br>"
                    f"{data['Aktivitas']}<br>"
                    f"ES: {es:g} | EF: {ef:g}<br>"
                    f"LS: {ls:g} | LF: {lf:g}<br>"
                    f"Durasi: {durasi:g}<br>Slack: {slack:g}"
                    "<extra></extra>"
                ),
                showlegend=False
            )
        )

        # Kode di bagian atas node
        fig.add_annotation(
            x=x, y=y + 0.42, text=f"<b>{kode}</b>", showarrow=False,
            font=dict(size=18, color="white")
        )

        # Dua nilai di bagian bawah node: kiri dan kanan
        fig.add_annotation(
            x=x - 0.48, y=y - 0.5, text=f"<b>{data[kunci_kiri]:g}</b>",
            showarrow=False, font=dict(size=14, color="white")
        )
        fig.add_annotation(
            x=x + 0.48, y=y - 0.5, text=f"<b>{data[kunci_kanan]:g}</b>",
            showarrow=False, font=dict(size=14, color="white")
        )

        # Keterangan di bawah node
        fig.add_annotation(
            x=x, y=y - R - 0.3,
            text=f"<b>{durasi:g} {project['unit'].lower()}</b>",
            showarrow=False,
            font=dict(size=12, color="#334155")
        )
        if mode == "mundur":
            fig.add_annotation(
                x=x, y=y - R - 0.7,
                text=f"Slack = {slack:g}", showarrow=False,
                font=dict(size=12, color="#ef4444" if kritis else "#64748b")
            )

    # ---------- Legenda ----------
    fig.add_trace(go.Scatter(
        x=[None], y=[None], mode="markers",
        marker=dict(size=13, color="#ef4444"), name="Aktivitas Kritis"
    ))
    fig.add_trace(go.Scatter(
        x=[None], y=[None], mode="markers",
        marker=dict(size=13, color="#1674e8"), name="Aktivitas Nonkritis"
    ))

    # ---------- Tampilan ----------
    fig.update_layout(
        title=dict(text=judul, font=dict(size=19, color="#142b48")),
        width=lebar,
        height=tinggi,
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(family="Arial", color="#334155"),
        showlegend=True,
        legend=dict(
            orientation="h", yanchor="bottom", y=1.0,
            xanchor="right", x=1
        ),
        xaxis=dict(visible=False, range=[x_min, x_max]),
        yaxis=dict(
            visible=False, range=[y_min, y_max],
            scaleanchor="x", scaleratio=1
        ),
        margin=dict(l=20, r=20, t=80, b=20)
    )
    return fig


# ==========================================
# JARINGAN 1: MAJU (ES dan EF)
# ==========================================

st.subheader("Jaringan 1 — Jaringan Maju (ES dan EF)")

fig_maju = buat_jaringan(
    "maju",
    "Jaringan Maju (ES dan EF) — Budidaya Kacang Panjang"
)

# Jika versi Streamlit Anda lama dan error, ganti baris di bawah dengan:
# st.plotly_chart(fig_maju, use_container_width=False)
st.plotly_chart(fig_maju, width="content")

st.markdown("""
- **Atas:** Kode aktivitas
- **Bawah kiri:** ES (Early Start), waktu mulai paling awal
- **Bawah kanan:** EF (Early Finish), waktu selesai paling awal
- **Di bawah simpul:** Durasi aktivitas
""")


# ==========================================
# JARINGAN 2: MUNDUR (LS dan LF)
# ==========================================

st.subheader("Jaringan 2 — Jaringan Mundur (LS dan LF)")

fig_mundur = buat_jaringan(
    "mundur",
    "Jaringan Mundur (LS dan LF) — Budidaya Kacang Panjang"
)

# Jika versi Streamlit Anda lama dan error, ganti baris di bawah dengan:
# st.plotly_chart(fig_mundur, use_container_width=False)
st.plotly_chart(fig_mundur, width="content")

st.markdown("""
- **Atas:** Kode aktivitas
- **Bawah kiri:** LS (Late Start), waktu mulai paling lambat
- **Bawah kanan:** LF (Late Finish), waktu selesai paling lambat
- **Di bawah simpul:** Durasi aktivitas dan Slack
""")

st.caption(
    "Merah = aktivitas kritis (Slack 0). "
    "Biru = aktivitas nonkritis. "
    "Panah menunjukkan hubungan ketergantungan aktivitas."
)


# ==========================================
# JALUR KRITIS
# ==========================================

st.subheader("Jalur Kritis Proyek")

for indeks, jalur in enumerate(analysis["cpm_paths"], 1):
    st.info(
        f"Jalur {indeks}: {jalur['Jalur']} — "
        f"{jalur['Durasi']:.2f} {project['unit'].lower()}"
    )


# ==========================================
# TABEL PERHITUNGAN CPM
# ==========================================

st.subheader("Tabel Perhitungan CPM")

tabel = cpm[
    [
        "Kode",
        "Aktivitas",
        "ES",
        "EF",
        "LS",
        "LF",
        "Durasi",
        "Slack_Hitung",
        "Kritis"
    ]
].copy()

tabel.columns = [
    "Kode",
    "Nama Aktivitas",
    "ES",
    "EF",
    "LS",
    "LF",
    "Durasi",
    "Slack",
    "Status"
]

# Urutkan berdasarkan Kode (A, B, C, ...) hanya untuk tampilan
tabel = tabel.sort_values("Kode").reset_index(drop=True)

st.dataframe(
    tabel,
    width="stretch",
    hide_index=True
)