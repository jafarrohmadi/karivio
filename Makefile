# Karivio AI SaaS — Standar Operasional (pola crediq-backend Makefile)
PYTHON := ./venv/bin/python
UVICORN := ./venv/bin/uvicorn

.PHONY: run dev migrate migration check-schema check test test-unit test-integration test-e2e ext-zip ext-firefox ext-prod docker-up docker-prod clean

run: migrate
	$(PYTHON) server.py

dev: migrate
	DEV_MODE=1 $(UVICORN) server:app --host 0.0.0.0 --port 8000 --reload

# Database schema (Alembic). New change: make migration m="add column x to users", then edit the file.
migrate:
	$(PYTHON) -m alembic upgrade head

migration:
	@test -n "$(m)" || (echo 'usage: make migration m="short description"' && exit 1)
	$(PYTHON) -m alembic revision -m "$(m)"

check-schema:
	$(PYTHON) scripts/check_schema.py

check:
	$(PYTHON) -W error -m py_compile server.py core/config.py core/deps.py core/middleware.py core/authz.py core/database.py core/cv_tailor.py core/interview_prep.py core/multi_cv.py core/dashboard_page.py core/templating.py core/auth_pages.py core/blog_pages.py core/legal_pages.py core/landing_page.py core/landing_page_en.py core/admin_page.py core/welcome_page.py core/extension_package.py scripts/build_prod_ext.py scripts/build_firefox_ext.py handlers/*.py services/*.py scripts/run_e2e.py schemas/*.py infrastructure/repositories/*.py domain/*.py domain/entities/*.py application/interfaces/*.py application/usecases/*/*.py domain/auth.py domain/billing.py handlers/error_mapping.py infrastructure/*.py infrastructure/adapters/*.py core/container.py core/ratelimit.py core/logging_config.py core/migrations.py migrations/env.py migrations/versions/*.py scripts/check_schema.py
	node --check extension/background.js
	node --check extension/content.js
	node --check extension/sidepanel.js
	node --check extension/popup.js
	@echo "ALL_SYNTAX_CHECKS_PASSED"

test-unit:
	$(PYTHON) -m pytest -q tests/unit
test-integration:
	$(PYTHON) -m pytest -q tests/integration
test:
	$(PYTHON) tests/run_all_tests.py
test-e2e:
	$(PYTHON) scripts/run_e2e.py

ext-zip:
	cd extension && zip -qr ../karivio-extension-v2.0.0.zip .
	@echo "Extension zip rebuilt."

ext-firefox:
	$(PYTHON) scripts/build_firefox_ext.py

ext-prod:
	$(PYTHON) scripts/build_prod_ext.py --domain $(or $(DOMAIN),https://karivio.crediq.id)

docker-up:
	docker compose up -d --build

docker-prod:
	docker compose -f docker-compose.prod.yml up -d --build

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
