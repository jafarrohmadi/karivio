# Decision Log (ADR) — Karivio

**STATUS: DECIDED**

Dokumen ini mencatat seluruh Keputusan Arsitektur & Produk (*Architectural Decision Records / ADR*) penting yang diambil selama perancangan, audit keamanan, dan penyempurnaan UX **Karivio**.

---

## 📑 Daftar Keputusan Arsitektur & Produk

### DL-001: Arsitektur Zero-Sandi Portal Session (Tanpa Simpan Kredensial JobStreet/LinkedIn/Glints)
- **Status:** Accepted | **Tanggal:** 2026-11-16 | **Menggantikan:** —
- **Alternatif dipertimbangkan:** Menyimpan email & kata sandi JobStreet/LinkedIn pengguna secara terenkripsi di database server lalu menjalankan headless browser dari IP server. Ditolak karena memicu blokir OTP/2FA dan merusak kepercayaan pengguna.
- **Konteks:** Meminta pengguna memasukkan email dan kata sandi asli akun JobStreet, LinkedIn, atau Glints di dalam Web Dashboard menimbulkan dua masalah fatal: (1) menurunkan kepercayaan pengguna karena takut akun dibajak, dan (2) memicu pemblokiran *Suspicious Login / OTP / 2FA* ketika server mencoba login dari alamat IP pusat (apalagi mayoritas pengguna login menggunakan tombol *Continue with Google*).
- **Keputusan:** **Karivio TIDAK PERNAH meminta atau menyimpan kata sandi portal kerja pihak ketiga.** Pengiriman *Quick Apply / Easy Apply* ke JobStreet, LinkedIn, dan Glints dilakukan melalui **Ekstensi Chrome Karivio** yang berjalan di atas sesi login asli di browser Chrome pengguna sendiri.
- **Konsekuensi:** Mengurangi risiko pemblokiran akibat IP server asing dan tantangan OTP/SSO Google, serta meningkatkan kepercayaan pengguna. Risiko dari sisi kebijakan portal (pembatasan otomasi) tetap ada, sehingga ekstensi menerapkan kuota harian dan jeda acak ("Shield Anti-Ban").

---

### DL-002: Pemisahan Jelas Peran "Web Autopilot" vs "Ekstensi Chrome" (Dual-Mode)
- **Status:** Accepted | **Tanggal:** 2026-11-17 | **Menggantikan:** —
- **Alternatif dipertimbangkan:** Menggabungkan tombol bot server dan panduan ekstensi dalam satu halaman penuh kartu, atau memanggil `subprocess.Popen("main.py")` secara langsung dari server tanpa sesi.
- **Konteks:** Karena server tidak menyimpan kata sandi JobStreet/LinkedIn pengguna (per `DL-001`), fungsi tombol *"Jalankan Pengiriman"* di Web Dashboard harus jujur, transparan, dan tidak boleh mengalami *crash* `net::ERR_NAME_NOT_RESOLVED` akibat memanggil subproses browser tanpa sesi.
- **Keputusan:** Memisahkan kedua mode ke dalam **2 menu mandiri di sidebar** dengan peran yang saling melengkapi:
  1. **Menu `4. Web Autopilot` (`#tab-autoapply`)**: Berfungsi sebagai **Discovery & ATS Auto-Prep Engine** di sisi server. Menyaring lowongan yang cocok dengan target posisi & skor CV ATS ($\ge 92\%$), menyusun *Cover Letter* & jawaban *screening*, lalu mencatatnya ke tabel **Tracker Lamaran** dengan log aktivitas bersih (tanpa *Python traceback*).
  2. **Menu `Ekstensi Chrome` (`#tab-extension`)**: Berfungsi sebagai **1-Click Portal Submitter** di browser lokal pengguna untuk mengklik tombol *Lamar Cepat* di JobStreet, LinkedIn, dan Glints.
- **Konsekuensi:** Alur kerja menjadi 100% logis, bebas dari error *subprocess crash*, dan setiap halaman memiliki fokus yang jelas.

---

### DL-003: Penambahan Fitur "Isi via Link ATS" (`core/link_autofill.py`)
- **Status:** Accepted | **Tanggal:** 2026-11-17 | **Menggantikan:** —
- **Alternatif dipertimbangkan:** Hanya mendukung 3 portal utama (JobStreet, LinkedIn, Glints) dan meminta pengguna mengisi form eksternal secara manual.
- **Konteks:** Banyak perusahaan teknologi, multinasional, dan BUMN di Indonesia membagikan tautan formulir lamaran langsung di luar JobStreet/LinkedIn (seperti **Greenhouse**, **Lever**, **Workday**, **SmartRecruiters**, **Kalibrr**, **Dealls**, dan **Google Forms HRD**). Formulir jenis ini umumnya hanya membutuhkan Nama, Email, No. WhatsApp, CV PDF, dan jawaban esai.
- **Keputusan:** Membangun modul `core/link_autofill.py` dan endpoint `POST /api/links/autofill` serta menu khusus **`Isi via Link ATS` (`#tab-link`)**, dilengkapi dukungan konten skrip pada ekstensi Chrome untuk domain-domain ATS tersebut.
- **Konsekuensi:** Pengguna cukup menempelkan (*paste*) link lowongan atau memilih 1 dari 4 preset populer (*Greenhouse, Lever, Workday, Google Forms*), dan sistem langsung memetakan 18 field biodata + jawaban kuesioner AI serta mencatatnya otomatis ke **Tracker Lamaran**.
- **Catatan:** Beberapa ATS (mis. Workday) umumnya mewajibkan pembuatan akun, jadi dukungannya terbatas pada form tanpa login. Lamaran dari fitur ini dicatat berstatus `DRAFT` dan baru menjadi `APPLIED` setelah pengguna mengonfirmasi submit.

