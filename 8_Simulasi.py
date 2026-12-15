import html
import re

import networkx as nx
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from utils.core import *
from utils.session import init_session_state


init_session_state()

# Halaman: Simulasi
project = st.session_state.project
activities = st.session_state.activities.copy()

try:
    analysis = validate_and_calculate(activities)
    calculation_error = None
except Exception as exc:
    analysis = None
    calculation_error = str(exc)

if calculation_error:
    st.error(f"Data belum dapat dianalisis: {calculation_error}")


# ==========================================
# PALET WARNA
# ==========================================
HIJAU_TUA = "#0b4a33"
HIJAU_UTAMA = "#0f9d6b"
HIJAU_MUDA = "#e3f4ea"
HIJAU_INPUT = "#d9f0e3"
HIJAU_HOVER = "#bfe5d0"
TEKS_GELAP = "#14452f"
TEKS_ABU = "#4b6b5c"
GARIS = "#cfe6d9"

NADA = {
    "hijau": ("#e3f4ea", "linear-gradient(135deg,#1fb87d,#0f8a5f)"),
    "mint": ("#dff5ef", "linear-gradient(135deg,#27b8a2,#0e8f7e)"),
    "sage": ("#eaf3dc", "linear-gradient(135deg,#8cc152,#5f9a2f)"),
    "kuning": ("#fff3dc", "linear-gradient(135deg,#f7b94a,#e8951a)"),
    "biru": ("#e1eef8", "linear-gradient(135deg,#4f9bd9,#2f6fae)"),
}

SKENARIO_PILIH = "---Pilih Skenario---"
SKENARIO_1 = "Skenario 1 — Menunda aktivitas kritis"
SKENARIO_2 = "Skenario 2 — Menunda aktivitas nonkritis"

