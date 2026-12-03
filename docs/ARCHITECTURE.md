# Architecture — Karivio Platform

**STATUS: DECIDED**

Dokumen ini mendefinisikan arsitektur teknis menyeluruh untuk **Karivio** (`autoapply`), mencakup pembagian tanggung jawab antara **FastAPI Web Backend**, **Single-Page Dashboard UI**, **Universal Link & Excel Solver**, serta **Chrome Extension Manifest V3**.

---

## 1. Peran & Pembagian Tanggung Jawab (Dual-Mode Architecture)

Salah satu masalah terbesar pada aplikasi *auto-apply* tradisional adalah meminta *username* dan *kata sandi* JobStreet/LinkedIn pengguna di server pusat, yang memicu pemblokiran OTP/2FA dan menurunkan kepercayaan pengguna. Karivio menyelesaikan masalah ini dengan **Arsitektur Dual-Mode Tanpa Simpan Kata Sandi Portal**:

```mermaid
flowchart TB
    subgraph Browser["Browser Pengguna (Lokal)"]
        UI["Web Dashboard (/app)\nCRM Tracker, CV ATS, Q&A, Link & Excel"]
        EXT["Karivio Chrome Extension (MV3)\nFloating Widget + DOM Autofill"]
        PORTAL["Tab Portal Kerja Aktif\n(JobStreet / LinkedIn / Glints / Greenhouse)"]
    end

    subgraph Server["Karivio FastAPI Backend (server.py)"]
        AUTH["Auth & Session Guard\n(PBKDF2-SHA256 + Rate Limiter)"]
        BOT["Web Discovery & ATS Prep Worker\n(run_bot_worker)"]
        AI["AI Drafter & Q&A Engine\n(core/ai_drafter.py)"]
        LINK["Universal Link ATS Solver\n(core/link_autofill.py)"]
        XLS["HR Biodata Excel Solver\n(core/excel_filler.py)"]
        DB[("PostgreSQL 18 Database\nkarivio (Port 5432)")]
    end

    UI <-->|"REST JSON + Cookie Session"| AUTH
    AUTH --> BOT & AI & LINK & XLS
    BOT & AI & LINK & XLS <--> DB
    EXT <-->|"Sync Profile, Q&A & Record Job"| AUTH
    EXT -->|"1-Click Autofill via Local Cookie"| PORTAL
```

### 1.1 Apa yang Hidup di Web Server (`server.py`)
1. **CRM Application Tracker & Analytics**: Menyimpan, memfilter, dan memvisualisasikan seluruh riwayat lamaran kerja lintas kanal (Tabel Rinci, Kanban Board, Slide-Over Drawer, & Funnel Konversi).
2. **CV ATS & Target Profile Engine**: Mengelola biodata kandidat, riwayat kerja, pendidikan S1, keahlian, kata kunci sasaran, dan *blacklist* anti-zonk.
3. **AI Questionnaire Drafter (`core/ai_drafter.py`)**: Menyusun jawaban profesional untuk pertanyaan *screening* HRD menggunakan kombinasi **Database Q&A Bank**, **model Gemini yang dikonfigurasi lewat `GEMINI_MODEL`** (default `gemini-2.5-flash`), dan **Local Context Engine**.
4. **Web Autopilot Discovery (`run_bot_worker`)**: Menyaring lowongan yang cocok dengan target posisi & skor CV ATS ($\ge 92\%$), menyiapkan paket *Cover Letter* & jawaban kuesioner, lalu memasukkannya ke tabel **Tracker Lamaran**.
5. **Universal Link ATS Solver (`core/link_autofill.py`)**: Menganalisis URL formulir rekrutmen publik (*Greenhouse, Lever, Workday, SmartRecruiters, Kalibrr, Dealls, Google Forms*) dan memetakan 18 field biodata + jawaban esai secara instan.
6. **Excel HR Biodata Filler (`core/excel_filler.py`)**: Membaca dan mengisi puluhan sel formulir `.xlsx` HRD perusahaan Indonesia (Astra, BCA, BUMN, ADS) dengan dukungan penuh pada *merged cells*.

### 1.2 Apa yang Hidup di Chrome Extension (`extension/`)
- **Eksekusi Quick Apply Berbasis Sesi Lokal**: Mengklik *Lamar Cepat / Easy Apply* di JobStreet, LinkedIn, dan Glints, serta mengisi formulir ATS publik (Greenhouse, Lever, Kalibrr, dll.) langsung di tab Chrome pengguna.
- **Zero Portal Credentials on Server**: Server Karivio **tidak pernah** meminta, menerima, atau menyimpan kata sandi portal kerja pihak ketiga.

