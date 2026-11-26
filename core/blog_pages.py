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
    <li><a href="#5-aturan-emas">3. 5 Aturan Emas Auto Apply yang Aman (Zero-Ban)</a></li>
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

<h2 id="5-aturan-emas">3. 5 Aturan Emas Auto Apply yang Aman (Zero-Ban)</h2>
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
    return """
:root {
  --blue: #5B4DFB;
  --blue-dark: #4A3CE8;
  --blue-soft: #F3F2FF;
  --blue-border: #DDD6FE;
  --ink: #0F172A;
  --ink-soft: #334155;
  --muted: #64748B;
  --bg: #FFFFFF;
  --bg-subtle: #F8FAFC;
  --card: #FFFFFF;
  --line: #E2E8F0;
  --line-strong: #CBD5E1;
  --emerald: #059669;
  --font: 'Inter', 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  --mono: 'JetBrains Mono', monospace;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
html { scroll-behavior: smooth; }
body {
  font-family: var(--font);
  color: var(--ink);
  background: var(--bg);
  line-height: 1.75;
  -webkit-font-smoothing: antialiased;
}
.wrap { max-width: 1180px; margin: 0 auto; padding: 0 24px; }

/* Floating Capsule Island Navbar */
.nav-island-container {
  position: sticky;
  top: 14px;
  z-index: 100;
  padding: 0 16px;
  width: 100%;
}
.nav {
  max-width: 1060px;
  margin: 0 auto;
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1.5px solid rgba(226, 232, 240, 0.9);
  border-radius: 9999px;
  box-shadow: 0 10px 30px -10px rgba(15, 23, 42, 0.08), 0 0 1px rgba(15, 23, 42, 0.05);
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}
.nav-in {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
  padding: 0 14px 0 20px;
}
.brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-weight: 800;
  font-size: 1.25rem;
  text-decoration: none;
  color: var(--ink);
  letter-spacing: -0.03em;
}
.brand-mark {
  width: 32px;
  height: 32px;
  background: var(--blue);
  border-radius: 9px;
  color: #fff;
  display: grid;
  place-items: center;
  font-size: 0.88rem;
  font-weight: 800;
  box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
}
.brand-mark span { color: #FFFFFF; }
.nav-links { display: flex; align-items: center; gap: 4px; }
.nav-link {
  padding: 7px 12px;
  border-radius: 999px;
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--ink-soft);
  text-decoration: none;
  transition: all 0.15s;
}
.nav-link:hover, .nav-link.active { color: var(--blue); background: var(--blue-soft); }
.nav-actions { display: flex; align-items: center; gap: 8px; }
.lang-switch {
  display: inline-flex;
  align-items: center;
  background: #F1F5F9;
  border: 1px solid var(--line);
  padding: 3px 5px;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 800;
  margin-right: 4px;
}
.lang-btn {
  padding: 2px 7px;
  border-radius: 999px;
  text-decoration: none;
  color: var(--muted);
  transition: all 0.15s;
}
.lang-btn.active {
  background: #FFFFFF;
  color: var(--ink);
  box-shadow: 0 1px 2px rgba(0,0,0,0.06);
}
.lang-sep { color: #CBD5E1; font-size: 0.7rem; }
.mobile-toggle {
  display: none;
  background: transparent;
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 6px;
  cursor: pointer;
  color: var(--ink);
}
.mobile-nav-dropdown {
  display: none;
  background: rgba(255, 255, 255, 0.98);
  backdrop-filter: blur(20px);
  border: 1.5px solid var(--line);
  border-radius: 20px;
  margin-top: 8px;
  box-shadow: 0 16px 36px -8px rgba(15, 23, 42, 0.12);
  overflow: hidden;
}
.mobile-nav-dropdown.open { display: block; }
@media (max-width: 900px) {
  .nav-links { display: none; }
  .mobile-toggle { display: inline-flex; align-items: center; justify-content: center; }
  .nav { border-radius: 20px; }
}
@media (max-width: 520px) {
  .nav-actions .btn.ghost { display: none; }
  .nav-in { padding: 0 10px 0 14px; }
}
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  font-family: inherit;
  font-weight: 700;
  font-size: 0.88rem;
  padding: 8px 18px;
  border-radius: 9999px;
  cursor: pointer;
  text-decoration: none;
  transition: all 0.2s;
  white-space: nowrap;
}
.btn.primary { background: var(--blue); color: #fff; box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25); }
.btn.primary:hover { background: var(--blue-dark); transform: translateY(-1px); }
.btn.ghost { background: #fff; border: 1px solid var(--line); color: var(--ink-soft); }
.btn.ghost:hover { border-color: var(--ink); color: var(--ink); background: var(--bg-subtle); }

/* Category Pills Colors */
.cat-pill {
  font-size: 0.72rem;
  font-weight: 800;
  padding: 3px 10px;
  border-radius: 999px;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  display: inline-block;
  white-space: nowrap;
}
.cat-blue, .cat-emerald, .cat-amber, .cat-sky, .cat-purple {
  background: #F1F5F9;
  color: #334155;
  border: 1px solid #E2E8F0;
}
.cat-blue { background: #F3F2FF; color: #4A3CE8; border: 1px solid #DBEAFE; }

/* Global Cohesive Footer */
.foot {
  background: #FFFFFF;
  border-top: 1px solid var(--line);
  padding: 48px 0 32px;
  color: var(--muted);
  font-size: 0.88rem;
}
.foot-top {
  display: flex;
  flex-direction: column;
  gap: 24px;
  margin-bottom: 32px;
  padding-bottom: 24px;
  border-bottom: 1px solid var(--line);
}
@media(min-width: 768px) {
  .foot-top {
    flex-direction: row;
    justify-content: space-between;
    align-items: center;
  }
}
.foot-brand { display: flex; align-items: center; gap: 12px; }
.foot-links { display: flex; flex-wrap: wrap; gap: 18px; }
.foot-links a { color: var(--ink-soft); text-decoration: none; font-weight: 600; font-size: 0.85rem; }
.foot-links a:hover { color: var(--blue); }
.foot-bottom {
  display: flex;
  flex-direction: column;
  gap: 12px;
  font-size: 0.82rem;
}
@media(min-width: 768px) {
  .foot-bottom {
    flex-direction: row;
    justify-content: space-between;
    align-items: center;
  }
}
.chrome-store-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: #F1F5F9;
  border: 1px solid #E2E8F0;
  padding: 4px 12px;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 700;
  color: #334155;
}
"""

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

    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blog Karir &amp; Panduan Otomasi Lamaran Kerja — Karivio</title>