CSS = f"""
<style>
.lp-banner {{
  background: linear-gradient(120deg, {HIJAU_TUA} 0%, #0d6b48 55%, {HIJAU_UTAMA} 100%);
  border-radius: 20px; padding: 22px 28px; margin-bottom: 22px;
  display: flex; align-items: center; gap: 18px;
  box-shadow: 0 6px 18px rgba(11,74,51,0.25);
}}
.lp-banner-icon {{
  width: 58px; height: 58px; border-radius: 14px; background: rgba(255,255,255,0.16);
  display: flex; align-items: center; justify-content: center; font-size: 30px;
}}
.lp-banner-title {{ color: #ffffff; font-size: 28px; font-weight: 800; line-height: 1.2; }}
.lp-banner-sub {{ color: #c9ecdc; font-size: 15px; font-style: italic; margin-top: 2px; }}
.lp-sec {{
  display: inline-flex; align-items: center; gap: 10px;
  background: linear-gradient(120deg, {HIJAU_TUA}, #0d6b48);
  color: #ffffff; font-weight: 700; font-size: 18px;
  padding: 9px 26px 9px 18px; border-radius: 16px 28px 0 0; margin-top: 18px;
}}
.lp-panel {{
  background: #ffffff; border: 1px solid {GARIS}; border-radius: 0 18px 18px 18px;
  padding: 18px; margin-bottom: 8px; box-shadow: 0 4px 14px rgba(11,74,51,0.08);
}}
.lp-grid {{
  display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 12px; margin-bottom: 12px;
}}
.lp-card {{
  border-radius: 14px; padding: 14px 16px; display: flex; align-items: center; gap: 14px;
  border: 1px solid rgba(15,157,107,0.12);
}}
.lp-card-ico {{
  width: 50px; height: 50px; border-radius: 50%; color: #ffffff; font-size: 24px;
  display: flex; align-items: center; justify-content: center; flex: 0 0 50px;
  box-shadow: 0 3px 8px rgba(0,0,0,0.15);
}}
.lp-card-lbl {{ color: {TEKS_ABU}; font-size: 13px; line-height: 1.2; }}
.lp-card-val {{ color: {TEKS_GELAP}; font-size: 28px; font-weight: 800; line-height: 1.15; }}
.lp-card-unit {{ color: {TEKS_ABU}; font-size: 13px; }}
.lp-path-box {{
  background: {HIJAU_MUDA}; border: 1px solid {GARIS}; border-radius: 14px;
  padding: 12px 14px; margin-bottom: 10px;
}}
.lp-path-tag {{
  display: inline-block; background: {HIJAU_TUA}; color: #ffffff; font-weight: 700;
  font-size: 14px; padding: 5px 14px; border-radius: 12px; margin-bottom: 10px;
}}
.lp-path-line {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }}
.lp-node {{
  width: 36px; height: 36px; border-radius: 50%; background: #ffffff;
  border: 2px solid {HIJAU_UTAMA}; color: {TEKS_GELAP}; font-weight: 800; font-size: 14px;
  display: flex; align-items: center; justify-content: center;
}}
.lp-arrow {{ color: {HIJAU_UTAMA}; font-weight: 800; }}
.lp-total {{
  margin-left: auto; background: {HIJAU_TUA}; color: #ffffff; font-weight: 800;
  padding: 7px 18px; border-radius: 20px; font-size: 15px;
}}
.lp-change {{
  background: #fff8e6; border: 1px solid #f3dca4; border-radius: 14px;
  padding: 14px 18px; color: {TEKS_GELAP}; font-size: 15px; line-height: 1.8; margin-bottom: 12px;
}}
.lp-kesimpulan {{
  background: {HIJAU_MUDA}; border: 1px solid {HIJAU_UTAMA}; border-radius: 14px;
  padding: 14px 18px; color: {TEKS_GELAP}; font-size: 15px; line-height: 1.7;
}}
.lp-tablewrap {{ overflow-x: auto; border-radius: 14px; border: 1px solid {GARIS}; }}
.lp-table {{ width: 100%; border-collapse: collapse; background: #ffffff; font-size: 13px; }}
.lp-table th {{
  background: linear-gradient(120deg, {HIJAU_TUA}, #0d6b48); color: #ffffff;
  padding: 10px 12px; text-align: left; white-space: nowrap;
}}
.lp-table td {{ color: {TEKS_GELAP}; padding: 8px 12px; border-bottom: 1px solid #e6f1ea; white-space: nowrap; }}
.lp-table tr:nth-child(even) td {{ background: #f4faf6; }}
.lp-table tr.lp-chg td {{ background: #fff3dc; font-weight: 600; }}
.lp-table tr.lp-pick td {{ background: #fde3b0; color: #7a4a00; font-weight: 700; }}

/* ===== Label ===== */
label, [data-testid="stWidgetLabel"] p {{
  color: {TEKS_GELAP} !important;
  font-weight: 600 !important;
}}

/* ===== Dropdown (selectbox) berwarna hijau ===== */
div[data-baseweb="select"],
div[data-baseweb="select"] > div,
div[data-baseweb="select"] > div > div {{
  background-color: {HIJAU_INPUT} !important;
  color: {TEKS_GELAP} !important;
}}
div[data-baseweb="select"] > div {{
  border: 1px solid {HIJAU_UTAMA} !important;
  border-radius: 12px !important;
}}
div[data-baseweb="select"] input,
div[data-baseweb="select"] span,
div[data-baseweb="select"] [data-testid="stSelectboxVirtualDropdown"] {{
  background-color: transparent !important;
  color: {TEKS_GELAP} !important;
  -webkit-text-fill-color: {TEKS_GELAP} !important;
}}
div[data-baseweb="select"] svg {{
  fill: {HIJAU_TUA} !important;
  color: {HIJAU_TUA} !important;
}}

/* Daftar pilihan saat dropdown dibuka */
div[data-baseweb="popover"],
div[data-baseweb="popover"] > div,
div[data-baseweb="popover"] ul,
ul[data-baseweb="menu"],
ul[role="listbox"] {{
  background-color: {HIJAU_MUDA} !important;
  color: {TEKS_GELAP} !important;
  border-radius: 12px !important;
}}
li[role="option"],
li[role="option"] * {{
  background-color: {HIJAU_MUDA} !important;
  color: {TEKS_GELAP} !important;
}}
li[role="option"]:hover,
li[role="option"]:hover *,
li[role="option"][aria-selected="true"],
li[role="option"][aria-selected="true"] * {{
  background-color: {HIJAU_HOVER} !important;
  color: {HIJAU_TUA} !important;
}}

/* ===== Kolom angka (number input) berwarna hijau ===== */
[data-testid="stNumberInputContainer"],
[data-testid="stNumberInput"] div[data-baseweb="input"],
[data-testid="stNumberInput"] div[data-baseweb="base-input"] {{
  background-color: {HIJAU_INPUT} !important;
  border-radius: 12px !important;
}}
[data-testid="stNumberInputContainer"] {{
  border: 1px solid {HIJAU_UTAMA} !important;
}}
[data-testid="stNumberInput"] input {{
  background-color: {HIJAU_INPUT} !important;
  color: {TEKS_GELAP} !important;
  -webkit-text-fill-color: {TEKS_GELAP} !important;
  font-weight: 600 !important;
}}
[data-testid="stNumberInput"] button {{
  background-color: {HIJAU_HOVER} !important;
  color: {HIJAU_TUA} !important;
  border: none !important;
}}
[data-testid="stNumberInput"] button:hover {{
  background-color: {HIJAU_UTAMA} !important;
  color: #ffffff !important;
}}
[data-testid="stNumberInput"] button svg {{
  fill: currentColor !important;
}}
</style>
"""