---

## 2. Struktur Repositori & Modul Inti

```text
autoapply/
├── server.py                      # Entrypoint FastAPI Server, Middleware OWASP, & REST Endpoints
├── Dockerfile                     # Multi-stage container runner Python 3.11-slim
├── docker-compose.yml             # Orkestrasi lokal PostgreSQL 16 + Web App
├── docker-compose.prod.yml        # Konfigurasi produksi (resource limits & log rotation)
├── docker-entrypoint.sh           # Bootstrap script (tunggu DB siap, cek skema, jalankan uvicorn)
├── alembic.ini, migrations/      # Migrasi Alembic: satu-satunya sumber skema database (make migrate)
├── core/
│   ├── database.py                # Infrastruktur PostgreSQL: pool, get_conn, skema, wiring repository (db.users, db.applications, ...)
│   ├── templating.py              # Environment Jinja2 (StrictUndefined, autoescape mati: escape eksplisit dengan |e / |tojson)
│   ├── migrate_to_postgres.py     # Skrip migrasi 100% data dari SQLite lama ke PostgreSQL
│   ├── auth.py                    # Hashing PBKDF2-SHA256 (>= 600k iterasi), token sesi, & kode unik invoice
│   ├── landing_page.py            # Halaman publik (/) — Hero, Cara Kerja 3 Langkah, Dual-Mode, Keamanan
│   ├── auth_pages.py              # Halaman Autentikasi (/login, /register, /pricing)
│   ├── dashboard_page.py          # Single-Page Application (/app) — 10 Menu Sidebar & Full-Width Views
│   ├── ai_drafter.py              # Mesin penjawab kuesioner HRD & generator template WA Follow-up
│   ├── link_autofill.py           # Mesin pemetaan 18 field dari tautan ATS + proteksi SSRF (validate_safe_external_url)
│   ├── excel_filler.py            # Solver pengisi formulir biodata Excel (.xlsx) HRD
│   ├── recap_exporter.py          # Generator laporan rekapitulasi lamaran ke Excel (.xlsx)
│   └── seed_db.py                 # Seeder data awal untuk akun demo
├── extension/                     # Paket Ekstensi Chrome Manifest V3 (v2.0.0)
│   ├── manifest.json              # Konfigurasi izin host (JobStreet, LinkedIn, Glints, Greenhouse, Lever, dll.)
│   ├── background.js              # Service worker MV3 (koordinasi event & pencatatan lamaran ke backend)
│   ├── content.js                 # Floating widget "⚡ Karivio" & DOM form solver
│   ├── popup.html / popup.js      # UI popup status koneksi & 1-Click Autofill
│   └── sidepanel.html             # Panel samping pemantauan eksekusi
├── domain/                        # Entity dan aturan bisnis murni (contoh: billing), tanpa framework/DB
├── application/                   # Use case per tindakan + port (Protocol); lihat docs/CLEAN_ARCHITECTURE.md
├── infrastructure/adapters/       # Adapter yang memenuhi port memakai infrastructure/repositories/
├── handlers/                      # Lapisan HTTP: validasi request, otorisasi, memanggil service/repository (tanpa SQL)
├── schemas/                       # Model Pydantic request per fitur (RequestModel: abaikan field asing, null -> "")
├── services/                      # Logika bisnis murni tanpa FastAPI/DB (hr_message, career_guard, url_safety, job_discovery, biodata_template)
├── infrastructure/repositories/   # Seluruh SQL, satu kelas per entitas (users, sessions, profiles, applications, qa, payments, referrals, ...)
├── templates/                     # Template Jinja2 halaman (auth/, blog/, legal/, cv/, pages/): HTML tidak lagi di dalam string Python
└── tests/
    ├── unit/                      # pytest tanpa server/DB: services, schemas, template (make test-unit)
    ├── integration/               # pytest ke PostgreSQL lokal: repositories (make test-integration)
    ├── golden/                    # capture_pages.py + compare.py: bukti render halaman identik sebelum/sesudah refactor
    └── run_all_tests.py           # Suite end-to-end API + Playwright terhadap server hidup (KARIVIO_TEST_URL, make test)
```

---

### 2.1 Arah Dependensi
`handlers` memakai `schemas`, `services`, dan `infrastructure/repositories` (lewat `core.database.db`). `services` tidak mengimpor FastAPI maupun database; konfigurasi dan kunci API dikirim sebagai parameter. `repositories` hanya menerima objek `Database` untuk `get_conn()`.

