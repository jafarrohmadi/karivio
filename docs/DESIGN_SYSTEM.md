# Design System & UX Guidelines — Karivio

**STATUS: DECIDED**

Dokumen ini mendefinisikan standar desain visual, palet warna, tipografi, aturan jarak (*whitespace*), tata letak halaman, dan pengorganisasian **10 Menu Sidebar** pada aplikasi **Karivio**. Standar ini dirancang dengan menggabungkan praktik terbaik dari **Teal HQ**, **Simplify.jobs**, dan **NextRole.my**, serta dioptimalkan khusus agar **nyaman di mata dalam penggunaan berjam-jam (Anti-Eye-Strain & Anti-Cramped)**.

---

## 1. Filosofi Desain Inti

1. **Tactile Daylight Mode (Kenyamanan Mata Maksimal)**
   - Pencari kerja menggunakan dashboard di siang hari untuk membaca ratusan baris teks lowongan, mengedit CV, dan menyalin jawaban kuesioner.
   - Oleh karena itu, Karivio menggunakan latar kanvas **Alabaster Slate (`#F8FAFC`)** dengan permukaan kartu **Putih Bersih (`#FFFFFF`)** dan teks **Deep Slate Ink (`#0F172A`)**.
   - Tema dikunci dengan `<meta name="color-scheme" content="light">` dan `:root { color-scheme: light; }` agar mode gelap paksa browser tidak merusak kontras. Dark mode resmi (opt-in) masuk backlog.
2. **Satu Kolom Penuh untuk Form & Alat Kerja (No Cramped Side-by-Side Panels)**
   - **Aturan**: Form kerja disusun 1 kolom penuh (`max-width: 1280px`). Pengecualian: field pendek yang berpasangan secara logis (Nama Depan/Belakang, Bulan/Tahun) boleh 2 kolom *di dalam* satu kartu. Lebar input teks dibatasi $\pm$`720px` agar mudah dibaca.
   - Setiap fitur kerja memiliki **menu mandiri di sidebar** dan disusun secara vertikal dari atas ke bawah agar setiap bagian leluasa dibaca.
3. **Hirarki Fungsional, Bukan Dekorasi AI Generik**
   - Tidak ada gradien neon ungu-biru, tidak ada terminal hitam ala *hacker*, dan tidak ada jargon teknis robotik (*daemon, subprocess, dry-run, stdout*). Semua pesan menggunakan bahasa Indonesia profesional yang ramah.

---

## 2. 3 Kelompok Warna + Warna Status

Karivio menerapkan disiplin ketat **3 kelompok warna utama** ditambah badge status terdesaturasi:

| Peran | Nama Warna | Kode Hex | Penggunaan Utama |
| :--- | :--- | :--- | :--- |
| **Canvas & Surface** | Alabaster & Pure White | `#F8FAFC` / `#FFFFFF` | Latar belakang utama halaman (`#F8FAFC`) & kartu konten (`#FFFFFF`) dengan garis tepi `#E2E8F0`. |
| **Primary Ink** | Deep Slate & Muted Slate | `#0F172A` / `#64748B` | Judul utama, isi tabel, teks tombol sekunder (`#0F172A`), serta label pendamping & metadata (`#64748B`). |
| **Brand Accent** | Electric Indigo | `#5B4DFB` (Hover `#4A3CE8`) | Menu sidebar aktif, tombol CTA utama, kartu tahapan terpilih, *progress bar*, dan badge *highlight* (`#F3F2FF` tint, `#DDD6FE` border). Nilai ini dipakai dashboard, halaman auth, dan landing. |

### Warna Semantik Tahapan Lamaran (Desaturated Badges)
Digunakan khusus pada dropdown tahap tabel dan badge kartu untuk membedakan status tanpa membuat kartu berwarna-warni:
- **Draf (`DRAFT`)**: Zinc Tint (`bg-zinc-50 text-zinc-600 border-zinc-200`, garis putus-putus)
- **Terkirim (`APPLIED`)**: Slate Tint (`bg-slate-100 text-slate-700 border-slate-200`)
- **Ditinjau HRD (`REVIEWED`)**: Indigo Tint (`bg-indigo-50 text-indigo-700 border-indigo-200`)
- **Wawancara (`INTERVIEW`)**: Amber Tint (`bg-amber-50 text-amber-800 border-amber-200`)
- **Offering (`OFFER`)**: Emerald Tint (`bg-emerald-50 text-emerald-800 border-emerald-200`)
- **Belum Sesuai (`REJECTED`)**: Rose Tint (`bg-rose-50 text-rose-700 border-rose-200`)

---