# ==========================================
# FUNGSI BANTU
# ==========================================
def esc(nilai):
    return html.escape(str(nilai))


def judul_bagian(ikon, teks):
    return f'<div class="lp-sec"><span>{ikon}</span><span>{esc(teks)}</span></div>'


def kartu(ikon, label, nilai, satuan="", nada="hijau"):
    latar, ikon_bg = NADA[nada]
    unit = f'<div class="lp-card-unit">{esc(satuan)}</div>' if satuan else ""
    return (
        f'<div class="lp-card" style="background:{latar};">'
        f'<div class="lp-card-ico" style="background:{ikon_bg};">{ikon}</div>'
        f'<div><div class="lp-card-lbl">{esc(label)}</div>'
        f'<div class="lp-card-val">{esc(nilai)}</div>{unit}</div>'
        f'</div>'
    )


def format_sel(nilai):
    if isinstance(nilai, float):
        return f"{nilai:.2f}".rstrip("0").rstrip(".") or "0"
    return str(nilai)


def tabel_perbandingan(df, kode_dipilih):
    """Tabel HTML. Baris yang berubah diberi warna kuning, aktivitas yang diubah lebih tegas."""
    kolom_ubah = [c for c in ["Perubahan ES", "Perubahan EF", "Perubahan Slack"] if c in df.columns]
    kepala = "".join(f"<th>{esc(c)}</th>" for c in df.columns)
    baris = []
    for _, row in df.iterrows():
        berubah = any(abs(float(row[c])) > 1e-9 for c in kolom_ubah)
        if str(row["Kode"]) == str(kode_dipilih):
            kelas = ' class="lp-pick"'
        elif berubah:
            kelas = ' class="lp-chg"'
        else:
            kelas = ""
        sel = "".join(f"<td>{esc(format_sel(v))}</td>" for v in row.tolist())
        baris.append(f"<tr{kelas}>{sel}</tr>")
    return (
        '<div class="lp-tablewrap"><table class="lp-table">'
        f"<thead><tr>{kepala}</tr></thead><tbody>{''.join(baris)}</tbody>"
        "</table></div>"
    )


def jalur_html(daftar_jalur, satuan):
    kotak = []
    for i, p in enumerate(daftar_jalur, 1):
        simpul = [s for s in re.split(r"\s*(?:→|->)\s*", str(p["Jalur"])) if s.strip()]
        rantai = '<span class="lp-arrow">→</span>'.join(
            f'<div class="lp-node">{esc(s.strip())}</div>' for s in simpul
        )
        kotak.append(
            '<div class="lp-path-box">'
            f'<div class="lp-path-tag">🔗 Jalur Kritis {i}</div>'
            f'<div class="lp-path-line">{rantai}'
            f'<div class="lp-total">({float(p["Durasi"]):.2f} {esc(satuan)})</div>'
            "</div></div>"
        )
    return "".join(kotak)