## 3. Skema Database (`core/database.py`, `repositories/`)

Seluruh state aplikasi disimpan secara persisten di **PostgreSQL 18** (database: `karivio`, port `5432`) dengan *connection pool* (`ThreadedConnectionPool`) dan 8 tabel inti (ditambah tabel pendukung `payments` yang dinonaktifkan sementara di UI, lihat `DL-007`):

| Nama Tabel | Fungsi Utama | Kolom Kunci |
| :--- | :--- | :--- |
| `users` | Data akun pengguna terdaftar & tier akses | `id` (`user_id`), `email`, `full_name`, `password_hash`, `whatsapp`, `tier` (`PRO`/`FREE`) |
| `user_sessions` | Token sesi login HTTP-Only (`karivio_session`) | `token`, `user_id`, `expires_at`, `created_at` |
| `candidate_profile` | Profil CV ATS per pengguna (`1 akun = 1 profil mandiri`) | `id` (`user_id`), `full_name`, `email`, `phone`, `experiences_json`, `education_json`, `skills_json`, `target_keywords_json` |
| `applied_jobs` | Tabel CRM Tracker seluruh lamaran kerja | `job_id`, `user_id`, `platform`, `title`, `company`, `location`, `salary_range`, `url`, `status` (`DRAFT`/`APPLIED`/`REVIEWED`/`INTERVIEW`/`OFFER`/`REJECTED`), `interview_date`, `recruiter_name`, `notes` |
| `qa_bank` | Bank jawaban baku untuk kuesioner formulir HRD | `id`, `user_id`, `question`, `answer`, `category` |
| `pending_questions` | Pertanyaan baru dari formulir rekruter yang butuh konfirmasi | `id`, `user_id`, `question_text`, `options`, `user_answer`, `status` |
| `generated_forms` | Riwayat berkas Excel HRD yang telah diisi otomatis | `id`, `user_id`, `original_filename`, `output_filename`, `matched_count`, `created_at` |
| `activity_logs` | Log aktivitas sistem & umpan riwayat *Web Autopilot* | `id`, `user_id`, `source`, `event_type`, `message`, `created_at` |
| `payments` *(Nonaktif Sementara)* | Pencatatan invoice QRIS manual (lihat `DL-007`) | `invoice_no`, `user_id`, `plan_name`, `amount`, `unique_code`, `total_amount`, `status` |

Catatan integritas (`DL-019`, migrasi 0004): `applied_jobs` berkunci `(user_id, job_id)`; tabel milik pengguna punya FK `ON DELETE CASCADE` ke `users`; `user_sessions.token` dan `password_resets.token` disimpan sebagai SHA-256; ID baru memakai `uuid4().hex`. Baris yatim lama dibersihkan manual dengan `scripts/purge_orphans.py` (dry-run default, `--apply` untuk menghapus).

---

## 4. Kontrak Endpoint API Utama (`server.py`)

### 4.1 Autentikasi & Halaman Web
- `GET /` — Merender Landing Page publik (`core/landing_page.py`).
- `GET /login` & `GET /register` — Merender halaman masuk & pendaftaran akun baru (`core/auth_pages.py`).
- `GET /app` (alias `/dashboard`) — Merender aplikasi utama 10 menu (`core/dashboard_page.py`), dilindungi sesi `karivio_session`.
- `POST /api/auth/register` — Mendaftarkan akun baru dengan hash PBKDF2-SHA256 dan langsung memberikan akses `tier="PRO"` (selama fase Go-Live awal).
- `POST /api/auth/login` — Memverifikasi kredensial dengan *rate-limiter* anti-brute-force per kombinasi `IP + email`.

### 4.2 CRM Tracker & Follow-Up
- `GET /api/applications` — Mengambil daftar lamaran beserta agregasi jumlah per portal dan tahapan (`DRAFT`, `APPLIED`, `REVIEWED`, `INTERVIEW`, `OFFER`, `REJECTED`).
- `POST /api/applications/create` — Mencatat lamaran baru (dari manual input maupun ekstensi Chrome).
- `PATCH /api/applications/{job_id}` — Memperbarui status, jadwal interview, kontak HRD, dan catatan (alias lama: `POST /api/applications/{job_id}/status`, `POST /api/applications/{job_id}/update`).
- `GET /api/applications/{job_id}/followup` — Menghasilkan draf pesan *WhatsApp Follow-Up* yang dipersonalisasi sesuai profil kandidat aktif.
- `GET /api/applications/export/excel` — Mengekspor seluruh tabel lamaran ke berkas `.xlsx` rapi.

