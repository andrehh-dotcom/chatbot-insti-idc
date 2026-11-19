PYTHON ?= python3
VENV   := .venv
BIN    := $(VENV)/bin

.PHONY: install run sim test seed

install:
	$(PYTHON) -m venv $(VENV)
	$(BIN)/pip install -q --upgrade pip
	$(BIN)/pip install -q -r requirements.txt

run:
	$(BIN)/uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

sim:
	$(BIN)/python scripts/simulate.py

test:
	$(BIN)/pytest -q

seed:
	$(BIN)/python -c "from app import db; c = db.connect('./data/idc.db'); db.init_db(c); db.seed_db(c); print('DB lista en ./data/idc.db')"