<meta name="description" content="Kumpulan panduan teruji format CV ATS Indonesia, strategi auto apply LinkedIn dan JobStreet yang aman, serta etika follow-up rekruter untuk melipatgandakan panggilan wawancara kerja.">
<meta name="keywords" content="blog karir indonesia, panduan cv ats, tips auto apply jobstreet linkedin, cara cepat dapat kerja 2026, otomasi pelamar kerja">
<link rel="canonical" href="http://localhost:8000/blog">
<meta property="og:title" content="Blog Karir &amp; Panduan Otomasi Lamaran Kerja — Karivio">
<meta property="og:description" content="Kumpulan panduan teruji format CV ATS Indonesia dan strategi auto apply yang aman untuk melipatgandakan panggilan wawancara kerja.">
<meta property="og:type" content="website">
<meta property="og:url" content="http://localhost:8000/blog">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 36 36'><rect width='36' height='36' rx='10' fill='%235B4DFB'/><path d='M11.5 10.5V25.5' stroke='white' stroke-width='3.2' stroke-linecap='round'/><path d='M12.5 18.5L23.5 10.5' stroke='white' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'/><path d='M18.2 10.5H23.8V15.8' stroke='white' stroke-width='2.8' stroke-linecap='round' stroke-linejoin='round'/><path d='M16.2 16.5L24 25.5' stroke='%23DDD6FE' stroke-width='3.2' stroke-linecap='round'/></svg>" />
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=JetBrains+Mono:wght@500;600;700&display=swap" rel="stylesheet">
<style>
{styles}

/* Blog Header & Search */
.blog-header {{
  padding: 60px 0 36px;
  background: radial-gradient(circle at 50% 0%, rgba(37, 99, 235, 0.07) 0%, transparent 68%);
  text-align: center;
  border-bottom: 1px solid var(--line);
}}
.pill-blog {{
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 14px;
  border-radius: 999px;
  background: var(--blue-soft);
  color: var(--blue);
  font-size: 0.78rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: 14px;
  border: 1px solid var(--blue-border);
}}
.blog-header h1 {{
  font-size: clamp(2.2rem, 4.5vw, 3.2rem);
  font-weight: 800;
  letter-spacing: -0.035em;
  color: var(--ink);
  line-height: 1.25;
  margin-bottom: 12px;
}}
.blog-header p {{
  font-size: 1.05rem;
  color: var(--muted);
  max-width: 660px;
  margin: 0 auto 28px;
}}

/* Search & Filters Container */
.filter-container {{
  max-width: 820px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 16px;
}}
.search-bar-wrap {{
  position: relative;
  width: 100%;
}}
.search-icon {{
  position: absolute;
  left: 18px;
  top: 50%;
  transform: translateY(-50%);
  color: var(--muted);
  pointer-events: none;
}}
.search-input {{
  width: 100%;
  padding: 13px 20px 13px 48px;
  border-radius: 999px;
  border: 1.5px solid var(--line);
  font-family: inherit;
  font-size: 0.95rem;
  color: var(--ink);
  background: #FFFFFF;
  box-shadow: 0 4px 14px -3px rgba(15, 23, 42, 0.06);
  outline: none;
  transition: all 0.2s;
}}
.search-input:focus {{
  border-color: var(--blue);
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15);
}}
.category-pills-bar {{
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
}}
.cat-filter-btn {{
  background: #FFFFFF;
  border: 1px solid var(--line);
  padding: 6px 14px;
  border-radius: 999px;
  font-family: inherit;
  font-size: 0.82rem;
  font-weight: 700;
  color: var(--ink-soft);
  cursor: pointer;
  transition: all 0.15s;
}}
.cat-filter-btn:hover {{
  border-color: var(--blue);
  color: var(--blue);
  background: var(--blue-soft);
}}
.cat-filter-btn.active {{
  background: var(--blue);
  color: #FFFFFF;
  border-color: var(--blue);
  box-shadow: 0 2px 8px rgba(37, 99, 235, 0.25);
}}