## 3. Tipografi & Skala Keterbacaan

- **Font Utama (UI & Editorial)**: `'Plus Jakarta Sans'`, `-apple-system`, `sans-serif` dengan `letter-spacing: -0.015em`.
  - Judul Halaman (`h2`): `20px–24px` (`text-xl` / `text-2xl`), `font-extrabold` (`800`), `#0F172A`.
  - Judul Seksi Kartu (`h3`): `12px` (`text-xs`), `uppercase`, `tracking-wider`, `font-bold`, `#0F172A`.
  - Judul Lowongan di Tabel: `13px–14px`, `font-bold`, `#0F172A`.
  - Teks Isi & Formulir: `14px` (minimum), `leading-relaxed`. Metadata `#64748B` minimal `13px`. Verifikasi kontras $\ge$ 4.5:1 (WCAG AA).
- **Font Angka & Metrik (`mono`)**: `'JetBrains Mono'`, `monospace` dengan `font-variant-numeric: tabular-nums`.
  - Dipakai pada angka metrik kartu tahapan (`text-3xl font-extrabold`), counter kuota harian (`14 / 30`), rentang gaji, tanggal pengiriman, dan nomor *invoice*.

---

## 4. Sistem Jarak & Ruang Napas (Anti-Cramped Spacing)

Untuk mencegah elemen terlihat dempet atau sesak, seluruh halaman wajib mematuhi skala ruang napas berikut:

| Area Komponen | Standar Kelas Tailwind | Ukuran Aktual |
| :--- | :--- | :--- |
| **Lebar Sidebar Kiri** | `md:w-72 p-4 space-y-4` | Lebar `288px`, padding `16px`, jarak antar grup `16px` |
| **Item Menu Sidebar** | `padding: 8px 10px`, `.nav-ico` `28x28px` | Tinggi tombol nyaman diklik, jarak antar tombol `space-y-1` (`4px`) |
| **Area Konten Utama (`main`)** | `p-6 md:p-9 space-y-6` | Padding layar `24px` (mobile) hingga `36px` (desktop), `max-width: 1280px` |
| **Padding Internal Kartu** | `p-5` s/d `p-6`, `rounded-2xl` | Padding dalam kartu `20px–24px` dengan sudut membulat `16px` |
| **Jarak Antar Kartu Grid** | `gap-4` s/d `gap-6` | Jarak horizontal/vertikal antar kartu `16px–24px` |
| **Sel Baris Tabel (`td` / `th`)** | `py-4 px-5` | Padding vertikal baris `16px` & horizontal `20px` (tidak berhimpitan) |

---

## 5. Arsitektur Navigasi 10 Menu Sidebar

Sidebar dirancang menggabungkan pola **NextRole.my** (kartu konsol mini *"Run hari ini"* di puncak sidebar), **Simplify.jobs** (kotak ikon `28×28px` di kiri + *live counter pill* di kanan), dan **Teal HQ** (pengelompokan terstruktur).

```text
┌──────────────────────────────────────────────────────────┐
│  [KV] Karivio [ID] — We Apply. You Interview.            │
│  ┌────────────────────────────────────────────────────┐  │
│  │ ● Run hari ini                             14 / 30 │  │
│  │ ████████████░░░░░░░░░░░░░  Shield Anti-Ban         │  │
│  └────────────────────────────────────────────────────┘  │
│                                                          │
│  1. PANTAU LAMARAN                                [CRM]  │
│   [⊞] Tracker Lamaran                             (195)  │
│   [📅] Jadwal Interview                            (21)  │
│   [📊] Statistik & Funnel                       (10.8%)  │
│  ──────────────────────────────────────────────────────  │
│  2. ALUR AUTOPILOT                        [Langkah 1–4]  │
│   [1] Profil & CV ATS                            ✓ (96%) │
│   [2] Keahlian & Target                          ✓ (14)  │
│   [3] Bank Jawaban AI                            ✓ (16)  │
│   [4] Web Autopilot                              ✓ (Web) │
│  ──────────────────────────────────────────────────────  │
│  3. ISI FORM & EKSTENSI                        [1-Klik]  │
│   [🔗] Isi via Link ATS                           (URL)  │
│   [📄] Isi Biodata Excel                        (.xlsx)  │
│   [🌐] Ekstensi Chrome                         (Portal)  │
└──────────────────────────────────────────────────────────┘
```

