import streamlit as st
import pandas as pd
from datetime import date, timedelta

from utils.core import DEFAULT_ACTIVITIES, COLUMNS


def _estimasi_target_awal():
    try:
        df_temp = pd.DataFrame(DEFAULT_ACTIVITIES, columns=COLUMNS)
        total_hari = int(round(float(pd.to_numeric(df_temp["Durasi CPM"], errors="coerce").fillna(0).sum())))
    except Exception:
        total_hari = 0
    return date.today() + timedelta(days=max(total_hari, 1))


def init_session_state():

    if "project" not in st.session_state:
        st.session_state.project = {
            "project_id": "PROYEK-001",
            "name": "Budidaya Kacang Panjang",
            "description": "Perencanaan dan penjadwalan kegiatan budidaya kacang panjang.",
            "start_date": date.today(),
            "target_date": _estimasi_target_awal(),
            "unit": "Hari"
        }

    if "activities" not in st.session_state:
        st.session_state.activities = pd.DataFrame(
            DEFAULT_ACTIVITIES,
            columns=COLUMNS
        )

    if "simulation" not in st.session_state:
        st.session_state.simulation = None

    if "simulation_history" not in st.session_state:
        st.session_state.simulation_history = []