def buat_perbandingan(before, after):
    """Tabel perbandingan jadwal sebelum dan sesudah simulasi."""
    comparison = before[["Kode", "Aktivitas", "ES", "EF", "LS", "LF", "Slack", "Kritis"]].merge(
        after[["Kode", "ES", "EF", "LS", "LF", "Slack", "Kritis"]],
        on="Kode", suffixes=(" Awal", " Simulasi")
    )
    comparison["Perubahan ES"] = comparison["ES Simulasi"] - comparison["ES Awal"]
    comparison["Perubahan EF"] = comparison["EF Simulasi"] - comparison["EF Awal"]
    comparison["Perubahan Slack"] = comparison["Slack Simulasi"] - comparison["Slack Awal"]
    return comparison


# ==========================================
# SIMULASI PENUNDAAN WAKTU MULAI (SKENARIO 1)
# ==========================================
def simulasi_tunda(cpm_awal, graph, kode, mulai_baru):
    """
    Menunda waktu mulai aktivitas `kode` sampai paling cepat `mulai_baru`
    (satuan waktu sama dengan kolom ES). Durasi semua aktivitas TIDAK berubah.

    Forward pass : ES = max(EF semua predecessor, mulai_baru untuk aktivitas ini)
    Backward pass: LF/LS dihitung ulang dari durasi proyek yang baru.
    Mengembalikan dict berbentuk sama dengan hasil validate_and_calculate:
    {"cpm": DataFrame, "cpm_total": float, "cpm_paths": [{"Jalur", "Durasi"}]}
    """
    eps = 1e-6
    if not isinstance(graph, nx.DiGraph):
        graph = nx.DiGraph(graph)

    df = cpm_awal.copy()
    durasi = dict(zip(df["Kode"], pd.to_numeric(df["Durasi"], errors="coerce").fillna(0.0)))

    def pred_dari(n):
        return [p for p in graph.predecessors(n) if p in durasi] if n in graph else []

    def succ_dari(n):
        return [s for s in graph.successors(n) if s in durasi] if n in graph else []

    urutan = [n for n in nx.topological_sort(graph) if n in durasi]
    urutan += [n for n in durasi if n not in set(urutan)]

    # ---------- Jaringan maju ----------
    es, ef = {}, {}
    for n in urutan:
        dasar = max((ef[p] for p in pred_dari(n)), default=0.0)
        es[n] = max(dasar, float(mulai_baru)) if n == kode else dasar
        ef[n] = es[n] + durasi[n]
    total = max(ef.values())

    # ---------- Jaringan mundur ----------
    ls, lf = {}, {}
    for n in reversed(urutan):
        lf[n] = min((ls[s] for s in succ_dari(n)), default=total)
        ls[n] = lf[n] - durasi[n]

    slack = {n: round(ls[n] - es[n], 6) for n in urutan}
    kritis = {n: abs(slack[n]) <= eps for n in urutan}

    # ---------- Jalur kritis (hanya sambungan yang rapat: EF = ES berikutnya) ----------
    def rapat_ke(n):
        return [s for s in succ_dari(n) if kritis[s] and abs(ef[n] - es[s]) <= eps]

    def punya_pred_rapat(n):
        return any(kritis[p] and abs(ef[p] - es[n]) <= eps for p in pred_dari(n))

    jalur = []

    def telusuri(n, jejak):
        jejak = jejak + [n]
        lanjut = rapat_ke(n)
        if not lanjut:
            jalur.append((jejak, ef[n]))
            return
        for s in lanjut:
            telusuri(s, jejak)

    for n in urutan:
        if kritis[n] and not punya_pred_rapat(n):
            telusuri(n, [])

    daftar_jalur = []
    for jejak, selesai in jalur:
        simpul = [str(x) for x in jejak]
        if es[jejak[0]] > eps:
            simpul = ["⏳"] + simpul   # ⏳ = aktivitas menunggu karena ditunda
        daftar_jalur.append({"Jalur": " → ".join(simpul), "Durasi": float(selesai)})

    # ---------- Susun hasil ----------
    df["ES"] = df["Kode"].map(es)
    df["EF"] = df["Kode"].map(ef)
    df["LS"] = df["Kode"].map(ls)
    df["LF"] = df["Kode"].map(lf)
    df["Slack"] = df["Kode"].map(slack)
    df["Kritis"] = df["Kode"].map(lambda k: "Ya" if kritis[k] else "Tidak")

    return {"cpm": df, "cpm_total": float(total), "cpm_paths": daftar_jalur}


