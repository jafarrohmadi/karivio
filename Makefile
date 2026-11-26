# Karivio AI SaaS — Standar Operasional (pola crediq-backend Makefile)
PYTHON := ./venv/bin/python
UVICORN := ./venv/bin/uvicorn

.PHONY: run dev check test ext-zip ext-firefox docker-up docker-prod clean

run:
	$(PYTHON) server.py

dev:
	DEV_MODE=1 $(UVICORN) server:app --host 0.0.0.0 --port 8000 --reload

check:
	$(PYTHON) -W error -m py_compile server.py core/config.py core/deps.py core/middleware.py core/authz.py core/database.py core/cv_tailor.py core/interview_prep.py core/multi_cv.py core/dashboard_page.py routers/*.py
	node --check extension/background.js
	node --check extension/content.js
	node --check extension/sidepanel.js
	node --check extension/popup.js
	@echo "ALL_SYNTAX_CHECKS_PASSED"

test:
	$(PYTHON) tests/run_all_tests.py

ext-zip:
	cd extension && zip -qr ../karivio-extension-v2.0.0.zip .
	@echo "Extension zip rebuilt."

ext-firefox:
	$(PYTHON) scripts/build_firefox_ext.py

docker-up:
	docker compose up -d --build

docker-prod:
	docker compose -f docker-compose.prod.yml up -d --build

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
