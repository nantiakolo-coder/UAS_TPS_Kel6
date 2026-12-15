import html
from datetime import timedelta

import streamlit as st
import pandas as pd
import plotly.express as px

from utils.core import *
from utils.session import init_session_state


def html_rapat(teks):
    """Menghapus spasi/baris kosong agar Markdown tidak salah membaca HTML."""
    return "".join(baris.strip() for baris in teks.splitlines())


# Inisialisasi data bersama
init_session_state()

project = st.session_state.project
activities = st.session_state.activities.copy()

# Satuan durasi proyek (misalnya Hari)
satuan = html.escape(str(project.get("unit") or "Hari"))
satuan_label = str(project.get('unit') or 'Hari').lower()

# Menghitung analisis CPM dan PERT
try:
    analysis = validate_and_calculate(activities)
    calculation_error = None
except Exception as exc:
    analysis = None
    calculation_error = str(exc)

nama_proyek = html.escape(str(project["name"]))
deskripsi = html.escape(str(project["description"]))

st.markdown(f"""
<div style="
    background: linear-gradient(135deg, #ffffff 0%, #f3faf6 100%);
    border: 1px solid #dce6f0;
    border-left: 5px solid #15966A;
    border-radius: 18px;
    padding: 25px 28px;
    margin-bottom: 22px;
    box-shadow: 0 3px 12px rgba(30,50,80,.05);
">
    <div style="
        display:inline-block;
        background:#e3f4ea;
        color:#0b4a33;
        padding:6px 12px;
        border-radius:20px;
        font-size:11px;
        font-weight:700;
        margin-bottom:10px;">
        KASUS PROYEK BUDIDAYA
    </div>
    <h2 style="
        color:#142b48;
        font-size:25px;
        margin:0 0 8px 0;">
        {nama_proyek}
    </h2>
    <p style="
        color:#718096;
        font-size:14px;
        line-height:1.6;
        margin:0;">
        {deskripsi}
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<h2 style="color:#142b48; margin-bottom:5px;">
Ringkasan Proyek
</h2>
<p style="color:#718096; font-size:13px; margin-top:0;">
Pantau aktivitas, durasi, jalur kritis, dan estimasi waktu proyek budidaya kacang panjang.
</p>
""", unsafe_allow_html=True)

# ==================================================
# KARTU STATISTIK
# ==================================================

if calculation_error:
    st.error(f"Data belum dapat dianalisis: {calculation_error}")

