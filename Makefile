.PHONY: test check verify smoke

test:
	python3 -m pytest

check:
	bash scripts/run_checks.sh

verify:
	python3 scripts/verify_bundle.py

smoke:
	python3 scripts/smoke_deployed_readonly.py
