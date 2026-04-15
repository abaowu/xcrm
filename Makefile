.PHONY: help backend-setup backend-dev frontend-setup frontend-dev dev seed seed-force demo-seed import-demo-school-clubs import-us-top100-club-intel db-clear clean

PY ?= python3
BACKEND_PORT ?= 8000
FRONTEND_PORT ?= 5173

help:
	@printf "xcrm Makefile targets:\n\n"
	@printf "  make backend-setup   Create venv + install backend deps\n"
	@printf "  make backend-dev     Run FastAPI (reload) on :$(BACKEND_PORT)\n"
	@printf "  make frontend-setup  Install frontend deps\n"
	@printf "  make frontend-dev    Run Vite dev server on :$(FRONTEND_PORT)\n"
	@printf "  make dev             Run backend + frontend together\n"
	@printf "  make seed            Seed test data (skips if data exists)\n"
	@printf "  make seed-force      Seed test data (clears tables first)\n"
	@printf "  make demo-seed       Clear + seed 10 demo customers\n"
	@printf "  make import-demo-school-clubs  Upsert 10 US school club intel rows\n"
	@printf "  make import-us-top100-club-intel Upsert top-100 US club intel (skips schools already in DB)\n"
	@printf "  make db-clear        Clear all CRM tables (no seeding)\n"
	@printf "  make clean           Remove venv, node_modules, build outputs\n\n"

backend-setup:
	@cd backend && \
	$(PY) -m venv .venv && \
	. .venv/bin/activate && \
	pip install -r requirements.txt

backend-dev:
	@cd backend && \
	. .venv/bin/activate && \
	uvicorn app.main:app --reload --port $(BACKEND_PORT)

frontend-setup:
	@cd frontend && npm install

frontend-dev:
	@cd frontend && npm run dev -- --port $(FRONTEND_PORT)

dev:
	@trap 'kill 0' INT TERM; \
	$(MAKE) backend-dev & \
	$(MAKE) frontend-dev & \
	wait

seed:
	@cd backend && \
	. .venv/bin/activate && \
	python -m app.seed --customers 25 --seed 7

seed-force:
	@cd backend && \
	. .venv/bin/activate && \
	python -m app.seed --force --customers 25 --seed 7

demo-seed:
	@cd backend && \
	. .venv/bin/activate && \
	python -m app.seed --force --customers 10 --seed 2026

import-demo-school-clubs:
	@cd backend && \
	. .venv/bin/activate && \
	python -m app.import_us_demo_school_clubs

import-us-top100-club-intel:
	@cd backend && \
	. .venv/bin/activate && \
	python -m app.import_us_top100_club_intel

db-clear:
	@cd backend && \
	. .venv/bin/activate && \
	python -m app.seed --clear

clean:
	@rm -rf backend/.venv backend/data frontend/node_modules frontend/dist
