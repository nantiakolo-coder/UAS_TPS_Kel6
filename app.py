import streamlit as st

from utils.core import init_db
from utils.session import init_session_state
from utils.style import apply_app_style


st.set_page_config(
    page_title="Sistem Manajemen Proyek Budidaya Kacang Panjang",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inisialisasi database dan session
init_db()
init_session_state()

# Terapkan desain aplikasi
apply_app_style()

# ==========================================
# WARNA HIJAU GLOBAL UNTUK SEMUA KOTAK INPUT
# ==========================================
HIJAU_TUA = "#0b4a33"
HIJAU_UTAMA = "#0f9d6b"
HIJAU_MUDA = "#e3f4ea"
HIJAU_INPUT = "#d9f0e3"
HIJAU_HOVER = "#bfe5d0"
TEKS_GELAP = "#14452f"

st.markdown(
    f"""
    <style>
    /* Paksa semua komponen memakai mode terang */
    html body .stApp {{
        color-scheme: light !important;
    }}

    /* Label */
    html body .stApp label,
    html body .stApp [data-testid="stWidgetLabel"] p {{
        color: {TEKS_GELAP} !important;
        font-weight: 600 !important;
    }}

    /* ===== Kolom teks, angka, tanggal: semua lapisan dalamnya ===== */
    html body .stApp [data-baseweb="input"],
    html body .stApp [data-baseweb="input"] div,
    html body .stApp [data-baseweb="base-input"],
    html body .stApp [data-baseweb="base-input"] div,
    html body .stApp [data-testid="stNumberInputContainer"],
    html body .stApp [data-testid="stNumberInputContainer"] div {{
        background-color: {HIJAU_INPUT} !important;
        background: {HIJAU_INPUT} !important;
    }}
    html body .stApp [data-baseweb="input"] {{
        border: 1px solid {HIJAU_UTAMA} !important;
        border-radius: 12px !important;
        overflow: hidden;
    }}
    html body .stApp [data-baseweb="input"] input,
    html body .stApp [data-baseweb="base-input"] input,
    html body .stApp [data-testid="stDateInput"] input,
    html body .stApp [data-testid="stNumberInput"] input,
    html body .stApp [data-testid="stTextInput"] input {{
        background-color: {HIJAU_INPUT} !important;
        background: {HIJAU_INPUT} !important;
        color: {TEKS_GELAP} !important;
        -webkit-text-fill-color: {TEKS_GELAP} !important;
        font-weight: 600 !important;
        caret-color: {TEKS_GELAP} !important;
    }}

    /* ===== Area teks (deskripsi) ===== */
    html body .stApp [data-testid="stTextArea"] [data-baseweb="textarea"],
    html body .stApp [data-testid="stTextArea"] [data-baseweb="textarea"] div,
    html body .stApp [data-testid="stTextArea"] [data-baseweb="base-input"],
    html body .stApp [data-testid="stTextArea"] textarea {{
        background-color: {HIJAU_INPUT} !important;
        background: {HIJAU_INPUT} !important;
        color: {TEKS_GELAP} !important;
        -webkit-text-fill-color: {TEKS_GELAP} !important;
        font-weight: 600 !important;
        caret-color: {TEKS_GELAP} !important;
    }}
    html body .stApp [data-testid="stTextArea"] [data-baseweb="textarea"] {{
        border: 1px solid {HIJAU_UTAMA} !important;
        border-radius: 12px !important;
        overflow: hidden;
    }}

    /* Placeholder */
    html body .stApp input::placeholder,
    html body .stApp textarea::placeholder {{
        color: #4b6b5c !important;
        -webkit-text-fill-color: #4b6b5c !important;
        opacity: 0.7 !important;
    }}

    /* Tombol plus/minus dan ikon kalender */
    html body .stApp [data-testid="stNumberInput"] button {{
        background-color: {HIJAU_HOVER} !important;
        color: {HIJAU_TUA} !important;
        border: none !important;
    }}
    html body .stApp [data-testid="stDateInput"] svg,
    html body .stApp [data-testid="stNumberInput"] button svg {{
        fill: {HIJAU_TUA} !important;
        color: {HIJAU_TUA} !important;
    }}

    /* ===== Dropdown (selectbox dan multiselect) ===== */
    html body .stApp [data-baseweb="select"],
    html body .stApp [data-baseweb="select"] > div,
    html body .stApp [data-baseweb="select"] > div > div,
    html body .stApp [data-baseweb="select"] div,
    html body .stApp [data-baseweb="select"] input {{
        background-color: {HIJAU_INPUT} !important;
        background: {HIJAU_INPUT} !important;
        color: {TEKS_GELAP} !important;
        -webkit-text-fill-color: {TEKS_GELAP} !important;
        font-weight: 600 !important;
    }}
    html body .stApp [data-baseweb="select"] > div {{
        border: 1px solid {HIJAU_UTAMA} !important;
        border-radius: 12px !important;
    }}
    html body .stApp [data-baseweb="select"] svg {{
        fill: {HIJAU_TUA} !important;
        color: {HIJAU_TUA} !important;
    }}

    /* ===== Judul expander (Muat Proyek yang Pernah Disimpan) ===== */
    html body .stApp [data-testid="stExpander"],
    html body .stApp [data-testid="stExpander"] details {{
        background-color: #ffffff !important;
        border: 1px solid {HIJAU_UTAMA} !important;
        border-radius: 14px !important;
        overflow: hidden;
    }}
    html body .stApp [data-testid="stExpander"] summary,
    html body .stApp [data-testid="stExpander"] summary:hover,
    html body .stApp [data-testid="stExpander"] summary > div,
    html body .stApp [data-testid="stExpander"] summary span {{
        background-color: {HIJAU_INPUT} !important;
        background: {HIJAU_INPUT} !important;
        color: {HIJAU_TUA} !important;
        -webkit-text-fill-color: {HIJAU_TUA} !important;
        font-weight: 700 !important;
    }}
    html body .stApp [data-testid="stExpander"] summary svg {{
        fill: {HIJAU_TUA} !important;
        color: {HIJAU_TUA} !important;
    }}

    /* ===== Daftar pilihan dan kalender yang terbuka ===== */
    html body div[data-baseweb="popover"],
    html body div[data-baseweb="popover"] > div,
    html body div[data-baseweb="popover"] div[data-baseweb="menu"],
    html body div[data-baseweb="popover"] ul,
    html body div[data-baseweb="calendar"],
    html body div[data-baseweb="calendar"] div,
    html body ul[role="listbox"] {{
        background-color: {HIJAU_MUDA} !important;
        background: {HIJAU_MUDA} !important;
        color: {TEKS_GELAP} !important;
        border-radius: 12px !important;
    }}
    html body div[data-baseweb="popover"] li,
    html body li[role="option"] {{
        background-color: {HIJAU_MUDA} !important;
        background: {HIJAU_MUDA} !important;
        color: {TEKS_GELAP} !important;
    }}
    html body div[data-baseweb="popover"] li *,
    html body li[role="option"] *,
    html body div[data-baseweb="calendar"] * {{
        color: {TEKS_GELAP} !important;
        -webkit-text-fill-color: {TEKS_GELAP} !important;
    }}
    html body div[data-baseweb="popover"] li:hover,
    html body li[role="option"]:hover,
    html body li[role="option"][aria-selected="true"] {{
        background-color: {HIJAU_HOVER} !important;
        background: {HIJAU_HOVER} !important;
    }}

    /* ===== Tombol: teks putih di latar hijau ===== */
    html body .stApp .stButton > button,
    html body .stApp .stFormSubmitButton > button,
    html body .stApp .stDownloadButton > button {{
        background: linear-gradient(135deg, #0f9d6b, #0b6f4c) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
    }}
    html body .stApp .stButton > button *,
    html body .stApp .stFormSubmitButton > button *,
    html body .stApp .stDownloadButton > button * {{
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# Daftar halaman aplikasi
pages = {
    "MENU UTAMA": [
        st.Page(
            "pages/1_Dashboard.py",
            title="Dashboard",
            icon="🏠",
            default=True
        ),
        st.Page(
            "pages/2_Manajemen_Proyek.py",
            title="Manajemen Proyek",
            icon="📁"
        ),
        st.Page(
            "pages/3_Data_Aktivitas.py",
            title="Data Aktivitas",
            icon="📋"
        ),
        st.Page(
            "pages/6_Jaringan_Proyek.py",
            title="Jaringan Proyek",
            icon="🔗"
        ),
        
    ],

    "ANALISIS PROYEK": [
        st.Page(
            "pages/4_Analisis_CPM.py",
            title="Analisis CPM",
            icon="⏱️"
        ),
        st.Page(
            "pages/5_Analisis_PERT.py",
            title="Analisis PERT",
            icon="📊"
        ),
    ],

    "PEMANTAUAN": [
        st.Page(
            "pages/7_Gantt_Chart.py",
            title="Gantt Chart",
            icon="📅"
        ),
        st.Page(
            "pages/8_Simulasi.py",
            title="Simulasi",
            icon="🧪"
        ),
        st.Page(
            "pages/9_Laporan.py",
            title="Laporan",
            icon="📄"
        ),
    ],
}

# Navigasi sidebar
selected_page = st.navigation(
    pages,
    position="sidebar"
)

selected_page.run()