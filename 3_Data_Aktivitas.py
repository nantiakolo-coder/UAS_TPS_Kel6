
import streamlit as st
import pandas as pd
from utils.core import *
from utils.session import init_session_state

# Inisialisasi data bersama
init_session_state()

# Halaman: Data Aktivitas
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



st.header("Tahap 2 — Input Aktivitas dan Predecessor")
st.write("Masukkan beberapa predecessor dengan pemisah koma, misalnya `F,G`. Aktivitas tanpa predecessor merupakan aktivitas awal.")
edited = st.data_editor(
    st.session_state.activities, num_rows="dynamic", use_container_width=True,
    column_config={
        "Kode": st.column_config.TextColumn("ID unik"),
        "Aktivitas": st.column_config.TextColumn("Nama aktivitas"),
        "Predecessor": st.column_config.TextColumn("Predecessor"),
        "Durasi CPM": st.column_config.NumberColumn("Durasi CPM", min_value=0.01, step=1.0),
        "a": st.column_config.NumberColumn("a optimistis", min_value=0.01, step=1.0),
        "m": st.column_config.NumberColumn("m paling mungkin", min_value=0.01, step=1.0),
        "b": st.column_config.NumberColumn("b pesimistis", min_value=0.01, step=1.0)
    }
)
if st.button("Validasi dan simpan aktivitas", type="primary"):
    try:
        checked = validate_and_calculate(edited[COLUMNS])
        st.session_state.activities = edited[COLUMNS].copy()
        save_activities(st.session_state.project["project_id"], st.session_state.activities)
        st.session_state.simulation = None
        st.success(f"{len(edited)} aktivitas valid dan berhasil disimpan.")
        st.rerun()
    except Exception as exc:
        st.error(str(exc))
if calculation_error is None:
    st.caption(f"Data aktif: {len(activities)} aktivitas. Aktivitas awal dan akhir dapat lebih dari satu.")
st.download_button(
    "Unduh data aktivitas CSV",
    st.session_state.activities.to_csv(index=False).encode("utf-8"),
    "data_aktivitas.csv", "text/csv"
)