---

### DL-004: Tata Letak 1 Kolom Penuh (Full-Width Stack) & Pemecahan Panel Samping Menjadi Menu Baru
- **Status:** Accepted | **Tanggal:** 2026-11-17 | **Menggantikan:** Layout 2-kolom bersebelahan pada tab Profil, Autopilot, Link ATS, & Excel.
- **Alternatif dipertimbangkan:** Mempertahankan layout 2 kolom kiri-kanan dengan memperkecil ukuran huruf. Ditolak karena tetap terasa sempit dan melelahkan mata.
- **Konteks:** Menaruh beberapa kartu bersebelahan secara horizontal (misal: form *Data Pribadi* di kiri dan *Keahlian & Target Kata Kunci* di kolom sempit kanan, atau form input di kiri dan hasil di kanan) membuat tampilan terlihat sempit, dempet, dan melelahkan saat dibaca.
- **Keputusan:**
  1. Memecah bagian *Keahlian, Sertifikasi, Jabatan Sasaran, & Blacklist* keluar dari halaman Profil menjadi menu mandiri **`2. Keahlian & Target` (`#tab-targets`)**.
  2. Mengubah seluruh halaman form dan alat kerja (`#tab-profile`, `#tab-targets`, `#tab-autoapply`, `#tab-link`, `#tab-excel`) menjadi **tata letak vertikal 1 kolom penuh (`max-width: 1280px`)** dari atas ke bawah.
  3. Melonggarkan jarak antar elemen (`p-6 md:p-9`, `space-y-6`, sel tabel `py-4 px-5`, lebar sidebar `md:w-72`).
- **Konsekuensi:** Keterbacaan meningkat signifikan, tidak ada lagi kartu sempit yang berhimpitan di samping, dan pengguna fokus pada satu tugas di setiap menu.

---

### DL-005: Penguncian Tema "Tactile Daylight Mode" & Penghapusan Auto-Dark-Mode
- **Status:** Accepted | **Tanggal:** 2026-11-16 | **Menggantikan:** Auto-Dark-Mode berbasis `prefers-color-scheme: dark`.
- **Alternatif dipertimbangkan:** Memperbaiki satu per satu warna teks di mode gelap. Ditolak untuk fase saat ini agar fokus pada satu tema terang yang benar-benar matang dan konsisten.
- **Konteks:** Override CSS `html.dark` yang aktif otomatis mengikuti `prefers-color-scheme: dark` pada sistem operasi menyebabkan tabrakan kontras parah (teks gelap di atas kartu gelap dan latar belakang belang).
- **Keputusan:** Menghapus seluruh blok CSS `html.dark` dan fungsi `initTheme()` otomatis, serta mengunci antarmuka pada **Tactile Daylight Mode** (`#F8FAFC` Alabaster Canvas, `#FFFFFF` Pure White Surface, `#0F172A` Slate Ink, `#2563EB` Royal Blue Accent). Tema dikunci dengan `color-scheme: light` pada `<meta>` dan `:root`.
- **Konsekuensi:** Kontras warna selalu konsisten 100% di semua perangkat (macOS, Windows, iOS, Android) baik saat OS pengguna berada di mode terang maupun gelap.

---

### DL-006: Arsitektur 10 Menu Sidebar Gabungan (NextRole.my + Simplify.jobs + Teal HQ)
- **Status:** Accepted | **Tanggal:** 2026-11-16 | **Menggantikan:** Sidebar 5-tab datar tanpa pengelompokan.
- **Alternatif dipertimbangkan:** Navigasi tab atas horizontal. Ditolak karena jumlah fitur kerja (10 menu) membutuhkan pengelompokan vertikal yang jelas.
- **Konteks:** Navigasi dashboard membutuhkan keseimbangan antara pemantauan hasil (*CRM*), langkah persiapan (*Alur Autopilot 1–4*), dan alat pengisian instan tanpa membuat pengguna tersesat.
- **Keputusan:** Mengorganisasikan 10 menu sidebar menjadi **3 grup bernomor** dengan komponen terbaik dari kompetitor global:
  1. **Mini Console Card *"Run hari ini"* (Gaya NextRole.my)** di bagian paling atas sidebar untuk memantau kuota harian (`14 / 30`) dan status *Shield Anti-Ban*.
  2. **Kotak Ikon `28×28px` + Live Counter Badge + Centang Hijau `✓` (Gaya Simplify.jobs)** pada setiap item menu (`1. Pantau Lamaran`, `2. Alur Autopilot Langkah 1–4`, `3. Isi Form & Ekstensi`).
  3. **4 Kartu Metrik Tahapan Interaktif (Gaya Teal HQ)** di atas tabel Tracker yang langsung memfilter tabel ketika diklik.
