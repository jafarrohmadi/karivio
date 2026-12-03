# Landing Page UX — Rencana Perbaikan Halaman Depan

Cakupan: `templates/pages/landing_id.html` dan `templates/pages/landing_en.html` (route `/` dan `/en`).
Tujuan: halaman depan lebih cepat dibuka di HP, pesan hero bisa dipahami dalam 5 detik, dan pengunjung HP tidak buntu.

## Latar belakang (hasil riset)

- Sekitar 72% halaman web di Indonesia dibuka dari HP (Statcounter, Des 2024). Produk Karivio butuh Chrome di laptop/PC, tetapi tombol utama langsung mengarah ke `/register` tanpa penjelasan.
- Ukuran tiap file landing 690 KB. Sekitar 575 KB berasal dari 4 screenshot base64 yang ditanam di HTML, sehingga tidak bisa di-cache atau di-lazy load. Belum ada mount `/static` di server.
- FastApply sudah mendukung JobStreet Indonesia lewat ekstensi Chrome dan menjual poin yang sama (jalan di browser sendiri, tanpa simpan kata sandi, trial gratis). Karena itu, "jalan di Chrome lokal" bukan lagi pembeda.
- Studi atas 28 situs SaaS (Tenet): rata-rata 1,4 CTA di hero, 57% hero memakai UI produk asli, dan 1–2 sinyal trust yang kuat lebih baik daripada banyak sinyal lemah.
- Trial gratis 7 hari (3 lamaran/hari, 10 hari via referral, lihat `application/usecases/billing/activate_trial.py`) sudah ada, tetapi belum disebut di hero.
- Warna brand: steering (`product.md`) dan landing memakai `#5B4DFB`, sedangkan `docs/DESIGN_SYSTEM.md` masih menyebut `#2563EB`. Acuannya adalah steering, jadi dokumennya yang perlu diperbarui.

## Keputusan yang perlu dikonfirmasi

1. **Alur pengunjung HP.** Default: keterangan "Butuh Chrome di laptop/PC" + tombol "Kirim link ke WhatsApp saya" (`https://wa.me/?text=...`, tanpa backend) + "Salin link". Pengunjung tetap boleh daftar dari HP. Opsi kirim via email membutuhkan endpoint baru, jadi di luar cakupan rencana ini.
2. **Latar pemandangan hero (gunung, awan, burung, orb).** Default: dihapus, sesuai prinsip "bukan dekorasi" di DESIGN_SYSTEM.
3. **CTA utama hero.** Default: "Coba Gratis 7 Hari" (mengarah ke `/register`), dengan tombol sekunder "Lihat cara kerja".
4. **Testimoni Fannia.** Foto, posisi, dan hasil hanya ditambahkan kalau ada izin tertulis dari Fannia. Kalau belum ada izin, task 6.1 dilewati.

## Tasks

- [x] **0. Baseline sebelum perubahan**
  - [x] 0.1 Ambil screenshot Playwright `/` dan `/en` di 1440×900 dan 390×844, simpan ke `tmp/landing-before/` (tidak di-commit).
  - [x] 0.2 Catat ukuran HTML, jumlah request, dan skor Lighthouse mobile (Performance, LCP) sebagai pembanding. **Catatan:** Lighthouse belum dijalankan. Baseline yang tercatat: HTML ID 706.980 B dan EN 706.462 B, tanpa overflow horizontal di 1440 dan 390 px. Screenshot ada di `tmp/landing-before/` (folder `tmp/` masuk `.gitignore`).

- [x] **1. Performa: keluarkan gambar dari HTML**
  - [x] 1.1 Ekstrak 4 gambar base64 besar dari kedua template ke `static/landing/*.webp` (hanya 1x. Sumbernya 1280×800, jadi versi 2x tidak ada gunanya). Ukuran 8 file: 48–67 KB, turun dari sekitar 97–118 KB per JPEG.
  - [x] 1.2 Tambahkan mount `StaticFiles` untuk `/static` di app FastAPI dengan `Cache-Control: public, max-age=86400`. Rencana awal `immutable` 1 tahun diganti 1 hari, karena nama file tidak memakai hash dan gambar yang diganti tidak akan sampai ke pengunjung lama. Hanya `static/landing` yang di-mount, jadi `static/templates/*.xlsx` tetap 404 (sudah dites).
  - [x] 1.3 Ganti `src` gambar dengan `<img loading="lazy" decoding="async" width height>` + `srcset`. Lightbox tetap jalan. Atribut `height` gambar ekstensi dibetulkan dari 568 ke 550 agar rasio 1,6 sesuai file aslinya.
  - [x] 1.4 Font: hapus Inter, pakai Plus Jakarta Sans untuk body (sesuai steering). Plus Jakarta Sans dimuat 400–800, JetBrains Mono hanya 500 dan 700. Teks isi kini tampil dengan Plus Jakarta Sans, bukan Inter, jadi ini perubahan yang terlihat.
  - **Hasil:** HTML ID 131.327 B dan EN 130.661 B. Tidak ada gambar raster base64 yang tersisa. Tes unit 392 lulus, `make check` lulus, dan `pytest` penuh 440 lulus.
  - Target: HTML < 150 KB per bahasa, tidak ada `data:image/(jpeg|png|webp);base64` > 5 KB.

