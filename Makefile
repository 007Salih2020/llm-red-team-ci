.PHONY: help install setup eval ui start report baseline clean test lint

PORT ?= 8501

help:
	@echo "LLM Red Team CI Pipeline - Available Commands"
	@echo ""
	@echo "  make install    - Install Python dependencies"
	@echo "  make setup      - Complete setup (install + promptfoo)"
	@echo "  make eval       - Run security evaluations"
	@echo "  make ui         - Launch Streamlit dashboard on PORT=$(PORT)"
	@echo "  make start      - Clear caches, free the port, and launch Streamlit"
	@echo "  make report     - Generate HTML report"
	@echo "  make baseline   - Save current results as baseline"
	@echo "  make clean      - Clean generated files"
	@echo "  make test       - Run unit tests"
	@echo "  make lint       - Run code linters"

install:
	pip install -r requirements.txt

setup: install
	npm install -g promptfoo
	mkdir -p reports logs
	cp .env.example .env
	@echo "Setup complete! Edit .env with your Azure credentials."

eval:
	python scripts/run_evals.py

ui:
	streamlit run ui.py --server.port $(PORT)

start:
	bash ./start.sh $(PORT)

report:
	python scripts/export_html.py

baseline:
	@if [ -f reports/summary.json ]; then \
		cp reports/summary.json reports/baseline.json; \
		echo "Baseline saved to reports/baseline.json"; \
	else \
		echo "No summary.json found. Run 'make eval' first."; \
	fi

compare:
	python scripts/compare_baseline.py

clean:
	rm -rf reports/*.json reports/*.md reports/*.html
	rm -rf logs/*.log
	rm -rf __pycache__ app/__pycache__ app/services/__pycache__ scripts/__pycache__ tests/__pycache__
	rm -rf .promptfoo/cache .pytest_cache .mypy_cache .ruff_cache .streamlit/cache

test:
	pytest tests -v --cov=app --cov-report=html

lint:
	ruff check app/ scripts/
	mypy app/ scripts/
	black --check app/ scripts/

format:
	black app/ scripts/
	ruff check --fix app/ scripts/