- **Konsekuensi:** Pengguna baru langsung memahami urutan langkah 1–4 berkat nomor urut dan tanda centang `✓` yang menyala otomatis saat langkah selesai.

---

### DL-007: Strategi Go-Live Tahap Awal — Penyembunyian UI Pembayaran & Auto-PRO pada Registrasi Manual
- **Status:** Accepted | **Tanggal:** 2026-11-16 | **Menggantikan:** Paywall QRIS di depan pendaftaran.
- **Alternatif dipertimbangkan:** Membiarkan halaman harga tampil dengan harga Rp 0. Ditolak agar antarmuka awal lebih bersih dan langsung mengarahkan pengguna ke pendaftaran akun.
- **Konteks:** Untuk mempercepat peluncuran (*Go-Live*) dan akuisisi pengguna awal tanpa hambatan friksi pembayaran, pembayaran disembunyikan terlebih dahulu dan mengandalkan pendaftaran manual.
- **Keputusan:**
  1. Menyembunyikan seksi `#harga` pada Landing Page (`/`) dan tombol *Upgrade / QRIS Manual* pada Sidebar Dashboard (`/app`).
  2. Mengatur endpoint `POST /api/auth/register` agar setiap pengguna yang mendaftar langsung mendapatkan `tier="PRO"` (`PRO ⚡`).
  3. Mengizinkan halaman `/register` tetap dapat dibuka kapan saja meskipun di browser masih terdapat cookie sesi sebelumnya.
- **Konsekuensi:** Alur *onboarding* dari Landing Page &rarr; `/register` &rarr; `/app` berjalan instan tanpa *paywall*, namun seluruh infrastruktur QRIS manual di backend tetap utuh dan siap diaktifkan kembali kapan saja hanya dengan menghapus kelas `hidden`.
- **Kriteria Tinjau Ulang:** Aktifkan kembali pembayaran ketika mencapai target awal (misal: 100 pengguna aktif pertama atau tanggal target komersialisasi). Sebelum itu, definisikan kuota harian tier `FREE` (misal: 5 lamaran/hari) vs `PRO` (30–60 lamaran/hari).

---

### DL-008: Remediasi Menyeluruh OWASP Top 10 pada Server & Template
- **Status:** Accepted | **Tanggal:** 2026-11-16 | **Menggantikan:** —
- **Alternatif dipertimbangkan:** Mengandalkan validasi di sisi frontend saja. Ditolak karena seluruh endpoint API dapat dipanggil langsung dari luar browser.
- **Konteks:** Audit keamanan mengidentifikasi potensi risiko pada autentikasi, manipulasi harga, *path traversal* unduhan file, *Server-Side Request Forgery (SSRF)*, dan *Cross-Site Scripting (XSS)*.
- **Keputusan:** Menerapkan pengamanan berlapis di `server.py`, `core/auth.py`, `core/link_autofill.py`, dan `core/dashboard_page.py`:
  1. **Strict PBKDF2-SHA256 Verification ($\ge$ 600.000 iterasi)**: Menghapus seluruh *hardcoded fallback* kata sandi.
  2. **Scoped Login Rate Limiter**: Membatasi maksimal 5 gagal login per 5 menit berbasis kunci `f"{client_ip}:{email}"`.
  3. **Server-Side Price Catalog (`OFFICIAL_PRICES`) & Admin Header Guard (`X-Admin-Key`)**.
  4. **Path Sanitization & SSRF Guard (`validate_safe_external_url`)**: Memblokir akses ke IP privat/loopback/metadata pada `/api/links/autofill`.
  5. **HTML Escaping & Modern Security Headers**: Menerapkan `escapeHtml()` di seluruh template JS, menyuntikkan `nosniff`, `SAMEORIGIN`, `Strict-Transport-Security`, serta menghapus header usang `X-XSS-Protection`.
- **Konsekuensi:** Lulus pengujian otomatis di `tests/test_owasp_remediation.py`. Lihat `ARCHITECTURE.md` §5 untuk backlog A06–A10.

---

### DL-009: Resolusi URL Lowongan Sintetis (`getValidJobPortalUrl`)
- **Status:** Accepted | **Tanggal:** 2026-11-16 | **Menggantikan:** Penggunaan langsung `job.url` tanpa validasi pola sintetis.
- **Alternatif dipertimbangkan:** Menghapus seluruh data lowongan bawaan (*seed*). Ditolak agar pengguna baru/demo tetap bisa melihat contoh visualisasi pipeline CRM yang kaya.
- **Konteks:** Data lowongan bawaan (*seed data*) menggunakan URL sintetis seperti `https://id.jobstreet.com/job/95000119` yang menghasilkan *404 Not Found* jika pengguna mengklik tombol panah `&rarr;` di tabel atau tombol *"Buka di Portal Asli"* di dalam *Slide-Over Drawer*.
- **Keputusan:** Membuat fungsi helper `getValidJobPortalUrl(job)` di frontend yang mendeteksi pola URL sintetis dan secara cerdas mengarahkannya ke URL pencarian aktif yang valid di portal terkait (`id.jobstreet.com/id/jobs?keywords=...`, `linkedin.com/jobs/search/?keywords=...`, atau `glints.com/id/opportunities/jobs/explore?keyword=...`), sementara URL asli dari *Isi via Link ATS* tetap dibuka apa adanya. Helper hanya mengizinkan skema `http`/`https`; tautan eksternal memakai `rel="noopener noreferrer"`. Data seed ditandai sebagai demo.
- **Konsekuensi:** Nol tautan mati (*broken links* / 404) di seluruh tabel Tracker Lamaran dan *Slide-Over Drawer*.

