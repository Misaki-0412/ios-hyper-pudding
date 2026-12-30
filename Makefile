.PHONY: check audit build-gate scanout-check
check: scanout-check
	python3 -B -m unittest discover -s workbench/host-tests -p 'test_*.py' -v
	python3 -B scripts/host_audit.py
	python3 -B scripts/staging_gate.py
audit:
	python3 -B scripts/host_audit.py
build-gate:
	python3 -B scripts/host_audit.py --require-build
scanout-check:
	@set -eu; tmp=$$(mktemp -d); trap 'rm -rf "$$tmp"' EXIT; 	  $(CC) -std=c11 -Wall -Wextra -Werror -pedantic -I drivers/board/display 	  drivers/board/display/scanout_layout.c workbench/host-tests/test_scanout_layout.c 	  -o "$$tmp/scanout-test"; "$$tmp/scanout-test"