def buat_gantt_simulasi(cpm_df, satuan, judul, cpm_awal=None):
    """
    Gantt Chart (sumbu X berupa angka hari, latar putih, teks gelap).
    Jika cpm_awal diberikan, jadwal awal digambar abu-abu di belakang batang
    sehingga pergeseran jadwal terlihat jelas.
    """
    WARNA_TEKS = "#1f2937"
    data = cpm_df.copy()
    for kolom in ["ES", "EF", "Durasi"]:
        data[kolom] = pd.to_numeric(data[kolom], errors="coerce")
    data = data.dropna(subset=["ES", "EF", "Durasi"])

    warna = [
        "#ef4444" if str(status).strip().lower() == "ya" else "#3b82f6"
        for status in data["Kritis"]
    ]
    durasi_proyek = float(data["EF"].max()) if not data.empty else 1

    fig = go.Figure()

    # ---------- Jadwal awal (bayangan abu-abu) ----------
    if cpm_awal is not None:
        awal = cpm_awal.copy()
        for kolom in ["ES", "EF", "Durasi"]:
            awal[kolom] = pd.to_numeric(awal[kolom], errors="coerce")
        awal = awal.dropna(subset=["ES", "EF", "Durasi"])
        durasi_proyek = max(durasi_proyek, float(awal["EF"].max()))
        fig.add_trace(
            go.Bar(
                x=awal["Durasi"],
                y=awal["Aktivitas"],
                base=awal["ES"],
                orientation="h",
                marker=dict(
                    color="rgba(148,163,184,0.45)",
                    line=dict(color="#94a3b8", width=1),
                ),
                hoverinfo="skip",
                showlegend=False,
            )
        )

    # ---------- Jadwal setelah simulasi ----------
    fig.add_trace(
        go.Bar(
            x=data["Durasi"],
            y=data["Aktivitas"],
            base=data["ES"],
            orientation="h",
            marker=dict(color=warna, line=dict(color="white", width=1)),
            text=data["Durasi"].apply(lambda nilai: f"{nilai:g} {satuan}"),
            textposition="outside",
            textangle=0,
            textfont=dict(color=WARNA_TEKS, size=12),
            cliponaxis=False,
            customdata=data[["Kode", "ES", "EF", "Kritis"]],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Kode: %{customdata[0]}<br>"
                "Mulai: ke-%{customdata[1]}<br>"
                "Selesai: ke-%{customdata[2]}<br>"
                "Durasi: %{x}<br>"
                "Status: %{customdata[3]}"
                "<extra></extra>"
            ),
            showlegend=False,
        )
    )

    # ---------- Legenda ----------
    fig.add_trace(
        go.Scatter(
            x=[None], y=[None], mode="markers",
            marker=dict(size=12, color="#ef4444"), name="Aktivitas Kritis"
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[None], y=[None], mode="markers",
            marker=dict(size=12, color="#3b82f6"), name="Aktivitas Nonkritis"
        )
    )
    if cpm_awal is not None:
        fig.add_trace(
            go.Scatter(
                x=[None], y=[None], mode="markers",
                marker=dict(size=12, color="rgba(148,163,184,0.7)", symbol="square"),
                name="Jadwal awal (sebelum simulasi)"
            )
        )

    fig.update_layout(
        height=max(500, len(data) * 42),
        barmode="overlay",
        title=dict(text=judul, font=dict(size=20, color="#12304a")),
        xaxis=dict(
            title=dict(
                text=f"Waktu Pelaksanaan ({satuan.capitalize()})",
                font=dict(color=WARNA_TEKS),
            ),
            tickfont=dict(color=WARNA_TEKS),
            rangemode="tozero",
            range=[0, max(1, durasi_proyek * 1.15)],
            dtick=1,
            showgrid=True,
            gridcolor="#e5eaf0",
            zeroline=True,
        ),
        yaxis=dict(
            title=None,
            tickfont=dict(color=WARNA_TEKS, size=12),
            autorange="reversed",
            categoryorder="array",
            categoryarray=list(data["Aktivitas"]),
            automargin=True,
        ),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(family="Arial", size=12, color=WARNA_TEKS),
        margin=dict(l=20, r=40, t=80, b=60),
        bargap=0.35,
        legend=dict(
            font=dict(color=WARNA_TEKS),
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
        ),
    )
    return fig