---

### DL-010: Isolasi Konteks Profil & Data Multi-User (`user_id` & `get_profile_data(user=user)`)
- **Status:** Accepted | **Tanggal:** 2026-11-16 | **Menggantikan:** Pengambilan profil default tunggal tanpa parameter `user`.
- **Alternatif dipertimbangkan:** Menyimpan profil hanya di `localStorage` browser. Ditolak karena data akan hilang saat pengguna berganti perangkat atau membersihkan cache.
- **Konteks:** Beberapa endpoint sekunder (`/api/forms/fill-excel`, `/api/forms/fill-sample`, `/api/ai/draft-question`, `/api/applications/{job_id}/followup`, dan `/api/applications/export/excel`) awalnya memanggil `get_profile_data()` tanpa parameter `user`, dan tabel operasional membutuhkan kolom `user_id`.
- **Keputusan:** Menambahkan kolom `user_id` pada tabel operasional (`applied_jobs`, `qa_bank`, `pending_questions`, `generated_forms`, `activity_logs`), meneruskan objek `user = get_current_user(request)` ke seluruh pemanggilan `get_profile_data(user=user)` di `server.py`, serta memperbarui kartu Hero Profil, modal *Preview CV ATS*, dan generator *Cover Letter* agar selalu merender data milik pengguna yang sedang aktif.
- **Konsekuensi:** Setiap pengguna baru yang mendaftar melalui `/register` memiliki ruang kerja, CV ATS, surat lamaran, dan hasil pengisian Excel yang terpersonalisasi atas namanya sendiri.
- **Tindak lanjut:** Parameter `user` pada `get_profile_data` dibuat **wajib** (tanpa fallback ke profil demo untuk sesi terautentikasi). Tambahkan test isolasi: user B tidak boleh membaca `applied_jobs`, `qa_bank`, dan profil milik user A.

---

### DL-011: Isolasi Multi-Tenant Mutlak & Penghapusan Permanen (UU PDP No. 27/2022)
- **Status:** Accepted | **Tanggal:** 2026-11-17 | **Menggantikan:** —
- **Alternatif dipertimbangkan:** Soft-delete (penanda `is_deleted = 1`), isolasi di level database terpisah per tenant.
- **Konteks:** Sesuai UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (UU PDP), pengguna berhak atas privasi penuh atas resume, nomor kontak, serta riwayat pekerjaan mereka, termasuk hak penghapusan tuntas (*Right to be Forgotten*).
- **Keputusan:**
  1. Menegakkan filter `user_id` di setiap query CRUD pada tabel `applied_jobs`, `qa_bank`, `candidate_profile`, dan `generated_forms`.
  2. Menyediakan endpoint `POST /api/account/delete` yang mewajibkan konfirmasi kata sandi dan secara fisik menghapus seluruh baris data pengguna (Hard Delete tanpa sisa).
  3. Memvalidasi isolasi dengan test silang otomatis (`tests/test_multi_tenant_isolation.py`).
- **Konsekuensi:** Menghilangkan risiko kebocoran data antar-pengguna dan memenuhi persyaratan kepatuhan hukum Indonesia.

---

### DL-012: Transparansi Risiko Otomasi & Pembagian Tanggung Jawab Mode Kerja
- **Status:** Accepted | **Tanggal:** 2026-11-17 | **Menggantikan:** Klaim "100% aman anti-ban"
- **Alternatif dipertimbangkan:** Menyembunyikan risiko agar konversi beta tinggi, otomasi headless di sisi backend.
- **Konteks:** Portal lowongan (JobStreet, Glints, LinkedIn) secara rutin memperbarui sistem pendeteksi bot. Menjanjikan "keamanan 100%" adalah tidak realistis dan merusak kepercayaan pengguna.
- **Keputusan:**
  1. Menegaskan perbedaan peran: **Web Autopilot** di server hanya bertindak sebagai *Job Discovery & AI Prep Assistant* (menemukan lowongan & menyiapkan jawaban), sedangkan eksekusi klik *Lamar Cepat* dilakukan oleh **Ekstensi Chrome** di browser lokal pengguna.
  2. Menampilkan *Banner Transparansi & Kebijakan Risiko* di antarmuka onboarding dan Web Autopilot dengan anjuran batas wajar 15–25 lamaran per hari.
- **Konsekuensi:** Menjaga ekspektasi pengguna tetap realistis, meningkatkan kredibilitas produk, dan meminimalkan komplain saat portal melakukan pembaruan keamanan.

---

