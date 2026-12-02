# Clean Architecture — Panduan Migrasi per Fitur

Tata letak mengikuti pola controller / usecase / repository / entity seperti `pocket-deals` dan
[bodaue/fastapi-clean-example](https://github.com/bodaue/fastapi-clean-example), disesuaikan untuk
FastAPI sinkron + psycopg2 (tanpa SQLAlchemy dan tanpa framework DI tambahan).

## Lapisan dan arah dependensi

```
routers/ (controller)  ->  application/usecases  ->  domain/
        |                        |                      ^
        |                        v                      |
        +--> core/container.py -> infrastructure/adapters -> repositories/ (SQL)
```

| Lapisan | Folder | Isi | Boleh mengimpor |
| :--- | :--- | :--- | :--- |
| Domain | `domain/` | entity (`entities/`), aturan bisnis murni, `exceptions.py` | stdlib saja |
| Application | `application/usecases/<fitur>/`, `application/interfaces/` | satu use case per tindakan, port (`Protocol`) | `domain` |
| Infrastructure | `infrastructure/adapters/`, `repositories/` | adapter port, SQL | `domain`, `application.interfaces` |
| Presentation | `routers/`, `schemas/` | controller tipis, DTO request | semua lapisan di atas |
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
| Controller | `routers/billing.py`, `routers/auth.py`, `routers/tracker.py`, `routers/admin.py`, `routers/profile.py`, `routers/bot.py`, `routers/forms.py`, `routers/cv.py`, `routers/interview.py`, `routers/jobs.py`, `routers/apply_assist.py` (cek admin bersama di `routers/dependencies.py`; status code lewat `routers/error_mapping.py`) |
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
- Perubahan yang belum dilakukan (opsional, mekanis): mengganti nama `routers/` jadi `handlers/` dan `repositories/` jadi `infrastructure/repositories/`.
