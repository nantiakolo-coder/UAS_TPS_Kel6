import streamlit as st
import pandas as pd
from utils.core import *
from utils.session import init_session_state
from utils.gantt import tampilkan_gantt_cpm


# ==========================================
# PERBAIKAN TEKS GRAFIK BURAM
# ==========================================
# Secara bawaan st.plotly_chart memakai theme="streamlit", yang menimpa
# warna teks grafik dengan warna tema aplikasi (terang pada tema hijau
# gelap) sehingga tulisan di atas latar putih menjadi buram.
# Di sini semua pemanggilan st.plotly_chart dipaksa memakai theme=None
# agar warna teks yang ditentukan Plotly (gelap) dipakai.

if not getattr(st.plotly_chart, "_tema_plotly", False):
    _plotly_chart_asli = st.plotly_chart

    def _plotly_chart_tema_plotly(*args, **kwargs):
        kwargs.setdefault("theme", None)
        return _plotly_chart_asli(*args, **kwargs)

    _plotly_chart_tema_plotly._tema_plotly = True
    st.plotly_chart = _plotly_chart_tema_plotly


init_session_state()

# Halaman: Analisis CPM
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


st.header("Tahap 3 — Analisis CPM")
if analysis:
    st.write(f"**Durasi total proyek: {analysis['cpm_total']:.2f} {project['unit'].lower()}**")

    # Urutkan tabel berdasarkan Kode (A, B, C, ...) hanya untuk tampilan
    cpm_table = (
        analysis["cpm"][["Kode", "Aktivitas", "Predecessor", "Durasi", "ES", "EF", "LS", "LF", "Slack", "Kritis"]]
        .sort_values("Kode")
        .reset_index(drop=True)
    )

    st.dataframe(
        cpm_table,
        width="stretch", hide_index=True
    )
    st.subheader("Semua jalur kritis CPM")
    for i, path in enumerate(analysis["cpm_paths"], 1):
        st.success(f"{i}. {path['Jalur']} | Durasi: {path['Durasi']:.2f}")
    if not analysis["cpm_paths"]:
        st.warning("Tidak ditemukan jalur kritis. Periksa kembali data jaringan dan durasi.")
    st.caption("ES = waktu mulai paling awal; EF = waktu selesai paling awal; LS = waktu mulai paling lambat; LF = waktu selesai paling lambat; Slack = kelonggaran waktu.")
else:
    st.warning("Perbaiki data aktivitas terlebih dahulu.")

if analysis:
    tampilkan_gantt_cpm(analysis, project)