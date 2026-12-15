
import streamlit as st


def apply_app_style(active_page=""):
    """Mengatur tampilan visual aplikasi dan sidebar."""

    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root {
        --forest: #123b2b;
        --forest-dark: #0b2b20;
        --green: #07845b;
        --mint: #d9f5e8;
        --ink: #173528;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: linear-gradient(180deg, #f7faf8, #f1f6f2);
        color: var(--ink);
    }

    [data-testid="stHeader"] {
        background: rgba(247,250,248,.94);
    }

    /* SIDEBAR */
    section[data-testid="stSidebar"] {
        background: linear-gradient(
            165deg,
            var(--forest),
            var(--forest-dark)
        );
        border-right: 1px solid rgba(255,255,255,.08);
    }

    section[data-testid="stSidebar"] > div {
        padding: 1rem .75rem;
    }

    section[data-testid="stSidebar"] * {
        color: #eaf5ef;
    }

    /* BRAND / LOGO */
    .app-brand {
        padding: 12px 8px 20px;
        margin-bottom: 15px;
        border-bottom: 1px solid rgba(255,255,255,.18);
    }

    .app-brand-top {
        display: flex;
        align-items: center;
        gap: 12px;
    }

    .app-brand-icon {
        width: 45px;
        height: 45px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 13px;
        background: rgba(255,255,255,.13);
        font-size: 25px;
    }

    .app-brand-name {
        color: #ffffff;
        font-size: 14px;
        font-weight: 800;
        letter-spacing: .5px;
    }

    .app-brand-sub {
        color: #a9cbbb;
        font-size: 9px;
        letter-spacing: 1px;
        margin-top: 4px;
    }

    /* MENU NAVIGASI */
    [data-testid="stSidebarNav"] {
        padding-top: 8px;
    }

    [data-testid="stSidebarNav"] ul {
        padding-top: 5px;
    }

    [data-testid="stSidebarNav"] a {
        border-radius: 11px;
        margin: 4px 0;
        padding: 10px 12px;
        min-height: 43px;
        transition: all .2s ease;
    }

    [data-testid="stSidebarNav"] a:hover {
        background: rgba(255,255,255,.12);
        transform: translateX(3px);
    }

    [data-testid="stSidebarNav"] a[aria-current="page"] {
        background: linear-gradient(100deg, #07845b, #0a9a68);
        box-shadow: 0 5px 14px rgba(0,0,0,.16);
    }

    [data-testid="stSidebarNav"] a[aria-current="page"] span {
        color: white;
        font-weight: 700;
    }

    [data-testid="stSidebarNav"] span {
        font-size: 13px;
        font-weight: 600;
    }

    [data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,.18);
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #c8ddd2;
        font-size: 12px;
    }

    /* KONTEN UTAMA */
    .block-container {
        max-width: 1420px;
        padding-top: 1.6rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3 {
        color: #173d2d !important;
        letter-spacing: -.35px;
        font-weight: 750 !important;
    }

    h1 {
        font-size: 2rem !important;
    }

    h2 {
        font-size: 1.5rem !important;
    }

    /* KARTU STATISTIK */
    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e1ebe4;
        border-radius: 16px;
        padding: 17px 19px;
        box-shadow: 0 5px 18px rgba(20,60,40,.055);
    }

    [data-testid="stMetricLabel"] {
        color: #667d70 !important;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: #087b50 !important;
        font-weight: 800;
    }

    /* FORM DAN TOMBOL */
    div[data-testid="stForm"],
    div[data-testid="stExpander"] {
        background: #ffffff;
        border: 1px solid #e1ebe4;
        border-radius: 14px;
    }

    div.stButton > button,
    div.stDownloadButton > button,
    [data-testid="stFormSubmitButton"] button {
        border-radius: 10px;
        font-weight: 700;
        min-height: 2.55rem;
    }

    div.stButton > button[kind="primary"],
    [data-testid="stFormSubmitButton"] button,
    button[kind="primary"] {
        background: #07845b;
        border-color: #07845b;
        color: white;
    }

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        border: 1px solid #e1ebe4;
        border-radius: 12px;
        overflow: hidden;
    }

    [data-testid="stAlert"] {
        border-radius: 11px;
    }

    /* HEADER DASHBOARD */
    .app-hero {
        background: linear-gradient(
            115deg,
            #123b2b,
            #176b49 65%,
            #15966a
        );
        border-radius: 18px;
        padding: 25px 28px;
        margin-bottom: 24px;
        color: white;
        box-shadow: 0 10px 25px rgba(18,59,43,.14);
    }

    .app-hero .eyebrow {
        color: #b9e9d0;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1.5px;
        margin-bottom: 7px;
    }

    .app-hero .hero-title {
        color: white;
        font-size: 25px;
        font-weight: 800;
        margin-bottom: 6px;
    }

    .app-hero .hero-desc {
        color: #e0f4e9;
        font-size: 14px;
    }

    .section-caption {
        color: #718579;
        font-size: 13px;
        margin-top: -8px;
    }

    

    </style>
    """, unsafe_allow_html=True)

    # Logo dan identitas aplikasi
    st.sidebar.markdown("""
    <div class="app-brand">
        <div class="app-brand-top">
            <div class="app-brand-icon">🌱</div>
            <div>
                <div class="app-brand-name">KACANG PANJANG</div>
                <div class="app-brand-sub">
                    PROJECT MANAGEMENT
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.sidebar.caption(
        "Perencanaan • Penjadwalan • Evaluasi"
    )