### Detail Tata Letak per Menu:
1. **`Tracker Lamaran` (`#tab-dashboard`)**:
   - Baris atas: 4 Kartu Pintasan Alur Cepat (bisa disembunyikan).
   - Baris kedua: **4 Kartu Metrik Tahapan Interaktif** (*Total Terkirim*, *Ditinjau HRD*, *Panggilan Wawancara*, *Tawaran Kerja*). Mengklik salah satu kartu langsung memfilter isi tabel di bawahnya.
   - Baris ketiga: Filter portal (*Semua, JobStreet, LinkedIn, Glints*), *switcher* **Tabel vs Kanban**, pencarian instan, dan Tabel Rinci berpaginasi (15 baris/halaman).
   - Klik baris membuka **Slide-Over Drawer** di sisi kanan yang memuat Stepper Tahapan, Catatan HRD, *Template WhatsApp Follow-Up*, dan *Surat Lamaran Formal (Cover Letter)*.
2. **`Jadwal Interview` (`#tab-interviews`)**:
   - Grid 3 kolom (`gap-4`) kartu undangan wawancara terkonfirmasi dengan padding lega (`p-5`), menampilkan jam/tanggal, posisi, perusahaan, nama pewawancara, tombol **Detail & Catatan**, dan pintasan **Google Meet**.
3. **`Statistik & Funnel` (`#tab-analytics`)**:
   - Menampilkan rasio konversi *real-time* (*Tingkat Dipanggil Interview* & *Offering Rate*), 4 kartu persentase tahapan, dan *Segmented Visual Bar* yang lebarnya dihitung otomatis dari data aktual.
4. **`1. Profil & CV ATS` (`#tab-profile`)**:
   - Susunan **1 kolom penuh**: Kartu ringkasan kandidat + skor ATS (`96/100`), diikuti kartu *1. Data Pribadi & Kontak*, *2. Riwayat Pengalaman Kerja*, dan *3. Riwayat Pendidikan Formal*, serta modal **Preview CV ATS** siap cetak (`@media print`).
5. **`2. Keahlian & Target` (`#tab-targets`)**:
   - Menu mandiri **1 kolom penuh** (dipisahkan dari halaman Profil agar tidak berdesakan di samping): berisi *1. Daftar Keahlian & Sertifikasi Kompetensi* dan *2. Kata Kunci Pencarian & Pengecualian (Anti-Zonk Filter)*.
6. **`3. Bank Jawaban AI` (`#tab-qa`)**:
   - Tabel lebar penuh berisi daftar pertanyaan rekruter, kategori, dan jawaban baku, dilengkapi modal **Tambah Jawaban** dengan tombol **"Gunakan Rekomendasi AI"**.
7. **`4. Web Autopilot` (`#tab-autoapply`)**:
   - Susunan **1 kolom penuh atas-bawah**: Kartu *1. Parameter Pencarian Lowongan* di atas, diikuti kartu *2. Riwayat Aktivitas Web Autopilot* di bawah.
8. **`Isi via Link ATS` (`#tab-link`)**:
   - Susunan **1 kolom penuh atas-bawah**: Kartu input tautan + 4 tombol preset (*Greenhouse, Lever, Workday, Google Forms*) di atas, dan daftar 18 field hasil pemetaan AI di bawah (dicatat ke Tracker sebagai `DRAFT` hingga pengguna mengonfirmasi pengiriman).
9. **`Isi Biodata Excel` (`#tab-excel`)**:
   - Susunan **1 kolom penuh atas-bawah**: Kartu unggah berkas `.xlsx` / tombol contoh ADS di atas, kartu hasil pengisian & tombol unduh di tengah, dan tabel riwayat di bawah.
10. **`Ekstensi Chrome` (`#tab-extension`)**:
    - Menu mandiri untuk mengunduh paket `.zip` ekstensi, membaca 3 langkah panduan *Zero-Sandi & Anti-OTP*, serta membuka tab pencarian **JobStreet**, **LinkedIn**, dan **Glints** di browser lokal.

---

## 6. Navigasi Mobile (Responsive Breakpoint `md`)

Pada layar ponsel dan tablet kecil (`< 768px` / di bawah breakpoint `md`):
- Sidebar kiri (`#app-sidebar`) otomatis disembunyikan (`hidden md:flex`) agar tidak memakan ruang vertikal di atas konten utama.
- Sebagai gantinya, muncul **Mobile Top Header Bar (`header.md:hidden`)** yang lengket di puncak layar (`sticky top-0 z-40`), menampilkan logo **Karivio**, badge `PRO ⚡`, dan tombol **`Menu`** (`toggleMobileSidebar()`).
- Ketika pengguna memilih salah satu dari 10 menu di dalam drawer mobile, fungsi `switchTab(tabId)` secara otomatis menutup kembali drawer mobile sehingga layar langsung berfokus pada halaman yang dipilih.
