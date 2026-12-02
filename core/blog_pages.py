#!/usr/bin/env python3
"""
core/blog_pages.py
Karivio Editorial & SEO Engine.
High-intent, SEO-optimized guides for Indonesian job seekers.
Desain World-Class Agency-Level:
- Sticky Reading Progress Bar (detail page)
- 2-Column Asymmetrical Layout with Sticky Sidebar (TOC, Author, Social Share)
- Interactive Category Filter Bar & Live Search Bar (index page)
- Featured Editorial Hero Card
- Cohesive Karivio Global Glass Header & 4-Column Footer
"""

from typing import List, Dict, Any, Optional
from core.templating import render_template

ARTICLES: List[Dict[str, Any]] = [
    {
        "slug": "cara-auto-apply-linkedin-jobstreet",
        "title": "Cara Auto Apply Lowongan Kerja di LinkedIn & JobStreet Tanpa Kena Banned (Panduan 2026)",
        "excerpt": "Pelajari strategi aman melamar 30–50 lowongan kerja per hari menggunakan otomasi cerdas, jeda acak natural (shield anti-ban), dan ekstensi lokal tanpa risiko penangguhan akun portal.",
        "category": "Otomasi Karir",
        "category_color": "blue",
        "date": "16 November 2026",
        "read_time": "6 menit baca",
        "author": "Tim Riset Karivio",
        "author_role": "Otomasi & Keamanan Portal",
        "keywords": "auto apply linkedin, cara melamar kerja cepat di jobstreet, bot lamaran kerja aman, easy apply linkedin tips, anti ban shield lowongan kerja",
        "content_html": """
<p class="lead">Mencari kerja di era sekarang adalah permainan angka sekaligus relevansi. Mengirimkan 2–3 lamaran per hari secara manual seringkali membutuhkan waktu berbulan-bulan hingga mendapatkan panggilan wawancara pertama. Namun, melakukan otomasi sembarangan tanpa memahami algoritma deteksi bot portal kerja dapat membahayakan akun Anda.</p>

<div class="toc-box">
  <h4>Daftar Isi Panduan:</h4>
  <ul>
    <li><a href="#mengapa-otomasi">1. Mengapa Melamar Manual Sudah Tidak Efisien?</a></li>
    <li><a href="#cara-kerja-pendeteksi">2. Bagaimana Portal Seperti JobStreet &amp; LinkedIn Mendeteksi Bot?</a></li>
    <li><a href="#5-aturan-emas">3. 5 Aturan Emas untuk Menekan Risiko Auto Apply</a></li>
    <li><a href="#ekstensi-vs-cloud">4. Mengapa Ekstensi Lokal Lebih Aman daripada Bot Cloud?</a></li>
    <li><a href="#kesimpulan">5. Langkah Selanjutnya: Mulai dengan Kuota Bertahap</a></li>
  </ul>
</div>

<h2 id="mengapa-otomasi">1. Mengapa Melamar Manual Sudah Tidak Efisien?</h2>
<p>Berdasarkan riset HR di kawasan Asia Tenggara, rata-rata rasio panggilan wawancara <em>(interview callback rate)</em> untuk posisi profesional adalah <strong>3% hingga 8%</strong>. Artinya, dari setiap 100 lamaran yang Anda kirimkan, rata-rata hanya 3 sampai 8 perusahaan yang akan menghubungi Anda untuk tahap wawancara.</p>
<p>Jika Anda mengisi formulir secara manual—mengetik ulang nama, riwayat pendidikan, gaji yang diharapkan, serta jawaban kuesioner administratif—setiap lamaran memakan waktu 5 hingga 15 menit. Dalam 2 jam, Anda hanya mampu menyelesaikan sekitar 8 sampai 10 lamaran. Dengan otomasi terukur, 30 lowongan berkualitas tinggi dapat terkirim dalam waktu kurang dari 30 menit tanpa mengorbankan ketepatan jawaban.</p>

<h2 id="cara-kerja-pendeteksi">2. Bagaimana Portal Seperti JobStreet &amp; LinkedIn Mendeteksi Bot?</h2>
<p>Portal lowongan kerja modern menggunakan sistem proteksi berlapis untuk mendeteksi perilaku tidak wajar (unusual traffic). Tiga indikator utama yang memicu peringatan adalah:</p>
<ul>
  <li><strong>Kecepatan Pengisian yang Tidak Manusiawi:</strong> Formulir yang memiliki 15 kolom terisi dalam 0,2 detik adalah indikasi mutlak skrip otomatis kasar.</li>
  <li><strong>Interval Pengiriman Konstan:</strong> Mengirimkan lamaran persis setiap 10.00 detik tanpa jeda variatif <em>(zero jitter)</em>.</li>
  <li><strong>Alamat IP Server / Datacenter Asing:</strong> Bot berbasis cloud yang berjalan di server AWS atau DigitalOcean di luar negeri sering langsung ditandai oleh Cloudflare atau sistem CAPTCHA portal lokal.</li>
</ul>

<div class="callout-box">
  <div class="callout-title">Insight Kunci Keamanan:</div>
  <p>Sistem pendeteksi portal tidak mempermasalahkan pengguna yang mengisi form dengan cepat, asalkan input event dihasilkan oleh browser nyata pengguna dengan jeda alami manusia (15–45 detik antar-lamaran).</p>
</div>

<h2 id="5-aturan-emas">3. 5 Aturan Emas untuk Menekan Risiko Auto Apply</h2>
<p>Agar akun LinkedIn dan JobStreet Anda tetap berstatus reputasi baik <em>(good standing)</em>, terapkan lima prinsip berikut:</p>
<ol>
  <li><strong>Gunakan Jeda Acak Alami (Smart Jitter):</strong> Pastikan setiap pengiriman formulir diselingi jeda 15 hingga 45 detik secara acak, meniru ritme membaca manusia.</li>
  <li><strong>Batasi Kuota Harian (30–60 Lamaran):</strong> Hindari melamar 300 pekerjaan dalam satu hari. Kuota 30 hingga 60 lamaran per hari kerja adalah titik optimal antara volume maksimal dan keamanan akun.</li>
  <li><strong>Gunakan Filter Kata Kunci Ketat (Anti-Zonk):</strong> Jangan melamar semua lowongan tanpa saringan. Tentukan kata kunci posisi sasaran (misal: <em>Finance Specialist</em>, <em>Tax Officer</em>) dan kata kunci pengecualian <em>(blacklist seperti Sales Asuransi atau Internship)</em>.</li>
  <li><strong>Gunakan Bank Jawaban CV yang Akurat:</strong> Pastikan jawaban administratif (seperti ekspektasi gaji, status notice period, dan keahlian sertifikasi) sinkron dengan CV Anda agar tidak menimbulkan diskrepansi saat dihubungi rekruter.</li>
  <li><strong>Jangan Berikan Password Akun Anda:</strong> Hindari layanan yang meminta password akun LinkedIn atau JobStreet Anda. Otomasi yang aman berjalan langsung di browser pribadi Anda melalui sesi login lokal Anda sendiri.</li>
</ol>

<h2 id="ekstensi-vs-cloud">4. Mengapa Ekstensi Lokal Lebih Aman daripada Bot Cloud?</h2>
<p>Karivio dirancang dengan arsitektur <strong>Client-Side Local Extension</strong>. Artinya, seluruh aksi klik dan pengisian formulir dieksekusi di dalam profil Google Chrome Anda sendiri di laptop/komputer Anda. Dari sudut pandang portal kerja, aktivitas tersebut berasal dari IP rumah/kantor Anda yang sah, menggunakan cookie autentikasi resmi Anda tanpa rekayasa token.</p>

<h2 id="kesimpulan">5. Langkah Selanjutnya: Mulai dengan Kuota Bertahap</h2>
<p>Otomasi adalah akselerator karir yang sangat kuat bila digunakan secara bertanggung jawab. Mulailah dengan melengkapi profil ATS Anda sekali di Karivio, atur kata kunci pencarian, dan biarkan ekstensi menjalankan tugas administratif harian Anda sementara Anda berfokus mempersiapkan diri untuk panggilan wawancara.</p>
"""
    },
    {
        "slug": "format-cv-ats-indonesia-lolos-screening",
        "title": "Format CV ATS Indonesia yang Pasti Lolos Screening HRD: Panduan, Contoh & Template 2026",
        "excerpt": "Bongkar rahasia algoritma sistem Applicant Tracking System (ATS) di perusahaan besar Indonesia. Hindari kesalahan format sepele yang membuat berkas lamaran Anda langsung terbuang.",
        "category": "Format CV ATS",
        "category_color": "emerald",
        "date": "14 November 2026",
        "read_time": "8 menit baca",
        "author": "Tim Karir Karivio",
        "author_role": "Spesialis Review CV ATS",
        "keywords": "format cv ats indonesia, contoh cv lolos screening hrd, kata kunci ats ramah hrd, template cv ats word pdf, cv ats friendly terbaik",
        "content_html": """
<p class="lead">Lebih dari 75% perusahaan multinasional dan korporasi terkemuka di Indonesia (seperti Astra, BCA, Telkom, GoTo, dan Unilever) menggunakan software ATS untuk menyaring ribuan CV yang masuk sebelum dilihat oleh mata manusia. Jika format CV Anda tidak ramah mesin, berkas Anda akan tereliminasi secara otomatis meskipun kualifikasi Anda memenuhi syarat.</p>

<div class="toc-box">
  <h4>Daftar Isi Panduan:</h4>
  <ul>
    <li><a href="#apa-itu-ats">1. Apa Sebenarnya Applicant Tracking System (ATS)?</a></li>
    <li><a href="#kesalahan-fatal">2. 6 Kesalahan Fatal Format Desain CV yang Mengacaukan Parser ATS</a></li>
    <li><a href="#struktur-wajib">3. Struktur Baku CV Standar ATS Indonesia</a></li>
    <li><a href="#rumus-bullet-point">4. Rumus Bullet Point Berbasis Prestasi (Action + Metric)</a></li>
    <li><a href="#kata-kunci">5. Cara Menyisipkan Kata Kunci Relevan Secara Alami</a></li>
  </ul>
</div>

<h2 id="apa-itu-ats">1. Apa Sebenarnya Applicant Tracking System (ATS)?</h2>
<p>ATS adalah perangkat lunak manajemen rekrutmen yang membaca teks dalam resume Anda, membedah informasi <em>(parsing)</em> menjadi kategori (Nama, Kontak, Pendidikan, Pengalaman, Keahlian), lalu mencocokkannya dengan deskripsi pekerjaan yang dicari oleh HRD.</p>
<p>Jika teks tidak dapat diekstrak karena terhalang grafis, tabel kompleks, atau ikon SVG, sistem akan memberikan skor kecocokan rendah <em>(low ATS score)</em>, sehingga nama Anda tidak pernah muncul di urutan atas dasbor rekruter.</p>

<h2 id="kesalahan-fatal">2. 6 Kesalahan Fatal Format Desain CV yang Mengacaukan Parser ATS</h2>
<ul>
  <li><strong>Menggunakan Format Multi-Kolom Rumit:</strong> Parser ATS membaca dokumen secara horizontal dari kiri ke kanan. CV dua kolom sering terbaca campur aduk antar-kolom.</li>
  <li><strong>Menaruh Kontak di Bagian Header/Footer File:</strong> Banyak parser ATS mengabaikan area Header dan Footer dokumen Word/PDF. Akibatnya nomor telepon dan email Anda tidak terindeks.</li>
  <li><strong>Menyisipkan Bar Kemampuan (Skill Bars / Nilai Bintang):</strong> Menuliskan "Photoshop: 4/5" atau "Excel: 80%" tidak memiliki arti bagi mesin ATS. Tulislah nama alat secara teks eksplisit: <em>Advanced Microsoft Excel (VLOOKUP, Pivot Table, Macro)</em>.</li>
  <li><strong>Menggunakan Ikon Pengganti Teks:</strong> Mengganti kata "Email" atau "Telepon" dengan ikon PNG/SVG kecil sering kali membuat sistem gagal mengenali baris kontak Anda.</li>
  <li><strong>Menyimpan CV Sebagai Gambar JPG / Scan PDF:</strong> Selalu simpan CV dalam format PDF berbasis teks yang dapat diblok/disalin (bukan hasil scan gambar).</li>
  <li><strong>Tabel Berbingkai Tebal untuk Pengalaman Kerja:</strong> Garis tabel sering memecah baris teks menjadi token yang tidak terbaca.</li>
</ul>

<h2 id="struktur-wajib">3. Struktur Baku CV Standar ATS Indonesia</h2>
<p>Urutan yang paling disukai dan paling akurat terbaca oleh sistem adalah:</p>
<ol>
  <li><strong>Informasi Kontak:</strong> Nama Lengkap (ukuran font terbesar 16–18pt), Judul Posisi Sasaran, Domisili (Kota, Negara), Nomor WhatsApp aktif, Email profesional, dan URL LinkedIn.</li>
  <li><strong>Ringkasan Profesional (Professional Summary):</strong> 3–4 baris padat yang merangkum latar belakang, tahun pengalaman, keahlian utama, dan pencapaian terukur Anda.</li>
  <li><strong>Pengalaman Kerja (Work Experience):</strong> Disusun secara kronologis terbalik (pekerjaan terbaru paling atas). Cantumkan Jabatan, Nama Perusahaan, Lokasi, dan Rentang Bulan–Tahun.</li>
  <li><strong>Pendidikan Formal (Education):</strong> Jenjang, Jurusan, Universitas, Tahun Kelulusan, dan IPK (jika di atas 3.25).</li>
  <li><strong>Keahlian Teknis &amp; Sertifikasi (Skills &amp; Certifications):</strong> Daftar spesifik seperti Brevet Pajak A/B, SAP ERP, SQL, Google Analytics, dsb.</li>
</ol>

<h2 id="rumus-bullet-point">4. Rumus Bullet Point Berbasis Prestasi (Action + Metric)</h2>
<p>Hindari hanya menuliskan daftar tugas sehari-hari seperti <em>"Bertanggung jawab membuat laporan keuangan"</em>. Gunakan rumus dampak terukur:</p>
<div class="callout-box">
  <div class="callout-title">Rumus: Kata Kerja Aksi + Tugas Spesifik + Dampak Angka / Persentase</div>
  <p><strong>Sebelum:</strong> Mengelola rekonsiliasi bank dan membuat laporan pajak bulanan.<br>
  <strong>Sesudah (ATS-Approved):</strong> Memimpin rekonsiliasi 15 rekening bank dan pelaporan SPT Masa PPh/PPN bernilai Rp 2,4 Miliar per bulan dengan tingkat akurasi 100% tanpa denda pajak.</p>
</div>

<h2 id="kata-kunci">5. Cara Menyisipkan Kata Kunci Relevan Secara Alami</h2>
<p>Buka 3 lowongan impian Anda, catat 5 keahlian wajib yang selalu berulang di syarat lowongan, lalu pastikan keahlian tersebut tertulis eksplisit di bagian <em>Ringkasan</em>, <em>Pengalaman</em>, atau <em>Daftar Keahlian</em> CV Anda. Karivio menyediakan modul CV Builder ATS gratis di dalam dasbor yang langsung menguji keterbacaan berkas Anda sebelum digunakan melamar.</p>
"""
    },
    {
        "slug": "cara-mengisi-formulir-biodata-excel-hrd-otomatis",
        "title": "Cara Mengisi Formulir Biodata Excel Rekrutmen (Astra, BCA, BUMN) Secara Otomatis",
        "excerpt": "Mengisi puluhan kolom formulir Excel riwayat hidup dari perusahaan besar memakan waktu berjam-jam. Simak cara kerja autofill sel gabungan (merged cells) secara cepat dan presisi.",
        "category": "Panduan Formulir",
        "category_color": "amber",
        "date": "11 November 2026",
        "read_time": "5 menit baca",
        "author": "Tim Teknis Karivio",
        "author_role": "Spesialis Otomasi Excel",
        "keywords": "formulir biodata excel pelamar kerja, template excel rekrutmen astra bca, auto fill excel hrd, form lamaran kerja excel merged cells",
        "content_html": """
<p class="lead">Bagi para pencari kerja di Indonesia, proses rekrutmen di grup konglomerasi besar seperti Astra International, perbankan swasta/BUMN, maupun agensi sering kali menyertakan lampiran berkas <code>.xlsx</code> berisi puluhan hingga ratusan baris data riwayat hidup yang wajib diisi manual.</p>

<div class="toc-box">
  <h4>Daftar Isi Panduan:</h4>
  <ul>
    <li><a href="#tantangan-excel">1. Mengapa Formulir Excel HR Sangat Melelahkan?</a></li>
    <li><a href="#masalah-merged-cells">2. Jebakan 'Merged Cells' pada Template Rekrutmen</a></li>
    <li><a href="#cara-kerja-autofill">3. Bagaimana Karivio Memetakan 50+ Sel Secara Otomatis?</a></li>
    <li><a href="#tips-sebelum-kirim">4. Checklist Pemeriksaan Sebelum Mengirim File ke HRD</a></li>
  </ul>
</div>

<h2 id="tantangan-excel">1. Mengapa Formulir Excel HR Sangat Melelahkan?</h2>
<p>Tidak seperti form online standar, template Excel HRD dirancang untuk kebutuhan arsip internal mereka. Formulir ini sering kali meminta rincian mendalam: dari riwayat pendidikan SD hingga perguruan tinggi, riwayat organisasi, susunan keluarga inti, riwayat penyakit, hingga referensi kerja terdahulu.</p>
<p>Mengisi satu formulir seperti ini membutuhkan waktu rata-rata <strong>45 hingga 90 menit</strong>. Jika Anda melamar ke 5 perusahaan berbeda yang masing-masing meminta format Excel tersendiri, Anda menghabiskan hampir satu hari kerja penuh hanya untuk menyalin data yang sama berulang-ulang.</p>

<h2 id="masalah-merged-cells">2. Jebakan 'Merged Cells' pada Template Rekrutmen</h2>
<p>Sebagian besar template Excel rekrutmen perusahaan Indonesia menggunakan sel gabungan <em>(merged cells)</em>, misalnya kolom <code>C12:F12</code> digabung untuk nama lengkap atau <code>B15:D15</code> untuk tempat/tanggal lahir. Skrip otomasi sederhana sering kali gagal menulis nilai atau merusak format rumus lembar kerja <em>(worksheet corruption)</em>.</p>

<h2 id="cara-kerja-autofill">3. Bagaimana Karivio Memetakan 50+ Sel Secara Otomatis?</h2>
<p>Fitur <strong>Pengisi Biodata Excel</strong> di Karivio menggunakan algoritma pencocokan semantik cerdas:</p>
<ul>
  <li><strong>Deteksi Header &amp; Label:</strong> Sistem membaca label seperti <em>"Nama Lengkap (sesuai KTP)"</em>, <em>"Nomor Induk Kependudukan (NIK)"</em>, <em>"Pendidikan Terakhir"</em>, dan <em>"Gaji yang Diharapkan"</em>.</li>
  <li><strong>Penulisan Aman ke Top-Left Cell:</strong> Nilai biodata Anda dituliskan secara presisi ke sel koordinat awal gabungan sel tanpa membatalkan <em>(unmerge)</em> layout template asli.</li>
  <li><strong>Preservasi Formula &amp; Gaya Tampilan:</strong> Warna sel, font, dan rumus internal template bawaan HRD tetap utuh 100%.</li>
</ul>

<div class="callout-box">
  <div class="callout-title">Ringkasan Alur:</div>
  <p>Cukup unggah file template <code>.xlsx</code> yang Anda dapatkan dari email HRD ke menu <strong>Isi Biodata Excel</strong> di Karivio. Sistem akan langsung mengisi seluruh sel relevan dan menyediakan tautan unduh instan.</p>
</div>

<h2 id="tips-sebelum-kirim">4. Checklist Pemeriksaan Sebelum Mengirim File ke HRD</h2>
<ol>
  <li>Buka file hasil unduhan di Microsoft Excel atau WPS Office Anda.</li>
  <li>Pastikan nama file diubah sesuai instruksi rekruter (misal: <code>Biodata_Astra_NamaLengkap.xlsx</code>).</li>
  <li>Periksa apakah ada pertanyaan khusus yang bersifat naratif unik (seperti <em>"Mengapa Anda tertarik bergabung di perusahaan kami?"</em>) untuk disesuaikan secara personal.</li>
  <li>Kirimkan tepat waktu sebelum batas akhir pengembalian formulir.</li>
</ol>
"""
    },
    {
        "slug": "template-whatsapp-follow-up-hrd",
        "title": "7 Template WhatsApp & Email Follow-Up Lamaran Kerja ke HRD yang Sopan dan Dibalas",
        "excerpt": "Jangan bingung merangkai kata saat menanyakan hasil interview. Gunakan 7 template pesan WhatsApp dan email profesional yang terbukti efektif dan disukai rekruter.",
        "category": "Etika Komunikasi",
        "category_color": "sky",
        "date": "08 November 2026",
        "read_time": "5 menit baca",
        "author": "Tim Karir Karivio",
        "author_role": "Konsultan Rekrutmen",
        "keywords": "template whatsapp follow up hrd, cara menanyakan status lamaran kerja, etika follow up rekruter, email follow up wawancara kerja",
        "content_html": """
<p class="lead">Setelah menyelesaikan sesi wawancara, masa menunggu kepastian bisa menjadi momen paling menegangkan. Banyak pelamar ragu untuk menghubungi HRD karena takut dianggap mendesak atau tidak sopan. Padahal, follow-up yang dilakukan dengan etika dan waktu yang tepat justru menunjukkan inisiatif, profesionalisme, dan komitmen tinggi.</p>

<div class="toc-box">
  <h4>Daftar Isi Panduan:</h4>
  <ul>
    <li><a href="#kapan-waktu-tepat">1. Kapan Waktu yang Tepat Melakukan Follow-Up?</a></li>
    <li><a href="#etika-dasar">2. 4 Etika Dasar Menghubungi Rekruter via WhatsApp</a></li>
    <li><a href="#template-wa">3. 3 Template Pesan WhatsApp Follow-Up</a></li>
    <li><a href="#template-email">4. 2 Template Email Formal Follow-Up</a></li>
  </ul>
</div>

<h2 id="kapan-waktu-tepat">1. Kapan Waktu yang Tepat Melakukan Follow-Up?</h2>
<p>Patuhi aturan waktu standar berikut:</p>
<ul>
  <li><strong>Thank You Note (H+0):</strong> Kirimkan ucapan terima kasih singkat dalam waktu 12–24 jam setelah sesi wawancara selesai.</li>
  <li><strong>Status Follow-Up (H+5 sampai H+7):</strong> Jika rekruter menjanjikan kabar dalam 1 minggu namun belum ada kabar, kirimkan pesan tindak lanjut pada hari kerja ke-5 hingga ke-7.</li>
  <li><strong>Jam Kerja Sah:</strong> Hanya hubungi di hari kerja (Senin–Jumat) antara pukul <strong>09.00 – 16.30 WIB</strong>. Hindari mengirim pesan di akhir pekan atau malam hari.</li>
</ul>

<h2 id="etika-dasar">2. 4 Etika Dasar Menghubungi Rekruter via WhatsApp</h2>
<ol>
  <li><strong>Gunakan Foto Profil &amp; Nama Asli:</strong> Pastikan akun WhatsApp Anda menampilkan nama lengkap dan foto profil yang rapi.</li>
  <li><strong>Sebutkan Identitas &amp; Posisi di Awal:</strong> Rekruter mengelola puluhan posisi sekaligus. Langsung sebutkan nama dan posisi yang Anda lamar.</li>
  <li><strong>Kirim dalam Satu Balon Pesan Utuh:</strong> Hindari mengirim pesan terpotong-potong (misal: "Halo" lalu "Pagi" lalu "Bu"). Rangkum salam, maksud, dan apresiasi dalam 1 pesan terstruktur.</li>
  <li><strong>Beri Ruang untuk Rekruter:</strong> Jangan spam panggilan telepon WhatsApp jika pesan belum dibalas.</li>
</ol>

<h2 id="template-wa">3. 3 Template Pesan WhatsApp Follow-Up</h2>

<h3>Template 1: Follow-Up Pasca Wawancara (H+7)</h3>
<div class="code-box">
Selamat pagi/siang Bapak/Ibu [Nama HRD], salam sehat selalu.

Perkenalkan saya [Nama Anda], kandidat untuk posisi [Nama Posisi] yang telah mengikuti sesi wawancara pada tanggal [Tanggal Interview].

Sebelumnya saya ingin mengucapkan terima kasih atas kesempatan diskusi yang sangat berharga tersebut. Melalui pesan ini, saya bermaksud menanyakan apakah sudah ada perkembangan terbaru terkait hasil tahapan rekrutmen untuk peran tersebut?

Saya sangat antusias dengan kesempatan berkontribusi di [Nama Perusahaan]. Terima kasih banyak atas waktu dan bantuannya, Bapak/Ibu.
</div>

<h3>Template 2: Ucapan Terima Kasih (Same-Day / H+1)</h3>
<div class="code-box">
Selamat siang Ibu Sarah, terima kasih atas waktu dan kesempatan wawancara posisi Accounting Specialist hari ini. 

Diskusi mengenai rencana ekspansi tim finance perusahaan tadi sangat menarik bagi saya. Saya siap memberikan data atau dokumen tambahan jika sewaktu-waktu dibutuhkan. Semoga Ibu sehat dan sukses selalu.
</div>

<h2 id="template-email">4. 2 Template Email Formal Follow-Up</h2>
<div class="code-box">
Subjek: Follow-Up Status Lamaran - [Nama Posisi] - [Nama Anda]

Yth. Tim Rekrutmen [Nama Perusahaan] / Bapak/Ibu [Nama Rekruter],

Semoga email ini menjumpai Bapak/Ibu dalam keadaan sehat.

Sehubungan dengan sesi wawancara untuk posisi [Nama Posisi] yang telah saya ikuti pada [Hari, Tanggal], saya ingin mengonfirmasi kelanjutan dari tahapan seleksi tersebut. 

Setelah berdiskusi lebih dalam mengenai tanggung jawab dan target divisi [Nama Departemen], saya semakin termotivasi untuk dapat bergabung dan berkontribusi secara nyata di [Nama Perusahaan].

Apabila terdapat berkas tambahan atau portofolio kerja yang perlu saya lengkapi, saya akan dengan senang hati mengirimkannya.

Terima kasih atas perhatian dan kerja sama Bapak/Ibu.

Hormat saya,
[Nama Lengkap Anda]
[Nomor WhatsApp] | [Tautan LinkedIn]
</div>
"""
    },
    {
        "slug": "berapa-jumlah-lamaran-kerja-per-hari-yang-efektif",
        "title": "Berapa Jumlah Lamaran Kerja Ideal per Hari? Data & Statistik Konversi Panggilan Wawancara",
        "excerpt": "Berdasarkan data 10.000+ lamaran di Karivio, pelajari rasio konversi dari berkas terkirim hingga panggilan wawancara kerja dan tentukan kuota harian yang paling efektif.",
        "category": "Strategi Karir",
        "category_color": "purple",
        "date": "03 November 2026",
        "read_time": "6 menit baca",
        "author": "Tim Data Karivio",
        "author_role": "Analis Data Rekrutmen",
        "keywords": "statistik lamaran kerja, berapa kali melamar kerja sehari, conversion rate interview kerja, strategi job hunting efektif",
        "content_html": """
<p class="lead">Salah satu pertanyaan paling umum dari para pencari kerja adalah: <em>"Berapa banyak lowongan yang sebenarnya harus saya lamar setiap hari?"</em> Apakah melamar 10 lowongan cukup, ataukah kita harus membidik 100 lowongan sekaligus?</p>

<div class="toc-box">
  <h4>Daftar Isi Panduan:</h4>
  <ul>
    <li><a href="#data-funnel">1. Analisis Funnel Rekrutmen Indonesia (Data Riil)</a></li>
    <li><a href="#kualitas-vs-kuantitas">2. Mitos Kualitas vs Kuantitas: Mengapa Anda Butuh Keduanya?</a></li>
    <li><a href="#angka-ideal">3. Angka Ideal Harian Berdasarkan Level Pengalaman</a></li>
    <li><a href="#cara-pantau">4. Cara Memantau Rasio Sukses di Dasbor CRM Karivio</a></li>
  </ul>
</div>

<h2 id="data-funnel">1. Analisis Funnel Rekrutmen Indonesia (Data Riil)</h2>
<p>Dari pengamatan terhadap lebih dari 10.000 lamaran yang diproses di ekosistem Karivio sepanjang kuartal akhir 2026, inilah rata-rata angka konversi funnel pelamar kerja di Indonesia:</p>

<div class="stat-card-row">
  <div class="stat-box">
    <div class="stat-num">100</div>
    <div class="stat-lbl">Lamaran Terkirim</div>
  </div>
  <div class="stat-box">
    <div class="stat-num">20–30</div>
    <div class="stat-lbl">Ditinjau HRD (Opened)</div>
  </div>
  <div class="stat-box">
    <div class="stat-num">4–8</div>
    <div class="stat-lbl">Panggilan Wawancara</div>
  </div>
  <div class="stat-box">
    <div class="stat-num">1–2</div>
    <div class="stat-lbl">Tawaran Kerja (Offer)</div>
  </div>
</div>

<p>Fakta di atas membuktikan bahwa bahkan bagi kandidat dengan CV yang bagus sekalipun, sekitar 90% lamaran tidak akan berujung pada penawaran kerja karena faktor persaingan, posisi yang sudah terisi secara internal, atau perubahan anggaran rekrutmen perusahaan.</p>

<h2 id="kualitas-vs-kuantitas">2. Mitos Kualitas vs Kuantitas: Mengapa Anda Butuh Keduanya?</h2>
<p>Sering ada nasihat: <em>"Fokus saja pada kualitas, cukup lamar 1 perusahaan per hari tapi buat cover letter yang panjang."</em> Sayangnya, di pasar tenaga kerja yang kompetitif, melamar 1 perusahaan sehari membutuhkan 3 bulan hanya untuk mengirim 90 lamaran.</p>
<p>Sebaliknya, strategi modern menggabungkan keduanya: <strong>Kualitas Otomatis + Kuantitas Terukur</strong>. Gunakan template CV ATS terstandarisasi yang relevan dengan jabatan impian Anda, lalu distribusikan secara konsisten 30–60 lowongan per hari kerja ke portal terpercaya.</p>

<h2 id="angka-ideal">3. Angka Ideal Harian Berdasarkan Level Pengalaman</h2>
<ul>
  <li><strong>Fresh Graduate &amp; Junior (0–2 Tahun Pengalaman):</strong> Target ideal adalah <strong>30 hingga 50 lamaran per hari</strong>. Di level ini persaingan pelamar sangat padat, sehingga volume distribusi yang tinggi sangat menentukan kecepatan mendapat panggilan.</li>
  <li><strong>Mid-Level Professional (3–6 Tahun Pengalaman):</strong> Target ideal adalah <strong>20 hingga 35 lamaran per hari</strong> dengan filter kata kunci spesifik industri.</li>
  <li><strong>Senior &amp; Manajerial (7+ Tahun Pengalaman):</strong> Target ideal adalah <strong>10 hingga 20 lamaran per hari</strong> yang menargetkan peran kepemimpinan.</li>
</ul>

<h2 id="cara-pantau">4. Cara Memantau Rasio Sukses di Dasbor CRM Karivio</h2>
<p>Dengan fitur <strong>Tracker Lamaran CRM</strong> di Karivio, Anda tidak perlu lagi mencatat lamaran di spreadsheet secara manual. Setiap lowongan yang Anda kirimkan tercatat statusnya: apakah sedang <em>Screening</em>, <em>Ditinjau HRD</em>, <em>Interview</em>, atau <em>Offering</em>. Pantau grafik funnel Anda setiap minggu untuk mengevaluasi efektivitas kata kunci pencarian Anda.</p>
"""
    }
]

