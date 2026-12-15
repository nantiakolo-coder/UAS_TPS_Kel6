import networkx as nx
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

WARNA_KRITIS = "#ef4444"
WARNA_NONKRITIS = "#1674e8"
WARNA_SLACK = "#cbd5e1"


def fmt(nilai):
    """Format angka: 3.00 -> 3, 3.17 -> 3.17"""
    return f"{nilai:.2f}".rstrip("0").rstrip(".")


def hitung_jadwal(durasi, graph):
    """
    Menghitung ES, EF, LS, LF, Slack dari dict {kode: durasi} dan graph
    precedence (DiGraph). Dipakai untuk jadwal PERT (durasi = TE).
    Mengembalikan (DataFrame, total_durasi).
    """
    if not isinstance(graph, nx.DiGraph):
        graph = nx.DiGraph(graph)

    urutan = [n for n in nx.topological_sort(graph) if n in durasi]

    es, ef = {}, {}
    for n in urutan:
        pred = [p for p in graph.predecessors(n) if p in ef]
        es[n] = max((ef[p] for p in pred), default=0.0)
        ef[n] = es[n] + durasi[n]

    total = max(ef.values())

    ls, lf = {}, {}
    for n in reversed(urutan):
        succ = [s for s in graph.successors(n) if s in ls]
        lf[n] = min((ls[s] for s in succ), default=total)
        ls[n] = lf[n] - durasi[n]

    df = pd.DataFrame({
        "Kode": urutan,
        "ES": [es[n] for n in urutan],
        "EF": [ef[n] for n in urutan],
        "LS": [ls[n] for n in urutan],
        "LF": [lf[n] for n in urutan],
    })
    df["Slack"] = (df["LS"] - df["ES"]).round(6)
    return df, total


def buat_gantt(df, mode, judul, durasi_proyek, unit,
               tampilkan_slack=True, tinggi_baris=36):
    """
    df harus punya kolom: Label, Durasi, ES, EF, LS, LF, Slack,
    Is_Kritis, Info (teks hover).
    mode = "awal"   -> batang ES sampai EF
    mode = "lambat" -> batang LS sampai LF
    """
    mulai_key, selesai_key = ("ES", "EF") if mode == "awal" else ("LS", "LF")

    fig = go.Figure()

    # ---------- Batang float (slack) ----------
    if tampilkan_slack:
        nk = df[df["Slack"] > 1e-9]
        if not nk.empty:
            basis = nk["EF"] if mode == "awal" else nk["ES"]
            fig.add_trace(go.Bar(
                y=nk["Label"], x=nk["Slack"], base=basis,
                orientation="h",
                marker=dict(
                    color=WARNA_SLACK,
                    pattern=dict(shape="/", fgcolor="#94a3b8", size=6),
                    line=dict(color="#94a3b8", width=1)
                ),
                name="Float (Slack)",
                hovertext=nk["Info"], hoverinfo="text"
            ))

    # ---------- Batang aktivitas ----------
    for kritis, warna, nama in [
        (True, WARNA_KRITIS, "Aktivitas Kritis"),
        (False, WARNA_NONKRITIS, "Aktivitas Nonkritis"),
    ]:
        d = df[df["Is_Kritis"] == kritis]
        if d.empty:
            continue
        fig.add_trace(go.Bar(
            y=d["Label"], x=d["Durasi"], base=d[mulai_key],
            orientation="h",
            marker=dict(color=warna, line=dict(color="white", width=1)),
            name=nama,
            hovertext=d["Info"], hoverinfo="text"
        ))

    # ---------- Teks ES -> EF di ujung kanan batang (selalu terbaca) ----------
    if mode == "awal":
        ujung = df["LF"] if tampilkan_slack else df["EF"]
    else:
        ujung = df["LF"]
    fig.add_trace(go.Scatter(
        x=ujung, y=df["Label"], mode="text",
        text=[f"{fmt(a)} → {fmt(b)}"
              for a, b in zip(df[mulai_key], df[selesai_key])],
        textposition="middle right",
        textfont=dict(size=12, color="#334155"),
        cliponaxis=False, hoverinfo="skip", showlegend=False
    ))

    fig.add_vline(
        x=durasi_proyek,
        line=dict(color="#142b48", width=1.5, dash="dash"),
        annotation_text=f"Selesai: {fmt(durasi_proyek)}",
        annotation_position="top"
    )

    fig.update_layout(
        title=dict(text=judul, font=dict(size=19, color="#142b48")),
        barmode="overlay",
        height=120 + tinggi_baris * len(df),
        plot_bgcolor="white", paper_bgcolor="white",
        font=dict(family="Arial", color="#334155"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02,
                    xanchor="right", x=1),
        xaxis=dict(
            title=f"Waktu ({unit})",
            range=[0, durasi_proyek * 1.12],
            showgrid=True, gridcolor="#e2e8f0", zeroline=False
        ),
        yaxis=dict(
            autorange="reversed", categoryorder="array",
            categoryarray=list(df["Label"]), showgrid=False,
            automargin=True, tickfont=dict(size=13)
        ),
        margin=dict(l=20, r=20, t=90, b=40),
        bargap=0.3
    )
    return fig


