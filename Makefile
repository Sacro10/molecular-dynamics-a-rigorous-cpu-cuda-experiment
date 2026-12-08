PYTHON ?= .venv/bin/python

.PHONY: inventory prepare smoke analyze test
inventory:
	$(PYTHON) scripts/inspect_compute.py
prepare:
	$(PYTHON) scripts/prepare.py
smoke:
	$(PYTHON) scripts/run.py --config configs/smoke.json --platform CPU --output results/smoke-new
analyze:
	$(PYTHON) scripts/analyze.py --input results/smoke-new
test:
	$(PYTHON) -m pytest -q
