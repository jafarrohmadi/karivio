"""
services/biodata_template.py
Builds the sample HR biodata Excel template on first use.
"""
import os


def ensure_sample_biodata_template(base_dir: str) -> str:
    """Pastikan template contoh Formulir Biodata HRD tersedia permanen di static/templates/."""
    tpl_dir = os.path.join(base_dir, "static", "templates")
    os.makedirs(tpl_dir, exist_ok=True)
    tpl_path = os.path.join(tpl_dir, "Formulir_Biodata_Pelamar_Karivio.xlsx")
    if os.path.exists(tpl_path):
        return tpl_path

    import openpyxl
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Formulir Biodata"
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 4
    ws.column_dimensions["C"].width = 48

    header_fill = PatternFill(start_color="5B4DFB", end_color="5B4DFB", fill_type="solid")
    section_fill = PatternFill(start_color="EEF2FF", end_color="EEF2FF", fill_type="solid")
    thin = Side(style="thin", color="CBD5E1")
    cell_border = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws.merge_cells("A1:C1")
    ws["A1"] = "FORMULIR BIODATA PELAMAR KERJA (STANDAR HRD)"
    ws["A1"].font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
    ws["A1"].fill = header_fill
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28

    rows = [
        ("SECTION", "I. DATA PRIBADI / PERSONAL INFORMATION"),
        ("Nama Lengkap", ""),
        ("Posisi yang Dilamar", ""),
        ("Alamat Email", ""),
        ("No. HP / WhatsApp", ""),
        ("Tempat, Tanggal Lahir", ""),
        ("Jenis Kelamin", ""),
        ("Status Pernikahan", ""),
        ("Agama", ""),
        ("Kewarganegaraan", ""),
        ("Alamat Domisili Saat Ini", ""),
        ("Kota / Kabupaten", ""),
        ("Nomor KTP / NIK", ""),
        ("LinkedIn / Portofolio", ""),
        ("SECTION", "II. PENDIDIKAN & EKSPEKTASI KERJA"),
        ("Pendidikan Terakhir", ""),
        ("Universitas / Institusi", ""),
        ("Jurusan / Program Studi", ""),
        ("IPK / Nilai Akhir", ""),
        ("Tahun Lulus", ""),
        ("Pengalaman Kerja (Tahun)", ""),
        ("Gaji yang Diharapkan", ""),
        ("Ketersediaan Bergabung (Notice Period)", ""),
        ("SECTION", "III. KEMAMPUAN & RINGKASAN PROFIL"),
        ("Keahlian Utama / Skills", ""),
        ("Bahasa yang Dikuasai", ""),
        ("Ringkasan Profil Singkat", ""),
    ]

    r = 3
    for label, val in rows:
        if label == "SECTION":
            ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
            c = ws.cell(r, 1, val)
            c.font = Font(name="Calibri", size=11, bold=True, color="1E1B4B")
            c.fill = section_fill
            ws.row_dimensions[r].height = 22
        else:
            c1 = ws.cell(r, 1, label)
            c2 = ws.cell(r, 2, ":")
            c3 = ws.cell(r, 3, val)
            c1.font = Font(name="Calibri", size=10, bold=True)
            c2.alignment = Alignment(horizontal="center")
            for c in (c1, c2, c3):
                c.border = cell_border
            ws.row_dimensions[r].height = 20
        r += 1

    wb.save(tpl_path)
    return tpl_path
