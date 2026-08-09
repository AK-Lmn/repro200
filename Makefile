.PHONY: check test readme

check:
	python3 -m harness check

test:
	python3 -m pytest -q

readme:
	python3 -m harness readme
