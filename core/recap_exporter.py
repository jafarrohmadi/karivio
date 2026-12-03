#!/usr/bin/env python3
"""
core/recap_exporter.py
Menghasilkan laporan Excel (.xlsx) rekapitulasi lamaran kerja yang elegan dan profesional.
"""

import os
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def spreadsheet_safe(value):
    """Neutralise spreadsheet formulas (CSV/formula injection): job titles and HR text come from
    outside, and a cell starting with = + - @ would run as a formula when the file is opened."""
    if isinstance(value, str) and value != "-" and value[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + value
    return value


def generate_excel_recap(applications: list, candidate_name: str = "Alex Morgan", output_path: str = None) -> str:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Rekap Lamaran Kerja"
    ws.views.sheetView[0].showGridLines = True

    # Palette
    NAVY = "1C3F94"
    WHITE = "FFFFFF"
    LIGHT_GRAY = "F8FAFC"
    BORDER_COLOR = "E2E8F0"

    title_font = Font(name="Calibri", size=15, bold=True, color="1E293B")
    sub_font = Font(name="Calibri", size=10, italic=True, color="64748B")
    header_font = Font(name="Calibri", size=11, bold=True, color=WHITE)
    data_font = Font(name="Calibri", size=10, color="0F172A")
    bold_data_font = Font(name="Calibri", size=10, bold=True, color="0F172A")

    header_fill = PatternFill(start_color=NAVY, end_color=NAVY, fill_type="solid")
    alt_fill = PatternFill(start_color=LIGHT_GRAY, end_color=LIGHT_GRAY, fill_type="solid")
    white_fill = PatternFill(start_color=WHITE, end_color=WHITE, fill_type="solid")

    thin_border = Border(
        left=Side(style='thin', color=BORDER_COLOR),
        right=Side(style='thin', color=BORDER_COLOR),
        top=Side(style='thin', color=BORDER_COLOR),
        bottom=Side(style='thin', color=BORDER_COLOR)
    )

    # 1. Judul & Header Info
    ws.merge_cells("A1:H1")
    ws["A1"] = "REKAPITULASI PELACAKAN LAMARAN KERJA (KARIVIO)"
    ws["A1"].font = title_font
    ws["A1"].alignment = Alignment(vertical="center")

    export_date = datetime.now().strftime("%d %B %Y %H:%M WIB")
    ws.merge_cells("A2:H2")
    ws["A2"] = f"Kandidat: {candidate_name}  |  Total Lamaran: {len(applications)}  |  Diunduh pada: {export_date}"
    ws["A2"].font = sub_font
    ws["A2"].alignment = Alignment(vertical="center")

    ws.row_dimensions[1].height = 28
    ws.row_dimensions[2].height = 18
    ws.row_dimensions[3].height = 10 # Spacing

    # 2. Table Headers
    headers = [
        "No",
        "Posisi Lowongan",
        "Nama Perusahaan",
        "Platform",
        "Wilayah / Lokasi",
        "Status Lamaran",
        "Tanggal Melamar",
        "Catatan Tambahan"
    ]

    header_row = 4
    ws.row_dimensions[header_row].height = 24

    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=header_row, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = thin_border

    # 3. Data Rows
    current_row = 5
    for idx, job in enumerate(applications, start=1):
        ws.row_dimensions[current_row].height = 20
        fill = alt_fill if idx % 2 == 0 else white_fill

        raw_date = job.get("applied_at", "")
        formatted_date = str(raw_date)[:10] if raw_date else "-"

        row_values = [
            idx,
            job.get("title", "-"),
            job.get("company", "Perusahaan Anonim"),
            job.get("platform", "Jobstreet"),
            job.get("location", "Jakarta"),
            job.get("status", "APPLIED"),
            formatted_date,
            job.get("notes", "") or "-"
        ]

        for col_idx, val in enumerate(row_values, start=1):
            cell = ws.cell(row=current_row, column=col_idx, value=spreadsheet_safe(val))
            cell.font = bold_data_font if col_idx in [1, 2] else data_font
            cell.fill = fill
            cell.border = thin_border

            # Alignment logic
            if col_idx in [1, 4, 5, 6, 7]:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")

        current_row += 1

    # 4. Auto-fit column widths
    min_widths = [6, 32, 28, 14, 20, 16, 16, 26]
    for col_idx, min_w in enumerate(min_widths, start=1):
        col_letter = get_column_letter(col_idx)
        max_len = min_w
        for row in range(4, current_row):
            val = str(ws.cell(row=row, column=col_idx).value or "")
            if len(val) > max_len:
                max_len = min(len(val) + 3, 50)
        ws.column_dimensions[col_letter].width = max_len

    if output_path is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        output_dir = os.path.join(base_dir, "generated_forms")
        os.makedirs(output_dir, exist_ok=True)
        filename = f"Rekap_Lamaran_{candidate_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.xlsx"
        output_path = os.path.join(output_dir, filename)

    wb.save(output_path)
    return output_path