def get_article_by_slug(slug: str) -> Optional[Dict[str, Any]]:
    for a in ARTICLES:
        if a["slug"] == slug:
            return a
    return None

def _get_blog_shared_styles() -> str:
    return render_template("blog/styles.html")

def render_blog_index_page() -> str:
    styles = _get_blog_shared_styles()
    featured_art = ARTICLES[0]
    
    # Generate cards HTML for all articles
    all_cards_html = ""
    for a in ARTICLES:
        all_cards_html += f"""
        <article class="blog-card" data-category="{a['category']}" data-title="{a['title'].lower()}" data-excerpt="{a['excerpt'].lower()}">
          <div class="card-accent-bar cat-{a['category_color']}"></div>
          <div class="blog-card-body">
            <div class="card-meta">
              <span class="cat-pill cat-{a['category_color']}">{a['category']}</span>
              <span class="meta-dot">&bull;</span>
              <span class="meta-time">{a['read_time']}</span>
            </div>
            <h3 class="card-title">
              <a href="/blog/{a['slug']}">{a['title']}</a>
            </h3>
            <p class="card-excerpt">{a['excerpt']}</p>
            <div class="card-footer">
              <div class="author-block">
                <div class="author-avatar">{a['author'][0]}</div>
                <div>
                  <div class="author-name">{a['author']}</div>
                  <div class="post-date">{a['date']}</div>
                </div>
              </div>
              <a href="/blog/{a['slug']}" class="read-btn">
                <span>Baca</span>
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="9 18 15 12 9 6"/></svg>
              </a>
            </div>
          </div>
        </article>
        """

    return render_template(
        "blog/index.html",
        all_cards_html=all_cards_html,
        featured_art=featured_art,
        styles=styles,
    )

