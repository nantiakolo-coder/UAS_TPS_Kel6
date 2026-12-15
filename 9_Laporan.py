import html
import io
import re

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.drawing.image import Image as XLImage
from utils.core import *
from utils.session import init_session_state
from openpyxl.utils import get_column_letter


init_session_state()

# Halaman: Laporan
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
# PALET WARNA (sesuaikan di sini bila perlu)
# ==========================================
HIJAU_TUA = "#0b4a33"
HIJAU_UTAMA = "#0f9d6b"
HIJAU_MUDA = "#e3f4ea"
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
.lp-info-title {{ color: {TEKS_GELAP}; font-size: 24px; font-weight: 800; }}
.lp-info-desc {{ color: {HIJAU_UTAMA}; font-size: 16px; margin-top: 4px; }}
.lp-divider {{ border-top: 1px solid {GARIS}; margin: 14px 0; }}
.lp-info-row {{ display: flex; flex-wrap: wrap; gap: 14px; }}
.lp-info-item {{
  flex: 1 1 200px; display: flex; align-items: center; gap: 12px;
  padding-right: 10px;
}}
.lp-info-ico {{
  width: 46px; height: 46px; border-radius: 12px; background: {HIJAU_MUDA};
  display: flex; align-items: center; justify-content: center; font-size: 22px;
}}
.lp-info-lbl {{ color: {TEKS_ABU}; font-size: 13px; }}
.lp-info-val {{ color: {TEKS_GELAP}; font-size: 18px; font-weight: 800; }}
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
.lp-tablewrap {{ overflow-x: auto; border-radius: 14px; border: 1px solid {GARIS}; }}
.lp-table {{ width: 100%; border-collapse: collapse; background: #ffffff; font-size: 14px; }}
.lp-table th {{
  background: linear-gradient(120deg, {HIJAU_TUA}, #0d6b48); color: #ffffff;
  padding: 10px 12px; text-align: left; white-space: nowrap;
}}
.lp-table td {{ color: {TEKS_GELAP}; padding: 8px 12px; border-bottom: 1px solid #e6f1ea; }}
.lp-table tr:nth-child(even) td {{ background: #f4faf6; }}
.lp-table tr.lp-crit td {{ background: #fdeceb; color: #8a1f1a; font-weight: 600; }}
.lp-box {{
  border-radius: 14px; padding: 16px 20px; margin-bottom: 12px; color: {TEKS_GELAP};
  line-height: 1.7; font-size: 15px;
}}
.lp-box-info {{ background: #e1eef8; border-left: 6px solid #2f6fae; }}
.lp-box-ok {{ background: {HIJAU_MUDA}; border-left: 6px solid {HIJAU_UTAMA}; }}
.lp-box ol {{ margin: 6px 0 6px 20px; padding: 0; }}
</style>
"""


# ==========================================
# FUNGSI BANTU
# ==========================================
def esc(nilai):
    return html.escape(str(nilai))


def tampilkan_nilai(nilai, kosong="Belum ditentukan"):
    """Ubah None / kosong menjadi teks yang rapi."""
    if nilai is None:
        return kosong
    teks = str(nilai).strip()
    if teks == "" or teks.lower() in ("none", "nan", "nat"):
        return kosong
    return teks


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


def tabel_html(df):
    """Tabel HTML berwarna hijau; baris aktivitas kritis diberi warna merah muda."""
    kepala = "".join(f"<th>{esc(c)}</th>" for c in df.columns)
    baris = []
    for _, row in df.iterrows():
        kritis = str(row.get("Kritis", "")).strip().lower() == "ya"
        sel = []
        for nilai in row.tolist():
            if isinstance(nilai, float):
                nilai = f"{nilai:.2f}".rstrip("0").rstrip(".")
            sel.append(f"<td>{esc(nilai)}</td>")
        kelas = ' class="lp-crit"' if kritis else ""
        baris.append(f"<tr{kelas}>{''.join(sel)}</tr>")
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


def buat_gantt_laporan(cpm_df, satuan):
    """Gantt Chart untuk laporan (sumbu X berupa angka hari, bukan tanggal)."""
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
    fig.add_trace(
        go.Bar(
            x=data["Durasi"],
            y=data["Aktivitas"],
            base=data["ES"],
            orientation="h",
            marker=dict(color=warna, line=dict(color="white", width=1)),
            text=data["Durasi"].apply(lambda nilai: f"{nilai:g} {satuan}"),
            textposition="inside",
            insidetextanchor="middle",
            textfont=dict(color="white"),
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
    fig.update_layout(
        height=max(500, len(data) * 42),
        title=dict(
            text="Gantt Chart — Budidaya Kacang Panjang",
            font=dict(size=20, color="#12304a"),
        ),
        xaxis=dict(
            title=dict(
                text=f"Waktu Pelaksanaan ({satuan.capitalize()})",
                font=dict(color=WARNA_TEKS),
            ),
            tickfont=dict(color=WARNA_TEKS),
            rangemode="tozero",
            range=[0, max(1, durasi_proyek * 1.1)],
            dtick=1,
            showgrid=True,
            gridcolor="#e5eaf0",
            zeroline=True,
        ),
        yaxis=dict(
            title=None,
            tickfont=dict(color=WARNA_TEKS, size=12),
            autorange="reversed",
            automargin=True,
        ),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(family="Arial", size=12, color=WARNA_TEKS),
        margin=dict(l=20, r=30, t=80, b=60),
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


def buat_excel_laporan_lengkap(
    project,
    activities,
    analysis,
    report_target,
    report_z,
    report_probability,
    sim=None,
    sim_history=None,
    fig_gantt=None,
):
    wb = Workbook()
    satuan = str(project.get("unit", "Hari")).lower()

    # Gaya sel seragam
    font_judul = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    font_subjudul = Font(name="Calibri", size=11, bold=True, color="0B4A33")
    font_header = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    font_bold = Font(name="Calibri", size=10, bold=True, color="14452F")
    font_normal = Font(name="Calibri", size=10, color="14452F")
    font_kritis = Font(name="Calibri", size=10, bold=True, color="8A1F1A")

    fill_banner = PatternFill("solid", fgColor="0B4A33")
    fill_header = PatternFill("solid", fgColor="0D6B48")
    fill_sub = PatternFill("solid", fgColor="E3F4EA")
    fill_zebra = PatternFill("solid", fgColor="F4FAF6")
    fill_kritis = PatternFill("solid", fgColor="FDECEB")
    fill_info = PatternFill("solid", fgColor="E1EEF8")

    garis_tipis = Side(style="thin", color="CFE6D9")
    border_sel = Border(left=garis_tipis, right=garis_tipis, top=garis_tipis, bottom=garis_tipis)

    def rapikan_kolom(ws, max_lebar=45):
        for col_idx, col in enumerate(ws.columns, 1):
            panjang = 0
            huruf = get_column_letter(col_idx)
            for cell in col:
                if cell.value is not None and not isinstance(cell, type(None)):
                    # Abaikan baris judul utama yang di-merge melebar ke kanan
                    if cell.row == 1:
                        continue
                    panjang = max(panjang, len(str(cell.value)))
            ws.column_dimensions[huruf].width = min(max(panjang + 4, 12), max_lebar)

    def tulis_tabel_df(ws, start_row, df, tandai_kritis=False):
        for c_idx, col_name in enumerate(df.columns, 1):
            cell = ws.cell(row=start_row, column=c_idx, value=str(col_name))
            cell.font = font_header
            cell.fill = fill_header
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = border_sel

        for r_idx, (_, row) in enumerate(df.iterrows(), start_row + 1):
            is_kritis = tandai_kritis and str(row.get("Kritis", "")).strip().lower() == "ya"
            for c_idx, val in enumerate(row.tolist(), 1):
                if isinstance(val, float):
                    val = round(val, 4)
                cell = ws.cell(row=r_idx, column=c_idx, value=val)
                cell.border = border_sel
                cell.alignment = Alignment(vertical="center", wrap_text=True)
                if is_kritis:
                    cell.font = font_kritis
                    cell.fill = fill_kritis
                else:
                    cell.font = font_normal
                    if r_idx % 2 == 0:
                        cell.fill = fill_zebra
        return start_row + len(df)

    # ==========================================================
    # SHEET 1: RINGKASAN & KESIMPULAN
    # ==========================================================
    ws1 = wb.active
    ws1.title = "1_Ringkasan_Laporan"

    ws1.merge_cells("A1:D1")
    ws1["A1"] = "LAPORAN HASIL ANALISIS MANAJEMEN PROYEK (CPM & PERT)"
    ws1["A1"].font = font_judul
    ws1["A1"].fill = fill_banner
    ws1["A1"].alignment = Alignment(horizontal="left", vertical="center")
    ws1.row_dimensions[1].height = 28

    # Informasi Proyek
    ws1.merge_cells("A3:D3")
    ws1["A3"] = "1. INFORMASI PROYEK"
    ws1["A3"].font = font_subjudul
    ws1["A3"].fill = fill_sub

    info_rows = [
        ("Nama Proyek", tampilkan_nilai(project.get("name"))),
        ("ID Proyek", tampilkan_nilai(project.get("project_id"))),
        ("Deskripsi", tampilkan_nilai(project.get("description"), "-")),
        ("Tanggal Mulai", tampilkan_nilai(project.get("start_date"))),
        ("Target Selesai", tampilkan_nilai(project.get("target_date"))),
        ("Satuan Waktu", tampilkan_nilai(project.get("unit"))),
    ]
    row_ptr = 4
    for label, val in info_rows:
        ws1.cell(row=row_ptr, column=1, value=label).font = font_bold
        ws1.merge_cells(start_row=row_ptr, start_column=2, end_row=row_ptr, end_column=4)
        ws1.cell(row=row_ptr, column=2, value=val).font = font_normal
        for c in range(1, 5):
            ws1.cell(row=row_ptr, column=c).border = border_sel
        row_ptr += 1

    # Ringkasan Analisis
    row_ptr += 1
    ws1.merge_cells(start_row=row_ptr, start_column=1, end_row=row_ptr, end_column=4)
    ws1.cell(row=row_ptr, column=1, value="2. RINGKASAN ANALISIS CPM & PERT").font = font_subjudul
    ws1.cell(row=row_ptr, column=1).fill = fill_sub
    row_ptr += 1

    ringkasan_rows = [
        ("Jumlah Aktivitas", f"{len(activities)} aktivitas"),
        ("Durasi Total CPM", f"{analysis['cpm_total']:.2f} {satuan}"),
        ("Expected Duration PERT", f"{analysis['pert_total']:.2f} {satuan}"),
        ("Varians Proyek PERT", f"{analysis['pert_variance']:.4f}"),
        ("Standar Deviasi Proyek PERT", f"{analysis['pert_sd']:.4f} {satuan}"),
        ("Jumlah Jalur Kritis", f"{len(analysis['cpm_paths'])} jalur"),
    ]
    for label, val in ringkasan_rows:
        ws1.cell(row=row_ptr, column=1, value=label).font = font_bold
        ws1.merge_cells(start_row=row_ptr, start_column=2, end_row=row_ptr, end_column=4)
        ws1.cell(row=row_ptr, column=2, value=val).font = font_normal
        for c in range(1, 5):
            ws1.cell(row=row_ptr, column=c).border = border_sel
        row_ptr += 1

    # Jalur Kritis
    row_ptr += 1
    ws1.merge_cells(start_row=row_ptr, start_column=1, end_row=row_ptr, end_column=4)
    ws1.cell(row=row_ptr, column=1, value="3. JALUR KRITIS TERIDENTIFIKASI").font = font_subjudul
    ws1.cell(row=row_ptr, column=1).fill = fill_sub
    row_ptr += 1

    if analysis["cpm_paths"]:
        for i, p in enumerate(analysis["cpm_paths"], 1):
            ws1.cell(row=row_ptr, column=1, value=f"Jalur Kritis {i}").font = font_bold
            ws1.cell(row=row_ptr, column=2, value=str(p["Jalur"])).font = font_normal
            ws1.cell(row=row_ptr, column=3, value=f"{float(p['Durasi']):.2f} {satuan}").font = font_bold
            for c in range(1, 5):
                ws1.cell(row=row_ptr, column=c).border = border_sel
            row_ptr += 1
    else:
        ws1.cell(row=row_ptr, column=1, value="Tidak ditemukan jalur kritis.").font = font_normal
        row_ptr += 1

    # Probabilitas Penyelesaian Proyek
    row_ptr += 1
    ws1.merge_cells(start_row=row_ptr, start_column=1, end_row=row_ptr, end_column=4)
    ws1.cell(row=row_ptr, column=1, value="4. PROBABILITAS PENYELESAIAN PROYEK (PERT)").font = font_subjudul
    ws1.cell(row=row_ptr, column=1).fill = fill_sub
    row_ptr += 1

    prob_rows = [
        ("Target Waktu Penyelesaian", f"{report_target:.2f} {satuan}"),
        ("Nilai Z", f"{report_z:.3f}"),
        ("Probabilitas Selesai Tepat Waktu", f"{report_probability * 100:.2f}%"),
    ]
    for label, val in prob_rows:
        ws1.cell(row=row_ptr, column=1, value=label).font = font_bold
        ws1.merge_cells(start_row=row_ptr, start_column=2, end_row=row_ptr, end_column=4)
        ws1.cell(row=row_ptr, column=2, value=val).font = font_normal
        for c in range(1, 5):
            ws1.cell(row=row_ptr, column=c).border = border_sel
        row_ptr += 1

    # Kesimpulan dan Rekomendasi Awal
    row_ptr += 1
    ws1.merge_cells(start_row=row_ptr, start_column=1, end_row=row_ptr, end_column=4)
    ws1.cell(row=row_ptr, column=1, value="5. KESIMPULAN DAN REKOMENDASI AWAL").font = font_subjudul
    ws1.cell(row=row_ptr, column=1).fill = fill_sub
    row_ptr += 1

    main_path = analysis["cpm_paths"][0]["Jalur"] if analysis["cpm_paths"] else "-"
    teks_kesimpulan = (
        f"Berdasarkan CPM, durasi proyek diperkirakan {analysis['cpm_total']:.2f} {satuan}. "
        f"Jalur kritis yang teridentifikasi antara lain {main_path}. "
        "Aktivitas pada jalur kritis perlu dipantau karena keterlambatan dapat memengaruhi waktu penyelesaian proyek."
    )
    teks_rekomendasi = (
        "1. Prioritaskan pemantauan aktivitas kritis.\n"
        "2. Pastikan ketersediaan tenaga kerja dan sarana sebelum aktivitas dimulai.\n"
        "3. Perbarui durasi berdasarkan hasil pengamatan aktual.\n"
        "Catatan: Kesimpulan ini perlu disesuaikan dengan hasil validasi manual dan kondisi lapangan."
    )

    for label, teks in [("Kesimpulan", teks_kesimpulan), ("Rekomendasi", teks_rekomendasi)]:
        ws1.cell(row=row_ptr, column=1, value=label).font = font_bold
        ws1.merge_cells(start_row=row_ptr, start_column=2, end_row=row_ptr, end_column=4)
        c_teks = ws1.cell(row=row_ptr, column=2, value=teks)
        c_teks.font = font_normal
        c_teks.alignment = Alignment(vertical="top", wrap_text=True)
        ws1.row_dimensions[row_ptr].height = 48 if label == "Kesimpulan" else 68
        for c in range(1, 5):
            ws1.cell(row=row_ptr, column=c).border = border_sel
        row_ptr += 1

    rapikan_kolom(ws1, max_lebar=65)
    ws1.column_dimensions["A"].width = 30
    ws1.column_dimensions["B"].width = 45

    # ==========================================================
    # SHEET 2: DATA AKTIVITAS INPUT
    # ==========================================================
    ws2 = wb.create_sheet("2_Data_Aktivitas")
    ws2["A1"] = "DATA AKTIVITAS PROYEK"
    ws2["A1"].font = font_subjudul
    tulis_tabel_df(ws2, 3, activities.sort_values("Kode").reset_index(drop=True))
    rapikan_kolom(ws2)

    # ==========================================================
    # SHEET 3: HASIL CPM DAN PERT
    # ==========================================================
    ws3 = wb.create_sheet("3_Hasil_CPM_PERT")
    ws3["A1"] = "HASIL PERHITUNGAN CPM DAN PERT (Baris merah muda = Jalur Kritis)"
    ws3["A1"].font = font_subjudul
    hasil_cpm_df = analysis["cpm"].sort_values("Kode").reset_index(drop=True)
    tulis_tabel_df(ws3, 3, hasil_cpm_df, tandai_kritis=True)
    rapikan_kolom(ws3)

    # ==========================================================
    # SHEET 4: GANTT CHART
    # ==========================================================
    ws4 = wb.create_sheet("4_Gantt_Chart")
    ws4["A1"] = "VISUALISASI GANTT CHART PROYEK"
    ws4["A1"].font = font_subjudul
    if fig_gantt is not None:
        try:
            img_bytes = fig_gantt.to_image(format="png", width=1100, height=max(520, len(activities) * 42), scale=2)
            img_stream = io.BytesIO(img_bytes)
            xl_img = XLImage(img_stream)
            ws4.add_image(xl_img, "A3")
        except Exception:
            ws4["A3"] = "Gambar Gantt Chart memerlukan paket 'kaleido'. Tabel jadwal tersedia di bawah ini:"
            tulis_tabel_df(ws4, 5, hasil_cpm_df[["Kode", "Aktivitas", "Durasi", "ES", "EF", "Kritis"]], tandai_kritis=True)
            rapikan_kolom(ws4)

    # ==========================================================
    # SHEET 5: HASIL SIMULASI TERAKHIR & ALASAN PERUBAHAN
    # ==========================================================
    ws5 = wb.create_sheet("5_Hasil_Simulasi")
    ws5["A1"] = "HASIL SIMULASI PENUNDAAN AKTIVITAS TERAKHIR"
    ws5["A1"].font = font_subjudul

    if sim:
        selisih_sim = round(sim["analysis"]["cpm_total"] - analysis["cpm_total"], 6)
        kritis_awal = int((analysis["cpm"]["Kritis"] == "Ya").sum())
        kritis_sim = int((sim["analysis"]["cpm"]["Kritis"] == "Ya").sum())

        nama_akt = sim.get("nama_aktivitas", "")
        label_akt = f"{sim['code']} — {nama_akt}" if nama_akt else str(sim["code"])

        if sim.get("jenis") == "tunda":
            tunda = sim["mulai_baru"] - sim["mulai_lama"]
            detail_perubahan = (
                f"Waktu mulai ke-{sim['mulai_lama']:g} → ke-{sim['mulai_baru']:g} {satuan} "
                f"(ditunda {tunda:g} {satuan}, slack awal {sim.get('slack_awal', 0):g} {satuan})"
            )
        else:
            detail_perubahan = f"Durasi {sim['old']:g} → {sim['new']:g} {satuan}"

        alasan_teks = sim.get("alasan_perubahan") or (
            f"Durasi total proyek berubah sebesar {selisih_sim:+.2f} {satuan} "
            f"(dari {analysis['cpm_total']:.2f} menjadi {sim['analysis']['cpm_total']:.2f} {satuan})."
        )

        ringkasan_sim = [
            ("Skenario Dipilih", sim["scenario"]),
            ("Aktivitas Diuji", label_akt),
            ("Perubahan Parameter", detail_perubahan),
            ("Durasi Proyek Awal", f"{analysis['cpm_total']:.2f} {satuan}"),
            ("Durasi Proyek Simulasi", f"{sim['analysis']['cpm_total']:.2f} {satuan}"),
            ("Perubahan Durasi Proyek", f"{selisih_sim:+.2f} {satuan}"),
            ("Jumlah Aktivitas Kritis (Awal → Simulasi)", f"{kritis_awal} → {kritis_sim}"),
            ("Alasan Perubahan Nilai & Dampak Jadwal", alasan_teks),
        ]

        r_sim = 3
        for label, val in ringkasan_sim:
            ws5.cell(row=r_sim, column=1, value=label).font = font_bold
            ws5.merge_cells(start_row=r_sim, start_column=2, end_row=r_sim, end_column=6)
            c_val = ws5.cell(row=r_sim, column=2, value=val)
            c_val.font = font_bold if label == "Alasan Perubahan Nilai & Dampak Jadwal" else font_normal
            c_val.alignment = Alignment(vertical="top", wrap_text=True)
            if label == "Alasan Perubahan Nilai & Dampak Jadwal":
                c_val.fill = fill_info
                ws5.row_dimensions[r_sim].height = 65
            for c in range(1, 7):
                ws5.cell(row=r_sim, column=c).border = border_sel
            r_sim += 1

        r_sim += 1
        ws5.cell(row=r_sim, column=1, value="TABEL PERBANDINGAN JADWAL AWAL VS SIMULASI").font = font_subjudul
        tulis_tabel_df(ws5, r_sim + 1, sim["comparison"].sort_values("Kode").reset_index(drop=True))
    else:
        ws5["A3"] = "Belum ada simulasi yang dijalankan pada sesi ini."
        ws5["A3"].font = font_normal

    rapikan_kolom(ws5, max_lebar=50)
    ws5.column_dimensions["A"].width = 36

    # ==========================================================
    # SHEET 6: RIWAYAT SIMULASI (JIKA LEBIH DARI SATU)
    # ==========================================================
    if sim_history:
        ws6 = wb.create_sheet("6_Riwayat_Simulasi")
        ws6["A1"] = "RIWAYAT SELURUH SIMULASI YANG PERNAH DIJALANKAN"
        ws6["A1"].font = font_subjudul
        gabungan_riwayat = pd.concat(sim_history, ignore_index=True)
        tulis_tabel_df(ws6, 3, gabungan_riwayat)
        rapikan_kolom(ws6, max_lebar=50)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output.getvalue()


# ==========================================
# HALAMAN
# ==========================================
st.markdown(CSS, unsafe_allow_html=True)

st.markdown(
    '<div class="lp-banner">'
    '<div class="lp-banner-icon">📋</div>'
    '<div><div class="lp-banner-title">Tahap 9 — Laporan Hasil Proyek</div>'
    '<div class="lp-banner-sub">Ringkasan hasil analisis CPM dan PERT</div></div>'
    "</div>",
    unsafe_allow_html=True,
)

if analysis:
    satuan = str(project.get("unit") or "Hari").lower()

    # ---------- INFORMASI PROYEK ----------
    target_tampil = tampilkan_nilai(
        project.get("target_date"),
        kosong="Belum ditentukan"
    )

    st.markdown(
        judul_bagian("🌱", "Informasi Proyek"),
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="lp-panel">'
        f'<div class="lp-info-title">'
        f'{esc(tampilkan_nilai(project.get("name")))} '
        f'({esc(tampilkan_nilai(project.get("project_id")))})'
        '</div>'
        f'<div class="lp-info-desc">'
        f'{esc(tampilkan_nilai(project.get("description"), "-"))}'
        '</div>'
        '<div class="lp-divider"></div>'
        '<div class="lp-info-row">'

        '<div class="lp-info-item">'
        '<div class="lp-info-ico">📅</div>'
        '<div><div class="lp-info-lbl">Tanggal mulai</div>'
        f'<div class="lp-info-val">'
        f'{esc(tampilkan_nilai(project.get("start_date")))}'
        '</div></div></div>'

        '<div class="lp-info-item">'
        '<div class="lp-info-ico">🎯</div>'
        '<div><div class="lp-info-lbl">Target selesai</div>'
        f'<div class="lp-info-val">{esc(target_tampil)}</div>'
        '</div></div>'

        '<div class="lp-info-item">'
        '<div class="lp-info-ico">🗓️</div>'
        '<div><div class="lp-info-lbl">Satuan waktu</div>'
        f'<div class="lp-info-val">'
        f'{esc(tampilkan_nilai(project.get("unit"), "Hari"))}'
        '</div></div></div>'

        '</div></div>',
        unsafe_allow_html=True,
    )

    

    # ---------- RINGKASAN ANALISIS ----------
    st.markdown(judul_bagian("📊", "Ringkasan Analisis"), unsafe_allow_html=True)
    baris_1 = (
        kartu("📝", "Jumlah Aktivitas", len(activities), "", "hijau")
        + kartu("⏱️", "Durasi CPM", f"{analysis['cpm_total']:.2f}", satuan, "mint")
        + kartu("⌛", "Expected Duration PERT", f"{analysis['pert_total']:.2f}", satuan, "sage")
    )
    baris_2 = (
        kartu("📈", "Varians Proyek PERT", f"{analysis['pert_variance']:.4f}", "", "kuning")
        + kartu("Σ", "Standar Deviasi Proyek", f"{analysis['pert_sd']:.4f}", satuan, "biru")
        + kartu("🔗", "Jumlah Jalur Kritis", len(analysis["cpm_paths"]), "", "hijau")
    )
    st.markdown(
        f'<div class="lp-panel"><div class="lp-grid">{baris_1}</div>'
        f'<div class="lp-grid">{baris_2}</div>',
        unsafe_allow_html=True,
    )
    if analysis["cpm_paths"]:
        st.markdown(
            jalur_html(analysis["cpm_paths"], satuan) + "</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown("</div>", unsafe_allow_html=True)
        st.warning("Tidak ditemukan jalur kritis. Periksa kembali data jaringan dan durasi.")

    # ---------- HASIL CPM DAN PERT ----------
    st.markdown(judul_bagian("🧮", "Hasil CPM dan PERT"), unsafe_allow_html=True)
    hasil_table = analysis["cpm"].sort_values("Kode").reset_index(drop=True)
    st.markdown(
        '<div class="lp-panel">' + tabel_html(hasil_table) + "</div>",
        unsafe_allow_html=True,
    )
    st.caption("Baris berwarna merah muda adalah aktivitas pada jalur kritis.")

    # ---------- GANTT CHART ----------
    st.markdown(judul_bagian("📅", "Gantt Chart"), unsafe_allow_html=True)
    fig_gantt = buat_gantt_laporan(analysis["cpm"], satuan)
    st.plotly_chart(fig_gantt, use_container_width=True, theme=None)

    # ---------- PROBABILITAS ----------
    st.markdown(judul_bagian("🎲", "Probabilitas Penyelesaian Proyek"), unsafe_allow_html=True)
    report_target = st.number_input(
        "Target waktu untuk ringkasan probabilitas laporan",
        min_value=0.1,
        value=max(0.1, float(analysis["pert_total"] + 2 * analysis["pert_sd"])),
        step=1.0,
        key="report_target"
    )
    report_z, report_probability = normal_probability(
        report_target, analysis["pert_total"], analysis["pert_sd"]
    )
    kartu_prob = (
        kartu("🎯", "Target Waktu", f"{report_target:.2f}", satuan, "hijau")
        + kartu("Z", "Nilai Z", f"{report_z:.3f}", "", "biru")
        + kartu("%", "Probabilitas", f"{report_probability*100:.2f}%", "", "mint")
    )
    st.markdown(f'<div class="lp-grid">{kartu_prob}</div>', unsafe_allow_html=True)

    # ---------- KESIMPULAN DAN REKOMENDASI ----------
    st.markdown(judul_bagian("💡", "Kesimpulan dan Rekomendasi Awal"), unsafe_allow_html=True)
    if analysis["cpm_paths"]:
        main_path = analysis["cpm_paths"][0]["Jalur"]
        st.markdown(
            '<div class="lp-box lp-box-info"><b>Kesimpulan:</b> Berdasarkan CPM, durasi proyek '
            f'diperkirakan <b>{analysis["cpm_total"]:.2f} {esc(satuan)}</b>. Jalur kritis yang '
            f'teridentifikasi antara lain <b>{esc(main_path)}</b>. Aktivitas pada jalur kritis '
            "perlu dipantau karena keterlambatan dapat memengaruhi waktu penyelesaian proyek.</div>",
            unsafe_allow_html=True,
        )
    st.markdown(
        '<div class="lp-box lp-box-ok"><b>Rekomendasi:</b><ol>'
        "<li>Prioritaskan pemantauan aktivitas kritis.</li>"
        "<li>Pastikan ketersediaan tenaga kerja dan sarana sebelum aktivitas dimulai.</li>"
        "<li>Perbarui durasi berdasarkan hasil pengamatan aktual.</li></ol>"
        "Kesimpulan ini perlu disesuaikan dengan hasil validasi manual dan kondisi lapangan.</div>",
        unsafe_allow_html=True,
    )

    # ---------- HASIL SIMULASI ----------
    sim_records = st.session_state.simulation_history or None
    sim = st.session_state.simulation
    if sim:
        st.markdown(judul_bagian("🧪", "Hasil Simulasi Terakhir"), unsafe_allow_html=True)

        selisih_sim = round(sim["analysis"]["cpm_total"] - analysis["cpm_total"], 6)
        kritis_awal = int((analysis["cpm"]["Kritis"] == "Ya").sum())
        kritis_sim = int((sim["analysis"]["cpm"]["Kritis"] == "Ya").sum())

        kartu_sim = (
            kartu("⏱️", "Durasi Awal", f"{analysis['cpm_total']:.2f}", satuan, "hijau")
            + kartu("🧪", "Durasi Simulasi", f"{sim['analysis']['cpm_total']:.2f}", satuan, "mint")
            + kartu("📈", "Perubahan Durasi", f"{selisih_sim:+.2f}", satuan, "kuning")
            + kartu("🔴", "Aktivitas Kritis (Awal → Simulasi)", f"{kritis_awal} → {kritis_sim}", "", "biru")
        )

        nama_akt = sim.get("nama_aktivitas", "")
        label_akt = f"{sim['code']} — {nama_akt}" if nama_akt else str(sim["code"])
        if sim.get("jenis") == "tunda":
            tunda = sim["mulai_baru"] - sim["mulai_lama"]
            detail_skenario = (
                f"<b>Skenario Terpilih:</b> {esc(sim['scenario'])}<br>"
                f"<b>Aktivitas Ditunda:</b> {esc(label_akt)} &nbsp;|&nbsp; "
                f"<b>Waktu Mulai:</b> ke-{sim['mulai_lama']:g} → ke-{sim['mulai_baru']:g} {esc(satuan)} "
                f"(ditunda {tunda:g} {esc(satuan)}, slack awal {sim.get('slack_awal', 0):g} {esc(satuan)})"
            )
        else:
            detail_skenario = (
                f"<b>Skenario Terpilih:</b> {esc(sim['scenario'])}<br>"
                f"<b>Aktivitas Diubah:</b> {esc(label_akt)} &nbsp;|&nbsp; "
                f"<b>Durasi:</b> {sim['old']:g} → {sim['new']:g} {esc(satuan)}"
            )

        alasan_teks = sim.get("alasan_perubahan")
        if not alasan_teks:
            if selisih_sim <= 1e-9:
                alasan_teks = (
                    f"Durasi total proyek tetap {sim['analysis']['cpm_total']:.2f} {satuan} karena perubahan "
                    f"pada aktivitas {sim['code']} masih berada dalam batas waktu longgar (slack), sehingga tidak "
                    f"menggeser penyelesaian jalur kritis."
                )
            else:
                alasan_teks = (
                    f"Durasi total proyek berubah sebesar {selisih_sim:+.2f} {satuan} (dari {analysis['cpm_total']:.2f} "
                    f"menjadi {sim['analysis']['cpm_total']:.2f} {satuan}) karena penundaan pada aktivitas {sim['code']} "
                    f"melebihi batas slack yang tersedia sehingga menggeser jadwal aktivitas penerus pada jalur kritis."
                )

        st.markdown(
            f'<div class="lp-panel">'
            f'<div class="lp-grid">{kartu_sim}</div>'
            f'<div class="lp-box lp-box-info" style="margin-bottom:10px;">{detail_skenario}</div>'
            f'<div class="lp-box lp-box-ok" style="margin-bottom:14px;">'
            f'<b>Alasan Perubahan Nilai & Dampak Jadwal:</b><br>{esc(alasan_teks)}'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        st.dataframe(
            sim["comparison"],
            use_container_width=True,
            hide_index=True
        )

    # ---------- UNDUH LAPORAN ----------
    st.markdown(judul_bagian("⬇️", "Unduh Laporan"), unsafe_allow_html=True)
    excel_bytes = buat_excel_laporan_lengkap(
        project=project,
        activities=activities,
        analysis=analysis,
        report_target=report_target,
        report_z=report_z,
        report_probability=report_probability,
        sim=st.session_state.simulation,
        sim_history=st.session_state.simulation_history,
        fig_gantt=fig_gantt,
    )

    kolom_unduh = st.columns(2)
    with kolom_unduh[0]:
        st.download_button(
            "Unduh laporan lengkap Excel",
            excel_bytes,
            "laporan_proyek_kacang_panjang.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    with kolom_unduh[1]:
        st.download_button(
            "Unduh hasil analisis CSV",
            analysis["cpm"].to_csv(index=False).encode("utf-8"),
            "hasil_analisis_cpm_pert.csv",
            "text/csv",
            use_container_width=True
        )

    st.caption(
        "Laporan mengambil data dari hasil perhitungan aplikasi. Untuk kesimpulan dan "
        "rekomendasi akademik, tambahkan interpretasi hasil dan hasil validasi manual "
        "pada dokumen laporan UAS."
    )
else:
    st.warning("Perbaiki data aktivitas terlebih dahulu.")