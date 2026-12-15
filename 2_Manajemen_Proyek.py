
import html
from datetime import date

import streamlit as st
import pandas as pd
from utils.core import *
from utils.session import init_session_state

# ==========================================
# INISIALISASI
# ==========================================

init_session_state()

project = st.session_state.project
activities = st.session_state.activities.copy()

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

# ==========================================
# CSS HALAMAN MANAJEMEN PROYEK
# ==========================================

CSS = f"""
<style>

.mp-banner {{
    background: linear-gradient(
        120deg, {HIJAU_TUA} 0%, #0d6b48 55%, {HIJAU_UTAMA} 100%
    );
    border-radius: 20px;
    padding: 22px 28px;
    margin-bottom: 22px;
    display: flex;
    align-items: center;
    gap: 18px;
    box-shadow: 0 6px 18px rgba(11,74,51,0.25);
}}

.mp-banner-icon {{
    width: 58px;
    height: 58px;
    border-radius: 14px;
    background: rgba(255,255,255,0.16);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 30px;
}}

.mp-banner-title {{
    color: #ffffff;
    font-size: 28px;
    font-weight: 800;
    line-height: 1.2;
}}

.mp-banner-sub {{
    color: #c9ecdc;
    font-size: 15px;
    font-style: italic;
    margin-top: 2px;
}}

.mp-sec {{
    display: inline-flex;
    align-items: center;
    gap: 10px;
    background: linear-gradient(120deg, {HIJAU_TUA}, #0d6b48);
    color: #ffffff;
    font-weight: 700;
    font-size: 18px;
    padding: 9px 26px 9px 18px;
    border-radius: 16px 28px 0 0;
    margin-top: 18px;
}}

.mp-sub {{
    color: {TEKS_GELAP};
    font-weight: 800;
    font-size: 17px;
    border-left: 5px solid {HIJAU_UTAMA};
    padding-left: 10px;
    margin: 14px 0 8px 0;
}}

.mp-panel {{
    background: #ffffff;
    border: 1px solid {GARIS};
    border-radius: 0 18px 18px 18px;
    padding: 18px;
    margin-bottom: 8px;
    box-shadow: 0 4px 14px rgba(11,74,51,0.08);
}}

.mp-info-title {{
    color: {TEKS_GELAP};
    font-size: 24px;
    font-weight: 800;
}}

.mp-info-id {{
    display: inline-block;
    background: {HIJAU_MUDA};
    color: {HIJAU_TUA};
    font-weight: 800;
    padding: 4px 12px;
    border-radius: 8px;
    margin: 8px 0;
    font-size: 14px;
}}

.mp-info-desc {{
    color: {HIJAU_UTAMA};
    font-size: 16px;
    margin-top: 4px;
}}

.mp-divider {{
    border-top: 1px solid {GARIS};
    margin: 14px 0;
}}

.mp-info-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
}}

.mp-info-item {{
    flex: 1 1 200px;
    display: flex;
    align-items: center;
    gap: 12px;
    background: #f4faf6;
    border: 1px solid {GARIS};
    border-radius: 14px;
    padding: 12px 14px;
}}

.mp-info-ico {{
    width: 46px;
    height: 46px;
    border-radius: 12px;
    background: {HIJAU_MUDA};
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
}}

.mp-info-lbl {{
    color: {TEKS_ABU};
    font-size: 13px;
}}

.mp-info-val {{
    color: {TEKS_GELAP};
    font-size: 18px;
    font-weight: 800;
}}

/* Label formulir */
html body .stApp label,
html body .stApp [data-testid="stWidgetLabel"] p {{
    color: {TEKS_GELAP} !important;
    font-weight: 600 !important;
}}

/* Kolom input */
html body .stApp div[data-baseweb="input"],
html body .stApp div[data-baseweb="base-input"],
html body .stApp div[data-baseweb="textarea"],
html body .stApp div[data-baseweb="textarea"] > div {{
    background-color: {HIJAU_INPUT} !important;
    background: {HIJAU_INPUT} !important;
    border: 1px solid {HIJAU_UTAMA} !important;
    border-radius: 12px !important;
}}

/* Teks di dalam input */
html body .stApp div[data-baseweb="input"] input,
html body .stApp div[data-baseweb="base-input"] input,
html body .stApp div[data-baseweb="textarea"] textarea {{
    color: {TEKS_GELAP} !important;
    background-color: {HIJAU_INPUT} !important;
}}

/* Efek saat input dipilih */
html body .stApp div[data-baseweb="input"]:focus-within,
html body .stApp div[data-baseweb="base-input"]:focus-within,
html body .stApp div[data-baseweb="textarea"]:focus-within {{
    border-color: {HIJAU_UTAMA} !important;
    box-shadow: 0 0 0 2px rgba(15,157,107,0.15) !important;
}}

/* Tombol */
html body .stApp div.stButton > button {{
    background-color: {HIJAU_UTAMA};
    color: #ffffff;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    padding: 0.55rem 1rem;
}}

/* Efek hover tombol */
html body .stApp div.stButton > button:hover {{
    background-color: {HIJAU_TUA};
    color: #ffffff;
}}

/* Tabel */
html body .stApp [data-testid="stDataFrame"],
html body .stApp [data-testid="stDataEditor"] {{
    border: 1px solid {GARIS};
    border-radius: 12px;
}}

/* Jarak halaman */
html body .stApp .block-container {{
    padding-top: 2rem;
    padding-bottom: 3rem;
}}

</style>
"""