# ==========================================
# HALAMAN
# ==========================================
st.markdown(CSS, unsafe_allow_html=True)

st.markdown(
    '<div class="lp-banner">'
    '<div class="lp-banner-icon">🧪</div>'
    '<div><div class="lp-banner-title">Tahap 7 — Simulasi Penundaan Aktivitas</div>'
    '<div class="lp-banner-sub">Uji dampak penundaan waktu mulai aktivitas terhadap jadwal proyek</div></div>'
    "</div>",
    unsafe_allow_html=True,
)

if analysis:
    satuan = project["unit"].lower()
    cpm_awal = analysis["cpm"]
    critical_codes = cpm_awal.loc[cpm_awal["Kritis"] == "Ya", "Kode"].tolist()
    noncritical_codes = cpm_awal.loc[cpm_awal["Kritis"] == "Tidak", "Kode"].tolist()
    semua_kode = cpm_awal["Kode"].tolist()
    nama_map = dict(zip(cpm_awal["Kode"], cpm_awal["Aktivitas"]))

    # ---------- PENGATURAN SIMULASI ----------
    st.markdown(judul_bagian("⚙️", "Pengaturan Simulasi"), unsafe_allow_html=True)
    with st.container(border=True):
        scenario = st.selectbox("Pilih skenario", [
            SKENARIO_PILIH, SKENARIO_1, SKENARIO_2
        ])

        if scenario == SKENARIO_PILIH:
            st.info("Pilih skenario terlebih dahulu untuk menampilkan pengaturannya.")
        else:
            if scenario == SKENARIO_1:
                options = sorted(critical_codes)
                help_text = (
                    "Pilih aktivitas pada jalur kritis yang waktu mulainya akan diundur. "
                    "Durasi aktivitas tidak berubah, hanya awal pelaksanaannya yang digeser."
                )
            else:
                options = sorted(noncritical_codes)
                help_text = (
                    "Pilih aktivitas pada jalur nonkritis (slack lebih dari nol) yang waktu mulainya "
                    "akan diundur. Durasi aktivitas tidak berubah, hanya awal pelaksanaannya yang digeser."
                )

            if not options:
                st.warning("Tidak tersedia aktivitas yang memenuhi syarat skenario ini pada jadwal saat ini.")
            else:
                kolom_input = st.columns(2)
                with kolom_input[0]:
                    chosen_code = st.selectbox(
                        "Pilih aktivitas", options,
                        format_func=lambda k: f"{k} — {nama_map.get(k, '')}"
                    )

                baris_awal = cpm_awal.loc[cpm_awal["Kode"] == chosen_code].iloc[0]
                es_awal = float(baris_awal["ES"])
                slack_awal = float(baris_awal["LS"]) - float(baris_awal["ES"])
                current_duration = float(activities.loc[activities["Kode"] == chosen_code, "Durasi CPM"].iloc[0])
                nama_aktivitas = nama_map.get(chosen_code, "")

                with kolom_input[1]:
                    new_start = st.number_input(
                        f"Mulai baru (lebih besar dari mulai awal = {es_awal:g})",
                        min_value=es_awal + 0.5, value=es_awal + 1.0, step=0.5
                    )

                st.caption(
                    f"{help_text} Aktivitas terpilih: {chosen_code} — {nama_aktivitas} "
                    f"(mulai awal ke-{es_awal:g}, durasi {current_duration:g} {satuan}, "
                    f"slack {slack_awal:g} {satuan}). "
                    + (
                        f"Aktivitas ini boleh ditunda sampai {slack_awal:g} {satuan} tanpa menambah durasi proyek."
                        if slack_awal > 1e-9 else
                        "Aktivitas ini kritis (slack 0), sehingga penundaan apa pun akan menambah durasi proyek."
                    )
                )

                if st.button("Jalankan dan simpan hasil simulasi", type="primary"):
                    try:
                        sim_data = activities.copy()
                        sim_analysis = simulasi_tunda(cpm_awal, analysis["graph"], chosen_code, new_start)
                        nilai_lama, nilai_baru = es_awal, float(new_start)
                        extra = {
                            "jenis": "tunda",
                            "mulai_lama": es_awal,
                            "mulai_baru": float(new_start),
                            "slack_awal": slack_awal,
                        }

                        comparison = buat_perbandingan(cpm_awal.copy(), sim_analysis["cpm"].copy())
                        st.session_state.simulation = {
                            "scenario": scenario, "code": chosen_code, "old": nilai_lama,
                            "new": nilai_baru, "data": sim_data, "analysis": sim_analysis,
                            "comparison": comparison, **extra
                        }
                        st.session_state.simulation_history.append(comparison.assign(
                            Skenario=scenario, Aktivitas_Diubah=chosen_code,
                            Durasi_Lama=nilai_lama, Durasi_Baru=nilai_baru
                        ))
                        st.success("Simulasi berhasil dihitung ulang.")
                    except Exception as exc:
                        st.error(str(exc))

    # ---------- HASIL SIMULASI ----------
    sim = st.session_state.simulation
    if sim:
        selisih = round(sim["analysis"]["cpm_total"] - analysis["cpm_total"], 6)
        sim_critical_count = int((sim["analysis"]["cpm"]["Kritis"] == "Ya").sum())
        before_critical_count = int((analysis["cpm"]["Kritis"] == "Ya").sum())
        jenis_tunda = sim.get("jenis") == "tunda"

        st.markdown(judul_bagian("📊", "Hasil Simulasi Terakhir"), unsafe_allow_html=True)

        baris_1 = (
            kartu("⏱️", "Durasi Awal", f"{analysis['cpm_total']:.2f}", satuan, "hijau")
            + kartu("🧪", "Durasi Simulasi", f"{sim['analysis']['cpm_total']:.2f}", satuan, "mint")
            + kartu("📈", "Perubahan Durasi", f"{selisih:+.2f}", satuan, "kuning")
        )
        baris_2 = (
            kartu("🔴", "Aktivitas Kritis Awal", before_critical_count, "", "sage")
            + kartu("🔴", "Aktivitas Kritis Simulasi", sim_critical_count, "", "biru")
        )

        if jenis_tunda:
            tunda = sim["mulai_baru"] - sim["mulai_lama"]
            detail = (
                f'<b>Aktivitas ditunda:</b> {esc(sim["code"])} &nbsp;|&nbsp; '
                f'<b>Waktu mulai:</b> ke-{sim["mulai_lama"]:g} → ke-{sim["mulai_baru"]:g} {esc(satuan)} '
                f'(ditunda {tunda:g} {esc(satuan)})'
            )
        else:
            detail = (
                f'<b>Aktivitas diubah:</b> {esc(sim["code"])} &nbsp;|&nbsp; '
                f'<b>Durasi:</b> {sim["old"]:g} → {sim["new"]:g} {esc(satuan)}'
            )

        st.markdown(
            f'<div class="lp-panel"><div class="lp-grid">{baris_1}</div>'
            f'<div class="lp-grid">{baris_2}</div>'
            '<div class="lp-change">'
            f'<b>Skenario:</b> {esc(sim["scenario"])}<br>{detail}'
            '</div></div>',
            unsafe_allow_html=True,
        )

        # ---------- Kesimpulan khusus penundaan ----------
        if jenis_tunda:
            slack_a = sim["slack_awal"]
            if selisih <= 1e-9:
                kesimpulan = (
                    f"<b>Durasi proyek tidak berubah.</b> Penundaan {tunda:g} {esc(satuan)} "
                    f"masih berada dalam slack aktivitas {esc(sim['code'])} "
                    f"({slack_a:g} {esc(satuan)}), sehingga aktivitas berikutnya "
                    f"tidak terganggu. Slack aktivitas ini berkurang menjadi "
                    f"{max(slack_a - tunda, 0):g} {esc(satuan)}."
                )
            else:
                kesimpulan = (
                    f"<b>Durasi proyek bertambah {selisih:g} {esc(satuan)}.</b> Penundaan "
                    f"{tunda:g} {esc(satuan)} melebihi slack aktivitas {esc(sim['code'])} "
                    f"({slack_a:g} {esc(satuan)}) sebesar {tunda - slack_a:g} {esc(satuan)}. "
                    f"Aktivitas yang bergantung padanya ikut mundur, dan jalur yang melewatinya menjadi kritis."
                )
            cmp_df = sim["comparison"]
            ikut = cmp_df.loc[
                (cmp_df["Perubahan ES"] > 1e-9) & (cmp_df["Kode"] != sim["code"]), "Kode"
            ].tolist()
            if ikut:
                kesimpulan += f" Aktivitas lain yang jadwalnya ikut bergeser: <b>{esc(', '.join(map(str, ikut)))}</b>."
            else:
                kesimpulan += " Tidak ada aktivitas lain yang jadwalnya bergeser."
            st.markdown(
                f'<div class="lp-kesimpulan">💡 {kesimpulan}</div>',
                unsafe_allow_html=True,
            )

        st.markdown(judul_bagian("🔗", "Jalur Kritis Setelah Simulasi"), unsafe_allow_html=True)
        if sim["analysis"]["cpm_paths"]:
            st.markdown(
                '<div class="lp-panel">' + jalur_html(sim["analysis"]["cpm_paths"], satuan) + "</div>",
                unsafe_allow_html=True,
            )
            if jenis_tunda and any("⏳" in p["Jalur"] for p in sim["analysis"]["cpm_paths"]):
                st.caption("⏳ = waktu tunggu: aktivitas sengaja dimulai lebih lambat sehingga jalur kritis dimulai dari penundaan ini.")
        else:
            st.warning("Tidak ditemukan jalur kritis setelah simulasi.")

        st.markdown(judul_bagian("🧮", "Perbandingan Setiap Aktivitas"), unsafe_allow_html=True)
        tabel_banding = sim["comparison"].sort_values("Kode").reset_index(drop=True)
        st.markdown(
            '<div class="lp-panel">' + tabel_perbandingan(tabel_banding, sim["code"]) + "</div>",
            unsafe_allow_html=True,
        )
        st.caption("Baris oranye tua adalah aktivitas yang diubah. Baris kuning muda adalah aktivitas lain yang jadwalnya ikut berubah.")

        st.markdown(judul_bagian("📅", "Gantt Chart Setelah Simulasi"), unsafe_allow_html=True)
        fig_sim = buat_gantt_simulasi(
            sim["analysis"]["cpm"], satuan, "Gantt Chart Setelah Simulasi",
            cpm_awal=analysis["cpm"]
        )
        st.plotly_chart(fig_sim, width="stretch", theme=None)
        st.caption("Batang abu-abu di belakang menunjukkan jadwal awal sebelum simulasi. Batang berwarna adalah jadwal setelah simulasi.")

        if jenis_tunda:
            st.caption("Simulasi ini hanya menggeser waktu mulai. Durasi aktivitas dan estimasi a, m, b tidak diubah, sehingga hasil PERT tetap sama.")
        else:
            st.caption("Simulasi ini mengubah durasi CPM. Estimasi a, m, b tidak diubah, sehingga hasil PERT tetap sama. Jika estimasi PERT diubah pada menu Data Aktivitas, sistem akan menghitung ulang PERT.")
else:
    st.warning("Perbaiki data aktivitas terlebih dahulu.")