# ==========================================
# BAGIAN TAMPILAN STREAMLIT (dipanggil dari halaman analisis)
# ==========================================

def _pendek(teks, maks=34):
    """Memendekkan nama aktivitas agar label sumbu tidak memakan tempat."""
    return teks if len(teks) <= maks else teks[:maks - 1].rstrip() + "…"


def _siapkan(df, unit, pert):
    """Mengurutkan baris, membuat label dan teks hover."""
    df = df.sort_values(["ES", "Kode"]).reset_index(drop=True)
    df["Label"] = (
        df["Kode"].astype(str) + " — "
        + df["Aktivitas"].astype(str).map(_pendek)
    )

    def info(r):
        teks = (
            f"<b>{r.Kode} — {r.Aktivitas}</b><br>"
            f"ES: {fmt(r.ES)} | EF: {fmt(r.EF)}<br>"
            f"LS: {fmt(r.LS)} | LF: {fmt(r.LF)}<br>"
        )
        if pert:
            teks += (
                f"a: {fmt(r.a)} | m: {fmt(r.m)} | b: {fmt(r.b)}<br>"
                f"TE: {fmt(r.TE)} {unit.lower()}<br>"
            )
        else:
            teks += f"Durasi: {fmt(r.Durasi)} {unit.lower()}<br>"
        return teks + f"Slack: {fmt(r.Slack)}"

    df["Info"] = [info(r) for r in df.itertuples()]
    return df


def _tampilkan(df, total, nama, unit, kunci, tampilkan_tabel):
    st.subheader(f"Gantt Chart {nama}")
    st.write(
        f"Dua Gantt Chart {nama}: jadwal paling awal (ES dan EF) dan "
        "jadwal paling lambat (LS dan LF)."
    )

    col1, col2 = st.columns(2)
    tampilkan_slack = col1.checkbox(
        "Tampilkan float (slack) sebagai batang muda",
        value=True, key=f"gantt_slack_{kunci}"
    )
    tinggi_baris = col2.slider(
        "Tinggi tiap baris", min_value=24, max_value=60, value=36,
        key=f"gantt_tinggi_{kunci}"
    )

    st.markdown(f"**Gantt Chart 1 — Jadwal Paling Awal (ES dan EF)**")
    fig_awal = buat_gantt(
        df, "awal", f"Gantt Chart {nama} — Jadwal Awal (ES–EF)",
        total, unit, tampilkan_slack, tinggi_baris
    )
    # Jika Streamlit lama dan error, ganti width="stretch" dengan
    # use_container_width=True
    st.plotly_chart(fig_awal, width="stretch", key=f"gantt_awal_{kunci}")
    st.markdown(
        "- **Batang berwarna:** aktivitas dari **ES** sampai **EF**\n"
        "- **Batang abu-abu bergaris:** float, yaitu waktu aktivitas boleh "
        "mundur (EF sampai LF) tanpa menunda proyek"
    )

    st.markdown(f"**Gantt Chart 2 — Jadwal Paling Lambat (LS dan LF)**")
    fig_lambat = buat_gantt(
        df, "lambat", f"Gantt Chart {nama} — Jadwal Lambat (LS–LF)",
        total, unit, tampilkan_slack, tinggi_baris
    )
    st.plotly_chart(fig_lambat, width="stretch", key=f"gantt_lambat_{kunci}")
    st.markdown(
        "- **Batang berwarna:** aktivitas dari **LS** sampai **LF**\n"
        "- **Batang abu-abu bergaris:** float, yaitu waktu aktivitas boleh "
        "dimajukan (ES sampai LS)"
    )
    st.caption(
        "Merah = aktivitas kritis (Slack 0), jadwal awal dan lambat identik. "
        "Biru = aktivitas nonkritis. Garis putus-putus = waktu selesai proyek."
    )

    if tampilkan_tabel:
        st.markdown(f"**Tabel Jadwal {nama}**")
        tabel = df[["Kode", "Aktivitas", "Durasi", "ES", "EF", "LS", "LF",
                    "Slack"]].copy()
        for k in ["Durasi", "ES", "EF", "LS", "LF", "Slack"]:
            tabel[k] = tabel[k].round(2)
        tabel["Status"] = df["Is_Kritis"].map({True: "Kritis", False: "Nonkritis"})
        tabel.columns = ["Kode", "Nama Aktivitas",
                         "TE" if nama == "PERT" else "Durasi",
                         "ES", "EF", "LS", "LF", "Slack", "Status"]
        st.dataframe(tabel.sort_values("Kode"), width="stretch",
                     hide_index=True)