### 4.3 Profil CV ATS, Bank Jawaban AI, & Autopilot
- `GET /api/profile` & `POST /api/profile` — Membaca dan menyimpan biodata, pengalaman, pendidikan, keahlian, serta kata kunci sasaran milik user yang sedang login.
- `GET /api/questions/all`, `POST /api/questions/create`, `DELETE /api/questions/{id}` — Operasi CRUD pada Bank Jawaban Formulir.
- `POST /api/ai/draft-question` — Menghasilkan rekomendasi jawaban *screening* berbasis CV kandidat.
- `POST /api/bot/start`, `POST /api/bot/stop`, `GET /api/bot/status` — Mengontrol jalannya *Web Autopilot* dan menyuplai log aktivitas bersih (dengan filter anti-traceback).

### 4.4 Pengisi Formulir Instan (Link ATS & Excel HRD)
- `POST /api/links/autofill` — Menerima URL lowongan (*Greenhouse, Lever, Workday, Google Forms, dll.*), memvalidasi keamanan URL terhadap SSRF, mendeteksi metadata perusahaan/posisi, memetakan 18 field + jawaban kuesioner AI, dan otomatis mencatatnya ke `applied_jobs` dengan status awal `DRAFT`.
> **Kuota Gemini.** Batas harian per paket ada di `TIER_LIMITS[...]["gemini_daily_cap"]` (Gold 10, Platinum 80, VIP 150). `core.deps.get_current_user` mengikat pengguna dan paket aktif ke request, dan `core.ai_drafter.call_gemini_api` menghitung panggilan di `rate_store` bersama dengan jendela 24 jam bergulir. Tanpa pengguna terikat, Gemini tidak dipanggil.
- `POST /api/cover-letter/draft` — Menyusun cover letter untuk satu lowongan dari deskripsi yang ditempel (`core/cover_letter.py`). Paket dengan `can_gemini_ai` memakai Gemini untuk menulis isi surat; paket lain dan semua kegagalan memakai penyusun lokal dari data profil. Salam, penutup, dan tanda tangan selalu disusun lokal, email dan nomor HP tidak dikirim ke Gemini, dan teks AI ditolak bila memuat placeholder, angka di luar profil/lowongan, atau panjang tak wajar. Dibatasi 10 permintaan per 5 menit per pengguna.
- `POST /api/forms/fill-excel` & `POST /api/forms/fill-sample` — Mengisi berkas `.xlsx` HRD secara otomatis menggunakan profil kandidat aktif.
- `GET /api/forms/download/{filename}` — Mengunduh hasil berkas Excel terisi dengan validasi anti-*Path Traversal*.

---

## 5. Lapisan Keamanan (OWASP Top 10 Hardening)

Endpoint di `server.py` dan template `core/dashboard_page.py` telah diaudit terhadap kategori OWASP Top 10 berikut. Kategori yang belum tercakup dicatat di bawah.

1. **A01 — Broken Access Control & Path Traversal (Selesai)**:
   - Endpoint `/api/forms/download/{filename}` dan `/api/forms/fill-excel` memvalidasi `os.path.basename` dan memastikan path absolut berada di dalam direktori `OUTPUT_DIR`.
   - Endpoint konfirmasi pembayaran admin dilindungi header rahasia `X-Admin-Key`.
   - Tabel database memiliki kolom `user_id` untuk isolasi data antar-pengguna.
2. **A02 & A07 — Cryptographic & Authentication Failures (Selesai)**:
   - Kata sandi di-hash menggunakan `PBKDF2-HMAC-SHA256` dengan *random salt* 16-byte dan **600.000 iterasi**. Tidak ada *master backdoor* kata sandi.
   - Dilengkapi *Brute-Force Rate Limiter* (`LOGIN_RATE_LIMIT = 5` percobaan gagal dalam jendela 5 menit per `IP:email` &rarr; HTTP `429 Too Many Requests`).
3. **A03 — Injection & Cross-Site Scripting / XSS (Selesai)**:
   - Seluruh query database menggunakan *parameterized queries* (`%s` / `?`) yang divalidasi oleh `CursorWrapper` di `core/database.py`.
   - Seluruh output dinamis di tabel, kartu Kanban, dan *drawer* di-escape dengan fungsi `escapeHtml()`, serta URL lowongan divalidasi melalui `getValidJobPortalUrl()` dengan `rel="noopener noreferrer"`.