def render_blog_detail_page(article: Dict[str, Any], related_articles: List[Dict[str, Any]]) -> str:
    styles = _get_blog_shared_styles()
    schema_json = f"""{{
  "@context": "https://schema.org",
  "@type": "BlogPosting",
  "headline": "{article['title']}",
  "description": "{article['excerpt']}",
  "datePublished": "2026-11-16T08:00:00+07:00",
  "dateModified": "2026-11-17T10:00:00+07:00",
  "author": {{
    "@type": "Organization",
    "name": "{article['author']}"
  }},
  "publisher": {{
    "@type": "Organization",
    "name": "Karivio",
    "logo": {{
      "@type": "ImageObject",
      "url": "http://localhost:8000/favicon.ico"
    }}
  }},
  "mainEntityOfPage": {{
    "@type": "WebPage",
    "@id": "http://localhost:8000/blog/{article['slug']}"
  }}
}}"""

    related_html = ""
    for r in related_articles:
        related_html += f"""
        <div class="rel-card">
          <span class="cat-pill cat-{r['category_color']}">{r['category']}</span>
          <h4><a href="/blog/{r['slug']}">{r['title']}</a></h4>
          <p>{r['read_time']}</p>
        </div>
        """

    return render_template(
        "blog/detail.html",
        article=article,
        related_html=related_html,
        schema_json=schema_json,
        styles=styles,
    )