# Terapkan CSS
st.markdown(CSS, unsafe_allow_html=True)


# ==========================================
# TAMPILAN MANAJEMEN PROYEK
# ==========================================

st.markdown("""
<div class="mp-banner">
    <div class="mp-banner-icon">🌱</div>
    <div>
        <div class="mp-banner-title">Manajemen Proyek</div>
        <div class="mp-banner-sub">
            Kelola aktivitas dan durasi proyek budidaya kacang panjang
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

st.subheader("Tambah Aktivitas Proyek")

with st.form("form_tambah_aktivitas", clear_on_submit=True):
    nama = st.text_input("Nama Aktivitas")

    c1, c2 = st.columns(2)

    with c1:
        durasi = st.number_input(
            "Durasi CPM (hari)",
            min_value=0.1,
            value=1.0,
            step=1.0
        )

        a = st.number_input(
            "a - Durasi Optimistis (hari)",
            min_value=0.1,
            value=1.0,
            step=1.0
        )

    with c2:
        m = st.number_input(
            "m - Durasi Paling Mungkin (hari)",
            min_value=0.1,
            value=1.0,
            step=1.0
        )

        b = st.number_input(
            "b - Durasi Pesimistis (hari)",
            min_value=0.1,
            value=2.0,
            step=1.0
        )

    kode_lama = st.session_state.activities["Kode"].astype(str).tolist()
    kode_baru = chr(65 + len(kode_lama)) if len(kode_lama) < 26 else f"X{len(kode_lama) + 1}"

    pilihan_predecessor = st.multiselect(
        "Aktivitas Pendahulu",
        options=kode_lama,
        help="Kosongkan jika aktivitas ini merupakan aktivitas awal."
    )

    tambah = st.form_submit_button(
        "Tambah dan Simpan Aktivitas",
        type="primary",
        use_container_width=True
    )

    if tambah:
        if not nama.strip():
            st.error("Nama aktivitas wajib diisi.")
        elif not (a <= m <= b):
            st.error("Nilai harus memenuhi a ≤ m ≤ b.")
        elif kode_baru in kode_lama:
            st.error("Kode aktivitas sudah digunakan.")
        else:
            data_baru = pd.DataFrame([{
                "Kode": kode_baru,
                "Aktivitas": nama.strip(),
                "Predecessor": ",".join(pilihan_predecessor),
                "Durasi CPM": durasi,
                "a": a,
                "m": m,
                "b": b
            }])

            data_akhir = pd.concat(
                [st.session_state.activities, data_baru],
                ignore_index=True
            )

            try:
                validate_and_calculate(data_akhir[COLUMNS])

                save_activities(
                    st.session_state.project["project_id"],
                    data_akhir[COLUMNS]
                )

                st.session_state.activities = data_akhir[COLUMNS].copy()
                st.session_state.simulation = None

                st.success(f"Aktivitas {kode_baru} berhasil disimpan.")
                st.rerun()

            except Exception as exc:
                st.error(f"Gagal menyimpan aktivitas: {exc}")

st.divider()
st.subheader("Daftar Aktivitas Proyek")
st.dataframe(
    st.session_state.activities,
    use_container_width=True,
    hide_index=True
)

