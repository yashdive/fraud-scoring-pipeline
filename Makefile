.PHONY: setup test lint format data run

setup:
	pip install -e ".[dev]"

test:
	pytest -q

lint:
	ruff check . && ruff format --check .

format:
	ruff check --fix . && ruff format .

data:
	@echo "Fill in: command that downloads raw data into data/raw"

run:
	@echo "Fill in: command that runs the system"
