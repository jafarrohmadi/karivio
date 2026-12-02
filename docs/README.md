# Karivio Handbook — Single Source of Truth

**STATUS: DECIDED & LIVE**

Handbook ini adalah satu sumber kebenaran (*single source of truth*) untuk seluruh keputusan arsitektur, sistem desain (*design system*), struktur menu, keamanan OWASP, dan log keputusan teknis (*Architectural Decision Records / ADR*) **Karivio** — platform AI Job Search, CRM Tracker, & Autonomous Career Assistant untuk pasar Indonesia.

---

## Cara Membaca Handbook Ini

Jika Anda baru pertama kali membuka repositori `autoapply`, urutan baca yang disarankan adalah:

1. **[ARCHITECTURE.md](./ARCHITECTURE.md)** — Arsitektur sistem end-to-end, pemisahan peran **Web Dashboard vs Chrome Extension**, struktur modul, skema 8 tabel database SQLite, daftar API, dan lapisan keamanan OWASP Top 10.
2. **[DESIGN_SYSTEM.md](./DESIGN_SYSTEM.md)** — Filosofi desain anti-slop (*Tactile Daylight Mode*), disiplin palet warna (`#5B4DFB` Electric Indigo & `#0F172A` Slate Ink), skala tipografi & *whitespace* (`p-6 md:p-9`), tata letak **1 Kolom Penuh (Full-Width Vertical Stack)**, serta spesifikasi 10 menu sidebar.
3. **[DECISION_LOG.md](./DECISION_LOG.md)** — Catatan keputusan arsitektur & produk (`DL-001` s/d `DL-010`) yang menjelaskan *mengapa* setiap keputusan teknis diambil (termasuk *Zero-Sandi Portal Session*, *Universal ATS Link Filler*, penyembunyian sementara fitur pembayaran saat Go-Live awal, dan penghapusan *auto-dark-mode*).

---

## Prinsip Arsitektur Inti (Ringkasan)

```text
Web Dashboard (/app)       → "How to Discover, Prepare & Track" → CRM Tracker, CV ATS 96%, Bank Jawaban AI, Isi via Link ATS, Isi Excel HRD
Chrome Extension (v2.0.0)  → "How to Submit on Auth Portals"    → 1-Click Quick Apply di JobStreet, LinkedIn, & Glints via sesi lokal Chrome user
PostgreSQL 18 + FastAPI Backend → "Single Source of State & AI"      → Menyimpan seluruh profil, lowongan, log aktivitas, & menjalankan AI Drafter
```

## Quick Start

### Opsi 1: Menjalankan Langsung (Python Host)
1. `./venv/bin/pip install -r requirements.txt` (atau aktifkan `source venv/bin/activate && pip install -r requirements.txt`)
2. Salin konfigurasi environment (opsional untuk integrasi penuh): isi `GEMINI_API_KEY`, `GEMINI_MODEL`, `ADMIN_API_KEY`, `ALLOWED_ORIGINS`, `EXTENSION_ID`
3. `./venv/bin/python server.py` (atau `./venv/bin/uvicorn server:app --reload --port 8000`) &rarr; buka `http://localhost:8000`
4. Tes: `./venv/bin/pytest tests/test_owasp_remediation.py tests/test_bruteforce_all.py` dan E2E `./venv/bin/python tests/verify_all_menus_e2e.py`

### Opsi 2: Menjalankan via Docker & Docker Compose (Pola CrediQ)
```bash
# Menjalankan database PostgreSQL 16 + Web App Karivio terorkestrasi:
docker compose up -d

# Mode Produksi (Resource limits 1.5 CPU/1GB RAM, log rotation, restart always):
docker compose -f docker-compose.prod.yml up -d
```

> Terakhir diperbarui: 2026-11-17

---

## Daftar Isi Dokumen (`docs/`)

| Dokumen | Status | Deskripsi Singkat |
| :--- | :--- | :--- |
| **[README.md](./README.md)** | `DECIDED` | Indeks utama & panduan navigasi dokumentasi Karivio. |
| **[ARCHITECTURE.md](./ARCHITECTURE.md)** | `DECIDED` | Arsitektur komponen, alur Dual-Mode, skema database, API contract, & OWASP Top 10. |
| **[DESIGN_SYSTEM.md](./DESIGN_SYSTEM.md)** | `DECIDED` | Standar visual, warna, tipografi, aturan *anti-cramped* 1 kolom, & struktur 10 menu. |
| **[DECISION_LOG.md](./DECISION_LOG.md)** | `DECIDED` | Rekaman 14 keputusan penting arsitektur, UX, keamanan, privasi UU PDP, migrasi PostgreSQL, kontainerisasi Docker, dan strategi Go-Live (`DL-001` – `DL-014`). |