### DL-013: Migrasi Mesin Basis Data ke PostgreSQL (Menggantikan SQLite)
- **Status:** Accepted | **Tanggal:** 2026-11-17 | **Menggantikan:** SQLite (`applied_jobs.db`)
- **Alternatif dipertimbangkan:** Mempertahankan SQLite dengan WAL mode, MySQL/MariaDB.
- **Konteks:** Untuk skala produksi multi-user SaaS dan konkurensi tinggi (akses bersamaan antara dashboard web, ekstensi Chrome, dan bot worker), SQLite berisiko mengalami *database locked* saat transaksi paralel intensif.
- **Keputusan:**
  1. Migrasikan seluruh database utama ke **PostgreSQL 18** (database: `karivio`).
  2. Mengimplementasikan `ThreadedConnectionPool` (1–20 koneksi) dan kustom cursor `RealDictCursor` dengan dukungan kompatibilitas `RowDict` (akses berbasis key nama kolom dan indeks numerik).
  3. Menyediakan skrip migrasi otomatis [`core/migrate_to_postgres.py`](file:///Users/amartekadmin/Project/autoapply/core/migrate_to_postgres.py) yang memindahkan seluruh data eksisting (216 lamaran, 18 user, 35 Q&A, 17 profil, dan log) tanpa *downtime* atau kehilangan data.
- **Konsekuensi:** Mendukung konkurensi penulisan paralel multi-user, transaksi ACID penuh, dan indexing relational enterprise. Menambah dependensi `psycopg2-binary`.

---

### DL-014: Kontainerisasi Docker dan Docker Compose (Pola Arsitektur CrediQ)
- **Status:** Accepted | **Tanggal:** 2026-11-17 | **Menggantikan:** Standalone Host Process (`python server.py`)
- **Alternatif dipertimbangkan:** Menjalankan manual dengan Systemd di VM, atau serverless containers tanpa database lokal.
- **Konteks:** Menyesuaikan standar deployment produksi infrastruktur modern di workspace (seperti `crediq`), aplikasi Karivio memerlukan kontainerisasi terisolasi yang mengemas web server, dependensi sistem (libpq, gcc, ca-certificates), dan basis data PostgreSQL dalam satu orkestrasi `docker-compose.yml` (development) dan `docker-compose.prod.yml` (production).
- **Keputusan:**
  1. Membuat `Dockerfile` berbasis `python:3.11-slim` dengan healthcheck endpoint bawaan (`/api/bot/status`), entrypoint script (`docker-entrypoint.sh`), dan direktori volume persisten (`uploads`, `generated_forms`).
  2. Mengimplementasikan `docker-entrypoint.sh` yang secara otomatis menunggu ketersediaan PostgreSQL (`pg_isready`), memverifikasi/menginisialisasi skema tabel dari `init-db.sql`, dan menjalankan server ASGI `uvicorn`.
  3. Mengadopsi pola orkestrasi seperti CrediQ dengan `docker-compose.yml` (layanan `postgres:16-alpine` + `karivio-app`) dan `docker-compose.prod.yml` (resource limits CPU/RAM, restart policy `always`, dan logging rotasi `json-file`).
  4. Menyediakan skrip inisialisasi DDL mandiri `init-db.sql` di root direktori untuk bootstrap container PostgreSQL baru secara instan.
- **Konsekuensi:** Portabilitas aplikasi menjadi 100% konsisten di lingkungan lokal pengembang maupun server VPS/Cloud (AWS Lightsail, Tencent Cloud, DigitalOcean). Deploy dapat dilakukan satu perintah: `docker compose up -d`.

---
### DL-015: Perbaikan UX Halaman Depan dan Penyatuan Warna Brand
- **Status:** Accepted | **Tanggal:** 2026-12-02 | **Memperbarui:** nilai `Royal Blue #2563EB` pada catatan Tactile Daylight Mode
- **Alternatif dipertimbangkan:** Mengganti seluruh UI ke `#2563EB` sesuai dokumen lama, atau memperbarui dokumen mengikuti kode.
- **Konteks:** Dashboard (363 pemakaian), halaman auth, dan landing sudah memakai `#5B4DFB`; `#2563EB` tidak muncul di template mana pun. Landing juga berukuran 690 KB karena 4 screenshot ditanam sebagai base64 di HTML, padahal sekitar 72% trafik web Indonesia berasal dari HP (Statcounter, Des 2024) sementara produk membutuhkan Chrome di laptop/PC.
- **Keputusan:**
  1. Acuan warna brand adalah `#5B4DFB` (hover `#4A3CE8`, tint `#F3F2FF`, border `#DDD6FE`), sesuai `.kiro/steering/product.md`.
  2. Screenshot landing disajikan dari `/static/landing` (hanya folder itu yang di-mount; `static/templates` tetap privat) dengan cache 1 hari, bukan 1 tahun, karena nama file tidak memakai hash.
  3. Tagline hero "We Apply. You Interview." dipertahankan. CTA utama "Coba Gratis 7 Hari", dan pengunjung HP mendapat keterangan "butuh laptop/PC" serta tombol kirim link ke WhatsApp.
  4. Latar pemandangan (hero, Fitur, Harga, CTA akhir) dihapus agar sejalan dengan prinsip "fungsional, bukan dekorasi".
- **Konsekuensi:** HTML landing turun dari sekitar 690 KB menjadi sekitar 120 KB. Perubahan gambar landing harus mengganti nama file atau menunggu cache 1 hari. Latar pemandangan di section Fitur, Harga, dan CTA akhir juga dihapus. Lighthouse mobile: skor 65 menjadi 86 dan LCP 6,4 s menjadi 3,3 s.

---
### DL-016: Cover Letter AI per Lowongan dengan Cadangan Lokal
- **Status:** Accepted | **Tanggal:** 2026-12-03 | **Menggantikan:** template cover letter tetap di `core/link_autofill.py`
- **Alternatif dipertimbangkan:** Meminta Gemini menulis seluruh surat termasuk salam dan tanda tangan; mengirim profil lengkap ke Gemini; menebak posisi dari baris pertama teks lowongan seperti pada fitur AI Email Apply.
- **Konteks:** Pesaing (FastApply, AIApply, Simplify+) menjual cover letter AI per lowongan, sedangkan Karivio hanya mengisi nama perusahaan dan posisi ke template. Uji awal menunjukkan penebak perusahaan di `core/email_apply.py` terlalu rakus (menghasilkan "PT Acme Indonesia membutuhkan Tax Officer dengan"), yang di sebuah surat berarti salam yang salah.
- **Keputusan:**
  1. Gemini hanya menulis isi surat. Salam, penutup, dan tanda tangan dibuat lokal. Email dan nomor HP tidak dikirim ke Gemini.
  2. Teks AI dipakai hanya jika lolos pemeriksaan: tanpa placeholder, tanpa angka di luar profil atau lowongan, panjang 60 sampai 260 kata. Jika tidak, surat lokal dikembalikan dengan `fallback_reason`.
  3. Posisi hanya diambil dari label eksplisit ("Posisi:", "Role:", dll.), perusahaan berhenti di kata huruf kecil pertama, dan hasil deteksi ditampilkan agar pengguna bisa mengoreksinya. Nilai default aplikasi dianggap tidak diketahui.
  4. Paket TRIAL mendapat penyusun lokal (`can_gemini_ai` tetap tidak aktif). Kuota harian Gemini per tier yang sudah ada tetap berlaku.
- **Konsekuensi:** Pemeriksaan hanya menjaga angka, placeholder, dan panjang. Model masih bisa menambah kalimat yang terlalu bagus (misalnya "berhasil menyederhanakan proses"), sehingga UI meminta pengguna membaca ulang. Hasil autofill link kini memakai penyusun lokal yang sama, tanpa panggilan Gemini tambahan.

---
### DL-017: Kuota Gemini per Paket Ditegakkan di Satu Titik, dan Default Akun Baru UNPAID
- **Status:** Accepted | **Tanggal:** 2026-12-03
- **Alternatif dipertimbangkan:** Mengirim `user_id` dan `tier` lewat setiap fungsi AI; menegakkan kuota di tiap usecase.
- **Konteks:** Audit menemukan bahwa batas Gemini per pengguna ("10x / 80x / 150x per hari") hampir tidak berlaku. Tailor CV, latihan interview, dan jawaban screening memanggil Gemini tanpa `user_id`, sehingga hanya batas global 250 panggilan per hari yang berlaku. AI Email Apply tidak mengirim `tier`, sehingga pengguna Platinum dan VIP dibatasi 10 panggilan seperti Gold. Penghitung ada di memori satu proses, hilang saat restart dan tidak dibagi antar worker. Beberapa pemanggil juga memakai `normalize_tier()` yang mengabaikan masa berlaku langganan. Terpisah dari itu, kolom `users.tier` berdefault `PRO` dan parameter repositori berdefault `STANDAR`, sehingga pembuatan akun yang lupa menyebut tier akan menghasilkan akun berbayar gratis.
- **Keputusan:**
  1. Batas Gemini harian per paket (`gemini_daily_cap`) ada di `domain/entitlements.py`, satu-satunya sumber. Paket tanpa AI bernilai 0.
  2. `core.deps.get_current_user` mengikat pemanggil AI (pengguna dan paket yang sudah memperhitungkan masa berlaku) ke konteks request. `call_gemini_api` memakai konteks itu, dan paket dari sesi menang atas `tier` yang dikirim pemanggil. Panggilan tanpa pengguna ditolak (gagal tertutup) dan jatuh ke penyusun lokal.
  3. Hitungan memakai `rate_store` bersama (Redis bila `REDIS_URL` diatur), jendela bergulir 24 jam. Batas global dicek lebih dulu agar kuota pengguna tidak terpakai saat batas global sudah penuh.
  4. Migrasi 0003 mengubah default `users.tier` menjadi `UNPAID` (baris yang ada tidak diubah), dan default repositori menjadi `UNPAID`.
  5. Tes mengunci angka kuota dan batas portal di landing dan halaman pricing agar sama dengan batas di kode.
- **Konsekuensi:** Satu kolam Gemini per hari kini dipakai bersama oleh tailor CV, jawaban screening, Isi via Link (4 panggilan per tautan), email, cover letter, dan balas HRD. Pengguna Gold akan lebih cepat jatuh ke penyusun lokal daripada sebelumnya. Batas global (`GEMINI_GLOBAL_DAILY_CAP`, default 250) harus disesuaikan dengan jumlah pelanggan: jumlah batas per pengguna mudah melampauinya.

---
### DL-018: Dua Paket Dijual (Gold dan Platinum), VIP Segera Hadir
- **Status:** Accepted | **Tanggal:** 2026-12-03 | **Memperbarui:** katalog paket di `domain/billing.py`
- **Alternatif dipertimbangkan:** Menghapus VIP sepenuhnya; mempertahankan VIP sebagai paket volume tanpa layanan manusia; menjual review CV per sesi.
- **Konteks:** VIP menjanjikan onboarding dan review CV 1-on-1 lewat WhatsApp, yang tidak akan dikerjakan. Tanpa itu, VIP hanya menambah 30 lamaran per hari dan 70 panggilan Gemini untuk harga 50% lebih mahal, dan pada pemakaian penuh biaya Gemini-nya 86% sampai 122% dari harga. Belum ada pelanggan, jadi menarik paket tidak merugikan siapa pun.
- **Keputusan:**
  1. Hanya Gold (Rp49.000) dan Platinum (Rp99.000) yang bisa dibeli. VIP tampil sebagai "Segera Hadir" tanpa harga dan tanpa janji layanan di landing, halaman pricing, halaman daftar, dashboard, dan syarat dan ketentuan.
  2. Penegakannya di server: `quote_plan` menolak semua nama paket VIP dengan `PlanNotAvailableError` (HTTP 400, "segera hadir") untuk setiap pembeli. Tampilan hanya mengikuti.
  3. Entitlement VIP di `TIER_LIMITS` dan `tier_for_plan` tidak dihapus, sehingga admin masih bisa memberi tier VIP dan invoice lama tetap dihormati saat dikonfirmasi.
  4. Tautan lama `?plan=vip` diarahkan ke Platinum. Tombol "Kabari Saya" membuka WhatsApp admin dengan pesan terisi sebagai daftar tunggu manual.
  5. Interview AI hanya untuk Platinum (sesuai iklan), dan Red Flag, Salary Guard, serta Auto-Learn tidak lagi dijual sebagai fitur Platinum karena berjalan di ekstensi untuk semua paket.
- **Konsekuensi:** Garansi perpanjangan 30 hari kini hanya berlaku untuk Gold dan Platinum. Sebelum VIP dijual, tentukan isinya, harganya, dan batas Gemini yang menutup biaya, lalu hapus `COMING_SOON_TIERS` di `domain/billing.py` dan perbarui kartunya.

---
### DL-019: Integritas Database: Kunci per Pengguna, FK, Token Ter-hash, Penghapusan Lengkap
- **Status:** Accepted | **Tanggal:** 2026-12-03 | **Migrasi:** `0004_per_user_keys_and_integrity`
- **Alternatif dipertimbangkan:** PK surrogate UUID untuk `applied_jobs`; mengubah semua PK serial menjadi UUID; menghapus baris yatim di dalam migrasi.
- **Konteks:** `applied_jobs` berkunci `job_id` global dan `record_application` memakai `ON CONFLICT (job_id) DO UPDATE ... WHERE user_id = ...`. Dua pengguna yang melamar lowongan yang sama membuat baris pengguna kedua dibuang diam-diam (sukses dikembalikan, baris tidak tampil, kuota harian 0). Database tidak punya foreign key, sehingga baris yatim menumpuk. Token sesi dan reset password tersimpan polos. ID pengguna `usr_<ms>` bisa ditebak dan bisa bentrok. `core/multi_cv.py` kehilangan data pada penyimpanan bersamaan (hanya 9 dari 24 pengguna bertahan pada uji paralel). Penghapusan akun meninggalkan file hasil, data varian CV, dan menghapus catatan pembayaran. Banyak repositori punya cabang "semua pengguna" atau default `usr_demo`.
- **Keputusan:**
  1. PK `applied_jobs` menjadi `(user_id, job_id)`. `job_id` tetap kunci yang dilihat klien (API dan ekstensi), jadi surrogate UUID ditolak.
  2. ID baru memakai `uuid4().hex` (pengguna, link, email, app, hrsync, invoice). ID lama tidak diubah. PK serial dipertahankan karena semua kueri sudah dibatasi `user_id`.
  3. FK `ON DELETE CASCADE` ditambahkan `NOT VALID` (berlaku untuk baris baru, yatim lama ditoleransi). Migrasi tidak menghapus apa pun. Yatim dibersihkan hanya lewat `scripts/purge_orphans.py --apply` (default dry-run, `--keep-profile ID` untuk menyelamatkan profil).
  4. Token sesi dan reset disimpan sebagai SHA-256 di dalam `SessionRepository`. Token yang ada di-hash di tempat oleh migrasi, cookie lama tetap berlaku.
  5. Repositori memanggil `require_owner(user_id)` dan menolak pemilik kosong. Log tanpa pemilik disimpan dengan `user_id NULL`.
  6. `confirm_payment` hanya untuk PENDING, memakai `FOR UPDATE`, dan tidak menurunkan paket aktif yang lebih tinggi. `reject_payment` hanya untuk PENDING.
  7. Hapus akun: pembayaran dianonimkan (`user_id='deleted'`, nama, email, WA, catatan dikosongkan), bukan dihapus. File hasil di `generated_forms/`, varian CV, dan `referred_by` milik orang lain ikut dibersihkan.
  8. `multi_cv` memakai RLock proses dan `fcntl.flock`, tulis atomik.
- **Konsekuensi:** Deploy: jalankan `make migrate` sebelum restart (kode lama gagal di skema baru karena `ON CONFLICT (job_id)`). Retensi pembayaran anonim perlu dikonfirmasi ke akuntan. Belum ditangani: kolom TIMESTAMP tanpa zona waktu dengan `CURRENT_DATE` (reset kuota harian mengikuti zona waktu DB, UTC = 07:00 WIB), dan `bot_state` global di `core/deps.py` yang dipakai bersama semua pengguna.
---
### DL-020: Halaman Perkenalan (`/welcome`) Sesudah Daftar, dan Teks English Dashboard di File Terpisah
- **Status:** Accepted | **Tanggal:** 2026-12-03
- **Alternatif dipertimbangkan:** Modal onboarding di dalam dashboard; menulis terjemahan langsung di `dashboard.html`.
- **Konteks:** Akun baru langsung masuk dashboard yang kosong. Semua fitur (autofill, Excel, PDF ATS) bergantung pada profil, dan import CV butuh PIN brankas lebih dulu. Mode English dashboard masih menampilkan ratusan teks Indonesia.
- **Keputusan:**
  1. Sesudah daftar, pengguna diarahkan ke `/welcome` (atau `/en/welcome`): buat PIN, unggah CV (PDF/DOCX), lihat hasil, lalu mulai trial dan buka dashboard. Bisa dilewati. Halaman ini memakai endpoint yang sudah ada (`/api/profile/vault/unlock`, `/api/profile/import-cv`, `/api/billing/activate-trial`).
  2. Teks English tambahan ada di `templates/pages/dashboard_i18n_en.json` (teks persis, placeholder, tooltip, dan pola regex untuk pesan berisi angka), di-include ke dashboard dan digabung ke kamus lama.
  3. Ikon ekstensi dan logo popup/sidepanel memakai logo "K" yang sama dengan web.
- **Konsekuensi:** Paket tanpa Gemini (Unpaid/Trial) membaca CV dengan parser lokal, yang tidak mengenali pengalaman kerja; halaman perkenalan memberi tahu pengguna untuk menambahkannya manual. Isi yang dihasilkan (contoh jawaban interview lokal, label kolom Excel HRD) tetap berbahasa Indonesia karena itu konten, bukan teks antarmuka. Teks ekstensi juga masih Indonesia.
---
### DL-021: Ekstensi Masuk Otomatis dari Dashboard, Paket Ekstensi Dibangun per Server, Pendaftar Berbayar Lewat `/welcome`
- **Status:** Accepted | **Tanggal:** 2026-12-03
- **Alternatif dipertimbangkan:** `externally_connectable` (tidak didukung Firefox); memakai ulang token cookie dashboard (token dashboard ikut tercabut saat ekstensi logout, dan cookie httponly tidak bisa dibaca skrip).
- **Konteks:** Setelah memasang ekstensi, pengguna harus login lagi di sidepanel. ZIP di `/download/extension` adalah file buatan `make ext-zip` yang selalu mengarah ke `localhost:8000`, dan di build produksi content script tidak mengenali domain Karivio (`IS_KARIVIO` hanya localhost). Pendaftar yang memilih paket langsung ke halaman pricing tanpa menyiapkan profil.
- **Keputusan:**
  1. Saat dashboard terbuka dan ekstensi melaporkan belum masuk (atau masuk dengan akun lain), dashboard memanggil `POST /api/auth/extension-token` (wajib sesi cookie dan header `X-Karivio-Ext-Link: 1`, maks 10 per jam). Tokennya sesi tersendiri untuk ekstensi. Dashboard mengirimnya lewat `postMessage` ke content script di origin yang sama; background memeriksa token itu ke `/api/auth/me` situs pengirim sebelum menyimpannya, dan hanya menerima dari origin aplikasi Karivio.
  2. `core/extension_package.py` membangun ZIP Chrome/Firefox per origin server: origin lokal ditulis ulang ke origin itu, server publik memakai `PUBLIC_BASE_URL` (bukan header Host) dan izin localhost dibuang. `scripts/build_prod_ext.py` dan `scripts/build_firefox_ext.py` memakai modul yang sama.
  3. Ekstensi mengenali situs Karivio lewat daftar origin `KARIVIO_APP_ORIGINS` yang ikut ditulis ulang saat build.
  4. Pendaftaran dengan `?plan=gold|platinum` diarahkan ke `/welcome?plan=...`; tombol terakhir membuka checkout paket itu, tanpa memulai trial.
- **Konsekuensi:** ID add-on Firefox untuk build produksi kini sama dengan build lokal (`copilot@karivio.id`). Belum masalah karena add-on belum terbit di AMO, tetapi jangan diubah lagi setelah terbit.
