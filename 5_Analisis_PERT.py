import streamlit as st
import pandas as pd
from utils.core import *
from utils.session import init_session_state
from utils.gantt import tampilkan_gantt_pert 


init_session_state()

# Halaman: Analisis PERT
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


st.header("Tahap 4 — Analisis PERT")
if analysis:
    # Urutkan tabel berdasarkan Kode (A, B, C, ...) hanya untuk tampilan
    pert_table = (
        analysis["cpm"][["Kode", "Aktivitas", "a", "m", "b", "TE", "Varians", "SD Aktivitas"]]
        .sort_values("Kode")
        .reset_index(drop=True)
    )

    st.dataframe(
        pert_table,
        use_container_width=True, hide_index=True
    )
    st.metric("Expected duration proyek", f"{analysis['pert_total']:.2f} {project['unit'].lower()}")
    st.write(f"Varians proyek: **{analysis['pert_variance']:.4f}**")
    st.write(f"Standar deviasi proyek: **{analysis['pert_sd']:.4f} {project['unit'].lower()}**")
    st.subheader("Jalur kritis berdasarkan expected time PERT")
    for i, path in enumerate(analysis["pert_paths"], 1):
        st.write(f"{i}. {path['Jalur']} | Durasi: {path['Durasi']:.2f} | Varians jalur: {path['Varians Jalur']:.4f}")
    target = st.number_input("Target waktu (T)", min_value=0.1, value=max(0.1, float(analysis["pert_total"] + 2*analysis["pert_sd"])), step=1.0, key="pert_target")
    z, prob = normal_probability(target, analysis["pert_total"], analysis["pert_sd"])
    st.write(f"Z = (T − TEp) / σp = **{z:.3f}**")
    st.write(f"Probabilitas perkiraan = **{prob*100:.2f}%**")
    st.info("Interpretasi: probabilitas menunjukkan perkiraan peluang proyek selesai pada atau sebelum target waktu berdasarkan pendekatan distribusi normal.")
    st.caption("Asumsi dan keterbatasan: pendekatan normal menganggap total durasi proyek dapat didekati distribusi normal dan estimasi aktivitas cukup mewakili ketidakpastian. Varians proyek dihitung pada jalur expected-time terpanjang; jika terdapat beberapa jalur PERT terpanjang, sistem menampilkan varians masing-masing dan memakai varians terbesar untuk ringkasan probabilitas.")
    cpm_path_strings = {p["Jalur"] for p in analysis["cpm_paths"]}
    pert_path_strings = {p["Jalur"] for p in analysis["pert_paths"]}
    if cpm_path_strings != pert_path_strings:
        st.warning("Jalur kritis CPM dan PERT berbeda. CPM menggunakan durasi tetap, sedangkan PERT menggunakan expected time. Perbedaan ini perlu dianalisis dalam laporan.")
    else:
        st.success("Jalur kritis CPM dan PERT pada data saat ini sama.")
else:
    st.warning("Perbaiki data aktivitas terlebih dahulu.")

if analysis:
    tampilkan_gantt_pert(analysis, project)