if analysis:
    critical_count = int(
        (analysis["cpm"]["Kritis"] == "Ya").sum()
    )

    total_aktivitas = len(activities)
    durasi_cpm = analysis["cpm_total"]
    durasi_pert = analysis["pert_total"]

    target_default = float(
        durasi_pert + 2 * analysis["pert_sd"]
    )

    target = max(0.1, target_default)

    z, probability = normal_probability(
        target,
        analysis["pert_total"],
        analysis["pert_sd"]
    )

    persen = probability * 100

    k1, k2, k3, k4 = st.columns(4)

    with k1:
        st.markdown(html_rapat(f"""
        <div style="background:white;border:1px solid #dce6f0;
        border-radius:15px;padding:17px;min-height:105px;">
            <div style="font-size:25px;">📋</div>
            <div style="font-size:12px;color:#718096;">
                TOTAL AKTIVITAS
            </div>
            <div style="font-size:27px;font-weight:800;color:#142b48;">
                {total_aktivitas}
            </div>
        </div>
        """), unsafe_allow_html=True)

    with k2:
        st.markdown(html_rapat(f"""
        <div style="background:white;border:1px solid #dce6f0;
        border-radius:15px;padding:17px;min-height:105px;">
            <div style="font-size:25px;">⏱️</div>
            <div style="font-size:12px;color:#718096;">
                DURASI PROYEK CPM
            </div>
            <div style="font-size:25px;font-weight:800;color:#059669;">
                {durasi_cpm:.2f} {satuan}
            </div>
        </div>
        """), unsafe_allow_html=True)

    with k3:
        st.markdown(html_rapat(f"""
        <div style="background:white;border:1px solid #dce6f0;
        border-radius:15px;padding:17px;min-height:105px;">
            <div style="font-size:25px;">🚨</div>
            <div style="font-size:12px;color:#718096;">
                AKTIVITAS KRITIS
            </div>
            <div style="font-size:27px;font-weight:800;color:#e11d48;">
                {critical_count}
            </div>
        </div>
        """), unsafe_allow_html=True)

    with k4:
        st.markdown(html_rapat(f"""
        <div style="background:white;border:1px solid #dce6f0;
        border-radius:15px;padding:17px;min-height:105px;">
            <div style="font-size:25px;">◷</div>
            <div style="font-size:12px;color:#718096;">
                EXPECTED DURATION PERT
            </div>
            <div style="font-size:25px;font-weight:800;color:#9333ea;">
                {durasi_pert:.2f} {satuan}
            </div>
        </div>
        """), unsafe_allow_html=True)

    st.write("")

    # ==================================================
    # JALUR KRITIS DAN ANALISIS RISIKO
    # ==================================================

    kiri, kanan = st.columns([1.65, 1])

    with kiri:
        if analysis["cpm_paths"]:
            isi_jalur = ""
            for i, path in enumerate(analysis["cpm_paths"], 1):
                isi_jalur += f"""
                <div style="background:#f5f8fc;border:1px solid #dce6f0;
                border-radius:10px;padding:13px;margin:10px 0;
                color:#183153;font-weight:600;">
                    Jalur {i}: {html.escape(str(path['Jalur']))}
                    <br>
                    <span style="color:#059669;font-size:13px;">
                        Durasi: {path['Durasi']:.2f} {satuan}
                    </span>
                </div>
                """
        else:
            isi_jalur = """
            <div style="background:#fff7e6;border:1px solid #fde1a8;
            border-radius:10px;padding:13px;margin:10px 0;color:#92400e;">
                Jalur kritis belum dapat ditampilkan.
            </div>
            """

        st.markdown(html_rapat(f"""
        <div style="background:white;border:1px solid #dce6f0;
        border-radius:16px;padding:20px;">
            <h3 style="color:#142b48;font-size:17px;margin:0 0 6px 0;">
                🔗 Jalur Kritis Proyek (Critical Path)
            </h3>
            {isi_jalur}
            <p style="font-size:12px;color:#718096;margin:10px 0 0 0;">
                Aktivitas pada jalur kritis perlu diperhatikan karena
                keterlambatan dapat memengaruhi penyelesaian proyek.
            </p>
        </div>
        """), unsafe_allow_html=True)

    with kanan:
        garis = "border-top:1px solid #e5ebf2;margin:12px 0;"

        st.markdown(html_rapat(f"""
        <div style="background:white;border:1px solid #dce6f0;
        border-radius:16px;padding:20px;">
            <h3 style="color:#142b48;font-size:17px;margin:0 0 14px 0;">
                🛡️ Analisis Risiko PERT
            </h3>

            <div style="font-size:13px;color:#718096;">
                Expected Duration (TEp)
            </div>
            <div style="color:#059669;font-size:22px;font-weight:800;">
                {durasi_pert:.2f} {satuan}
            </div>
            <div style="{garis}"></div>

            <div style="font-size:13px;color:#718096;">
                Varians Proyek (σ²)
            </div>
            <div style="color:#142b48;font-size:22px;font-weight:800;">
                {analysis['pert_variance']:.4f}
            </div>
            <div style="{garis}"></div>

            <div style="font-size:13px;color:#718096;">
                Standar Deviasi (σ)
            </div>
            <div style="color:#142b48;font-size:22px;font-weight:800;">
                {analysis['pert_sd']:.2f}
            </div>
            <div style="{garis}"></div>

            <div style="font-size:13px;color:#718096;">
                Nilai Z-Score
            </div>
            <div style="color:#4f46e5;font-size:22px;font-weight:800;">
                {z:.2f}
            </div>
            <div style="{garis}"></div>

            <div style="background:#eef2ff;border:1px solid #d9e1ff;
            border-radius:10px;padding:12px;color:#3730a3;font-size:13px;">
                Probabilitas penyelesaian proyek pada target
                {target:.2f} {satuan}: <b>{persen:.2f}%</b>
            </div>
        </div>
        """), unsafe_allow_html=True)

    st.write("")

    # ==================================================
    # GRAFIK DURASI AKTIVITAS
    # ==================================================

    st.markdown("""
    <h3 style="color:#142b48;">
        📊 Grafik Durasi Aktivitas Proyek
    </h3>
    """, unsafe_allow_html=True)

    if not activities.empty:
        chart_data = activities[
            ["Aktivitas", "Durasi CPM"]
        ].copy()

        chart_data["Durasi CPM"] = pd.to_numeric(
            chart_data["Durasi CPM"],
            errors="coerce"
        )

        chart_data = chart_data.dropna(
            subset=["Aktivitas", "Durasi CPM"]
        )

        chart_data = chart_data.sort_values(
            "Durasi CPM",
            ascending=True
        )

        fig = px.bar(
            chart_data,
            x="Durasi CPM",
            y="Aktivitas",
            orientation="h",
            text=chart_data["Durasi CPM"].apply(lambda v: f"{v:g} {satuan_label}"),
            color_discrete_sequence=["#15966A"]
        )

        fig.update_layout(
            template="plotly_white",
            height=480,
            autosize=True,
            margin=dict(l=20, r=45, t=25, b=55),
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(
                family="Arial, sans-serif",
                size=14,
                color="#263238"
            ),
            xaxis=dict(
                title=dict(
                    text=f"Durasi ({satuan_label.capitalize()})",
                    font=dict(
                        family="Arial, sans-serif",
                        size=14,
                        color="#263238"
                    )
                ),
                tickfont=dict(
                    family="Arial, sans-serif",
                    size=12,
                    color="#263238"
                ),
                tickcolor="#263238",
                showgrid=True,
                gridcolor="#E0E5E2",
                showline=True,
                linecolor="#AAB5AE",
                zeroline=False
            ),
            yaxis=dict(
                title=dict(text=""),
                tickfont=dict(
                    family="Arial, sans-serif",
                    size=12,
                    color="#263238"
                ),
                tickcolor="#263238",
                showgrid=False,
                showline=False,
                automargin=True,
                categoryorder="array",
                categoryarray=chart_data["Aktivitas"].tolist()
            )
        )

        fig.update_traces(
            textposition="outside",
            textfont=dict(
                family="Arial, sans-serif",
                size=12,
                color="#263238"
            ),
            cliponaxis=False,
            marker_line_width=0
        )

        st.plotly_chart(
            fig,
            width="stretch",
            config={
                "displayModeBar": True,
                "displaylogo": False,
                "responsive": True
            }
        )
    else:
        st.info("Belum ada data aktivitas untuk ditampilkan.")

    # ==================================================
    # PROBABILITAS PERT
    # ==================================================

    st.markdown("""
    <h3 style="color:#142b48;">
        📈 Simulasi Target Penyelesaian PERT
    </h3>
    """, unsafe_allow_html=True)

    target_input = st.number_input(
        "Masukkan target waktu penyelesaian",
        min_value=0.1,
        value=float(target_default),
        step=1.0,
        key="dashboard_target"
    )

    z_input, prob_input = normal_probability(
        target_input,
        analysis["pert_total"],
        analysis["pert_sd"]
    )

    st.metric(
        "Probabilitas penyelesaian",
        f"{prob_input * 100:.2f}%"
    )

    st.caption(
        "Probabilitas merupakan pendekatan distribusi normal "
        "berdasarkan analisis PERT."
    )

else:
    st.warning(
        "Perbaiki data aktivitas terlebih dahulu agar Dashboard "
        "dapat menampilkan analisis proyek."
    )