def tampilkan_gantt_cpm(analysis, project):
    """Dua Gantt Chart CPM (ES-EF dan LS-LF). Panggil di halaman Analisis CPM."""
    unit = str(project["unit"])
    cpm = analysis["cpm"].copy()

    wajib = ["Kode", "Aktivitas", "ES", "EF", "LS", "LF", "Durasi", "Kritis"]
    hilang = [k for k in wajib if k not in cpm.columns]
    if hilang:
        st.error("Kolom CPM belum lengkap: " + ", ".join(hilang))
        return

    for k in ["ES", "EF", "LS", "LF", "Durasi"]:
        cpm[k] = pd.to_numeric(cpm[k], errors="coerce")
    cpm = cpm.dropna(subset=["ES", "EF", "LS", "LF", "Durasi"])
    if cpm.empty:
        st.warning("Belum ada aktivitas untuk ditampilkan.")
        return

    cpm["Slack"] = (cpm["LS"] - cpm["ES"]).round(6)
    cpm["Is_Kritis"] = cpm["Kritis"].astype(str).str.strip().str.lower() == "ya"
    df = _siapkan(cpm, unit, pert=False)

    _tampilkan(df, analysis["cpm_total"], "CPM", unit, "cpm",
               tampilkan_tabel=False)


def tampilkan_gantt_pert(analysis, project):
    """
    Dua Gantt Chart PERT (ES-EF dan LS-LF). Jadwal dihitung dari TE.
    Panggil di halaman Analisis PERT.
    """
    unit = str(project["unit"])
    cpm = analysis["cpm"].copy()

    wajib = ["Kode", "Aktivitas", "a", "m", "b", "TE"]
    hilang = [k for k in wajib if k not in cpm.columns]
    if hilang:
        st.error("Kolom PERT belum lengkap: " + ", ".join(hilang))
        return

    for k in ["a", "m", "b", "TE"]:
        cpm[k] = pd.to_numeric(cpm[k], errors="coerce")
    cpm = cpm.dropna(subset=["TE"])
    if cpm.empty:
        st.warning("Belum ada aktivitas untuk ditampilkan.")
        return

    te = dict(zip(cpm["Kode"], cpm["TE"]))
    jadwal, total = hitung_jadwal(te, analysis["graph"])

    df = jadwal.merge(cpm[["Kode", "Aktivitas", "a", "m", "b", "TE"]],
                      on="Kode")
    df["Durasi"] = df["TE"]
    df["Is_Kritis"] = df["Slack"].abs() <= 1e-6
    df = _siapkan(df, unit, pert=True)

    _tampilkan(df, total, "PERT", unit, "pert", tampilkan_tabel=True)