> **Fase A selesai** (task 0 dan 1). Task 8.1 dan 8.2 sudah dikerjakan sebagian di `tests/unit/test_templates.py` (ukuran HTML, tanpa raster inline, file gambar ada, tanpa Inter, route `/static/landing` dan 404 untuk file lain). Lighthouse dan perbandingan screenshot akhir masih menunggu fase berikutnya.

- [x] **2. Hero: pesan dan kerapian**
  - [x] 2.1 Ganti subjudul "We help you land your dream job faster." dengan kalimat Indonesia yang konkret: apa yang dilakukan, di portal mana, dan pembedanya (Glints, harga Rupiah sekali bayar, dukungan WhatsApp). Versi EN dibuat setara. **Dikerjakan:** judul "We Apply. You Interview." tidak diubah (diminta dipertahankan, dan dijaga oleh test). Yang diganti hanya subjudul.
  - [x] 2.2 Pill di atas judul diganti satu manfaat (bukan daftar portal), atau dihapus. **Dikerjakan:** pill menjadi "Jalan di Chrome Anda, bukan bot cloud" / "Runs in your Chrome, not a cloud bot".
  - [x] 2.3 Gabungkan chip "Mendukung" dan poin trust menjadi satu baris: logo portal + maksimal 2 poin trust. **Dikerjakan:** satu baris `.hc-proof` berisi chip JobStreet, LinkedIn, Glints dan 2 poin trust. Chip "Formulir Excel HRD" dan label "Mendukung:" dihapus dari hero (Excel tetap ada di section fitur).
  - [x] 2.4 CTA: primer "Coba Gratis 7 Hari", sekunder "Lihat cara kerja" (tanpa panah dan angka).
  - [x] 2.5 Hapus latar pemandangan dan orb (kalau keputusan #2 disetujui), beserta CSS-nya. **Dikerjakan:** hanya di hero. Latar pemandangan di section Fitur, Harga, dan CTA akhir belum diubah. **Dibatalkan (3 Des):** atas permintaan pemilik, latar pemandangan dan orb di hero, latar section Fitur dan Harga, dan pemandangan di CTA akhir dikembalikan (dekoratif, `aria-hidden`). Halaman tetap < 150 KB dan tanpa overflow di 390 px.
  - Kriteria: di 1440×900, bagian atas mockup simulasi terlihat tanpa scroll. Di 390×844, judul, subjudul, dan CTA terlihat tanpa scroll.

- [x] **3. Alur pengunjung HP**
  - [x] 3.1 Di layar ≤ 768px atau `pointer: coarse`, tampilkan keterangan di bawah CTA hero: "Karivio berjalan di Chrome laptop/PC".
  - [x] 3.2 Tambahkan tombol "Kirim link ke WhatsApp saya" (`wa.me/?text=` berisi URL `/register`) dan "Salin link" (Clipboard API dengan fallback). **Dikerjakan:** link WhatsApp dibuat di browser dari `location.origin`, jadi tidak ada domain yang ditulis mati. Sudah dites: tombol "Salin link" menyalin `/register` (ID) dan `/en/register` (EN).
  - [x] 3.3 Terapkan keterangan yang sama di section CTA akhir dan langkah "Pasang Ekstensi Chrome". **Dikerjakan:** catatan di kartu langkah 01 dan di CTA akhir, tampil hanya di layar ≤ 768px atau pointer sentuh.
  - [x] 3.4 Di HP, tombol "Daftar Akun" tetap terlihat di nav kapsul. Di tablet (641–960px), "Masuk" ditampilkan lagi. **Dikerjakan:** "Daftar Akun" sudah terlihat di HP sejak sebelumnya. Aturan yang menyembunyikan "Masuk" di ≤ 960px dihapus. Di layar ≤ 640px "Masuk" tetap disembunyikan lewat aturan lain.

> **Fase B selesai** (task 2 dan 3). Di 1440×900 dan 1280×720 bagian atas mockup terlihat tanpa scroll (top 502 px). Di 390×844 judul, subjudul, dan tombol utama terlihat (bawah tombol di 544 px). Tidak ada overflow horizontal di 1440, 1280, 768, dan 390 px, baik di ID maupun EN.
>
> **Catatan untuk Fase C:** mockup hero ternyata sudah punya animasi pengetikan dan status "Mengisi…". Sebelum mengerjakan task 4, periksa JS yang ada (di bagian `<script>` akhir template) supaya tidak menulis ulang yang sudah jalan.

- [x] **4. Mockup simulasi hero**
  - [x] 4.1 Counter `sim-count` naik bertahap dan progress bar mengikuti. Baris lowongan baru muncul satu per satu dengan status "Mengisi…" lalu "✓ Terkirim". **Sudah ada sebelumnya:** simulator berjalan sendiri (efek mengetik, status "Mengisi…", counter dan progress bar naik). Tidak ditulis ulang.
  - [x] 4.2 Tab JobStreet, LinkedIn, dan Glints mengganti isi baris dan counter per portal sesuai batas harian per portal. **Dikerjakan:** saat tab berpindah (otomatis atau diklik), isi baris dan counter ikut ke portal itu. Sebelumnya counter bisa melompat kembali ke nilai lama setelah tab diklik. Penyebut "/ 30" tetap sama untuk semua portal.
  - [x] 4.3 Animasi berhenti saat tab browser tidak aktif (`visibilitychange`) dan dimatikan untuk `prefers-reduced-motion`. **Sudah ada sebelumnya:** berhenti saat tab browser tersembunyi atau mockup tidak terlihat, dan nonaktif untuk `prefers-reduced-motion`.
  - [x] 4.4 Hapus efek laser `hcScan` yang hampir tidak terlihat. **Dikerjakan:** elemen, CSS, dan keyframes laser dihapus. **Dibatalkan (3 Des):** animasi scan dikembalikan atas permintaan pemilik; tetap mati untuk `prefers-reduced-motion`.

- [x] **5. Navigasi**
  - [x] 5.1 Scrollspy: link nav yang sesuai dengan section aktif diberi warna brand (`IntersectionObserver`, tanpa library). **Dikerjakan:** `IntersectionObserver` pada pita 35–45% tinggi layar. Link aktif berwarna biru dengan garis bawah dan `aria-current`. Dites untuk 4 link di ID dan EN (halaman memakai `scroll-behavior: smooth`, jadi tes perlu menunggu scroll selesai).
  - [x] 5.2 Menu mobile ditutup saat klik di luar atau tombol Esc. Tambahkan `aria-expanded` pada tombol toggle. **Dikerjakan:** menu tertutup saat klik di luar `#topNav` atau menekan Esc. `aria-expanded` mengikuti status menu, dan `aria-label` ID diganti ke bahasa Indonesia.

> **Fase C selesai** (task 4 dan 5). Sisa: Fase D (task 6, 7, 8).

- [x] **6. Social proof** (6.1 dilewati, tanpa izin Fannia)
  - [ ] 6.1 (Butuh izin) Testimoni Fannia: foto, posisi yang didapat, dan angka hasil. **Dilewati:** tidak ada izin dari Fannia.
  - [x] 6.2 Ubah label marquee "Pengguna kami melamar ke perusahaan seperti" menjadi label yang tidak terbaca sebagai klaim kemitraan, misalnya "Lowongan dari perusahaan seperti". **Dikerjakan:** "Lowongan dari perusahaan seperti" / "Jobs from companies like", termasuk `aria-label`. **Diperbarui (3 Des):** marquee kini berisi nama industri, bukan merek perusahaan asli, dengan label "Lowongan dari berbagai industri" / "Jobs across industries" (aturan Kiroween tentang merek dagang pihak ketiga).

- [x] **7. Kebersihan kode dan dokumen**
  - [x] 7.1 Hapus CSS yang tidak terpakai: `.hero-grid`, `.hero-copy`, `.hero-sim-wrap`, `.hero-sim-glow`, dan blok lama yang ditimpa "RESTORED TOP". Verifikasi dengan grep nama class di HTML dan JS sebelum menghapus. **Dikerjakan:** 33 class dan 2 keyframes yang tidak dirujuk HTML maupun JS dihapus per aturan CSS (bukan per baris), ditambah JS simulator lama (`simFeeds`, `switchSimTab`) yang tidak punya pemanggil. Dibuktikan lewat screenshot seluruh halaman (1440 dan 390 px, ID dan EN, animasi dimatikan): identik piksel demi piksel dengan versi sebelum pembersihan setelah label marquee lama dipulihkan.
  - [x] 7.2 Pindahkan style inline section referral (termasuk `!important`) ke class. **Dikerjakan:** 19 atribut `style` dan 2 `!important` di section referral menjadi class `ref-*`.
  - [x] 7.3 Perbarui `docs/DESIGN_SYSTEM.md`: brand accent `#5B4DFB` / hover `#4A3CE8`, sesuai steering. **Dikerjakan:** `DESIGN_SYSTEM.md` dan `docs/README.md` memakai `#5B4DFB`, dan `DECISION_LOG.md` mendapat DL-015. Dashboard memakai `#5B4DFB` di 363 tempat dan `#2563EB` di nol tempat.

- [x] **8. Verifikasi**
  - [x] 8.1 Tambah unit test di `tests/unit/test_templates.py`: ukuran HTML landing < 150 KB, tidak ada base64 gambar besar, subjudul hero berbahasa sesuai halaman, dan ada keterangan laptop/PC.
  - [x] 8.2 Tes route `/static/landing/<file>` mengembalikan 200 dengan header cache, dan path di luar `static/landing` mengembalikan 404.
  - [x] 8.3 `make check` dan `make test` lulus.
  - [x] 8.4 Screenshot ulang (seperti task 0.1). Bandingkan sebelum dan sesudah, cek tidak ada horizontal overflow di 390px. Screenshot sebelum ada di `tmp/landing-before/`. Perbandingan akhir dilakukan lewat diff piksel (lihat 7.1) dan tidak ada overflow horizontal di 390 px.
  - [x] 8.5 Lighthouse mobile dibandingkan dengan baseline. LCP harus turun. **Hasil Lighthouse 12 (mobile, 3 kali, median; font Google dimuat normal):** skor 65 → 86, FCP 4,9 s → 3,1 s, LCP 6,4 s → 3,3 s, Speed Index 4,9 s → 3,1 s, total byte 797 KB → 229 KB, TBT 0 ms dan CLS 0 di kedua versi. Koreksi: pengukuran Playwright sebelumnya (font diblokir, FCP/LCP sama di 516 ms) tidak mewakili kondisi nyata dan tidak boleh dipakai sebagai kesimpulan FCP/LCP. Data Playwright yang tetap berlaku: transfer 691 KB → 120 KB dan load 3,6 s → 0,9 s di slow 4G.

> **Fase D selesai.** Semua task selesai kecuali 6.1 (butuh izin Fannia). `pytest` penuh 454 lulus dan `make check` lulus.

## Urutan dan ukuran

| Fase | Task | Risiko | Perkiraan |
|---|---|---|---|
| A | 0, 1 | Rendah (tampilan tidak berubah) | 0,5 hari |
| B | 2, 3 | Sedang (copy dan tata letak hero) | 1 hari |
| C | 4, 5 | Rendah | 0,5–1 hari |
| D | 6, 7, 8 | Rendah | 0,5 hari |

Setiap fase dikerjakan untuk ID dan EN sekaligus, lalu diverifikasi (task 8) sebelum lanjut ke fase berikutnya.

## Tindak lanjut setelah Fase D

- [x] Latar pemandangan di section Fitur, Harga, dan CTA akhir dihapus (markup, CSS, dan test).
- [x] Tombol CTA akhir mengarah ke `/register` (ID) dan `/en/register` (EN), bukan `/login`.
- [x] Teks trial di `.kiro/steering/product.md`, `.kiro/steering/tech-security.md`, dan spec `karivio-career-os` (requirements, design, tasks) diselaraskan dengan kode: 7 hari, 10 hari via referral, 3 lamaran per hari, kunci WhatsApp berupa hash SHA-256 bergaram, batas 2 aktivasi per IP per hari.
- [x] Lighthouse dijalankan (lihat 8.5).

## Di luar cakupan

- Kirim link via email (butuh endpoint dan layanan email).
- Memecah template 3.400 baris menjadi partial Jinja. Ini disarankan, tetapi merupakan refactor tersendiri.
- Perubahan pada section selain hero, nav, testimoni, dan marquee (cara kerja, bento, harga, FAQ) akan direview terpisah.
