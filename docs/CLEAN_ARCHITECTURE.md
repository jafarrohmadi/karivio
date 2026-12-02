# Clean Architecture — Panduan Migrasi per Fitur

Tata letak mengikuti pola controller / usecase / repository / entity seperti `pocket-deals` dan
[bodaue/fastapi-clean-example](https://github.com/bodaue/fastapi-clean-example), disesuaikan untuk
FastAPI sinkron + psycopg2 (tanpa SQLAlchemy dan tanpa framework DI tambahan).

## Lapisan dan arah dependensi

```
handlers/ (controller)  ->  application/usecases  ->  domain/
        |                        |                      ^
        |                        v                      |
        +--> core/container.py -> infrastructure/adapters -> repositories/ (SQL)
```

| Lapisan | Folder | Isi | Boleh mengimpor |
| :--- | :--- | :--- | :--- |
| Domain | `domain/` | entity (`entities/`), aturan bisnis murni, `exceptions.py` | stdlib saja |
| Application | `application/usecases/<fitur>/`, `application/interfaces/` | satu use case per tindakan, port (`Protocol`) | `domain` |
| Infrastructure | `infrastructure/adapters/`, `infrastructure/repositories/` | adapter port, SQL | `domain`, `application.interfaces` |
| Presentation | `handlers/`, `schemas/` | controller tipis, DTO request | semua lapisan di atas |
| Composition | `core/container.py` | merakit use case dari adapter, dipakai lewat `Depends` | semua |

Aturan: `domain` dan `application` tidak mengimpor FastAPI, `core.database`, maupun `core.config`.
Kunci API, jam, dan generator ID dikirim sebagai parameter atau port.

## Contoh lengkap: billing

| Peran | Berkas |
| :--- | :--- |
| Entity | `domain/entities/payment.py` |
| Aturan murni | `domain/billing.py`, `domain/auth.py`, `domain/tracker.py`, `domain/admin.py`, `domain/profile.py`, `domain/vault.py`, `domain/bot.py`, `domain/entitlements.py`, `domain/forms.py`, `domain/jobs.py`, `domain/url_safety.py`, `domain/career_guard.py` |
| Error domain | `domain/exceptions.py` |
| Port | `application/interfaces/billing.py` |
| Use case | `application/usecases/billing/{create_payment_order,list_payments,activate_trial}.py` |
| Adapter | `infrastructure/adapters/billing.py` |
| Wiring | `core/container.py` |
| Controller | `handlers/billing.py`, `handlers/auth.py`, `handlers/tracker.py`, `handlers/admin.py`, `handlers/profile.py`, `handlers/bot.py`, `handlers/forms.py`, `handlers/cv.py`, `handlers/interview.py`, `handlers/jobs.py`, `handlers/apply_assist.py` (cek admin bersama di `handlers/dependencies.py`; status code lewat `handlers/error_mapping.py`) |
| Tes | `tests/unit/billing/` (fake repository, tanpa DB) |

## Langkah memigrasi fitur berikutnya

1. Tulis tes karakterisasi untuk perilaku sekarang (response, status code, efek ke database).
2. Pindahkan aturan murni ke `domain/<fitur>.py`; buat entity jika perlu. Entity memakai nama kolom
   yang sama dan punya `to_dict()` agar bentuk response tidak berubah.
3. Definisikan port di `application/interfaces/<fitur>.py` (hanya method yang dipakai use case).
4. Buat satu kelas use case per tindakan dengan `execute(command) -> result`. Lempar `DomainError`
   untuk pelanggaran aturan; jangan lempar `HTTPException`.
5. Buat adapter di `infrastructure/adapters/<fitur>.py` yang membungkus repository SQL.
6. Tambahkan provider di `core/container.py`, lalu pakai `Depends(provider)` di controller.
7. Controller hanya: autentikasi, rate limit, memetakan request ke command, menangkap `DomainError`
   dan memetakannya ke status code, lalu menyusun response.
8. Tulis unit test use case dengan fake; jalankan `make check test-unit test-integration` dan suite e2e.

## Status migrasi

| Fitur | Status |
| :--- | :--- |
| billing | selesai (contoh acuan) |
| auth (login, register, reset password, hapus akun, referral) | selesai |
| tracker (bank Q&A, CRM lamaran, draf AI, sync pesan HRD, ekspor) | selesai |
| admin (overview, konfirmasi/tolak pembayaran, ubah tier) | selesai |
| profile (profil, vault PIN, impor CV, AI settings) | selesai |
| bot (start/stop, status, log, Karivio Shield, trial portal) | selesai |
| forms (isi Excel, unduhan), cv (tailor, PDF, varian), interview, jobs (skor, discover), apply_assist (link ATS, email) | selesai |

Semua fitur sudah dimigrasi. Catatan pembagian peran folder lama:

- `services/` kini hanya berisi implementasi mesin yang dipakai adapter (`hr_message`, `job_discovery.fetch_live_jobstreet_jobs`, `biodata_template`).
  Aturan murninya (guard topik, SSRF, skor kecocokan) sudah ada di `domain/`.
- `core/*.py` yang besar (`excel_filler`, `cv_tailor`, `interview_prep`, `link_autofill`, `email_apply`, `cv_parser`, `ai_drafter`, `multi_cv`)
  adalah mesin infrastruktur. Controller dan use case mengaksesnya hanya lewat adapter di `infrastructure/adapters/`.
- `core/authz.py` dan `core/deps.py` adalah pembungkus HTTP tipis di atas `domain/entitlements.py` dan `infrastructure/profile_vault.py`.
- `routers/` sudah diganti nama menjadi `handlers/`, dan `repositories/` menjadi `infrastructure/repositories/`.

## Rate limit dan penghapusan data

- **Rate limit** (`infrastructure/rate_limit.py`, `core/ratelimit.py`): penghitung sliding window untuk login dan endpoint. Tanpa `REDIS_URL`
  penghitungnya per proses. Dengan `REDIS_URL`, penghitung ada di Redis (satu sorted set per kunci, skrip Lua atomik, memakai jam server Redis),
  sehingga semua worker berbagi batas. Bila Redis tidak terjangkau, otomatis turun ke penghitung lokal dan mencoba lagi tiap 5 detik.
- **Hak hapus data (UU PDP)**: `delete_user_account_and_data` menghapus semua baris milik user, termasuk `password_resets`. Kunci Trial tetap ada
  agar trial tidak bisa diklaim ulang, tetapi nomor WhatsApp hanya disimpan sebagai hash bergaram (`CLAIM_HASH_SALT`) dan `user_id`-nya diganti
  `deleted`. Log `ACCOUNT_DELETED` hanya memuat referensi anonim (`domain.auth.anonymous_reference`), tanpa nama, email, atau id.

## CI dan dependensi

- `.github/workflows/ci.yml` berjalan di setiap push ke `main` dan pull request: Python 3.11 (sama dengan Dockerfile),
  layanan PostgreSQL 16 dan Redis 7, lalu `make check`, `make test-unit`, `make test-integration`, dan `make test-e2e`
  (server dijalankan dengan Redis; job gagal bila log server memuat traceback).
- `requirements.txt` berisi batas minimum; `requirements.lock` mengunci semua paket ke versi yang sudah teruji.
  Docker dan CI memasang dari `requirements.lock`. Setelah mengubah `requirements.txt`, buat ulang dengan:
  `uv pip compile requirements.txt --python-version 3.11 --python-platform x86_64-unknown-linux-gnu -o requirements.lock`

## Kolaborator yang dipakai bersama

- `application/usecases/auth/session_issuer.py` (`SessionIssuer`): satu-satunya tempat yang membuat token sesi 30 hari; dipakai `Login` dan `Register`.
- `application/usecases/auth/onboarding.py` (`OnboardNewAccount`): profil kosong, jawaban Q&A awal, kode referral, dan kredit pengundang untuk akun baru.
- `application/usecases/forms/pdf_publisher.py` (`PublishPdf`): render HTML ke PDF di folder output dan catat pemiliknya (dasar cek anti-IDOR unduhan).

## Pengisi formulir HR

- `core/excel_filler.fill_hr_biodata_excel` kini hanya merangkai tahap: `_Sheet` (snapshot label, zona section, `mark`/`put`),
  `_Applicant` (fakta pelamar dalam bahasa formulir, termasuk `get_exp` dan `edu_map`), `_scan_fields` yang menjalankan
  `_FIELD_RULES` berurutan (aturan pertama yang mengembalikan `True` menangani sel), `_tick_choice_boxes`, `_mark_work_interest`, lalu simpan.
  Aturan baru = satu fungsi `_rule_*` baru yang disisipkan di posisi yang tepat dalam `_FIELD_RULES`.
- `services/hr_message.build_hr_questionnaire_reply`: `_CandidateFacts.from_profile` -> `_fill_question_lines` (`_answer_line`, `_lookup_qa`)
  -> lapis Gemini opsional (`_gemini_answer_open_questions`, `_gemini_free_reply`) -> `_format_reply`.
- Golden master keduanya: `python tests/golden/capture_forms.py /tmp/a.json` sebelum dan sesudah perubahan, lalu
  `python tests/golden/compare.py /tmp/a.json /tmp/b.json` (waktu dibekukan, Gemini dipalsukan, tanpa jaringan).

## Migrasi database (Alembic)

Skema hanya diubah lewat migrasi di `migrations/versions/`. Aplikasi tidak lagi membuat atau mengubah tabel saat start;
saat start ia hanya mencatat ERROR di log bila database tertinggal versi.

| Perintah | Fungsi |
| :--- | :--- |
| `make migrate` | `alembic upgrade head` (juga dijalankan otomatis oleh `make run`, `make dev`, `docker-entrypoint.sh`, dan CI) |
| `make migration m="tambah kolom x"` | Membuat berkas revisi baru; isi `upgrade()` dan `downgrade()` dengan SQL eksplisit (tanpa autogenerate) |
| `make check-schema` | Hanya membaca: membandingkan database dengan `tests/golden/schema_snapshot.json` dan melaporkan revisinya |

Aturan:
- Satu perubahan skema = satu revisi baru. Jangan mengedit revisi yang sudah berjalan di produksi.
- Setelah mengubah skema, perbarui snapshot (`tests/integration/test_migrations.py` akan gagal sampai snapshot cocok).
- Beberapa kontainer boleh menjalankan migrasi bersamaan: `migrations/env.py` mengambil advisory lock PostgreSQL.

Langkah pertama di produksi (database yang dibuat kode lama):
1. Backup database.
2. `make check-schema` terhadap produksi. Revisi akan tertulis "none"; yang penting bagian *schema drift*.
   Baseline `0001` hanya menambah yang belum ada dan tidak memperbaiki kolom yang bentuknya berbeda, jadi selesaikan
   drift yang berarti sebelum lanjut.
3. `make migrate`. Pada database lama, `0001` tidak mengubah apa pun dan `0002` menjalankan pembersihan data satu kali
   (sama dengan yang dulu dijalankan setiap start).
