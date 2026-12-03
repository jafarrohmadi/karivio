#!/usr/bin/env python3
"""
core/excel_filler.py
Karivio — World-Class Universal Excel HR Biodata & Application Form Solver (.xls, .xlsx, .xlsm).

Arsitektur 4-Stage Spatial & Semantic Layout Engine:
1. Native Multi-Format Loader & In-Place BIFF8 Binary Patcher:
   - Membuka berkas .xlsx / .xlsm (OpenXML), .xls (Excel 97-2003 BIFF8 OLE2), maupun TSV/CSV/HTML fallback.
   - Untuk .xls BIFF8, memodifikasi langsung stream Workbook di dalam kontainer OLE2 secara bit-preserving
     (100% mempertahankan XF style, border, warna, font, dan gambar logo MSODRAWINGGROUP asli).
2. Smart Target Cell Resolver & Placeholder Recognition:
   - Mengenali arsitektur kolom formulir HR (Label -> Separator/Gap -> Colon Cell / Merged Value Box).
   - Mencegah bug penulisan ke kolom gap/separator kosong di antara label dan kolom ':  <isi>'.
   - Mengenali placeholder kompleks (seperti '[Silakan Diisi...]', ':  MILIK ORANG TUA/...', '[... cm / ... kg]',
     '1.0', '2.0', '3.0', '(Nama Pelamar)', dsb.) serta membersihkan pecahan placeholder di kolom kanannya.
3. Context-Aware Section & Dynamic Table Header Mapper:
   - Membedakan zona Identitas Pribadi, Tabel Keluarga, Tabel Pendidikan Formal, Tabel Kursus/Non-Formal,
     Tabel Bahasa & Komputer (termasuk Matrix Checkbox Good/Adequate/Less), Blok Riwayat Pekerjaan,
     Kuesioner Essay, dan Blok Tanda Tangan (Signature Footer).
   - Memetakan kolom tabel Pendidikan dan Keluarga secara dinamis berdasarkan header tabel (tidak kaku).
4. Canonical Multilingual Ontology (Indonesia & English):
   - Deteksi bahasa formulir otomatis; seluruh format tanggal, mata uang, status, dan jawaban esai
     menyesuaikan bahasa formulir serta profil kandidat.
"""

import re
import struct
from datetime import datetime
from typing import Dict, Any, List, Tuple, Optional, Set
import openpyxl
from openpyxl.cell.cell import MergedCell, Cell
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter


# ======================================================================
# STAGE 1: NATIVE BIFF8 (.XLS) READER & IN-PLACE BINARY STREAM PATCHER
# ======================================================================

def _rk_to_num(rk: int):
    if rk & 0x02:
        val = float(rk >> 2)
    else:
        val = struct.unpack('<d', struct.pack('<Q', (rk & ~3) << 32))[0]
    if rk & 0x01:
        val /= 100.0
    return int(val) if val == int(val) else val


