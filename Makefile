.PHONY: check audit build-gate
check:
	python3 -B -m unittest discover -s workbench/host-tests -p 'test_*.py' -v
	python3 -B scripts/host_audit.py
audit:
	python3 -B scripts/host_audit.py
build-gate:
	python3 -B scripts/host_audit.py --require-build