/* Featured Article Hero */
.featured-sec {{
  padding: 44px 0 24px;
}}
.featured-card {{
  background: #FFFFFF;
  border: 1.5px solid var(--line);
  border-radius: 24px;
  padding: 36px;
  box-shadow: 0 8px 30px -8px rgba(15, 23, 42, 0.06);
  display: flex;
  flex-direction: column;
  gap: 28px;
  transition: all 0.25s;
}}
@media(min-width: 900px) {{
  .featured-card {{
    flex-direction: row;
    align-items: center;
  }}
}}
.featured-card:hover {{
  border-color: var(--blue-border);
  box-shadow: 0 16px 40px -10px rgba(37, 99, 235, 0.12);
}}
.featured-left {{ flex: 1.2; }}
.featured-badge-row {{
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 14px;
}}
.badge-featured {{
  font-size: 0.72rem;
  font-weight: 800;
  padding: 3px 10px;
  border-radius: 999px;
  background: #F3F2FF;
  color: #4A3CE8;
  border: 1px solid #DBEAFE;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}}
.featured-left h2 {{
  font-size: clamp(1.5rem, 2.8vw, 2.1rem);
  font-weight: 800;
  line-height: 1.3;
  letter-spacing: -0.03em;
  margin-bottom: 14px;
}}
.featured-left h2 a {{
  color: var(--ink);
  text-decoration: none;
  transition: color 0.15s;
}}
.featured-left h2 a:hover {{ color: var(--blue); }}
.featured-left p {{
  color: var(--muted);
  font-size: 0.98rem;
  line-height: 1.65;
  margin-bottom: 22px;
}}
.featured-meta {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 16px;
}}

/* Featured Right Preview Box */
.featured-right {{
  flex: 0.8;
  background: linear-gradient(135deg, #F8FAFC 0%, #F3F2FF 100%);
  border: 1px solid #DBEAFE;
  border-radius: 20px;
  padding: 24px;
}}
.preview-title {{
  font-size: 0.78rem;
  font-weight: 800;
  color: var(--blue);
  text-transform: uppercase;
  letter-spacing: 0.06em;
  margin-bottom: 14px;
  display: flex;
  align-items: center;
  gap: 6px;
}}
.preview-item {{
  display: flex;
  align-items: flex-start;
  gap: 10px;
  font-size: 0.85rem;
  color: var(--ink-soft);
  margin-bottom: 10px;
  line-height: 1.45;
}}
.preview-icon {{
  color: var(--emerald);
  flex-shrink: 0;
  margin-top: 2px;
}}

/* Grid of Articles */
.grid-sec-title {{
  font-size: 1.25rem;
  font-weight: 800;
  color: var(--ink);
  letter-spacing: -0.02em;
  margin: 32px 0 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}}
.blog-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(330px, 1fr));
  gap: 24px;
  padding-bottom: 64px;
}}
.blog-card {{
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 20px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  transition: all 0.25s cubic-bezier(0.23, 1, 0.32, 1);
  box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
}}
.blog-card:hover {{
  transform: translateY(-3px);
  border-color: #CBD5E1;
  box-shadow: 0 14px 28px -6px rgba(15, 23, 42, 0.08);
}}
.card-accent-bar {{
  height: 4px;
  width: 100%;
}}
.card-accent-bar {{
  height: 4px;
  width: 100%;
  background: #5B4DFB;
}}
.card-accent-bar.cat-blue,
.card-accent-bar.cat-emerald,
.card-accent-bar.cat-amber,
.card-accent-bar.cat-sky,
.card-accent-bar.cat-purple {{ background: #5B4DFB; }}

.blog-card-body {{
  padding: 24px;
  display: flex;
  flex-direction: column;
  flex: 1;
}}
.card-meta {{
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
  font-size: 0.78rem;
}}
.meta-dot {{ color: #CBD5E1; }}
.meta-time {{ color: var(--muted); font-weight: 600; }}
.card-title {{
  font-size: 1.18rem;
  font-weight: 800;
  line-height: 1.35;
  margin-bottom: 10px;
  letter-spacing: -0.02em;
}}
.card-title a {{
  color: var(--ink);
  text-decoration: none;
  transition: color 0.15s;
}}
.card-title a:hover {{ color: var(--blue); }}
.card-excerpt {{
  color: var(--muted);
  font-size: 0.9rem;
  line-height: 1.6;
  margin-bottom: 20px;
  flex: 1;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}}
.card-footer {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding-top: 16px;
  border-top: 1px solid var(--line);
  margin-top: auto;
}}
.author-block {{ display: flex; align-items: center; gap: 8px; min-width: 0; }}
.author-avatar {{
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--ink);
  color: #fff;
  display: grid;
  place-items: center;
  font-weight: 800;
  font-size: 0.8rem;
  flex-shrink: 0;
}}
.author-name {{ font-size: 0.8rem; font-weight: 800; color: var(--ink); white-space: nowrap; }}
.post-date {{ font-size: 0.72rem; color: var(--muted); white-space: nowrap; }}
.read-btn {{
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 0.82rem;
  font-weight: 700;
  color: var(--blue);
  text-decoration: none;
  transition: transform 0.15s;
  white-space: nowrap;
  flex-shrink: 0;
}}
.read-btn:hover {{ transform: translateX(2px); }}

/* Empty Search State */
.empty-state {{
  display: none;
  text-align: center;
  padding: 64px 20px;
  background: var(--bg-subtle);
  border-radius: 20px;
  border: 1px dashed var(--line-strong);
  margin-bottom: 60px;
}}
.empty-state h3 {{ font-size: 1.25rem; font-weight: 800; margin-bottom: 6px; }}
.empty-state p {{ color: var(--muted); font-size: 0.92rem; }}

/* CTA Banner */
.cta-banner {{
  margin: 20px 0 64px;
  background: #0F172A;
  color: #fff;
  border-radius: 24px;
  padding: 48px 32px;
  text-align: center;
  box-shadow: 0 20px 40px -10px rgba(15, 23, 42, 0.2);
}}
.cta-banner h3 {{ font-size: 1.85rem; font-weight: 800; margin-bottom: 10px; letter-spacing: -0.03em; }}
.cta-banner p {{ color: #94A3B8; font-size: 0.98rem; max-width: 540px; margin: 0 auto 24px; }}
</style>
</head>
<body>

  <!-- FLOATING CAPSULE ISLAND NAVBAR -->
  <div class="nav-island-container">
    <header class="nav">
      <div class="nav-in">
        <a href="/" class="brand">
          <div class="brand-mark" style="background:transparent;padding:0;overflow:hidden;"><svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;" aria-hidden="true"><defs><linearGradient id="kvLogoGrad" x1="2" y1="2" x2="34" y2="34" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#6D5FFF"/><stop offset="100%" stop-color="#4A3CE8"/></linearGradient></defs><rect width="36" height="36" rx="10" fill="url(#kvLogoGrad)"/><path d="M11.5 10.5V25.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round"/><path d="M12.5 18.5L23.5 10.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"/><path d="M18.2 10.5H23.8V15.8" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.2 16.5L24 25.5" stroke="#DDD6FE" stroke-width="3.1" stroke-linecap="round"/></svg></div>
          <span>Karivio</span>
        </a>
        <nav class="nav-links" aria-label="Menu Utama">
          <a href="/#cara-kerja" class="nav-link">Cara Kerja</a>
          <a href="/#fitur" class="nav-link">Fitur</a>
          <a href="/pricing" class="nav-link">Harga</a>
          <a href="/#faq" class="nav-link">FAQ</a>
        </nav>
        <div class="nav-actions">
          <div class="lang-switch">
            <a href="/blog" class="lang-btn active">ID</a>
            <span class="lang-sep">/</span>
            <a href="/en" class="lang-btn">EN</a>
          </div>
          <a href="/login" class="btn ghost">Masuk</a>
          <a href="/register" class="btn primary">Daftar Akun</a>
          <button id="mobileMenuBtn" class="mobile-toggle" aria-label="Toggle Menu" onclick="toggleLandingMenu()">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="3" y1="12" x2="21" y2="12"></line><line x1="3" y1="6" x2="21" y2="6"></line><line x1="3" y1="18" x2="21" y2="18"></line></svg>
          </button>
        </div>
      </div>
      <!-- Mobile Navigation Dropdown -->
      <div id="mobileNavDropdown" class="mobile-nav-dropdown">
        <div style="padding: 14px 20px; display: flex; flex-direction: column; gap: 8px;">
          <div style="display:flex; justify-content:space-between; align-items:center; padding-bottom: 8px; border-bottom: 1px solid var(--line); margin-bottom: 4px;">
            <span style="font-size:0.75rem; font-weight:700; color:var(--muted); text-transform:uppercase;">Bahasa / Language</span>
            <div class="lang-switch">
              <a href="/blog" class="lang-btn active">ID</a>
              <span class="lang-sep">/</span>
              <a href="/en" class="lang-btn">EN</a>
            </div>
          </div>
          <a href="/#cara-kerja" class="nav-link" onclick="toggleLandingMenu(false)">Cara Kerja</a>
          <a href="/#fitur" class="nav-link" onclick="toggleLandingMenu(false)">Fitur</a>
          <a href="/pricing" class="nav-link" onclick="toggleLandingMenu(false)">Harga</a>
          <a href="/#faq" class="nav-link" onclick="toggleLandingMenu(false)">FAQ</a>
          <div style="display:flex; gap:8px; padding-top:8px; border-top:1px solid var(--line); margin-top:4px;">
            <a href="/login" class="btn ghost" style="flex:1; text-align:center;">Masuk</a>
            <a href="/register" class="btn primary" style="flex:1; text-align:center;">Daftar</a>
          </div>
        </div>
      </div>
    </header>
  </div>

  <!-- Blog Header Hero -->
  <section class="blog-header">
    <div class="wrap">
      <div class="pill-blog">
        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
        <span>Riset &amp; Panduan Karir Indonesia</span>
      </div>
      <h1>Wawasan &amp; Taktik Otomasi Lamaran Kerja</h1>
      <p>
        Kumpulan panduan teruji format CV ATS Indonesia, strategi auto apply yang aman dari ban portal, dan etika follow-up rekruter untuk melipatgandakan panggilan wawancara kerja Anda.
      </p>

      <!-- Search & Category Filters -->
      <div class="filter-container">
        <div class="search-bar-wrap">
          <svg class="search-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
          <input type="text" id="searchInput" class="search-input" placeholder="Cari panduan karir, format ATS, strategi form Excel..." oninput="handleFilter()">
        </div>
        <div class="category-pills-bar">
          <button class="cat-filter-btn active" onclick="setCategory('all', this)">Semua (5)</button>
          <button class="cat-filter-btn" onclick="setCategory('Otomasi Karir', this)">Otomasi Karir</button>
          <button class="cat-filter-btn" onclick="setCategory('Format CV ATS', this)">Format CV ATS</button>
          <button class="cat-filter-btn" onclick="setCategory('Panduan Formulir', this)">Panduan Formulir</button>
          <button class="cat-filter-btn" onclick="setCategory('Etika Komunikasi', this)">Etika Komunikasi</button>
          <button class="cat-filter-btn" onclick="setCategory('Strategi Karir', this)">Strategi Karir</button>
        </div>
      </div>

    </div>
  </section>

  <!-- Main Container -->
  <main class="wrap">
    
    <!-- Featured Hero Article -->
    <section class="featured-sec" id="featuredSection">
      <div class="featured-card">
        <div class="featured-left">
          <div class="featured-badge-row">
            <span class="badge-featured">PANDUAN UTAMA</span>
            <span class="cat-pill cat-{featured_art['category_color']}">{featured_art['category']}</span>
            <span class="meta-dot">&bull;</span>
            <span class="meta-time">{featured_art['read_time']}</span>
          </div>
          <h2><a href="/blog/{featured_art['slug']}">{featured_art['title']}</a></h2>
          <p>{featured_art['excerpt']}</p>
          <div class="featured-meta">
            <div class="author-block">
              <div class="author-avatar">{featured_art['author'][0]}</div>
              <div>
                <div class="author-name">{featured_art['author']}</div>
                <div class="post-date">{featured_art['date']}</div>
              </div>
            </div>
            <a href="/blog/{featured_art['slug']}" class="btn primary">
              <span>Baca Panduan Lengkap</span>
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>
            </a>
          </div>
        </div>

        <div class="featured-right">
          <div class="preview-title">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
            <span>5 Prinsip Shield Anti-Ban:</span>
          </div>
          <div class="preview-item">
            <svg class="preview-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <div><strong>Jeda Acak Alami (15–45s):</strong> Meniru ritme membaca manusia sejati.</div>
          </div>
          <div class="preview-item">
            <svg class="preview-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <div><strong>Batas Kuota Harian (30–60):</strong> Volume optimal tanpa flagged bot.</div>
          </div>
          <div class="preview-item">
            <svg class="preview-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <div><strong>Filter Kata Kunci Anti-Zonk:</strong> Hindari posisi irrelevan otomatis.</div>
          </div>
          <div class="preview-item">
            <svg class="preview-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
            <div><strong>Ekstensi Client-Side Lokal:</strong> IP rumah sah tanpa cloud proxy.</div>
          </div>
        </div>
      </div>
    </section>

    <!-- Grid Header -->
    <div class="grid-sec-title">
      <span id="gridTitle">Semua Panduan Karir</span>
      <span style="font-size:0.85rem; color:var(--muted); font-weight:600;" id="articleCount">Menampilkan 5 artikel</span>
    </div>

    <!-- Empty State -->
    <div class="empty-state" id="emptyState">
      <h3>Tidak Ada Artikel yang Cocok</h3>
      <p>Coba gunakan kata kunci pencarian yang lebih umum atau pilih kategori "Semua".</p>
    </div>

    <!-- Articles Grid -->
    <div class="blog-grid" id="articlesGrid">
      {all_cards_html}
    </div>

    <!-- Bottom Conversion Banner -->
    <section class="cta-banner">
      <h3>Siap Melamar 30–60 Lowongan Setiap Hari?</h3>
      <p>Hemat ratusan jam mengetik ulang formulir biodata. Gunakan Karivio dengan Shield Anti-Ban cerdas.</p>
      <div style="display:flex; justify-content:center; gap:12px; flex-wrap:wrap;">
        <a href="/register" class="btn primary" style="padding:12px 28px; font-size:0.95rem;">Daftar Akun Karivio &rarr;</a>
        <a href="/pricing" class="btn ghost" style="padding:12px 24px; color:#fff; border-color:#475569; background:transparent;">Lihat Paket Langganan</a>
      </div>
    </section>

  </main>

  <!-- Global Footer -->
  <footer class="foot">
    <div class="wrap foot-wrap">
      <div class="foot-top">
        <div class="foot-brand">
          <div class="brand-mark" style="background:transparent;padding:0;overflow:hidden;"><svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;" aria-hidden="true"><defs><linearGradient id="kvLogoGrad" x1="2" y1="2" x2="34" y2="34" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#6D5FFF"/><stop offset="100%" stop-color="#4A3CE8"/></linearGradient></defs><rect width="36" height="36" rx="10" fill="url(#kvLogoGrad)"/><path d="M11.5 10.5V25.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round"/><path d="M12.5 18.5L23.5 10.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"/><path d="M18.2 10.5H23.8V15.8" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.2 16.5L24 25.5" stroke="#DDD6FE" stroke-width="3.1" stroke-linecap="round"/></svg></div>
          <div style="text-align:left;">
            <div style="font-weight:800; color:var(--ink); font-size:1.05rem;">Karivio</div>
            <div style="font-size:0.8rem; color:var(--muted);">We Apply. You Interview.</div>
          </div>
        </div>
        <div class="foot-links">
          <a href="/blog">Blog &amp; Panduan</a>
          <a href="/pricing">Paket Harga</a>
          <a href="/privacy">Kebijakan Privasi</a>
          <a href="/terms">Ketentuan Layanan</a>
          <a href="/download/karivio-extension.zip">Unduh Ekstensi (.zip)</a>
          <a href="/app">Buka Dashboard</a>
        </div>
      </div>
      <div class="foot-bottom">
        <div>&copy; 2026 Karivio. Hak Cipta Dilindungi. Sesuai Standar Google Chrome Web Store &amp; UU PDP No. 27/2022.</div>
        <div class="chrome-store-pill">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="4"/><line x1="21.17" y1="8" x2="12" y2="8"/><line x1="3.95" y1="6.06" x2="8.54" y2="14"/><line x1="10.88" y1="21.94" x2="15.46" y2="14"/></svg>
          <span>Chrome Web Store Compliant</span>
        </div>
      </div>
    </div>
  </footer>

  <script>
    let activeCategory = 'all';

    function setCategory(cat, btn) {{
      activeCategory = cat;
      document.querySelectorAll('.cat-filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      handleFilter(false);
    }}

    function handleFilter(isSearchInput = true) {{
      const searchEl = document.getElementById('searchInput');
      const query = (searchEl ? searchEl.value : '').toLowerCase().trim();
      
      // If user is actively typing a search query, reset category to 'all' so search spans entire catalog
      if (isSearchInput && query.length > 0 && activeCategory !== 'all') {{
        activeCategory = 'all';
        document.querySelectorAll('.cat-filter-btn').forEach(b => {{
          if (b.textContent.includes('Semua')) b.classList.add('active');
          else b.classList.remove('active');
        }});
      }}

      const cards = document.querySelectorAll('.blog-card');
      const featuredSec = document.getElementById('featuredSection');
      let visibleCount = 0;

      // Hide or show featured section based on search query or category filter
      if (query !== '' || activeCategory !== 'all') {{
        if (featuredSec) featuredSec.style.display = 'none';
      }} else {{
        if (featuredSec) featuredSec.style.display = 'block';
      }}

      cards.forEach(card => {{
        const cardCat = card.getAttribute('data-category');
        const cardTitle = card.getAttribute('data-title');
        const cardExcerpt = card.getAttribute('data-excerpt');

        const matchesCat = (activeCategory === 'all' || cardCat === activeCategory);
        const matchesQuery = (query === '' || cardTitle.includes(query) || cardExcerpt.includes(query));

        if (matchesCat && matchesQuery) {{
          card.style.display = 'flex';
          visibleCount++;
        }} else {{
          card.style.display = 'none';
        }}
      }});

      const emptyState = document.getElementById('emptyState');
      const countLabel = document.getElementById('articleCount');
      if (countLabel) {{
        countLabel.textContent = `Menampilkan ${{visibleCount}} artikel`;
      }}

      if (visibleCount === 0) {{
        emptyState.style.display = 'block';
      }} else {{
        emptyState.style.display = 'none';
      }}
    }}

    function toggleLandingMenu(force) {{
      const d = document.getElementById('mobileNavDropdown');
      if (!d) return;
      if (typeof force === 'boolean') {{
        if (force) d.classList.add('open');
        else d.classList.remove('open');
      }} else {{
        d.classList.toggle('open');
      }}
    }}
  </script>

</body>
</html>
"""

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

    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{article['title']} — Karivio Blog</title>
<meta name="description" content="{article['excerpt']}">
<meta name="keywords" content="{article['keywords']}">
<link rel="canonical" href="http://localhost:8000/blog/{article['slug']}">
<meta property="og:title" content="{article['title']} — Karivio">
<meta property="og:description" content="{article['excerpt']}">
<meta property="og:type" content="article">
<meta property="og:url" content="http://localhost:8000/blog/{article['slug']}">
<script type="application/ld+json">
{schema_json}
</script>
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 36 36'><rect width='36' height='36' rx='10' fill='%235B4DFB'/><path d='M11.5 10.5V25.5' stroke='white' stroke-width='3.2' stroke-linecap='round'/><path d='M12.5 18.5L23.5 10.5' stroke='white' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'/><path d='M18.2 10.5H23.8V15.8' stroke='white' stroke-width='2.8' stroke-linecap='round' stroke-linejoin='round'/><path d='M16.2 16.5L24 25.5' stroke='%23DDD6FE' stroke-width='3.2' stroke-linecap='round'/></svg>" />
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=JetBrains+Mono:wght@500;600;700&display=swap" rel="stylesheet">
<style>
{styles}

/* Sticky Reading Progress Indicator */
#reading-bar {{
  position: fixed;
  top: 0;
  left: 0;
  height: 3.5px;
  background: linear-gradient(90deg, #5B4DFB, #6366F1);
  z-index: 9999;
  width: 0%;
  transition: width 0.1s ease-out;
}}

/* Article Hero Header */
.art-hero {{
  padding: 48px 0 28px;
  background: radial-gradient(circle at 50% 0%, rgba(37, 99, 235, 0.05) 0%, transparent 65%);
  border-bottom: 1px solid var(--line);
}}
.breadcrumb {{
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--muted);
  margin-bottom: 18px;
  flex-wrap: wrap;
}}
.breadcrumb a {{ color: var(--muted); text-decoration: none; }}
.breadcrumb a:hover {{ color: var(--blue); }}
h1.art-title {{
  font-size: clamp(2rem, 3.8vw, 2.75rem);
  font-weight: 800;
  line-height: 1.25;
  letter-spacing: -0.035em;
  color: var(--ink);
  margin-bottom: 20px;
}}
.art-meta-row {{
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 0.85rem;
  color: var(--muted);
  flex-wrap: wrap;
}}
.art-meta-item {{ display: flex; align-items: center; gap: 6px; }}

/* 2-Column Asymmetric Article Layout */
.art-layout {{
  display: flex;
  flex-direction: column;
  gap: 48px;
  padding: 44px 0 88px;
}}
@media (min-width: 960px) {{
  .art-layout {{
    flex-direction: row;
    align-items: flex-start;
  }}
}}

/* Sticky Sidebar */
.art-sidebar {{
  width: 100%;
}}
@media (min-width: 960px) {{
  .art-sidebar {{
    width: 290px;
    flex-shrink: 0;
    position: sticky;
    top: 86px;
  }}
}}
.sidebar-box {{
  background: var(--bg-subtle);
  border: 1px solid var(--line);
  border-radius: 18px;
  padding: 22px;
  margin-bottom: 20px;
}}
.sidebar-box-title {{
  font-size: 0.75rem;
  font-weight: 800;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: 0.06em;
  margin-bottom: 14px;
}}

/* Author Card in Sidebar */
.sidebar-author {{
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}}
.s-avatar {{
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: var(--ink);
  color: #fff;
  display: grid;
  place-items: center;
  font-weight: 800;
  font-size: 1rem;
}}
.s-name {{ font-size: 0.92rem; font-weight: 800; color: var(--ink); }}
.s-role {{ font-size: 0.78rem; color: var(--muted); }}

/* Social Share Buttons */
.share-btns {{
  display: flex;
  flex-direction: column;
  gap: 8px;
}}
.share-btn {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 9px 14px;
  border-radius: 10px;
  font-size: 0.82rem;
  font-weight: 700;
  text-decoration: none;
  cursor: pointer;
  border: 1px solid var(--line);
  background: #FFFFFF;
  color: var(--ink-soft);
  transition: all 0.15s;
}}
.share-btn:hover {{
  border-color: var(--blue);
  color: var(--blue);
  background: var(--blue-soft);
}}
.share-btn.wa:hover {{
  border-color: #25D366;
  color: #128C7E;
  background: #E8F8EE;
}}
.share-btn.li:hover {{
  border-color: #0A66C2;
  color: #0A66C2;
  background: #EDF5FC;
}}

/* Toast */
#toast {{
  position: fixed;
  bottom: 24px;
  right: 24px;
  background: #0F172A;
  color: #FFFFFF;
  padding: 10px 18px;
  border-radius: 10px;
  font-size: 0.85rem;
  font-weight: 700;
  box-shadow: 0 10px 25px -5px rgba(0,0,0,0.3);
  display: none;
  z-index: 10000;
}}

/* Main Content Typography */
.art-content {{
  flex: 1;
  min-width: 0;
  max-width: 780px;
}}
.content {{ font-size: 1.05rem; color: #334155; line-height: 1.8; }}
.content p {{ margin-bottom: 22px; }}
.content p.lead {{ font-size: 1.18rem; font-weight: 500; color: var(--ink); line-height: 1.7; margin-bottom: 28px; }}
.content h2 {{
  font-size: 1.55rem;
  font-weight: 800;
  color: var(--ink);
  margin: 44px 0 16px;
  letter-spacing: -0.025em;
  scroll-margin-top: 90px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--line);
}}
.content h3 {{ font-size: 1.22rem; font-weight: 800; color: var(--ink); margin: 30px 0 12px; }}
.content ul, .content ol {{ margin-bottom: 24px; padding-left: 26px; }}
.content li {{ margin-bottom: 10px; }}
.content strong {{ color: var(--ink); }}
.content code {{
  font-family: var(--mono);
  font-size: 0.88em;
  background: var(--bg-subtle);
  border: 1px solid var(--line);
  padding: 2px 6px;
  border-radius: 5px;
  color: var(--blue);
}}

/* Callouts & Tables */
.toc-box {{
  background: var(--bg-subtle);
  border: 1px solid var(--line);
  border-radius: 16px;
  padding: 22px 26px;
  margin: 28px 0 36px;
}}
.toc-box h4 {{ font-size: 0.88rem; font-weight: 800; color: var(--ink); margin-bottom: 12px; text-transform: uppercase; letter-spacing: 0.05em; }}
.toc-box ul {{ list-style: none; padding-left: 0; margin-bottom: 0; }}
.toc-box li {{ margin-bottom: 8px; }}
.toc-box a {{ color: var(--blue); font-weight: 700; text-decoration: none; font-size: 0.92rem; }}
.toc-box a:hover {{ text-decoration: underline; }}

.callout-box {{
  background: linear-gradient(135deg, #F3F2FF 0%, #FFFFFF 100%);
  border: 1.5px solid var(--blue-border);
  border-left: 5px solid var(--blue);
  border-radius: 0 16px 16px 0;
  padding: 22px 26px;
  margin: 32px 0;
  box-shadow: 0 4px 14px -3px rgba(37, 99, 235, 0.08);
}}
.callout-title {{ font-weight: 800; color: #1E40AF; margin-bottom: 6px; font-size: 0.98rem; }}
.callout-box p {{ margin-bottom: 0; color: #1E3A8A; font-size: 0.95rem; }}

.code-box {{
  background: #0F172A;
  color: #E2E8F0;
  font-family: var(--mono);
  font-size: 0.85rem;
  padding: 22px 24px;
  border-radius: 16px;
  white-space: pre-wrap;
  line-height: 1.65;
  margin: 24px 0 32px;
  box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.15);
}}

.stat-card-row {{
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin: 24px 0 32px;
}}
.stat-box {{
  background: var(--bg-subtle);
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: 18px 12px;
  text-align: center;
}}
.stat-num {{ font-size: 1.6rem; font-weight: 800; color: var(--blue); font-family: var(--mono); }}
.stat-lbl {{ font-size: 0.75rem; font-weight: 700; color: var(--muted); margin-top: 4px; }}

/* In-Article Promotion Card */
.in-article-cta {{
  margin: 48px 0;
  background: linear-gradient(135deg, #F3F2FF 0%, #DBEAFE 100%);
  border: 1.5px solid #DDD6FE;
  border-radius: 20px;
  padding: 36px 30px;
  text-align: center;
  box-shadow: 0 10px 25px -5px rgba(37, 99, 235, 0.1);
}}
.in-article-cta h3 {{ font-size: 1.45rem; font-weight: 800; color: #1E3A8A; margin-bottom: 8px; }}
.in-article-cta p {{ color: #1E40AF; font-size: 0.95rem; max-width: 520px; margin: 0 auto 22px; }}

/* Related Posts */
.related-sec {{ border-top: 1px solid var(--line); padding-top: 48px; margin-top: 60px; }}
.related-sec h3 {{ font-size: 1.35rem; font-weight: 800; margin-bottom: 22px; letter-spacing: -0.02em; }}
.related-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 18px; }}
.rel-card {{
  background: var(--bg-subtle);
  border: 1px solid var(--line);
  border-radius: 16px;
  padding: 20px;
  transition: all 0.2s;
}}
.rel-card:hover {{ border-color: var(--blue); transform: translateY(-2px); }}
.rel-card h4 {{ font-size: 0.95rem; font-weight: 800; margin: 8px 0 6px; line-height: 1.4; }}
.rel-card a {{ color: var(--ink); text-decoration: none; }}
.rel-card a:hover {{ color: var(--blue); }}
.rel-card p {{ font-size: 0.75rem; color: var(--muted); }}

@media(max-width: 640px) {{
  .stat-card-row {{ grid-template-columns: repeat(2, 1fr); }}
}}
</style>
</head>
<body>

  <!-- Reading Progress Bar -->
  <div id="reading-bar"></div>

  <!-- FLOATING CAPSULE ISLAND NAVBAR -->
  <div class="nav-island-container">
    <header class="nav">
      <div class="nav-in">
        <a href="/" class="brand">
          <div class="brand-mark" style="background:transparent;padding:0;overflow:hidden;"><svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;" aria-hidden="true"><defs><linearGradient id="kvLogoGrad" x1="2" y1="2" x2="34" y2="34" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#6D5FFF"/><stop offset="100%" stop-color="#4A3CE8"/></linearGradient></defs><rect width="36" height="36" rx="10" fill="url(#kvLogoGrad)"/><path d="M11.5 10.5V25.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round"/><path d="M12.5 18.5L23.5 10.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"/><path d="M18.2 10.5H23.8V15.8" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.2 16.5L24 25.5" stroke="#DDD6FE" stroke-width="3.1" stroke-linecap="round"/></svg></div>
          <span>Karivio</span>
        </a>
        <nav class="nav-links" aria-label="Menu Utama">
          <a href="/#cara-kerja" class="nav-link">Cara Kerja</a>
          <a href="/#fitur" class="nav-link">Fitur</a>
          <a href="/pricing" class="nav-link">Harga</a>
          <a href="/#faq" class="nav-link">FAQ</a>
        </nav>
        <div class="nav-actions">
          <div class="lang-switch">
            <a href="/blog" class="lang-btn active">ID</a>
            <span class="lang-sep">/</span>
            <a href="/en" class="lang-btn">EN</a>
          </div>
          <a href="/login" class="btn ghost">Masuk</a>
          <a href="/register" class="btn primary">Daftar Akun</a>
          <button id="mobileMenuBtn" class="mobile-toggle" aria-label="Toggle Menu" onclick="toggleLandingMenu()">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="3" y1="12" x2="21" y2="12"></line><line x1="3" y1="6" x2="21" y2="6"></line><line x1="3" y1="18" x2="21" y2="18"></line></svg>
          </button>
        </div>
      </div>
      <!-- Mobile Navigation Dropdown -->
      <div id="mobileNavDropdown" class="mobile-nav-dropdown">
        <div style="padding: 14px 20px; display: flex; flex-direction: column; gap: 8px;">
          <div style="display:flex; justify-content:space-between; align-items:center; padding-bottom: 8px; border-bottom: 1px solid var(--line); margin-bottom: 4px;">
            <span style="font-size:0.75rem; font-weight:700; color:var(--muted); text-transform:uppercase;">Bahasa / Language</span>
            <div class="lang-switch">
              <a href="/blog" class="lang-btn active">ID</a>
              <span class="lang-sep">/</span>
              <a href="/en" class="lang-btn">EN</a>
            </div>
          </div>
          <a href="/#cara-kerja" class="nav-link" onclick="toggleLandingMenu(false)">Cara Kerja</a>
          <a href="/#fitur" class="nav-link" onclick="toggleLandingMenu(false)">Fitur</a>
          <a href="/pricing" class="nav-link" onclick="toggleLandingMenu(false)">Harga</a>
          <a href="/#faq" class="nav-link" onclick="toggleLandingMenu(false)">FAQ</a>
          <div style="display:flex; gap:8px; padding-top:8px; border-top:1px solid var(--line); margin-top:4px;">
            <a href="/login" class="btn ghost" style="flex:1; text-align:center;">Masuk</a>
            <a href="/register" class="btn primary" style="flex:1; text-align:center;">Daftar</a>
          </div>
        </div>
      </div>
    </header>
  </div>

  <!-- Article Hero -->
  <section class="art-hero">
    <div class="wrap">
      <div class="breadcrumb">
        <a href="/">Beranda</a> &rsaquo;
        <a href="/blog">Blog</a> &rsaquo;
        <span class="cat-pill cat-{article['category_color']}">{article['category']}</span>
      </div>

      <h1 class="art-title">{article['title']}</h1>
      
      <div class="art-meta-row">
        <div class="art-meta-item">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
          <span>{article['read_time']}</span>
        </div>
        <div class="art-meta-item">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
          <span>Diperbarui {article['date']}</span>
        </div>
        <div class="art-meta-item">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
          <span>{article['author']}</span>
        </div>
      </div>
    </div>
  </section>

  <!-- Main 2-Column Article Layout -->
  <main class="wrap art-layout">
    
    <!-- Left Sticky Sidebar -->
    <aside class="art-sidebar">
      
      <!-- Back Link -->
      <a href="/blog" style="display:inline-flex; align-items:center; gap:6px; font-size:0.85rem; font-weight:700; color:var(--blue); text-decoration:none; margin-bottom:18px;">
        &larr; Kembali ke Semua Panduan
      </a>

      <!-- Author Box -->
      <div class="sidebar-box">
        <div class="sidebar-box-title">Penulis &amp; Reviewer</div>
        <div class="sidebar-author">
          <div class="s-avatar">{article['author'][0]}</div>
          <div>
            <div class="s-name">{article['author']}</div>
            <div class="s-role">{article['author_role']}</div>
          </div>
        </div>
        <p style="font-size:0.78rem; color:var(--muted); margin:0;">
          Menganalisis sistem rekrutmen perusahaan dan keamanan otomasi di Indonesia.
        </p>
      </div>

      <!-- Social Share Card -->
      <div class="sidebar-box">
        <div class="sidebar-box-title">Bagikan Panduan Ini</div>
        <div class="share-btns">
          <button class="share-btn" onclick="copyArticleUrl()">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
            <span id="copyBtnText">Salin Tautan</span>
          </button>
          <a class="share-btn wa" href="https://api.whatsapp.com/send?text={article['title']} - http://localhost:8000/blog/{article['slug']}" target="_blank" rel="noopener">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg>
            <span>WhatsApp</span>
          </a>
          <a class="share-btn li" href="https://www.linkedin.com/sharing/share-offsite/?url=http://localhost:8000/blog/{article['slug']}" target="_blank" rel="noopener">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/></svg>
            <span>LinkedIn</span>
          </a>
        </div>
      </div>

    </aside>

    <!-- Right Main Column -->
    <article class="art-content">
      <div class="content">
        {article['content_html']}
      </div>

      <!-- In-Article High-Converting CTA Box -->
      <div class="in-article-cta">
        <h3>Ingin Melamar Puluhan Posisi Tanpa Mengetik Ulang Formulir?</h3>
        <p>Karivio mengotomatiskan pengisian formulir di JobStreet, LinkedIn, dan Glints secara aman dengan Shield Anti-Ban lokal.</p>
        <a href="/register" class="btn primary" style="padding:11px 26px; font-size:0.95rem;">Coba Karivio Sekarang &rarr;</a>
      </div>

      <!-- Related Articles -->
      <div class="related-sec">
        <h3>Panduan Terkait Lainnya</h3>
        <div class="related-grid">
          {related_html}
        </div>
      </div>
    </article>

  </main>

  <!-- Global Footer -->
  <footer class="foot">
    <div class="wrap foot-wrap">
      <div class="foot-top">
        <div class="foot-brand">
          <div class="brand-mark" style="background:transparent;padding:0;overflow:hidden;"><svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;" aria-hidden="true"><defs><linearGradient id="kvLogoGrad" x1="2" y1="2" x2="34" y2="34" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#6D5FFF"/><stop offset="100%" stop-color="#4A3CE8"/></linearGradient></defs><rect width="36" height="36" rx="10" fill="url(#kvLogoGrad)"/><path d="M11.5 10.5V25.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round"/><path d="M12.5 18.5L23.5 10.5" stroke="#FFFFFF" stroke-width="3.1" stroke-linecap="round" stroke-linejoin="round"/><path d="M18.2 10.5H23.8V15.8" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.2 16.5L24 25.5" stroke="#DDD6FE" stroke-width="3.1" stroke-linecap="round"/></svg></div>
          <div style="text-align:left;">
            <div style="font-weight:800; color:var(--ink); font-size:1.05rem;">Karivio</div>
            <div style="font-size:0.8rem; color:var(--muted);">We Apply. You Interview.</div>
          </div>
        </div>
        <div class="foot-links">
          <a href="/blog">Blog &amp; Panduan</a>
          <a href="/pricing">Paket Harga</a>
          <a href="/privacy">Kebijakan Privasi</a>
          <a href="/terms">Ketentuan Layanan</a>
          <a href="/download/karivio-extension.zip">Unduh Ekstensi (.zip)</a>
          <a href="/app">Buka Dashboard</a>
        </div>
      </div>
      <div class="foot-bottom">
        <div>&copy; 2026 Karivio. Hak Cipta Dilindungi. Sesuai Standar Google Chrome Web Store &amp; UU PDP No. 27/2022.</div>
        <div class="chrome-store-pill">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="4"/><line x1="21.17" y1="8" x2="12" y2="8"/><line x1="3.95" y1="6.06" x2="8.54" y2="14"/><line x1="10.88" y1="21.94" x2="15.46" y2="14"/></svg>
          <span>Chrome Web Store Compliant</span>
        </div>
      </div>
    </div>
  </footer>

  <!-- Toast Notification -->
  <div id="toast">Tautan Berhasil Disalin! ✓</div>

  <script>
    // Reading Progress Calculation
    window.addEventListener('scroll', () => {{
      const winScroll = document.body.scrollTop || document.documentElement.scrollTop;
      const height = document.documentElement.scrollHeight - document.documentElement.clientHeight;
      const scrolled = (winScroll / height) * 100;
      const bar = document.getElementById('reading-bar');
      if (bar) bar.style.width = scrolled + '%';
    }});

    // Copy link helper
    function copyArticleUrl() {{
      navigator.clipboard.writeText(window.location.href).then(() => {{
        const btnText = document.getElementById('copyBtnText');
        const toast = document.getElementById('toast');
        if (btnText) btnText.textContent = 'Tersalin! ✓';
        if (toast) {{
          toast.style.display = 'block';
          setTimeout(() => {{
            toast.style.display = 'none';
            if (btnText) btnText.textContent = 'Salin Tautan';
          }}, 2200);
        }}
      }}).catch(() => {{
        alert('Gagal menyalin tautan.');
      }});
    }}

    function toggleLandingMenu(force) {{
      const d = document.getElementById('mobileNavDropdown');
      if (!d) return;
      if (typeof force === 'boolean') {{
        if (force) d.classList.add('open');
        else d.classList.remove('open');
      }} else {{
        d.classList.toggle('open');
      }}
    }}
  </script>

</body>
</html>
"""
