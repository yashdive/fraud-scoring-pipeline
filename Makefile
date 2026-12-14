.PHONY: setup test lint format data run

# Run every tool through the active interpreter, so a stray pip or pytest
# earlier on PATH (for example a system Python) is never picked up.
PYTHON ?= python

setup:
	$(PYTHON) -m pip install -e ".[dev]"

test:
	$(PYTHON) -m pytest -q

lint:
	$(PYTHON) -m ruff check . && $(PYTHON) -m ruff format --check .

format:
	$(PYTHON) -m ruff check --fix . && $(PYTHON) -m ruff format .

data:
	$(PYTHON) -m fraud.download

run:
	@echo "Fill in: command that runs the system"