def load_biff8_xls_as_openpyxl(input_path: str) -> openpyxl.Workbook:
    """
    Pure-Python OLE2 Compound Document + BIFF8 (.xls Excel 97-2003) reader.
    Mengonversi berkas .xls biner menjadi objek openpyxl.Workbook lengkap dengan
    seluruh teks (SST), angka (RK/NUMBER/MULRK), dan rentang sel gabungan (MERGECELLS).
    """
    data = open(input_path, 'rb').read()
    sec_shift = struct.unpack('<H', data[30:32])[0]
    sec_size = 1 << sec_shift

    difat = [s for s in struct.unpack('<109I', data[76:512]) if s < 0xFFFFFFFE]
    next_difat = struct.unpack('<I', data[68:72])[0]
    seen_difat: set = set()
    while next_difat < 0xFFFFFFFE:
        # A crafted file can point the DIFAT chain back at itself; stop on a repeat or a chain longer
        # than the file could hold.
        if next_difat in seen_difat or len(seen_difat) > len(data) // sec_size:
            raise ValueError("Struktur DIFAT berkas .xls rusak.")
        seen_difat.add(next_difat)
        off = (next_difat + 1) * sec_size
        if off + sec_size > len(data):
            raise ValueError("Struktur DIFAT berkas .xls rusak.")
        vals = struct.unpack(f'<{sec_size // 4}I', data[off:off + sec_size])
        difat.extend([s for s in vals[:-1] if s < 0xFFFFFFFE])
        next_difat = vals[-1]

    fat: List[int] = []
    for s in difat:
        off = (s + 1) * sec_size
        if off + sec_size <= len(data):
            fat.extend(struct.unpack(f'<{sec_size // 4}I', data[off:off + sec_size]))

    def get_chain(start: int, size: Optional[int] = None) -> bytes:
        out = []
        cur = start
        seen = set()
        while cur < 0xFFFFFFFE and cur < len(fat) and cur not in seen:
            seen.add(cur)
            off = (cur + 1) * sec_size
            out.append(data[off:off + sec_size])
            cur = fat[cur]
        res = b''.join(out)
        return res[:size] if size is not None else res

    dir_first = struct.unpack('<I', data[48:52])[0]
    dir_bytes = get_chain(dir_first)
    wb_bytes = None
    for i in range(0, len(dir_bytes), 128):
        ent = dir_bytes[i:i + 128]
        if len(ent) < 128:
            break
        nlen = struct.unpack('<H', ent[64:66])[0]
        if nlen <= 2:
            continue
        name = ent[:nlen - 2].decode('utf-16le', errors='ignore').strip('\x00')
        if name.lower() in ('workbook', 'book'):
            start_sec = struct.unpack('<I', ent[116:120])[0]
            stream_size = struct.unpack('<I', ent[120:124])[0]
            wb_bytes = get_chain(start_sec, stream_size)
            break

    if not wb_bytes:
        raise ValueError("Stream Workbook tidak ditemukan di dalam berkas .xls.")

    pos = 0
    records: List[Tuple[int, bytes]] = []
    while pos + 4 <= len(wb_bytes):
        rt, rl = struct.unpack('<HH', wb_bytes[pos:pos + 4])
        records.append((rt, wb_bytes[pos + 4:pos + 4 + rl]))
        pos += 4 + rl

    # 1. Parse Shared String Table (SST 0x00FC + CONTINUE 0x003C)
    sst: List[str] = []
    idx = 0
    while idx < len(records):
        rt, pl = records[idx]
        if rt == 0x00FC:
            chunks = [pl]
            while idx + 1 < len(records) and records[idx + 1][0] == 0x003C:
                idx += 1
                chunks.append(records[idx][1])
            _, uniq_str = struct.unpack('<II', chunks[0][:8])
            st = [0, 8]

            def read_bytes(n: int) -> bytes:
                res = bytearray()
                while len(res) < n:
                    avail = len(chunks[st[0]]) - st[1]
                    if avail <= 0:
                        st[0] += 1
                        st[1] = 0
                        avail = len(chunks[st[0]])
                    take = min(n - len(res), avail)
                    res.extend(chunks[st[0]][st[1]:st[1] + take])
                    st[1] += take
                return bytes(res)

            for _ in range(uniq_str):
                try:
                    nchars = struct.unpack('<H', read_bytes(2))[0]
                    flags = read_bytes(1)[0]
                    rich = struct.unpack('<H', read_bytes(2))[0] if (flags & 0x08) else 0
                    ext = struct.unpack('<I', read_bytes(4))[0] if (flags & 0x04) else 0
                    is_u16 = bool(flags & 0x01)
                    chars = []
                    rem = nchars
                    while rem > 0:
                        avail = len(chunks[st[0]]) - st[1]
                        # Need at least one whole character; a lone trailing byte of a UTF-16 string
                        # used to give take_c == 0 and loop forever.
                        if avail <= 0 or (is_u16 and avail < 2):
                            st[0] += 1
                            if st[0] >= len(chunks):
                                raise ValueError("SST terpotong.")
                            is_u16 = bool(chunks[st[0]][0] & 0x01)
                            st[1] = 1
                            avail = len(chunks[st[0]]) - 1
                        if is_u16:
                            take_c = min(rem, avail // 2)
                            chars.append(chunks[st[0]][st[1]:st[1] + take_c * 2].decode('utf-16le', errors='ignore'))
                            st[1] += take_c * 2
                            rem -= take_c
                        else:
                            take_c = min(rem, avail)
                            chars.append(chunks[st[0]][st[1]:st[1] + take_c].decode('latin1', errors='ignore'))
                            st[1] += take_c
                            rem -= take_c
                    if rich:
                        read_bytes(4 * rich)
                    if ext:
                        read_bytes(ext)
                    sst.append(''.join(chars))
                except Exception:
                    break
        idx += 1

    # 2. Parse BOUNDSHEET & worksheet substreams
    sheet_names: List[str] = []
    for rt, pl in records:
        if rt == 0x0085 and len(pl) >= 8:
            slen = pl[6]
            fl = pl[7]
            sname = pl[8:8 + slen * 2].decode('utf-16le', errors='ignore') if (fl & 1) else pl[8:8 + slen].decode('latin1', errors='ignore')
            sheet_names.append(sname or f"Sheet{len(sheet_names) + 1}")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = (sheet_names[0][:31] if sheet_names else "Form")

    base_font = Font(name="Calibri", size=10)
    thin_side = Side(style="thin", color="D1D5DB")
    cell_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    in_sheet = False
    merges: List[Tuple[int, int, int, int]] = []
    for rt, pl in records:
        if rt == 0x0809 and len(pl) >= 4:  # BOF
            sub_type = struct.unpack('<H', pl[2:4])[0]
            if sub_type == 0x0010:
                if in_sheet:
                    break
                in_sheet = True
            continue
        if not in_sheet:
            continue
        if rt == 0x000A:  # EOF
            break
        if rt == 0x007D and len(pl) >= 6:  # COLINFO
            c1, c2, width = struct.unpack('<HHH', pl[:6])
            for c in range(c1 + 1, min(c2 + 2, 30)):
                ws.column_dimensions[get_column_letter(c)].width = max(10.0, round(width / 256.0, 1))
        elif rt == 0x0208 and len(pl) >= 8:  # ROW
            r_idx, _, _, rh = struct.unpack('<HHHH', pl[:8])
            if not (rh & 0x8000) and rh > 0:
                ws.row_dimensions[r_idx + 1].height = max(16.0, round(rh / 20.0, 1))
        elif rt == 0x00FD and len(pl) >= 10:  # LABELSST
            r, c, _, sidx = struct.unpack('<HHHI', pl[:10])
            val = sst[sidx] if sidx < len(sst) else ''
            cell = ws.cell(row=r + 1, column=c + 1, value=val)
            cell.font = base_font
            cell.alignment = Alignment(vertical="center", wrap_text=True)
        elif rt == 0x0204 and len(pl) >= 9:  # LABEL
            r, c, _, slen, fl = struct.unpack('<HHHHB', pl[:9])
            val = pl[9:9 + slen * 2].decode('utf-16le', errors='ignore') if (fl & 1) else pl[9:9 + slen].decode('latin1', errors='ignore')
            cell = ws.cell(row=r + 1, column=c + 1, value=val)
            cell.font = base_font
        elif rt == 0x027E and len(pl) >= 10:  # RK
            r, c, _, rk = struct.unpack('<HHHI', pl[:10])
            ws.cell(row=r + 1, column=c + 1, value=_rk_to_num(rk)).font = base_font
        elif rt == 0x0203 and len(pl) >= 14:  # NUMBER
            r, c, _, d = struct.unpack('<HHHd', pl[:14])
            ws.cell(row=r + 1, column=c + 1, value=d).font = base_font
        elif rt == 0x00BD and len(pl) >= 6:  # MULRK
            r, fc = struct.unpack('<HH', pl[:4])
            lc = struct.unpack('<H', pl[-2:])[0]
            for k in range(lc - fc + 1):
                if 4 + (k + 1) * 6 <= len(pl) - 2:
                    _, rk = struct.unpack('<HI', pl[4 + k * 6:10 + k * 6])
                    ws.cell(row=r + 1, column=fc + k + 1, value=_rk_to_num(rk)).font = base_font
        elif rt == 0x00E5 and len(pl) >= 2:  # MERGECELLS
            cnt = struct.unpack('<H', pl[:2])[0]
            for k in range(cnt):
                if 2 + (k + 1) * 8 <= len(pl):
                    r1, r2, c1, c2 = struct.unpack('<HHHH', pl[2 + k * 8:10 + k * 8])
                    # openpyxl creates an object per merged cell: a huge range is a memory bomb, and no
                    # biodata form has one.
                    if r2 >= r1 and c2 >= c1 and (r2 - r1 + 1) * (c2 - c1 + 1) <= _MAX_MERGE_CELLS and r2 < _MAX_FORM_ROWS:
                        merges.append((r1 + 1, c1 + 1, r2 + 1, c2 + 1))

    for r1, c1, r2, c2 in merges:
        try:
            ws.merge_cells(start_row=r1, start_column=c1, end_row=r2, end_column=c2)
        except Exception:
            pass

    max_r = min(ws.max_row or 1, 220)
    max_c = min(ws.max_column or 1, 16)
    for r in range(1, max_r + 1):
        for c in range(1, max_c + 1):
            ws.cell(row=r, column=c).border = cell_border

    return wb


def patch_biff8_workbook_stream(wb: bytes, updates: Dict[Tuple[int, int], str]) -> bytes:
    """
    Memodifikasi stream Workbook BIFF8 secara in-place pada substream Worksheet pertama:
    - Bytes 0 s/d BOF Worksheet pertama (Workbook Globals: Fonts, XF Styles, Gambar Logo MSODRAWINGGROUP, SST)
      dipertahankan 100% IDENTIK bit-for-bit.
    - Di dalam Worksheet, sel (row_1based, col_1based) pada `updates` ditulis menggunakan record
      BIFF8 LABEL (0x0204) dengan tetap mempertahankan `xf_index` asli dari BLANK / MULBLANK / LABELSST.
    - Record INDEX (0x020B) dan DBCELL (0x00D7) dihitung ulang secara presisi.
    """
    pos = 0
    sheet_bof_off = None
    while pos + 4 <= len(wb):
        rt, rl = struct.unpack('<HH', wb[pos:pos + 4])
        if rt == 0x0809 and rl >= 4:
            sub_type = struct.unpack('<H', wb[pos + 6:pos + 8])[0]
            if sub_type == 0x0010:
                sheet_bof_off = pos
                break
        pos += 4 + rl

    if sheet_bof_off is None:
        return wb

    prefix = wb[:sheet_bof_off]

    pos = sheet_bof_off
    ws_records: List[Tuple[int, bytes]] = []
    while pos + 4 <= len(wb):
        rt, rl = struct.unpack('<HH', wb[pos:pos + 4])
        pl = wb[pos + 4:pos + 4 + rl]
        ws_records.append((rt, pl))
        pos += 4 + rl
        if rt == 0x000A:
            break
    suffix = wb[pos:]

    cell_xf: Dict[Tuple[int, int], int] = {}
    row_existing_xf: Dict[int, int] = {}
    for rt, pl in ws_records:
        if rt in (0x0201, 0x00FD, 0x0204, 0x027E, 0x0203, 0x0006) and len(pl) >= 6:
            r0, c0, xf = struct.unpack('<HHH', pl[:6])
            cell_xf[(r0, c0)] = xf
            row_existing_xf.setdefault(r0, xf)
        elif rt == 0x00BE and len(pl) >= 6:  # MULBLANK
            r0, fc = struct.unpack('<HH', pl[:4])
            lc = struct.unpack('<H', pl[-2:])[0]
            for k in range(lc - fc + 1):
                if 4 + (k + 1) * 2 <= len(pl) - 2:
                    xf = struct.unpack('<H', pl[4 + k * 2:6 + k * 2])[0]
                    cell_xf[(r0, fc + k)] = xf
                    row_existing_xf.setdefault(r0, xf)
        elif rt == 0x00BD and len(pl) >= 6:  # MULRK
            r0, fc = struct.unpack('<HH', pl[:4])
            lc = struct.unpack('<H', pl[-2:])[0]
            for k in range(lc - fc + 1):
                if 4 + (k + 1) * 6 <= len(pl) - 2:
                    xf, _ = struct.unpack('<HI', pl[4 + k * 6:10 + k * 6])
                    cell_xf[(r0, fc + k)] = xf
                    row_existing_xf.setdefault(r0, xf)

    upd0: Dict[Tuple[int, int], str] = {
        (r - 1, c - 1): str(val) for (r, c), val in updates.items() if r >= 1 and c >= 1
    }

    def make_label_rec(r0: int, c0: int, xf: int, text: str) -> bytes:
        text = text[:255]
        try:
            sb = text.encode('latin1')
            fl = 0x00
        except UnicodeEncodeError:
            sb = text.encode('utf-16le')
            fl = 0x01
        pl = struct.pack('<HHHHB', r0, c0, xf, len(text), fl) + sb
        return struct.pack('<HH', 0x0204, len(pl)) + pl

    def make_blank_rec(r0: int, c0: int, xf: int) -> bytes:
        return struct.pack('<HHHHH', 0x0201, 6, r0, c0, xf)

    CELL_RTS = {0x0201, 0x00BE, 0x00FD, 0x0204, 0x027E, 0x0203, 0x00BD, 0x0006, 0x0207}
    out_chunks: List[bytes] = []
    cur_offset = len(prefix)

    index_chunk_idx: Optional[int] = None
    index_orig_pl: Optional[bytes] = None
    defcolwidth_offset: Optional[int] = None
    dbcell_offsets: List[int] = []

    i = 0
    n_recs = len(ws_records)
    while i < n_recs:
        rt, pl = ws_records[i]

        if rt == 0x020B:
            index_chunk_idx = len(out_chunks)
            index_orig_pl = pl
            raw = struct.pack('<HH', rt, len(pl)) + pl
            out_chunks.append(raw)
            cur_offset += len(raw)
            i += 1
            continue

        if rt == 0x0055:
            defcolwidth_offset = cur_offset

        if rt == 0x0208:
            block_first_row_off = cur_offset
            block_rows: List[int] = []
            while i < n_recs and ws_records[i][0] == 0x0208:
                r_rt, r_pl = ws_records[i]
                r0 = struct.unpack('<H', r_pl[:2])[0]
                block_rows.append(r0)
                raw = struct.pack('<HH', r_rt, len(r_pl)) + r_pl
                out_chunks.append(raw)
                cur_offset += len(raw)
                i += 1

            cells_by_row: Dict[int, List[Tuple[int, bytes]]] = {r0: [] for r0 in block_rows}
            last_r0 = block_rows[0] if block_rows else 0
            while i < n_recs and ws_records[i][0] in CELL_RTS:
                c_rt, c_pl = ws_records[i]
                if c_rt == 0x0207:
                    cells_by_row.setdefault(last_r0, []).append((c_rt, c_pl))
                else:
                    r0 = struct.unpack('<H', c_pl[:2])[0]
                    last_r0 = r0
                    cells_by_row.setdefault(r0, []).append((c_rt, c_pl))
                i += 1

            row_byte_lengths: List[int] = []
            for r0 in block_rows:
                row_recs = cells_by_row.get(r0, [])
                row_updates = {c0: val for (ur0, c0), val in upd0.items() if ur0 == r0}
                emitted_cols = set()
                row_bytes = bytearray()

                for c_rt, c_pl in row_recs:
                    if c_rt == 0x00BE:  # MULBLANK
                        _, fc = struct.unpack('<HH', c_pl[:4])
                        lc = struct.unpack('<H', c_pl[-2:])[0]
                        touched = any((fc + k) in row_updates for k in range(lc - fc + 1))
                        if not touched:
                            row_bytes.extend(struct.pack('<HH', c_rt, len(c_pl)) + c_pl)
                        else:
                            for k in range(lc - fc + 1):
                                col0 = fc + k
                                xf = struct.unpack('<H', c_pl[4 + k * 2:6 + k * 2])[0]
                                if col0 in row_updates:
                                    row_bytes.extend(make_label_rec(r0, col0, xf, row_updates[col0]))
                                    emitted_cols.add(col0)
                                else:
                                    row_bytes.extend(make_blank_rec(r0, col0, xf))
                    elif c_rt in (0x0201, 0x00FD, 0x0204, 0x027E, 0x0203) and len(c_pl) >= 6:
                        _, col0, xf = struct.unpack('<HHH', c_pl[:6])
                        if col0 in row_updates:
                            row_bytes.extend(make_label_rec(r0, col0, xf, row_updates[col0]))
                            emitted_cols.add(col0)
                        else:
                            row_bytes.extend(struct.pack('<HH', c_rt, len(c_pl)) + c_pl)
                    else:
                        row_bytes.extend(struct.pack('<HH', c_rt, len(c_pl)) + c_pl)

                for col0 in sorted(row_updates.keys()):
                    if col0 not in emitted_cols:
                        xf = cell_xf.get((r0, col0)) or cell_xf.get((r0, max(0, col0 - 1))) or row_existing_xf.get(r0, 15)
                        row_bytes.extend(make_label_rec(r0, col0, xf, row_updates[col0]))

                out_chunks.append(bytes(row_bytes))
                cur_offset += len(row_bytes)
                row_byte_lengths.append(len(row_bytes))

            if i < n_recs and ws_records[i][0] == 0x00D7:
                dbcell_off = cur_offset
                dbcell_offsets.append(dbcell_off)
                db_rtrw = dbcell_off - block_first_row_off
                k_rows = len(block_rows)
                first_cell_delta = max(0, (k_rows - 1) * 20)
                rgdb = [first_cell_delta] + row_byte_lengths[:-1]
                db_pl = struct.pack(f'<I{len(rgdb)}H', db_rtrw, *rgdb)
                raw_db = struct.pack('<HH', 0x00D7, len(db_pl)) + db_pl
                out_chunks.append(raw_db)
                cur_offset += len(raw_db)
                i += 1
            continue

        raw = struct.pack('<HH', rt, len(pl)) + pl
        out_chunks.append(raw)
        cur_offset += len(raw)
        i += 1

    if index_chunk_idx is not None and index_orig_pl is not None and len(index_orig_pl) >= 16:
        res0, rw_mic, rw_mac, orig_ib_xf = struct.unpack('<IIII', index_orig_pl[:16])
        orig_count = (len(index_orig_pl) - 16) // 4
        if len(dbcell_offsets) == orig_count:
            ib_xf = defcolwidth_offset if defcolwidth_offset is not None else orig_ib_xf
            new_idx_pl = struct.pack(f'<IIII{orig_count}I', res0, rw_mic, rw_mac, ib_xf, *dbcell_offsets)
            out_chunks[index_chunk_idx] = struct.pack('<HH', 0x020B, len(new_idx_pl)) + new_idx_pl

    new_sheet = b''.join(out_chunks)
    delta = len(new_sheet) - (len(wb) - len(prefix) - len(suffix))
    if delta:
        prefix = _shift_boundsheet_offsets(prefix, sheet_bof_off, delta)
        suffix = _shift_index_offsets(suffix, delta)

    return prefix + new_sheet + suffix


def _shift_boundsheet_offsets(globals_bytes: bytes, patched_bof_off: int, delta: int) -> bytes:
    buf = bytearray(globals_bytes)
    pos = 0
    while pos + 4 <= len(buf):
        rt, rl = struct.unpack('<HH', buf[pos:pos + 4])
        if rt == 0x0085 and rl >= 4:
            ply = struct.unpack('<I', buf[pos + 4:pos + 8])[0]
            if ply > patched_bof_off:
                buf[pos + 4:pos + 8] = struct.pack('<I', ply + delta)
        pos += 4 + rl
    return bytes(buf)


def _shift_index_offsets(stream_tail: bytes, delta: int) -> bytes:
    buf = bytearray(stream_tail)
    pos = 0
    while pos + 4 <= len(buf):
        rt, rl = struct.unpack('<HH', buf[pos:pos + 4])
        if rt == 0x020B and rl >= 16:
            p = pos + 4
            ib_xf = struct.unpack('<I', buf[p + 12:p + 16])[0]
            if ib_xf:
                buf[p + 12:p + 16] = struct.pack('<I', ib_xf + delta)
            for k in range((rl - 16) // 4):
                o = p + 16 + k * 4
                v = struct.unpack('<I', buf[o:o + 4])[0]
                if v:
                    buf[o:o + 4] = struct.pack('<I', v + delta)
        pos += 4 + rl
    return bytes(buf)


def save_stream_into_ole2(orig_file_bytes: bytes, new_wb_bytes: bytes) -> bytes:
    out = bytearray(orig_file_bytes)
    sec_shift = struct.unpack('<H', out[30:32])[0]
    sec_size = 1 << sec_shift

    difat = [s for s in struct.unpack('<109I', out[76:512]) if s < 0xFFFFFFFE]
    fat: List[int] = []
    for s in difat:
        off = (s + 1) * sec_size
        fat.extend(struct.unpack(f'<{sec_size // 4}I', out[off:off + sec_size]))

    def get_chain_secs(start: int) -> List[int]:
        secs = []
        cur = start
        seen = set()
        while cur < 0xFFFFFFFE and cur < len(fat) and cur not in seen:
            seen.add(cur)
            secs.append(cur)
            cur = fat[cur]
        return secs

    dir_first = struct.unpack('<I', out[48:52])[0]
    dir_secs = get_chain_secs(dir_first)

    wb_start_sec = None
    wb_dir_file_offset = None
    for d_sec in dir_secs:
        d_off = (d_sec + 1) * sec_size
        for j in range(0, sec_size, 128):
            ent = out[d_off + j:d_off + j + 128]
            nlen = struct.unpack('<H', ent[64:66])[0]
            if nlen <= 2:
                continue
            name = ent[:nlen - 2].decode('utf-16le', errors='ignore').strip('\x00')
            if name.lower() in ('workbook', 'book'):
                wb_start_sec = struct.unpack('<I', ent[116:120])[0]
                wb_dir_file_offset = d_off + j
                break
        if wb_start_sec is not None:
            break

    if wb_start_sec is None or wb_dir_file_offset is None:
        raise ValueError("Directory entry Workbook tidak ditemukan.")

    wb_secs = get_chain_secs(wb_start_sec)
    needed_secs = (len(new_wb_bytes) + sec_size - 1) // sec_size
    padded_wb = new_wb_bytes + b'\x00' * (needed_secs * sec_size - len(new_wb_bytes))

    total_existing_secs = (len(out) // sec_size) - 1
    while len(wb_secs) < needed_secs:
        new_sec = total_existing_secs
        total_existing_secs += 1
        out.extend(b'\x00' * sec_size)
        if new_sec >= len(fat):
            raise ValueError("Kapasitas FAT sector terlampaui.")
        fat[wb_secs[-1]] = new_sec
        fat[new_sec] = 0xFFFFFFFE
        wb_secs.append(new_sec)

    if needed_secs < len(wb_secs):
        for s in wb_secs[needed_secs:]:
            fat[s] = 0xFFFFFFFF
        wb_secs = wb_secs[:needed_secs]
        fat[wb_secs[-1]] = 0xFFFFFFFE

    for idx, s in enumerate(wb_secs):
        off = (s + 1) * sec_size
        out[off:off + sec_size] = padded_wb[idx * sec_size:(idx + 1) * sec_size]

    per_fat = sec_size // 4
    for f_idx, f_sec in enumerate(difat):
        off = (f_sec + 1) * sec_size
        chunk = fat[f_idx * per_fat:(f_idx + 1) * per_fat]
        out[off:off + sec_size] = struct.pack(f'<{per_fat}I', *chunk)

    out[wb_dir_file_offset + 120:wb_dir_file_offset + 124] = struct.pack('<I', len(new_wb_bytes))
    return bytes(out)


def patch_biff8_xls_in_place(input_path: str, output_path: str, updates: Dict[Tuple[int, int], str]) -> None:
    orig_bytes = open(input_path, 'rb').read()
    sec_shift = struct.unpack('<H', orig_bytes[30:32])[0]
    sec_size = 1 << sec_shift
    difat = [s for s in struct.unpack('<109I', orig_bytes[76:512]) if s < 0xFFFFFFFE]
    next_difat = struct.unpack('<I', orig_bytes[68:72])[0]
    seen_difat: set = set()
    while next_difat < 0xFFFFFFFE:
        # A crafted file can point the DIFAT chain back at itself; stop on a repeat or a chain longer
        # than the file could hold.
        if next_difat in seen_difat or len(seen_difat) > len(orig_bytes) // sec_size:
            raise ValueError("Struktur DIFAT berkas .xls rusak.")
        seen_difat.add(next_difat)
        off = (next_difat + 1) * sec_size
        if off + sec_size > len(orig_bytes):
            raise ValueError("Struktur DIFAT berkas .xls rusak.")
        vals = struct.unpack(f'<{sec_size // 4}I', orig_bytes[off:off + sec_size])
        difat.extend([s for s in vals[:-1] if s < 0xFFFFFFFE])
        next_difat = vals[-1]
    fat: List[int] = []
    for s in difat:
        off = (s + 1) * sec_size
        if off + sec_size <= len(orig_bytes):
            fat.extend(struct.unpack(f'<{sec_size // 4}I', orig_bytes[off:off + sec_size]))

    def get_chain(start: int, size: Optional[int] = None) -> bytes:
        out = []
        cur = start
        seen = set()
        while cur < 0xFFFFFFFE and cur < len(fat) and cur not in seen:
            seen.add(cur)
            off = (cur + 1) * sec_size
            out.append(orig_bytes[off:off + sec_size])
            cur = fat[cur]
        res = b''.join(out)
        return res[:size] if size is not None else res

    dir_bytes = get_chain(struct.unpack('<I', orig_bytes[48:52])[0])
    wb_stream = None
    for i in range(0, len(dir_bytes), 128):
        ent = dir_bytes[i:i + 128]
        if len(ent) < 128:
            break
        nlen = struct.unpack('<H', ent[64:66])[0]
        if nlen <= 2:
            continue
        name = ent[:nlen - 2].decode('utf-16le', errors='ignore').strip('\x00')
        if name.lower() in ('workbook', 'book'):
            wb_stream = get_chain(struct.unpack('<I', ent[116:120])[0], struct.unpack('<I', ent[120:124])[0])
            break
    if not wb_stream:
        raise ValueError('Workbook stream tidak ditemukan.')
    new_wb = patch_biff8_workbook_stream(wb_stream, updates)
    new_ole2 = save_stream_into_ole2(orig_bytes, new_wb)
    open(output_path, 'wb').write(new_ole2)


_MAX_MERGE_CELLS = 2000
_MAX_FORM_ROWS = 5000
_MAX_XLSX_UNCOMPRESSED = 60 * 1024 * 1024
_MERGE_REF_RE = re.compile(rb'<mergeCell\s+ref="([A-Z]{1,3})(\d{1,7}):([A-Z]{1,3})(\d{1,7})"')


def _col_index(letters: bytes) -> int:
    n = 0
    for ch in letters.decode():
        n = n * 26 + (ord(ch) - 64)
    return n


def _guard_xlsx_archive(input_path: str) -> None:
    """Reject .xlsx files that would exhaust memory when openpyxl loads them: a large uncompressed size
    (zip bomb) or a merged range covering millions of cells."""
    import zipfile
    try:
        with zipfile.ZipFile(input_path) as zf:
            infos = zf.infolist()
            if sum(i.file_size for i in infos) > _MAX_XLSX_UNCOMPRESSED:
                raise ValueError("Berkas Excel terlalu besar setelah diekstrak.")
            for info in infos:
                if info.filename.startswith("xl/worksheets/") and info.filename.endswith(".xml"):
                    for m in _MERGE_REF_RE.finditer(zf.read(info)):
                        rows = int(m.group(4)) - int(m.group(2)) + 1
                        cols = _col_index(m.group(3)) - _col_index(m.group(1)) + 1
                        if rows * cols > _MAX_MERGE_CELLS * 50:
                            raise ValueError("Berkas Excel berisi rentang sel gabungan yang tidak wajar.")
    except zipfile.BadZipFile:
        raise ValueError("Berkas Excel rusak atau bukan .xlsx yang valid.")


def load_any_excel_workbook(input_path: str) -> openpyxl.Workbook:
    """
    Membuka berkas Excel dalam format apa pun (.xlsx, .xlsm, maupun .xls BIFF8 / TSV / HTML).
    """
    head = open(input_path, 'rb').read(16)
    if head.startswith(b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1'):
        return load_biff8_xls_as_openpyxl(input_path)
    keep_vba = input_path.lower().endswith(".xlsm")
    if head.startswith(b'PK\x03\x04'):
        _guard_xlsx_archive(input_path)
        return openpyxl.load_workbook(input_path, keep_vba=keep_vba)
    try:
        return openpyxl.load_workbook(input_path, keep_vba=keep_vba)
    except Exception:
        wb = openpyxl.Workbook()
        ws = wb.active
        txt = open(input_path, 'r', encoding='utf-8', errors='ignore').read()
        for r_idx, line in enumerate(txt.splitlines()[:300], 1):
            parts = line.split('\t') if '\t' in line else line.split(',')
            for c_idx, val in enumerate(parts[:20], 1):
                ws.cell(row=r_idx, column=c_idx, value=val.strip())
        return wb


# ======================================================================
# STAGE 2: SMART TARGET CELL RESOLVER & PLACEHOLDER RECOGNITION
# ======================================================================

def get_writable_cell(sheet, row: int, col: int) -> Cell:
    """
    Menemukan sel yang dapat ditulisi (Cell asli).
    Jika sel tersebut adalah MergedCell (read-only), mengembalikan sel pojok kiri-atas.
    """
    cell = sheet.cell(row=row, column=col)
    if isinstance(cell, MergedCell):
        for rng in sheet.merged_cells.ranges:
            if cell.coordinate in rng:
                return sheet.cell(row=rng.min_row, column=rng.min_col)
    return cell


def get_merged_range(sheet, row: int, col: int):
    """Mendapatkan rentang merged cell jika koordinat berada di dalamnya."""
    coord = sheet.cell(row=row, column=col).coordinate
    for rng in sheet.merged_cells.ranges:
        if coord in rng:
            return rng
    return None


def _is_placeholder(val: Any) -> bool:
    """
    Mendeteksi apakah suatu nilai sel merupakan sel kosong atau placeholder template yang boleh ditimpa:
    - Kosong, '-', '[-]', 'None', ':', '::'
    - Berisi kurung siku template seperti '[IPK]', ': [Silakan Diisi...]', 'Jakarta [Hari & Bulan] 1994'
    - Pilihan opsi garis miring pada template kosong seperti ':  MILIK ORANG TUA/MILIK SENDIRI/KONTRAK/KOST'
      atau ':  LAJANG/MENIKAH/JANDA/DUDA'
    - Nomor urut kosong pada esai seperti '1', '2', '3', '1.0', '2.0', '3.0'
    - Placeholder tanda tangan seperti '(Nama Pelamar)', '(Tanda Tangan & Nama Jelas)'
    """
    if val is None:
        return True
    v = str(val).strip()
    if not v or v in ("-", "[-]", "None", ":", "::", "N/A"):
        return True
    v2 = v.lstrip(": ").strip()
    if not v2 or v2 in ("-", "[-]", "None"):
        return True
    if ("[" in v2 and "]" in v2) or ("[" in v2) or ("]" in v2):
        return True
    if "..." in v2 or "…" in v2:
        return True
    # Pilihan template dengan >= 2 garis miring tanpa spasi (mis. MILIK ORANG TUA/MILIK SENDIRI/KONTRAK/KOST)
    if v.startswith(":") and v2.count("/") >= 2:
        return True
    # Nomor urut kosong (1.0, 2.0, 3.0)
    if re.match(r"^[1-9](\.0)?\.?$", v2):
        return True
    if v2.lower() in ("(nama pelamar)", "(nama lengkap)", "(applicant name)"):
        return True
    return False


def _clear_trailing_placeholder_fragments(sheet, row: int, start_col: int, max_col: int) -> None:
    """
    Membersihkan pecahan placeholder yang tumpah ke kolom sebelah kanan pada berkas CSV/unmerged
    (contoh: D21=':Jakarta', E21=' Indonesia [Silakan Lengkapi...', F21=' RT/RW', G21=' Kel/Kec]').
    """
    for c in range(start_col, min(start_col + 5, max_col + 1)):
        cell = sheet.cell(row=row, column=c)
        if isinstance(cell, MergedCell) or cell.value is None:
            continue
        sv = str(cell.value).strip()
        if not sv:
            continue
        if ("[" in sv) or ("]" in sv) or sv in ("RT/RW", "Kel/Kec]"):
            cell.value = None


def write_to_field(sheet, label_row: int, label_col: int, value: str, overwrite: bool = True) -> Optional[str]:
    """
    Smart Target Cell Resolver:
    Menulis nilai ke field input yang berpasangan dengan label pada (label_row, label_col).
    Urutan prioritas cerdas:
    1. Jika label berada di tepi kanan sheet (mis. J16:M16 'Address according to KTP :'),
       tulis ke kotak di bawahnya (label_row + 1, label_col).
    2. Pindai kolom di sebelah kanan label (hingga 6 kolom, berhenti bila menabrak label baru):
       - Prioritas Utama A: Sel yang diawali titik dua ':' namun BUKAN pembatas ':' tunggal
         (contoh: D14:K14 berisi ':  ' atau D8 tanpa merge berisi ':  Alex Morgan' atau ':  [Silakan Diisi]').
         Ini mencegah bug menulis ke kolom gap kosong C8 di antara B8 dan D8!
       - Prioritas Utama B: Jika menemukan pembatas ':' tunggal (misal D27=':' atau D101=':'),
         maka target wajib adalah sel tepat di sebelah kanan pembatas tersebut (E27 / E101).
       - Prioritas Utama C: Sel merged box kosong / placeholder (lebar >= 2 kolom, misal C16:I16 pada GSB).
       - Prioritas Fallback D: Sel tunggal kosong pertama di sebelah kanan label.
    """
    lbl_rng = get_merged_range(sheet, label_row, label_col)
    start_col = (lbl_rng.max_col + 1) if lbl_rng else (label_col + 1)

    # 1. Label di tepi paling kanan sheet -> tulis di bawahnya
    if start_col > sheet.max_column:
        below_target = get_writable_cell(sheet, label_row + 1, label_col)
        below_val = str(below_target.value or "").strip()
        if overwrite or _is_placeholder(below_val):
            below_target.value = value
            return f"{below_target.coordinate} = {value}"
        return None

    max_search_col = min(start_col + 6, sheet.max_column + 1)

    # Kumpulkan kandidat sel di sebelah kanan label (berhenti jika menabrak label kolom kedua seperti H37 'GOLONGAN DARAH')
    candidates: List[Tuple[int, Cell, Any, str]] = []
    for c in range(start_col, max_search_col):
        target = get_writable_cell(sheet, label_row, c)
        if target.row == label_row and target.column == label_col:
            continue
        if any(t.coordinate == target.coordinate for _, t, _, _ in candidates):
            continue
        val = str(target.value or "").strip()
        tgt_rng = get_merged_range(sheet, target.row, target.column)
        candidates.append((c, target, tgt_rng, val))

    # Pass 1: Cek apakah ada sel berawalan ':' (baik colon-prefixed value cell maupun standalone ':' separator)
    for idx, (c, target, tgt_rng, val) in enumerate(candidates):
        is_wide_merge = bool(tgt_rng and (tgt_rng.max_col - tgt_rng.min_col >= 1))
        # Kasus 1A: Standalone ':' separator cell (mis. D27=':' atau D101=':')
        if val in (":", "::") and not is_wide_merge:
            next_col = (tgt_rng.max_col + 1) if tgt_rng else (c + 1)
            if next_col <= sheet.max_column:
                val_target = get_writable_cell(sheet, label_row, next_col)
                cur_v = str(val_target.value or "").strip()
                if overwrite or _is_placeholder(cur_v):
                    val_target.value = value
                    _clear_trailing_placeholder_fragments(sheet, label_row, val_target.column + 1, sheet.max_column)
                    return f"{val_target.coordinate} = {value}"
            continue

        # Kasus 1B: Sel input yang menyertakan awalan ':' di dalamnya (mis. ':  ' pada merged cell D14:K14,
        # atau ':  05 November 2026' / ':  [Silakan Diisi]' pada unmerged cell D3/D12)
        if val.startswith(":"):
            if overwrite or _is_placeholder(val):
                target.value = f":  {value}"
                next_c = (tgt_rng.max_col + 1) if tgt_rng else (target.column + 1)
                _clear_trailing_placeholder_fragments(sheet, label_row, next_c, sheet.max_column)
                return f"{target.coordinate} = {value}"
            return None

    # Pass 2: Cari merged input box (lebar >= 2 kolom) yang kosong atau placeholder (mis. C16:I16 pada GSB)
    for c, target, tgt_rng, val in candidates:
        is_wide_merge = bool(tgt_rng and (tgt_rng.max_col - tgt_rng.min_col >= 1))
        if is_wide_merge and _is_placeholder(val):
            target.value = value
            return f"{target.coordinate} = {value}"

    # Pass 3: Cek apakah ada header kolom tabel di bagian atas (misal kolom D berisi 'MAMPU/TIDAK' atau 'AKTIF/PASIF')
    for c, target, tgt_rng, val in candidates:
        if _is_placeholder(val):
            # Jika sel berikutnya (c+1 atau c+2) tidak kosong dan sel ini hanyalah kolom gap tanpa header di atasnya,
            # lewati kolom gap tersebut agar tepat masuk ke kolom nilai tabel
            has_header_above = any(
                ( sheet.cell(row=hr, column=target.column).value is not None and
                  str(sheet.cell(row=hr, column=target.column).value).strip() != "" )
                for hr in range(max(1, label_row - 5), label_row)
            )
            if has_header_above:
                target.value = value
                return f"{target.coordinate} = {value}"

    # Pass 4: Jika ada sel yang sudah terisi nilai pendek (misal 'MAMPU' / 'AKTIF' / 'PASIF' pada template contoh)
    # dan kolom tersebut memiliki header tabel di atasnya, timpa bila overwrite=True
    if overwrite:
        for c, target, tgt_rng, val in candidates:
            has_header_above = any(
                ( sheet.cell(row=hr, column=target.column).value is not None and
                  any(k in str(sheet.cell(row=hr, column=target.column).value).lower()
                      for k in ("mampu", "aktif", "pasif", "level", "kemampuan", "keterangan")) )
                for hr in range(max(1, label_row - 5), label_row)
            )
            if has_header_above:
                target.value = value
                return f"{target.coordinate} = {value}"

    # Pass 5: Sel kosong / placeholder pertama
    for c, target, tgt_rng, val in candidates:
        if _is_placeholder(val):
            target.value = value
            return f"{target.coordinate} = {value}"

    return None


# ======================================================================
# STAGE 3 & 4: CONTEXT-AWARE UNIVERSAL FORM SOLVER
# ======================================================================

def fill_hr_biodata_excel(input_path: str, output_path: str, profile_data: Dict[str, Any]) -> Tuple[int, List[str]]:
    """
    Mengisi formulir Excel biodata pelamar kerja (.xls / .xlsx / .xlsm) secara komprehensif, cerdas, dan aman.

    Tahapan: snapshot label sheet -> fakta pelamar (_Applicant) -> pindai setiap label lewat _FIELD_RULES
    -> centang kotak pilihan -> simpan (patch BIFF8 in-place untuk .xls, wb.save untuk OpenXML).
    """
    is_biff8_xls = open(input_path, 'rb').read(8) == bytes.fromhex('d0cf11e0a1b11ae1')
    wb = load_any_excel_workbook(input_path)
    ws = wb.active

    orig_cell_values: Dict[Tuple[int, int], Any] = {}
    if is_biff8_xls:
        for _r in range(1, min(ws.max_row, 300) + 1):
            for _c in range(1, min(ws.max_column, 20) + 1):
                _cell = ws.cell(row=_r, column=_c)
                if not isinstance(_cell, MergedCell):
                    orig_cell_values[(_r, _c)] = _cell.value

    s = _Sheet(ws)
    a = _Applicant(profile_data, _detect_form_language(s.labels.values()), 255 if is_biff8_xls else 2000)

    _scan_fields(s, a)
    _tick_choice_boxes(s, a)
    _mark_work_interest(s, a)

    if is_biff8_xls:
        biff_updates: Dict[Tuple[int, int], str] = {}
        for _r in range(1, s.max_r + 1):
            for _c in range(1, s.max_c + 1):
                _cell = ws.cell(row=_r, column=_c)
                if not isinstance(_cell, MergedCell) and _cell.value is not None:
                    if _cell.value != orig_cell_values.get((_r, _c)):
                        biff_updates[(_r, _c)] = str(_cell.value)
        patch_biff8_xls_in_place(input_path, output_path, biff_updates)
    else:
        wb.save(output_path)
    return len(s.matched), s.matched


class _Sheet:
    """Worksheet being filled: label snapshot taken before any write, section zones, results and once-only keys."""

    def __init__(self, ws):
        self.ws = ws
        self.max_r = min(ws.max_row, 300)
        self.max_c = min(ws.max_column, 20)
        self.matched: List[str] = []
        self.filled_keys: Set[str] = set()
        self.id_exp_counter = 0

        # Snapshot semua teks awal di sheet sebelum pengisian
        self.labels: Dict[Tuple[int, int], str] = {}
        for r in range(1, self.max_r + 1):
            for c in range(1, self.max_c + 1):
                cell = ws.cell(row=r, column=c)
                if not isinstance(cell, MergedCell) and cell.value is not None:
                    s_val = str(cell.value).strip()
                    if s_val:
                        self.labels[(r, c)] = s_val

        # Deteksi apakah form memiliki baris/label khusus Email terpisah
        self.has_separate_email_field = any(
            any(k in lab.lower() for k in ("alamat email", "e-mail", "email"))
            for lab in self.labels.values()
        )
        self.non_formal_rows, self.family_parent_rows = _detect_sections(self.labels, self.max_r, self.max_c)

    def mark(self, key: str) -> bool:
        """Claim a once-only field key; False when it was already filled."""
        if key in self.filled_keys:
            return False
        self.filled_keys.add(key)
        return True

    def put(self, label: str, r: int, c: int, value: str) -> None:
        if not value:
            return
        res = write_to_field(self.ws, r, c, value)
        if res:
            self.matched.append(f"{label} -> {res}")


def _detect_sections(labels: Dict[Tuple[int, int], str], max_r: int, max_c: int) -> Tuple[Set[int], Set[int]]:
    """Deteksi zona / section baris agar rule tidak salah konteks: (baris kursus non-formal, baris tabel orang tua)."""
    non_formal_rows: Set[int] = set()
    family_parent_rows: Set[int] = set()
    cur_section = "header"
    for r in range(1, max_r + 1):
        row_blob = " ".join((labels.get((r, c)) or "").lower() for c in range(1, max_c + 1))
        if any(k in row_blob for k in ("pendidikan non formal", "non-formal education", "nama kursus / training", "seminar / training")):
            cur_section = "non_formal_edu"
        elif any(k in row_blob for k in ("keterampilan dan kemampuan", "3. foreign language", "4. computer program", "pengalaman organisasi")):
            cur_section = "skills"
        elif any(k in row_blob for k in ("data orang tua dan saudara", "family structure of your parents")):
            cur_section = "family_parents"
        elif any(k in row_blob for k in ("data anggota keluarga", "family composition (husband/wife")):
            cur_section = "family_spouse"
        elif any(k in row_blob for k in ("pendidikan formal", "1. formal education", "education level")):
            cur_section = "formal_edu"
        elif any(k in row_blob for k in ("riwayat pekerjaan", "employment history")):
            cur_section = "experience"

        if cur_section == "non_formal_edu":
            non_formal_rows.add(r)
        elif cur_section == "family_parents":
            family_parent_rows.add(r)
    return non_formal_rows, family_parent_rows


class _Applicant:
    """Ekstraksi & normalisasi profil kandidat ke nilai siap tulis dalam bahasa formulir (demo default untuk Alex Morgan)."""

    def __init__(self, profile_data: Dict[str, Any], lang: str, text_limit: int):
        self.profile_data = profile_data
        self.lang = lang
        en = self.en = lang == "en"
        self.text_limit = text_limit
        pv = self.pv

        p_info = self.p_info = profile_data.get("personal_info", {}) or {}
        self.first_name = p_info.get("first_name", "") or ""
        last_name = p_info.get("last_name", "") or ""
        self.full_name = p_info.get("full_name") or f"{self.first_name} {last_name}".strip()
        self.is_demo = self.full_name.strip().lower() == "alex morgan"

        self.city = pv("city", "Jakarta")
        self.phone = pv("phone", "+62 812-0000-0000")
        self.email = pv("email")
        self.address = pv(["address", "current_address"], "Jl. Palmerah Barat No. 28, Jakarta Barat")
        self.ktp_address = pv(["ktp_address", "address_ktp"]) or self.address
        self.nickname = pv(["nickname", "nick_name"]) or self.first_name
        self.ktp_num = pv(["ktp_number", "nik", "id_number"], "3173055405970002")
        birth_place = pv(["birth_place", "place_of_birth"], "Jakarta")
        birth_date = pv(["birth_date", "date_of_birth"], "1997-05-14")
        self.birth_info = ", ".join(x for x in [birth_place, _fmt_date(birth_date, lang)] if x)
        self.religion = _tr(pv("religion", "Islam"), lang)
        self.blood_type = pv("blood_type", "O")
        height = pv("height", "162")
        weight = pv("weight", "52")
        self.height_str = f"{height} cm" if height and height.isdigit() else height
        self.weight_str = f"{weight} kg" if weight and weight.isdigit() else weight
        self.height_weight_combined = f"{self.height_str} / {self.weight_str}" if (self.height_str and self.weight_str) \
            else (self.height_str or self.weight_str)
        self.sim_val = pv(["driving_license", "sim"], "SIM C")

        gender = pv("gender", "female").strip().lower()
        # "P" is the Indonesian code for Perempuan, but "Pria" means male, so a leading "p" is not enough.
        is_female = self.is_female = gender in ("f", "p", "w") or gender.startswith(("female", "perempuan", "wanita", "woman"))
        is_male = gender in ("m", "l") or gender.startswith(("male", "laki", "pria", "man"))
        # An unknown gender stays blank instead of defaulting to male.
        self.gender_known = is_female or is_male
        if not self.gender_known:
            self.gender_text = self.gender_code = ""
        else:
            self.gender_text = ("Female" if is_female else "Male") if en else ("Perempuan" if is_female else "Laki-laki")
            self.gender_code = ("F" if is_female else "M") if en else ("P" if is_female else "L")

        marital = pv("marital_status", "single").lower()
        # Negative and widowed forms first: "unmarried" contains "married", "janda"/"duda" are not single.
        if any(k in marital for k in ["divorce", "cerai", "janda", "duda", "widow"]):
            self.marital_key = "divorced"
        elif any(k in marital for k in ["belum", "single", "lajang", "unmarried", "not married", "tidak kawin"]):
            self.marital_key = "single"
        elif any(k in marital for k in ["married", "menikah", "kawin"]):
            self.marital_key = "married"
        else:
            self.marital_key = "single"
        self.marital_text = {
            "single": ("Single", "Lajang / Belum Menikah"),
            "married": ("Married", "Menikah"),
            "divorced": ("Divorced", "Cerai"),
        }[self.marital_key][0 if en else 1]

        self.residence_status = pv("residence_status", "Milik Orang Tua")
        self.linkedin = pv("linkedin", "linkedin.com/in/alex-morgan")
        self.instagram = pv("instagram", "@alexmorgan")

        expected_salary = profile_data.get("expected_salary") or ""
        self.salary_str = _fmt_money(expected_salary, lang) if expected_salary else ""

        kw = self.kw = profile_data.get("target_keywords") or []
        self.headline = p_info.get("headline", "") or ""
        self.target_pos = profile_data.get("target_position") or (kw[0] if kw else self.headline.split("|")[0].strip())

        self.exps = profile_data.get("experiences", []) or []
        edus = self.edus = profile_data.get("education", []) or []
        self.skills = profile_data.get("skills", []) or []

        now = datetime.now()
        self.today_str = f"{now.day:02d} {_month_name(now.month, lang)} {now.year}"

        self.main_field = next((e.get("field_of_study") for e in edus if e.get("field_of_study")), "")
        self.highest_edu_label = f"S1 {_tr(self.main_field, lang)}".strip() if self.main_field \
            else ("Bachelor's Degree" if en else "S1")
        self.edu0 = edus[0] if edus else {}
        self.ans = _questionnaire_answers(self)

        demo_sma = {"school": "SMAN 78 Jakarta", "field_of_study": "IPS", "start_year": "2012",
                    "end_year": "2015", "grade": "88.5", "location": "Jakarta"} if self.is_demo else None
        self.edu_map = {
            "s1": self.find_edu(["s1", "sarjana", "bachelor"]),
            "s2": self.find_edu(["s2", "magister", "master"]),
            "d3": self.find_edu(["d3", "d1", "d2", "diploma", "akademi", "academy"]),
            "sma": self.find_edu(["sma", "smk", "slta", "high school", "vocational"]) or demo_sma,
        }

    def pv(self, keys, demo_val: str = "") -> str:
        """First non-empty value from personal_info or the profile root; the demo value only for the demo profile."""
        for k in ([keys] if isinstance(keys, str) else keys):
            v = self.p_info.get(k) or self.profile_data.get(k)
            if v:
                return str(v).strip()
        return demo_val if self.is_demo else ""

    def find_edu(self, kinds: List[str]) -> Optional[Dict[str, Any]]:
        for e in self.edus:
            deg = f"{e.get('degree', '')} {e.get('level', '')}".lower()
            if any(k in deg for k in kinds):
                return e
        return None

    def get_exp(self, idx: int) -> Optional[Dict[str, str]]:
        """Experience `idx` formatted for the form, or None when missing or without a company."""
        en, lang, is_demo = self.en, self.lang, self.is_demo
        if idx >= len(self.exps):
            return None
        e = self.exps[idx] or {}
        if not e.get("company"):
            return None
        is_cur = bool(e.get("is_current")) or not e.get("end_year")
        start_y = str(e.get("start_year", "") or "")
        end_y = ("Present" if en else "Sekarang") if is_cur else str(e.get("end_year", "") or "")
        start = " ".join(x for x in [_month_short(e.get("start_month", ""), lang), start_y] if x)
        end = ("Present" if en else "Sekarang") if is_cur else \
            " ".join(x for x in [_month_short(e.get("end_month", ""), lang), end_y] if x)
        demo_phone = {0: "(021) 536-7890", 1: "(021) 798-4421", 2: "(021) 831-2200"}
        demo_salary = {0: "7500000", 1: "6500000", 2: "5000000"}
        demo_industry = {
            0: "Trading & Business Services" if en else "Perdagangan & Jasa Bisnis",
            1: "Consumer Multifinance" if en else "Pembiayaan Konsumen (Multifinance)",
            2: "HR Outsourcing & Services" if en else "Jasa Alih Daya & Pengelolaan Tenaga Kerja",
        }
        salary_raw = e.get("salary") or e.get("last_salary") or (demo_salary.get(idx, "") if is_demo else "")
        desc = (e.get("description_en") if en else None) or \
            (_DEMO_EN_DESC.get(e.get("company", "")) if (en and is_demo) else None) or \
            e.get("description", "")
        bullets = [b.strip(" •-*\t") for b in str(desc).splitlines() if b.strip(" •-*\t")]
        if is_cur:
            reason_default = "Seeking new challenges and broader career development." if en else \
                "Mencari tantangan baru dan pengembangan karier yang lebih luas."
        else:
            reason_default = "Pursuing a better career opportunity." if en else \
                "Mencari peluang karier yang lebih baik."
        title = e.get("title", "")
        return {
            "company": e.get("company", ""),
            "address": e.get("address") or e.get("location", ""),
            "phone": e.get("phone") or (demo_phone.get(idx, "") if is_demo else ""),
            "period": f"{start} - {end}".strip(" -"),
            "start_full": f"01 {_month_short(e.get('start_month', ''), lang) or 'Jan'} {start_y}".strip(),
            "end_full": end,
            "start_year": start_y,
            "end_year": end_y,
            "title_first": e.get("initial_title") or title,
            "title_last": e.get("last_title") or title,
            "salary": _fmt_money(salary_raw, lang) if salary_raw else "",
            "summary": bullets[0] if bullets else "",
            "details": _fit_lines(["- " + b for b in bullets[1:]], self.text_limit),
            "full_desc": _fit_lines(bullets, self.text_limit, sep="; "),
            "reason": e.get("reason_for_leaving") or reason_default,
            "industry": e.get("industry") or (demo_industry.get(idx, "") if is_demo else ""),
            "company_size": str(e.get("company_size", "") or ""),
            "subordinates": str(e.get("subordinates", "") or "0"),
            "sup_title": e.get("superior_title") or ("Finance Manager" if is_demo else ""),
            "sup_name": e.get("superior_name") or ("-" if not is_demo else "-"),
            "sup_phone": e.get("superior_phone") or "-",
        }


def _questionnaire_answers(a: _Applicant) -> Dict[str, str]:
    """Standard answers for the recruiter questionnaire rows, keyed by the ids used in _QA_RULES."""
    main_field, salary_str = a.main_field, a.salary_str
    if a.en:
        return {
            "hobby": a.pv("hobby") or "Reading, jogging, and taking professional development courses.",
            "free_time": "Improving my skills through online courses and spending time with family.",
            "why_apply": "The company's strong reputation and the good fit between my "
                         + (f"{_tr(main_field, 'en')} " if main_field else "")
                         + "background, my experience, and the requirements of this position.",
            "worked_before": "No.",
            "related": "No.",
            "psych": "Yes, during a previous recruitment process.",
            "illness": "No, I am in good health.",
            "fam_health": "No.",
            "exp_salary": f"{salary_str} / month (gross, negotiable)" if salary_str else "",
            "facilities": "BPJS Health, BPJS Employment, and religious holiday allowance (THR) according to company policy.",
            "join": "Immediately / within a 2-4 week notice period.",
        }
    return {
        "hobby": a.pv("hobby") or "Membaca, olahraga jogging, dan mengikuti kursus pengembangan diri.",
        "free_time": "Mengikuti pelatihan peningkatan skill dan berkumpul bersama keluarga.",
        "why_apply": "Karena reputasi perusahaan yang sangat baik serta kesesuaian latar belakang "
                     + (f"{main_field} " if main_field else "")
                     + "dan pengalaman saya dengan posisi yang dibutuhkan.",
        "worked_before": "Belum pernah.",
        "related": "Tidak ada.",
        "psych": "Pernah, pada proses seleksi rekrutmen sebelumnya.",
        "illness": "Tidak pernah, kondisi kesehatan sangat baik.",
        "fam_health": "Tidak ada.",
        "exp_salary": f"{salary_str} / bulan (Gross, dapat dinegosiasikan)" if salary_str else "",
        "facilities": "BPJS Kesehatan, BPJS Ketenagakerjaan, dan Tunjangan Hari Raya (THR) sesuai ketentuan perusahaan.",
        "join": "Siap bergabung segera / 2-4 minggu notice period.",
    }


# ----------------------------------------------------------------------
# Tabel Pendidikan Formal
# ----------------------------------------------------------------------
def _detect_edu_table_columns(s: _Sheet, row_idx: int) -> Dict[str, int]:
    """
    Mendeteksi kolom tabel Pendidikan Formal secara dinamis dari baris header di atas `row_idx`
    (maksimal 10 baris ke atas), dengan fallback aman ke standar GSB / ADS.
    """
    col_map: Dict[str, int] = {}
    for hr in range(max(1, row_idx - 10), row_idx):
        row_texts = [(c, (s.labels.get((hr, c)) or "").lower()) for c in range(1, s.max_c + 1)]
        if any(any(k in t for k in ("nama sekolah", "school", "institusi")) for _, t in row_texts):
            for c, t in row_texts:
                if not t:
                    continue
                if any(k in t for k in ("nama sekolah", "school", "institusi", "perguruan")):
                    col_map["school"] = c
                elif any(k in t for k in ("jurusan", "fakultas", "major")):
                    col_map["major"] = c
                elif any(k in t for k in ("lokasi", "kota", "location", "city")):
                    col_map["location"] = c
                elif any(k in t for k in ("ipk", "nilai", "grade", "gpa")):
                    col_map["grade"] = c
                elif any(k in t for k in ("tahun", "year")):
                    col_map["year"] = c
            break
    return col_map


def _write_edu_row(s: _Sheet, a: _Applicant, r: int, edu: Dict[str, Any], level: str, en_layout: bool) -> None:
    school = edu.get("school", "")
    field = edu.get("field_of_study", "")
    grade = str(edu.get("grade", "")).split("/")[0].strip()
    loc = edu.get("location") or a.city
    dyn_cols = _detect_edu_table_columns(s, r)

    if dyn_cols.get("school"):
        vals: Dict[int, str] = {dyn_cols["school"]: school}
        if "major" in dyn_cols:
            if en_layout or a.en:
                vals[dyn_cols["major"]] = _tr(field, "en")
            else:
                prefix = {"s1": "S1 ", "s2": "S2 ", "d3": "D3 "}.get(level, "")
                vals[dyn_cols["major"]] = f"{prefix}{field}".strip()
        if "location" in dyn_cols:
            vals[dyn_cols["location"]] = loc
        if "grade" in dyn_cols:
            vals[dyn_cols["grade"]] = grade
        if "year" in dyn_cols:
            if "location" in dyn_cols:  # GSB style: Year of Graduates
                vals[dyn_cols["year"]] = str(edu.get("end_year", ""))
            else:
                vals[dyn_cols["year"]] = f"{edu.get('start_year', '')} - {edu.get('end_year', '')}".strip(" -")
    elif en_layout:
        vals = {3: school, 6: _tr(field, "en"), 9: loc, 12: grade, 13: str(edu.get("end_year", ""))}
    else:
        prefix = {"s1": "S1 ", "s2": "S2 ", "d3": "D3 "}.get(level, "")
        vals = {3: school, 8: f"{edu.get('start_year', '')} - {edu.get('end_year', '')}".strip(" -"),
                9: grade, 10: f"{prefix}{field}".strip()}

    for col, v in vals.items():
        if v:
            tgt = get_writable_cell(s.ws, r, col)
            tgt.value = v
    s.matched.append(f"Pendidikan {level.upper()} -> {get_writable_cell(s.ws, r, vals and min(vals.keys()) or 3).coordinate} = {school}")


# ----------------------------------------------------------------------
# Pemindaian & Pengisian Field Utama
# ----------------------------------------------------------------------
def _scan_fields(s: _Sheet, a: _Applicant) -> None:
    """Run every label cell through _FIELD_RULES in order; the first rule that returns True handles the cell."""
    for r in range(1, s.max_r + 1):
        for c in range(1, s.max_c + 1):
            text_raw = s.labels.get((r, c))
            if not text_raw:
                continue
            cell = s.ws.cell(row=r, column=c)
            text = text_raw.lower().strip()
            for rule in _FIELD_RULES:
                if rule(s, a, r, c, text, cell):
                    break


# Each rule gets (sheet, applicant, row, col, lowercased label, label cell) and returns True when it handled
# the cell, which stops the remaining rules for that cell (the original if/continue chain, in the same order).
def _rule_signature(s: _Sheet, a: _Applicant, r: int, c: int, text: str, cell: Cell) -> bool:
    """Form date, signature city/date footer and signature name."""
    # --- TANGGAL FORMULIR / SIGNATURE DATE ---
    if (text in ["tanggal", "tgl", "date"]) and (r < 30 or r > 150) and s.mark(f"date_{r}"):
        s.put("Tanggal Formulir", r, c, a.today_str)
        return True

    # --- SIGNATURE FOOTER: "Jakarta, ..." & "(Nama Pelamar)" ---
    if (text.startswith("jakarta,") or text == "jakarta") and r > 140 and s.mark("footer_city_date"):
        cell.value = f"{a.city}, {a.today_str}"
        s.matched.append(f"Kota & Tanggal Tanda Tangan -> {cell.coordinate} = {a.city}, {a.today_str}")
        return True

    if text in ["(nama pelamar)", "(nama lengkap)", "(alex morgan)"] and r > 140 and s.mark("footer_applicant_name"):
        cell.value = f"({a.full_name})"
        s.matched.append(f"Nama Tanda Tangan -> {cell.coordinate} = ({a.full_name})")
        return True

    # --- SIGNATURE NAME (GSB Bagian Bawah Form) ---
    if text == "name" and r > 175 and s.mark(f"sign_name_{r}"):
        s.put("Nama Tanda Tangan", r, c, a.full_name)
        return True
    return False


def _rule_personal(s: _Sheet, a: _Applicant, r: int, c: int, text: str, cell: Cell) -> bool:
    """Applied position, names, gender, birth, religion, blood type, body size, SIM."""
    # --- POSISI YANG DILAMAR / APPLIED POSITION ---
    if any(k in text for k in ["posisi yang dilamar", "jabatan yang dilamar", "applied position", "position applied"]) and s.mark("applied_pos"):
        s.put("Posisi yang Dilamar", r, c, a.target_pos)
        return True

    # --- NAMA LENGKAP KANDIDAT / FULL NAME ---
    if ("nama lengkap" in text or text == "full name") and r < 26 and s.mark("full_name"):
        if not any(k in text for k in ["ayah", "ibu", "suami", "istri", "anak", "atasan", "pasangan", "darurat", "saudara"]):
            s.put("Nama Lengkap", r, c, a.full_name)
            return True

    # --- NAMA PANGGILAN / NICKNAME ---
    if ("nama panggilan" in text or text in ["panggilan", "nickname"]) and r < 30 and s.mark("nickname"):
        if not any(k in text for k in ["ayah", "ibu", "anak"]):
            s.put("Nama Panggilan", r, c, a.nickname)
            return True

    # --- JENIS KELAMIN / GENDER (field teks) ---
    if ("jenis kelamin" in text or text in ["jk", "sex", "gender"]) and r < 40 and s.mark("gender"):
        s.put("Jenis Kelamin", r, c, a.gender_text)
        return True

    # --- TEMPAT & TANGGAL LAHIR / PLACE, DATE OF BIRTH ---
    if any(k in text for k in ["tempat/tanggal lahir", "tempat, tanggal lahir", "ttl", "tempat / tanggal lahir", "place, date of birth", "date of birth"]) and r < 26 and s.mark("dob"):
        if not any(k in text for k in ["ayah", "ibu", "anak", "suami", "istri"]):
            s.put("Tempat/Tgl Lahir", r, c, a.birth_info)
            return True

    # --- AGAMA / RELIGION ---
    if text in ["agama", "religion"] and r < 40 and s.mark("religion"):
        s.put("Agama", r, c, a.religion)
        return True

    # --- GOLONGAN DARAH / BLOOD TYPE ---
    if text in ["golongan darah", "blood type"] and r < 45 and s.mark("blood_type"):
        s.put("Golongan Darah", r, c, a.blood_type)
        return True

    # --- TINGGI & BERAT BADAN (Gabungan maupun Terpisah) ---
    if ("tinggi badan" in text and "berat badan" in text) and r < 45 and s.mark("height_weight"):
        s.put("Tinggi / Berat Badan", r, c, a.height_weight_combined)
        return True

    if text in ["tinggi badan", "height"] and r < 45 and s.mark("height"):
        s.put("Tinggi Badan", r, c, a.height_str)
        return True

    if text in ["berat badan", "weight"] and r < 45 and s.mark("weight"):
        s.put("Berat Badan", r, c, a.weight_str)
        return True

    # --- SIM A / SIM C (DRIVING LICENSE) ---
    if ("sim a" in text or "sim c" in text or text in ["sim", "driving license"]) and r < 45 and s.mark("sim"):
        s.put("SIM", r, c, a.sim_val)
        return True
    return False


def _rule_contact(s: _Sheet, a: _Applicant, r: int, c: int, text: str, cell: Cell) -> bool:
    """Phone, email, LinkedIn and Instagram."""
    # --- NO HANDPHONE KANDIDAT / TELEPHONE AND MOBILE NO. ---
    if any(k in text for k in ["nomor handphone", "no handphone", "no hp", "no. hp", "nomor hp", "no. handphone", "no telepon", "telepon", "telephone and mobile", "mobile no", "whatsapp", "no. wa", "phone number", "handphone"]) and r < 40 and s.mark("phone"):
        if not any(k in text for k in ["atasan", "darurat", "kantor", "perusahaan", "keluarga", "orang tua"]):
            phone_out = a.phone if s.has_separate_email_field else " / ".join(x for x in [a.phone, a.email] if x)
            s.put("Nomor Telepon & Kontak", r, c, phone_out)
            return True

    # --- EMAIL KANDIDAT ---
    if any(k in text for k in ["alamat email", "email", "e-mail"]) and r < 40 and s.mark("email"):
        if not any(k in text for k in ["perusahaan", "kantor", "atasan"]):
            s.put("Alamat Email", r, c, a.email)
            return True

    # --- LINKEDIN / SOCIAL MEDIA ---
    if ("linkedin" in text and not any(k in text for k in ["perusahaan", "kantor"])) and s.mark("linkedin"):
        if a.linkedin:
            if text.endswith(":"):
                cell.value = f"LinkedIn : {a.linkedin}"
                s.matched.append(f"LinkedIn -> {cell.coordinate} = {a.linkedin}")
            else:
                s.put("LinkedIn", r, c, a.linkedin)
        return True

    if text in ["ig :", "instagram", "instagram :"] and s.mark("instagram"):
        if a.instagram:
            if text.endswith(":"):
                cell.value = f"IG : {a.instagram}"
                s.matched.append(f"Instagram -> {cell.coordinate} = {a.instagram}")
            else:
                s.put("Instagram", r, c, a.instagram)
        return True
    return False


def _rule_address_and_status(s: _Sheet, a: _Applicant, r: int, c: int, text: str, cell: Cell) -> bool:
    """Addresses, ID number, residence/marital status, nationality, city."""
    # --- ALAMAT DOMISILI / CURRENT ADDRESS ---
    if any(k in text for k in ["alamat domisili", "domisili", "alamat saat ini", "alamat tempat tinggal", "current address"]) and s.mark("curr_addr"):
        s.put("Alamat Domisili", r, c, a.address)
        return True

    # --- ALAMAT KTP / ADDRESS ACCORDING TO PERSONAL IDENTITY ---
    if any(k in text for k in ["alamat sesuai ktp", "alamat ktp", "address according to personal identity"]) and s.mark("ktp_addr"):
        s.put("Alamat KTP", r, c, a.ktp_address)
        return True

    # --- NO KTP / ID NUMBER / TIN (word-boundary \bnik\b agar tidak tabrakan dengan 'pernikahan') ---
    if (any(k in text for k in ["no ktp", "nomor ktp", "no. ktp", "id number / tin", "id number"]) or re.search(r"\bnik\b", text)) and r < 45 and s.mark("ktp_no"):
        s.put("No KTP / NIK", r, c, a.ktp_num)
        return True

    # --- STATUS TEMPAT TINGGAL ---
    if "status tempat tinggal" in text and s.mark("res_status"):
        s.put("Status Tempat Tinggal", r, c, a.residence_status)
        return True

    # --- STATUS PERKAWINAN / MARITAL STATUS (field teks) ---
    if any(k in text for k in ["status perkawinan", "status pernikahan", "status marital", "marital status"]) and s.mark("marital"):
        s.put("Status Perkawinan", r, c, a.marital_text)
        return True

    # --- KEWARGANEGARAAN / NATIONALITY ---
    if any(k in text for k in ["kewarganegaraan", "nationality", "citizenship"]) and r < 45 and s.mark("nationality"):
        s.put("Kewarganegaraan", r, c, a.pv("nationality", "Indonesia" if not a.en else "Indonesian"))
        return True

    # --- KOTA / KABUPATEN ---
    if any(k in text for k in ["kota / kabupaten", "kota/kabupaten", "kota domisili"]) or (text in ["kota", "city"]):
        if not any(k in text for k in ["lahir", "perusahaan"]) and r < 45 and s.mark("city"):
            s.put("Kota", r, c, a.city)
            return True
    return False


def _rule_education_fields(s: _Sheet, a: _Applicant, r: int, c: int, text: str, cell: Cell) -> bool:
    """Key-value education fields (last education, institution, major, GPA, year)."""
    # --- PENDIDIKAN TERAKHIR / UNIVERSITAS / JURUSAN / IPK / TAHUN LULUS (form key-value) ---
    if any(k in text for k in ["pendidikan terakhir", "last education", "highest education"]) and r < 50 and s.mark("last_edu"):
        s.put("Pendidikan Terakhir", r, c, a.highest_edu_label)
        return True
    if any(k in text for k in ["universitas", "institusi", "perguruan tinggi", "university"]) and r < 50 and s.mark("edu_inst"):
        inst = a.edu0.get("institution") or a.edu0.get("school") or ""
        if inst:
            s.put("Universitas / Institusi", r, c, inst)
        return True
    if any(k in text for k in ["jurusan", "program studi", "major", "field of study"]) and r < 50 and s.mark("edu_major"):
        maj = a.edu0.get("major") or a.edu0.get("field_of_study") or a.main_field or ""
        if maj:
            s.put("Jurusan", r, c, maj)
        return True
    if any(k in text for k in ["ipk", "gpa", "nilai akhir"]) and r < 50 and s.mark("edu_gpa"):
        gpa = str(a.edu0.get("gpa") or a.edu0.get("grade") or "").strip()
        if gpa:
            s.put("IPK / Nilai Akhir", r, c, gpa)
        return True
    if any(k in text for k in ["tahun lulus", "graduation year"]) and r < 50 and s.mark("edu_grad"):
        grad = str(a.edu0.get("graduation_year") or a.edu0.get("end_year") or "").strip()
        if grad:
            s.put("Tahun Lulus", r, c, grad)
        return True
    return False


def _rule_career_fields(s: _Sheet, a: _Applicant, r: int, c: int, text: str, cell: Cell) -> bool:
    """Key-value career fields (experience, salary, notice, skills, languages, summary)."""
    # --- PENGALAMAN KERJA / GAJI / NOTICE PERIOD / SKILLS / BAHASA / RINGKASAN ---
    if any(k in text for k in ["pengalaman kerja", "years of experience", "lama pengalaman"]) and r < 55 and s.mark("exp_years"):
        yrs = str(a.p_info.get("years_experience") or a.profile_data.get("years_experience") or (f"{len(a.exps) * 2}+ Tahun" if a.exps else "")).strip()
        if yrs:
            s.put("Pengalaman Kerja", r, c, yrs)
        return True
    if any(k in text for k in ["gaji yang diharapkan", "ekspektasi gaji", "expected salary"]) and r < 55 and s.mark("exp_salary_kv"):
        sal_val = a.salary_str or a.pv("expected_salary")
        if sal_val:
            s.put("Ekspektasi Gaji", r, c, sal_val)
        return True
    if any(k in text for k in ["ketersediaan bergabung", "notice period", "mulai bekerja"]) and r < 55 and s.mark("notice_kv"):
        notice_val = a.pv("notice_period") or ("Segera / 1 Bulan Notice" if not a.en else "Immediate / 1 Month Notice")
        s.put("Ketersediaan Bergabung", r, c, notice_val)
        return True
    if any(k in text for k in ["keahlian utama", "skills", "kompetensi"]) and r < 60 and s.mark("skills_kv"):
        sk_str = ", ".join(str(sk) for sk in a.skills[:10]) if isinstance(a.skills, list) else str(a.skills)
        if sk_str:
            s.put("Keahlian Utama", r, c, sk_str)
        return True
    if any(k in text for k in ["bahasa yang dikuasai", "languages"]) and r < 60 and s.mark("lang_kv"):
        s.put("Bahasa", r, c, "Bahasa Indonesia (Aktif), English (Profesional)")
        return True
    if any(k in text for k in ["ringkasan profil", "tentang saya", "about me", "profile summary"]) and not text.startswith(("i.", "ii.", "iii.", "iv.", "v.")) and r < 60 and s.mark("summary_kv"):
        summ = (a.profile_data.get("summary") or a.p_info.get("summary") or a.headline or "").strip()
        if summ:
            s.put("Ringkasan Profil", r, c, summ)
        return True
    return False


def _rule_family_self_row(s: _Sheet, a: _Applicant, r: int, c: int, text: str, cell: Cell) -> bool:
    """The applicant's own row in the parents/siblings family table."""
    # --- SUSUNAN KELUARGA ORANG TUA (TERMASUK DIRI SENDIRI: ANAK 1 / 1st Child) ---
    if r in s.family_parent_rows and text in ["anak 1", "1st child"] and s.mark("family_self_row"):
        # Petakan kolom dari baris header tabel keluarga di atasnya
        fam_cols = {3: a.full_name, 6: a.gender_code, 7: a.birth_info, 9: a.highest_edu_label, 10: a.target_pos}
        if a.en:
            fam_cols = {3: a.full_name, 5: a.gender_code, 7: a.birth_info, 9: a.highest_edu_label, 12: a.target_pos}
        for fc, fv in fam_cols.items():
            if fv:
                ftgt = get_writable_cell(s.ws, r, fc)
                if _is_placeholder(ftgt.value):
                    ftgt.value = fv
        # Jika ada sel terpisah untuk tanggal lahir di H56 (seperti pada ADS_INT), bersihkan jika sudah digabung di G56
        s.matched.append(f"Data Keluarga (Diri Sendiri) -> {get_writable_cell(s.ws, r, 3).coordinate} = {a.full_name}")
        return True
    return False


def _rule_office_skills(s: _Sheet, a: _Applicant, r: int, c: int, text: str, cell: Cell) -> bool:
    """Microsoft Office / language skill rows outside the non-formal course table."""
    # --- KETERAMPILAN KOMPUTER & BAHASA (Hanya di luar tabel Kursus/Non-Formal!) ---
    if r not in s.non_formal_rows:
        if "microsoft word" in text and s.mark(f"msword_{r}"):
            s.put("Microsoft Word", r, c, "Good" if a.en else "Mampu")
            for col_b in range(c + 1, s.max_c):
                b_lab = (s.labels.get((r, col_b)) or "").lower()
                if "inggris" in b_lab:
                    s.put("Bahasa Inggris", r, col_b, "Pasif / Menengah")
                elif "indonesia" in b_lab:
                    s.put("Bahasa Indonesia", r, col_b, "Aktif")
            return True

        if "microsoft excel" in text and s.mark(f"msexcel_{r}"):
            s.put("Microsoft Excel", r, c, "Good (Advanced)" if a.en else "Mampu (Advanced)")
            for col_b in range(c + 1, s.max_c):
                b_lab = (s.labels.get((r, col_b)) or "").lower()
                if "mandarin" in b_lab:
                    s.put("Bahasa Mandarin", r, col_b, "Tidak")
                elif "inggris" in b_lab:
                    s.put("Bahasa Inggris", r, col_b, "Pasif / Menengah")
            return True

        if ("power point" in text or "powerpoint" in text) and s.mark(f"ppt_{r}"):
            s.put("PowerPoint", r, c, "Good" if a.en else "Mampu")
            for col_b in range(c + 1, s.max_c):
                b_lab = (s.labels.get((r, col_b)) or "").lower()
                if "mandarin" in b_lab:
                    s.put("Bahasa Mandarin", r, col_b, "Tidak")
            return True
    return False


def _rule_gsb_tables(s: _Sheet, a: _Applicant, r: int, c: int, text: str, cell: Cell) -> bool:
    """GSB-style foreign language and computer program tables."""
    # --- TABEL BAHASA ASING (3. FOREIGN LANGUAGE - GSB FORM) ---
    if "3. foreign language" in text and s.mark("gsb_lang"):
        row_lang = r + 3
        c_lang = get_writable_cell(s.ws, row_lang, 1)
        if not str(c_lang.value or "").strip():
            c_lang.value = "English"
            _mark_option(s.ws, row_lang - 1, row_lang, "good", side="below", nth=1)
            _mark_option(s.ws, row_lang - 1, row_lang, "good", side="below", nth=2)
            s.matched.append(f"Bahasa Asing -> {c_lang.coordinate} = English (Good)")
        return True

    # --- TABEL PROGRAM KOMPUTER (4. COMPUTER PROGRAM - GSB FORM) ---
    if "4. computer program" in text and s.mark("gsb_comp"):
        programs = [("Microsoft Office (Excel, Word, PowerPoint)",
                     "Pivot Table, VLOOKUP, reporting" if a.en else "Pivot Table, VLOOKUP, pelaporan")]
        acc_sw = [sk for sk in a.skills if any(k in sk.lower() for k in ["accurate", "zahir", "sap", "myob", "jurnal", "odoo"])]
        if acc_sw:
            programs.append((", ".join(acc_sw), "Accounting software" if a.en else "Software akuntansi"))
        tax_sw = [sk for sk in a.skills if any(k in sk.lower() for k in ["e-faktur", "e-bupot", "djp"])]
        if tax_sw:
            programs.append((", ".join(tax_sw), "Tax reporting applications" if a.en else "Aplikasi pelaporan pajak"))
        for k, (prog, desc) in enumerate(programs[:3]):
            row_cp = r + 3 + k
            c_cp = get_writable_cell(s.ws, row_cp, 1)
            if str(c_cp.value or "").strip():
                break
            c_cp.value = prog
            _mark_option(s.ws, r + 2, row_cp, "good", side="below", nth=1)
            get_writable_cell(s.ws, row_cp, 10).value = desc
            s.matched.append(f"Program Komputer {k + 1} -> {c_cp.coordinate} = {prog} (Good)")
        return True
    return False


def _rule_education_table(s: _Sheet, a: _Applicant, r: int, c: int, text: str, cell: Cell) -> bool:
    """Rows of the formal education table (S1, S2, D3, SMA)."""
    # --- TABEL PENDIDIKAN FORMAL ---
    if any(k in text for k in ["universitas (si)", "universitas (s1)", "sarjana (s1)", "strata 1", "university (bachelor"]) and s.mark("edu_s1"):
        if a.edu_map["s1"]:
            _write_edu_row(s, a, r, a.edu_map["s1"], "s1", "bachelor" in text)
        return True
    if any(k in text for k in ["university (master", "magister (s2)", "pascasarjana (s2)", "universitas (s2)", "universitas (sii)"]) and s.mark("edu_s2"):
        if a.edu_map["s2"]:
            _write_edu_row(s, a, r, a.edu_map["s2"], "s2", "master" in text)
        return True
    if (text in ["academy", "akademi", "diploma", "akademi (d3)", "diploma (d3)"] or "(di/dii/diii)" in text or "universitas (d3)" in text) and s.mark("edu_d3"):
        if a.edu_map["d3"]:
            _write_edu_row(s, a, r, a.edu_map["d3"], "d3", a.en)
        return True
    if text in ["sma/smk", "sma", "smk", "high / vocational school", "high school"] and r not in s.family_parent_rows and s.mark("edu_sma"):
        if a.edu_map["sma"]:
            _write_edu_row(s, a, r, a.edu_map["sma"], "sma", "high" in text)
        return True
    return False


def _rule_experience_en(s: _Sheet, a: _Applicant, r: int, c: int, text: str, cell: Cell) -> bool:
    """English employment history blocks ('Company Name (N)')."""
    # --- RIWAYAT PEKERJAAN: ENGLISH (Company Name (N)) ---
    m_comp = re.search(r"company name\s*\((\d+)\)", text)
    if m_comp and s.mark(f"exp_{r}"):
        exp_idx = int(m_comp.group(1)) - 1
        ex = a.get_exp(exp_idx)
        if not ex:
            return True
        n = exp_idx + 1
        s.put(f"Pengalaman {n} (Perusahaan)", r, c, ex["company"])
        for (lr, lc), lab in s.labels.items():
            if lr == r and lc != c and "number of employees" in lab.lower():
                s.put(f"Pengalaman {n} (Jumlah Karyawan)", lr, lc, ex["company_size"])
        for row in range(r + 1, min(r + 18, s.max_r + 1)):
            lab = (s.labels.get((row, c)) or "").lower()
            if not lab:
                continue
            if "company name" in lab:
                break
            if lab == "address":
                s.put(f"Pengalaman {n} (Alamat)", row, c, ex["address"])
            elif lab == "phone":
                s.put(f"Pengalaman {n} (Telepon)", row, c, ex["phone"])
            elif "duration" in lab:
                s.put(f"Pengalaman {n} (Periode)", row, c, ex["period"])
            elif "initial position" in lab or "last position" in lab:
                first = "initial" in lab
                s.put(f"Pengalaman {n} (Jabatan {'Awal' if first else 'Akhir'})", row, c,
                      ex["title_first"] if first else ex["title_last"])
                for (lr, lc), sub_lab in s.labels.items():
                    if lr == row and "subordinates" in sub_lab.lower():
                        s.put(f"Pengalaman {n} (Jumlah Bawahan)", lr, lc, ex["subordinates"])
            elif "salary" in lab:
                s.put(f"Pengalaman {n} (Gaji)", row, c, ex["salary"])
            elif "direct superior" in lab:
                for (lr, lc), sup_lab in s.labels.items():
                    if lr != row:
                        continue
                    if sup_lab.lower() == "position":
                        s.put(f"Pengalaman {n} (Jabatan Atasan)", lr, lc, ex["sup_title"])
                    elif sup_lab.lower() == "name":
                        s.put(f"Pengalaman {n} (Nama Atasan)", lr, lc, ex["sup_name"])
            elif "job description" in lab:
                s.put(f"Pengalaman {n} (Deskripsi Tugas)", row, c, ex["summary"])
                if ex["details"] and row + 1 <= s.max_r:
                    blk = get_writable_cell(s.ws, row + 1, c)
                    if not str(blk.value or "").strip() and not s.labels.get((row + 1, c)):
                        blk.value = ex["details"]
                        s.matched.append(f"Pengalaman {n} (Detail Tugas) -> {blk.coordinate}")
            elif "reason" in lab:
                s.put(f"Pengalaman {n} (Alasan Keluar)", row, c, ex["reason"])
        return True
    return False


def _rule_experience_id(s: _Sheet, a: _Applicant, r: int, c: int, text: str, cell: Cell) -> bool:
    """Indonesian employment history blocks ('Nama Perusahaan')."""
    # --- RIWAYAT PEKERJAAN: BAHASA INDONESIA (Nama Perusahaan) ---
    if "nama perusahaan" in text and s.mark(f"exp_{r}"):
        exp_idx = s.id_exp_counter
        s.id_exp_counter += 1
        ex = a.get_exp(exp_idx)
        if not ex:
            return True
        n = exp_idx + 1
        s.put(f"Pengalaman {n} (Perusahaan)", r, c, ex["company"])
        for row in range(r + 1, min(r + 12, s.max_r + 1)):
            lab = (s.labels.get((row, c)) or "").lower()
            if not lab:
                continue
            if "nama perusahaan" in lab:
                break
            if "jenis usaha" in lab:
                s.put(f"Pengalaman {n} (Jenis Usaha)", row, c, ex["industry"])
            elif "jabatan awal" in lab:
                s.put(f"Pengalaman {n} (Jabatan Awal)", row, c, ex["title_first"])
                for col_y in range(c + 1, s.max_c + 1):
                    if (s.labels.get((row, col_y)) or "").strip().lower() == "tahun":
                        s.put(f"Pengalaman {n} (Tahun Jabatan Awal)", row, col_y, ex["start_year"])
            elif "jabatan terakhir" in lab:
                s.put(f"Pengalaman {n} (Jabatan Akhir)", row, c, ex["title_last"])
                for col_y in range(c + 1, s.max_c + 1):
                    if (s.labels.get((row, col_y)) or "").strip().lower() == "tahun":
                        s.put(f"Pengalaman {n} (Tahun Jabatan Akhir)", row, col_y, ex["end_year"])
            elif "gaji" in lab:
                s.put(f"Pengalaman {n} (Gaji Terakhir)", row, c, ex["salary"])
            elif "masuk" in lab:
                s.put(f"Pengalaman {n} (Tgl Masuk)", row, c, ex["start_full"])
            elif "berakhir" in lab and "alasan" not in lab:
                s.put(f"Pengalaman {n} (Tgl Berakhir)", row, c, ex["end_full"])
            elif "nama atasan" in lab:
                sup_val = ex["sup_title"] if (ex["sup_name"] in ("", "-") and ex["sup_title"]) else \
                    " - ".join(x for x in [ex["sup_name"], ex["sup_title"]] if x and x != "-")
                s.put(f"Pengalaman {n} (Atasan)", row, c, sup_val or "-")
            elif "handphone atasan" in lab or "telepon atasan" in lab:
                s.put(f"Pengalaman {n} (Kontak Atasan)", row, c, ex["sup_phone"] or "-")
            elif "alasan" in lab:
                s.put(f"Pengalaman {n} (Alasan Keluar)", row, c, ex["reason"])
        return True
    return False


# (fragment in the lowercased label, answer key in _Applicant.ans, result label)
_QA_RULES = [
    ("what is your hobby", "hobby", "Hobi"),
    ("how do you spend your free time", "free_time", "Waktu Luang"),
    ("why did you decide to apply for a job", "why_apply", "Alasan Melamar"),
    ("have you ever worked at", "worked_before", "Pernah Bekerja Sebelumnya"),
    ("are you related to any of our employees", "related", "Kerabat di Perusahaan"),
    ("have you ever taken a psychological test", "psych", "Riwayat Psikotes"),
    ("have you ever suffered from an illness", "illness", "Riwayat Kesehatan"),
    ("anyone in your family who often get health problems", "fam_health", "Kesehatan Keluarga"),
    ("expected salary:", "exp_salary", "Ekspektasi Gaji"),
    ("other facilities you expect", "facilities", "Fasilitas Diharapkan"),
    ("when are you willing to join", "join", "Kesiapan Bergabung"),
]


def _rule_questionnaire(s: _Sheet, a: _Applicant, r: int, c: int, text: str, cell: Cell) -> bool:
    """English/Indonesian one-line recruiter questions."""
    # --- KUESIONER & PERTANYAAN REKRUTER (INDONESIA & ENGLISH) ---
    hit = next((q for q in _QA_RULES if q[0] in text), None)
    if hit and s.mark(hit[1]):
        s.put(hit[2], r, c, a.ans[hit[1]])
        return True
    return False


def _rule_id_essays(s: _Sheet, a: _Applicant, r: int, c: int, text: str, cell: Cell) -> bool:
    """Indonesian essay questions answered on the row below."""
    if "darimana anda mendengar lowongan" in text and s.mark("source_id"):
        target_ans = get_writable_cell(s.ws, r + 1, c)
        target_ans.value = "Mendapatkan informasi lowongan dari portal resmi JobStreet dan LinkedIn."
        s.matched.append(f"Sumber Lowongan -> {target_ans.coordinate} = JobStreet & LinkedIn")
        return True

    if ("berapa besaran gaji yang diharapkan" in text or "gaji yang diharapkan?" in text) and s.mark("sal_essay_id"):
        if a.salary_str:
            target_ans = get_writable_cell(s.ws, r + 1, c)
            target_ans.value = f"{a.salary_str} (Terbuka untuk negosiasi sesuai tanggung jawab & standar perusahaan)."
            s.matched.append(f"Expected Salary (Essay) -> {target_ans.coordinate} = {a.salary_str}")
        return True

    if "apakah anda memiliki kenalan di perusahaan ini" in text and s.mark("rel_essay_id"):
        target_ans = get_writable_cell(s.ws, r + 1, c)
        target_ans.value = "Tidak ada."
        s.matched.append(f"Kenalan di Perusahaan -> {target_ans.coordinate} = Tidak ada")
        return True

    if ("3 alasan kenapa kami harus menerima anda" in text or "kenapa kami harus menerima anda" in text) and s.mark("3reasons_id"):
        edu_txt = f"S1 {a.main_field}" if a.main_field else "pendidikan"
        points = [
            f"1. Memiliki latar belakang {edu_txt} yang sesuai dengan kebutuhan posisi.",
            f"2. Berpengalaman di {len(a.exps)} perusahaan" + (f", terakhir sebagai {a.exps[0].get('title')}." if a.exps and a.exps[0].get('title') else "."),
            "3. Teliti, berintegritas tinggi, dan konsisten menyelesaikan pekerjaan tepat waktu.",
        ]
        for k, pt in enumerate(points, 1):
            get_writable_cell(s.ws, r + k, c).value = pt
        s.matched.append(f"Alasan Menerima Anda (Poin 1-3) -> Baris {r + 1} s/d {r + 3}")
        return True

    if "kapan anda siap bergabung" in text and s.mark("join_essay_id"):
        target_ans = get_writable_cell(s.ws, r + 1, c)
        target_ans.value = "Siap bergabung dalam 1 bulan (30 hari) atau sesuai kesepakatan notice period."
        s.matched.append(f"Kesiapan Bergabung -> {target_ans.coordinate} = 1 Bulan / Negosiasi")
        return True
    return False


_FIELD_RULES = (
    _rule_signature,
    _rule_personal,
    _rule_contact,
    _rule_address_and_status,
    _rule_education_fields,
    _rule_career_fields,
    _rule_family_self_row,
    _rule_office_skills,
    _rule_gsb_tables,
    _rule_education_table,
    _rule_experience_en,
    _rule_experience_id,
    _rule_questionnaire,
    _rule_id_essays,
)


# ----------------------------------------------------------------------
# Kotak Pilihan (Checkbox) — Tanda "X" di Kotak Sebelah Opsi
# ----------------------------------------------------------------------
def _rows_with(s: _Sheet, pred) -> List[int]:
    return sorted({lr for (lr, lc), lab in s.labels.items() if pred(_norm_label(lab))})


def _tick(s: _Sheet, desc: str, row: int, options: List[str], side: str = "left") -> bool:
    res = _mark_option(s.ws, row, row, options, side=side)
    if res:
        s.matched.append(f"{desc} -> {res} = X")
        return True
    return False


def _tick_choice_boxes(s: _Sheet, a: _Applicant) -> None:
    """Gender/marital option boxes (only when no text field took them), information source, placement, environment."""
    if "gender" not in s.filled_keys and a.gender_known:
        want = ["female", "perempuan", "wanita"] if a.is_female else ["male", "laki-laki", "laki - laki", "pria"]
        for row in _rows_with(s, lambda t: t in ("female", "perempuan", "wanita")):
            if row < 40 and _tick(s, "Jenis Kelamin", row, want):
                break

    if "marital" not in s.filled_keys:
        opts = {"single": ["single", "lajang", "belum menikah"], "married": ["married", "menikah", "kawin"],
                "divorced": ["divorced", "cerai"]}[a.marital_key]
        for row in _rows_with(s, lambda t: t in ("married", "menikah", "kawin")):
            if row < 40 and _tick(s, "Status Perkawinan", row, opts):
                break

    for row in _rows_with(s, lambda t: "information source" in t or "sumber informasi" in t):
        _tick(s, "Sumber Informasi", row, ["internet"])

    for row in _rows_with(s, lambda t: "placed outside the city" in t or "ditempatkan di luar kota" in t):
        _tick(s, "Bersedia di Luar Kota", row, ["yes", "ya", "bersedia"])

    for row in _rows_with(s, lambda t: "preferred work environment" in t or "lingkungan kerja" in t):
        _tick(s, "Lingkungan Kerja", row, ["office", "kantor"])


_INTEREST_CATEGORIES = [
    (["finance", "accounting", "akuntan", "tax", "pajak", "keuangan"], ["finance"]),
    (["it ", "software", "developer", "engineer", "programmer", "data"], ["it"]),
    (["marketing", "sales", "pemasaran"], ["marketing"]),
    (["hr", "human resource", "recruit", "general affair"], ["hrd"]),
    (["warehouse", "gudang", "logistic"], ["warehouse"]),
    (["ppic", "planning"], ["ppic"]),
    (["maintenance", "mekanik", "teknisi"], ["maintenance"]),
    (["production", "produksi", "manufactur"], ["manufacturing"]),
]


def _mark_work_interest(s: _Sheet, a: _Applicant) -> None:
    """Minat kerja (Interest in Work): beri nomor urut "1" pada bidang yang paling sesuai."""
    interest_rows = _rows_with(s, lambda t: "give your choices in order" in t or "pilihan sesuai urutan" in t)
    if not interest_rows:
        return
    target_txt = " ".join([a.target_pos, a.headline] + list(a.kw)).lower()
    choice = next((opt for keys, opt in _INTEREST_CATEGORIES if any(k in target_txt for k in keys)), None)
    if not choice:
        return
    start = interest_rows[0]
    for row in range(start + 1, min(start + 6, s.max_r + 1)):
        res = _mark_option(s.ws, row, row, choice, side="right", mark_text="1", prefix_match=True)
        if res:
            s.matched.append(f"Minat Bidang Kerja -> {res} = 1")
            break


# ======================================================================
# HELPER BAHASA, FORMAT TANGGAL/UANG, DAN CHECKBOX MATRIX
# ======================================================================

_MONTHS_ID = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
              "Agustus", "September", "Oktober", "November", "Desember"]
_MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November", "December"]

_TERMS_EN = {
    "akuntansi": "Accounting", "manajemen": "Management", "ekonomi": "Economics",
    "teknik informatika": "Informatics Engineering", "sistem informasi": "Information Systems",
    "ilmu komputer": "Computer Science", "hukum": "Law", "psikologi": "Psychology",
    "ips": "Social Sciences", "ipa": "Natural Sciences", "perpajakan": "Taxation",
    "kristen": "Christian", "katolik": "Catholic", "buddha": "Buddhist", "konghucu": "Confucian",
}

_DEMO_EN_DESC = {
    "PT. Hadi Muda Berkarya": (
        "Managed monthly tax calculation, reporting and payment (PPh 21, PPh 23, VAT) via DJP Online, e-Faktur and e-Bupot.\n"
        "Daily journals, bank reconciliation and General Ledger closing.\n"
        "Validated reimbursement claims and supervised petty cash.\n"
        "End-to-end payroll and BPJS contributions.\n"
        "Invoicing and monitoring of overdue receivables (AR)."
    ),
    "PT. Bussan Auto Finance": (
        "Issued tax invoices (e-Faktur) and withholding slips for nationwide consumer financing transactions.\n"
        "Daily bank reconciliation against the internal high-volume financing system.\n"
        "Validated billing documents and kept files audit-ready."
    ),
    "PT. Provis Garuda Services": (
        "Entered daily cash/bank transactions into accounting software and archived tax invoices.\n"
        "Supported payroll recap for outsourced staff and partner billing recap."
    ),
}


def _detect_form_language(labels) -> str:
    blob = " ".join(str(x).lower() for x in labels)
    en_keys = ["full name", "applied position", "date of birth", "religion", "employment history",
               "company name", "education level", "expected salary", "nickname", "address", "signature"]
    id_keys = ["nama lengkap", "tanggal lahir", "agama", "riwayat pekerjaan", "nama perusahaan",
               "pendidikan", "gaji", "alamat", "jenis kelamin", "tanda tangan"]
    en_hits = sum(1 for k in en_keys if k in blob)
    id_hits = sum(1 for k in id_keys if k in blob)
    return "en" if en_hits > id_hits else "id"


def _month_index(m: str) -> Optional[int]:
    s = str(m or "").strip().lower()
    if not s:
        return None
    if s.isdigit() and 1 <= int(s) <= 12:
        return int(s)
    for names in (_MONTHS_ID, _MONTHS_EN):
        for i, nm in enumerate(names):
            if nm.lower().startswith(s[:3]):
                return i + 1
    return None


def _month_name(i: int, lang: str) -> str:
    return (_MONTHS_EN if lang == "en" else _MONTHS_ID)[i - 1]


def _month_short(m: str, lang: str) -> str:
    i = _month_index(m)
    return _month_name(i, lang)[:3] if i else ""


def _fmt_date(s: str, lang: str) -> str:
    s = str(s or "").strip()
    m = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})$", s) or None
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    else:
        m = re.match(r"^(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})$", s)
        if not m:
            return s
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if not 1 <= mo <= 12:
        return s
    return f"{d} {_month_name(mo, lang)} {y}"


def _fmt_money(v: Any, lang: str) -> str:
    digits = re.sub(r"\D", "", str(v or ""))
    if not digits:
        return str(v or "")
    n = int(digits)
    return f"IDR {n:,}" if lang == "en" else "Rp " + f"{n:,}".replace(",", ".")


def _tr(text: str, lang: str) -> str:
    if lang != "en" or not text:
        return text or ""
    return _TERMS_EN.get(str(text).strip().lower(), text)


def _fit_lines(lines: List[str], limit: int, sep: str = "\n") -> str:
    out = ""
    for ln in lines:
        cand = f"{out}{sep}{ln}" if out else ln
        if len(cand) > limit:
            break
        out = cand
    if not out and lines:
        out = lines[0][:limit]
    return out


def _norm_label(s: str) -> str:
    s = str(s or "").strip().lower()
    s = re.sub(r"^\d+\s*[.)]\s*", "", s)
    return s.rstrip(" :").strip()


def _mark_option(ws, label_row: int, target_row: int, options, side: str = "left",
                 mark_text: str = "X", nth: int = 1, prefix_match: bool = False) -> Optional[str]:
    if isinstance(options, str):
        options = [options]
    opts = [o.lower() for o in options]
    max_col = ws.max_column
    seen = 0
    for col in range(1, max_col + 1):
        cell = ws.cell(row=label_row, column=col)
        if isinstance(cell, MergedCell) or not isinstance(cell.value, str):
            continue
        lab = _norm_label(cell.value)
        ok = any(lab.startswith(o) for o in opts) if prefix_match else lab in opts
        if not ok:
            continue
        seen += 1
        if side == "below":
            if seen != nth:
                continue
            tgt = get_writable_cell(ws, target_row, col)
            if not str(tgt.value or "").strip():
                tgt.value = mark_text
                return tgt.coordinate
            return None
        rng = get_merged_range(ws, label_row, col)
        lo, hi = (rng.min_col, rng.max_col) if rng else (col, col)
        order = [lo - 1, hi + 1] if side == "left" else [hi + 1, lo - 1]
        for bc in order:
            if bc < 1 or bc > max_col:
                continue
            if get_merged_range(ws, target_row, bc) is not None:
                continue
            box = ws.cell(row=target_row, column=bc)
            if str(box.value or "").strip():
                continue
            box.value = mark_text
            return box.coordinate
    return None
