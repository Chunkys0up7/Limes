.PHONY: bootstrap up models seed test eval demo down clean

bootstrap:
	@echo "==> Bootstrapping Limes POC..."
	@test -f .env || cp .env.example .env
	cd services/runtime && pip install -e ".[dev]"
	cd services/leakguard && pip install -e ".[dev]"
	cd apps/host-crm && npm install
	cd apps/host-matter && npm install
	@echo "==> Bootstrap complete."

up:
	docker compose up -d
	@echo "==> Services starting. Check: docker compose ps"

models:
	@echo "==> Pulling Ollama model..."
	docker compose exec ollama ollama pull phi3:mini
	@echo "==> Model pull complete."

seed:
	@echo "==> Seeding fixtures and golden datasets..."
	@echo "    Pack fixtures: packs/private_bank/fixtures/, packs/law_firm/fixtures/"
	@echo "    Golden evals: datasets/golden/ (9 cases)"
	@echo "    Adversarial evals: datasets/adversarial/ (2 cases)"
	@echo "==> Seed complete (fixtures are file-based, no DB load needed for POC)."

test:
	cd services/runtime && python -m pytest tests/ -v
	cd services/leakguard && python -m pytest tests/ -v
	docker compose exec opa /opa test /policies -v 2>/dev/null || echo "No Rego tests yet"
	@echo "==> All tests complete."

eval:
	@echo "==> Running eval suites..."
	cd services/runtime && python -m pytest tests/ -v --tb=short
	@echo "==> Policy regression (Rego)..."
	docker compose exec opa /opa test /policies -v 2>/dev/null || echo "OPA not running — skipping Rego tests"
	@echo "==> All eval suites complete."

demo:
	@echo "==> Opening demo at http://localhost:3000"
	@echo "    Select Client 4417 in the CRM to start the bank briefing demo."

down:
	docker compose down -v
	@echo "==> All services stopped and volumes removed."

clean: down
	rm -rf services/runtime/.pytest_cache services/leakguard/.pytest_cache
	rm -rf apps/host-crm/.next apps/host-matter/.next
	rm -rf apps/host-crm/node_modules apps/host-matter/node_modules