4. **A04 — Insecure Design / Anti-Price Tampering (Selesai)**:
   - Harga paket langganan diambil mutlak dari katalog server `OFFICIAL_PRICES`, mengabaikan nominal yang dikirim dari sisi klien.
5. **A05 — Security Misconfiguration (Selesai)**:
   - Middleware menyuntikkan header keamanan standar (`X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: strict-origin-when-cross-origin`, `Strict-Transport-Security: max-age=31536000; includeSubDomains`, `Permissions-Policy`). Header usang `X-XSS-Protection` telah dihapus.
6. **Cookie & Header — A05 Lanjutan (Selesai Sebagian / Rencana CSP)**:
   - Cookie sesi `karivio_session` menggunakan atribut `HttpOnly; SameSite=Lax` (atribut `Secure` dan `Content-Security-Policy` ketat tanpa *unsafe-inline* dijadwalkan pada **Rencana** deployment HTTPS produksi).
7. **CORS Ekstensi (Rencana)**:
   - Saat ini pengembangan lokal mengizinkan regex ekstensi Chrome; untuk rilis Chrome Web Store produksi, origin akan dikunci ke `chrome-extension://<EXTENSION_ID>` resmi dan menggunakan token API terpisah (`Bearer`), bukan cookie.
8. **A10 — Server-Side Request Forgery / SSRF (Selesai)**:
   - Endpoint `/api/links/autofill` (`validate_safe_external_url` di `core/link_autofill.py`) hanya menerima skema `http(s)` dan memblokir akses ke host/IP privat, loopback, maupun link-local metadata (`localhost`, `127.0.0.0/8`, `::1`, `169.254.0.0/16`, serta blok privat RFC1918).
9. **Backlog Keamanan (Rencana)**:
   - **A06** (Audit kerentanan dependensi otomatis via `pip-audit` di CI/CD), **A08** (Verifikasi integritas paket rilis ekstensi), dan **A09** (Pencatatan khusus *security event logging* & alerting).
10. **Password=<REDACTED_PASSWORD> Standard (Selesai)**:
    - Menggunakan `PBKDF2-HMAC-SHA256` dengan **$\ge$ 600.000 iterasi** di `core/auth.py`.

---

## 6. Arsitektur Kontainerisasi & Orkestrasi Docker (Pola CrediQ)

Sistem mengadopsi standar kontainerisasi multi-layanan yang setara dengan proyek `crediq`:

```mermaid
flowchart LR
    subgraph Host["Host Docker Engine"]
        COMPOSE["docker compose up -d"]
        V1[("Volume:\npostgres_data")]
        V2[("Volume:\nuploads_data")]
        V3[("Volume:\nforms_data")]
    end

    subgraph C1["Container: karivio-postgres (postgres:16-alpine)"]
        PG["PostgreSQL Server 16\nPort 5432"]
    end

    subgraph C2["Container: karivio-app (karivio-app:latest)"]
        ENTRY["docker-entrypoint.sh
(Wait DB, alembic upgrade head)"]
        UVICORN["FastAPI Uvicorn\n0.0.0.0:8000"]
    end

    COMPOSE --> C1 & C2
    C1 --- V1
    C2 --- V2 & V3
    INIT -.-> PG
    C2 ==>|"Health Dependency (pg_isready)"| C1
    ENTRY --> UVICORN
```

1. **`Dockerfile`**: Image berbasis `python:3.11-slim`, menyertakan `libpq-dev` dan `curl`, direktori volume `/app/uploads` & `/app/generated_forms`, serta healthcheck berkala ke `/api/bot/status`.
2. **`docker-entrypoint.sh`**: Memastikan koneksi PostgreSQL telah siap menerima koneksi (`max_retries = 30`), menjalankan `alembic upgrade head` (gagal = kontainer berhenti), lalu menjalankan `uvicorn server:app`.
3. **`docker-compose.yml`**: Orkestrasi standar untuk pengembangan lokal dengan deklarasi healthcheck `pg_isready` dan dependency `condition: service_healthy`.
4. **`docker-compose.prod.yml`**: Konfigurasi produksi dengan resource limits (1.5 CPU / 1GB RAM), restart policy `always`, dan rotasi logging JSON (`max-size: 20m`, `max-file: 5`).
5. **`migrations/`**: Migrasi Alembic (SQL eksplisit). `0001` adalah skema baseline, `0002` pembersihan data satu kali. `init-db.sql` dihapus karena bentuk tabelnya berbeda dari skema aplikasi dan membuat akun demo PRO.
