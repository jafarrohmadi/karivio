---
inclusion: always
---
# Karivio — Code Structure and Conventions

Clean architecture. Dependencies point inward, and this holds in the code today (no import of an outer layer from `domain/` or `application/`; `infrastructure/` never imports `handlers/`).

| Layer | Folder | Rule |
|---|---|---|
| Rules | `domain/` | Pure functions, dataclasses and `DomainError` subclasses (`domain/exceptions.py`). No I/O, no framework, no `core.*`. |
| Use cases | `application/usecases/<area>/` | One class per use case, orchestration only. Depends on the Protocols in `application/interfaces/`, never on a concrete adapter. |
| Adapters | `infrastructure/` | Repositories (`infrastructure/repositories/`) and adapters (`infrastructure/adapters/`) that implement the interfaces. PostgreSQL through `core/database.py`. |
| HTTP | `handlers/` | Parse the request (`schemas/`), call one use case, map `DomainError` to a status in `handlers/error_mapping.py`. |
| Wiring | `core/container.py` | The only place that builds use cases and picks implementations. |
| Parsers | `services/`, `core/*.py` | HR message parser, job discovery, CV parser/tailor, Excel filler, Gemini drafter. |
| Schema | `migrations/` | Alembic is the only source of the database schema (`make migrate`). |

## Adding a feature (in this order)
1. A pure rule in `domain/` with a unit test. If it parses untrusted text or guards money, quota or stage order, add a Hypothesis property in `tests/unit/test_properties.py`.
2. The use case, tested with fakes (see `tests/unit/*/fakes.py`).
3. The repository or adapter, tested against PostgreSQL in `tests/integration/`.
4. The handler and the container wiring.
5. If the UI changes, both languages (see the `frontend` steering file).

## Rules that apply everywhere
- Every repository query filters by `user_id` (`require_owner`). Never accept a user id or tier from the client.
- Raise `DomainError` subclasses, not `HTTPException`, outside `handlers/`.
- Config comes from `core/config.py` (environment). No secrets, keys or passwords in code or examples.
- Error messages shown to users are Indonesian today; do not add new English-only user-facing errors without a translation path.
- Do not put real employer or brand names in demo data, copy or screenshots. Use fictional companies (for example "PT Lentera Niaga Digital").
