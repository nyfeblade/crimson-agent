BLOOD ?= blood
export BLOOD_CACHE_DIR ?= $(HOME)/.cache/crimson-agent/blood
export BLOOD_CACHE_MAX_GB ?= 1
export BLOOD_RT_SCRUB := 1
export BLOOD_RT_NOCACHE := 1
export CB := $(CURDIR)/bin/crimson

.PHONY: build deps check test integration
build: deps
	mkdir -p bin
	$(BLOOD) build crimson.agent.main --release --opt 3 --lto full -o bin/crimson

# Opt-in experiment. Keep the regular binary and packaging gates unchanged.
.PHONY: profiled
profiled: deps
	BLOOD="$(BLOOD)" $(PYTHON) scripts/profile-build.py

deps:
	@$(BLOOD) --version | grep -Eq '^blood 0\.0\.25( |$$)' || { echo 'Use Blood 0.0.25 for this preview.' >&2; exit 1; }
	$(BLOOD) pkg fetch
	$(BLOOD) pkg fetch --frozen

check: deps
	$(BLOOD) check
	$(BLOOD) lint

test: check
	$(BLOOD) test

integration:
	mkdir -p .build
	$(CC) -std=c11 -Wall -Wextra -Werror -I apps/crimson-agent tests/https_check.c -o .build/https-check $(if $(filter Linux,$(shell uname -s)),-ldl -pthread)
	.build/https-check
	python3 tests/install.py
	python3 tests/smoke.py "$(CB)"
	python3 tests/readiness.py "$(CB)"
	python3 tests/enter.py "$(CB)"
	python3 tests/commit.py "$(CB)"
	python3 tests/key_protocol.py "$(CB)"
	python3 tests/verify.py
	python3 tests/documents.py "$(CB)"
	python3 tests/loopback_styles.py "$(CB)"
	python3 tests/capture.py "$(CB)"
	python3 tests/capture_ready.py "$(CB)"
	python3 tests/branches.py "$(CB)"
	python3 tests/modules.py "$(CB)"
	python3 tests/source.py "$(CB)"
	python3 tests/negotiate.py "$(CB)"
	python3 tests/response_policy.py "$(CB)"
	python3 tests/session_checks.py "$(CB)"
	python3 tests/caption.py
	python3 tests/pool_test.py "$(CB)"
ifeq ($(shell uname -s),Darwin)
	python3 tests/permissions.py "$(CB)"
endif

PYTHON ?= python3

.PHONY: release-gate test-release-gate
release-gate:
	@test -n "$(EVIDENCE)" && test -n "$(BASE)" && test -n "$(CANDIDATE)" || { echo 'Set EVIDENCE, BASE and CANDIDATE' >&2; exit 2; }
	@$(PYTHON) scripts/release-gate.py "$(EVIDENCE)" --base "$(BASE)" --candidate "$(CANDIDATE)"

test-release-gate:
	@$(PYTHON) tests/release_gate.py
	@$(PYTHON) tests/reuse_gate.py

# The live process check uses only pinned files from the local benchmark.
REACT_ASSETS ?= $(patsubst %/evidence,%,$(patsubst %/,%,$(EVIDENCE)))/cache/apps
.PHONY: reuse-gate
reuse-gate:
	@test -n "$(CANDIDATE)" && test -d "$(REACT_ASSETS)" || { echo 'Set CANDIDATE and REACT_ASSETS or EVIDENCE' >&2; exit 2; }
	@$(PYTHON) scripts/reuse_gate.py "$(CANDIDATE)" "$(REACT_ASSETS)"

# Stage a private copy before validation. Test and archive those exact bytes.
.PHONY: package
package: test-release-gate
	@test -n "$(CANDIDATE)" && test -x "$(CANDIDATE)" || { echo 'Set CANDIDATE to an executable' >&2; exit 2; }
	@mkdir -p .build
	@set -eu; stage=$$(mktemp -d "$(CURDIR)/.build/package.XXXXXX"); \
	trap 'rm -rf "$$stage"' EXIT; \
	cp "$(CANDIDATE)" "$$stage/crimson"; \
	$(MAKE) release-gate CANDIDATE="$$stage/crimson"; \
	$(MAKE) reuse-gate CANDIDATE="$$stage/crimson"; \
	$(MAKE) test; \
	$(MAKE) integration CB="$$stage/crimson"; \
	tar -czf "$$stage/crimson.tar.gz" LICENSE SECURITY.md notices -C "$$stage" crimson; \
	(cd "$$stage" && shasum -a 256 crimson.tar.gz > SHA256SUMS); \
	mkdir -p .build/release; \
	mv "$$stage/crimson.tar.gz" "$$stage/SHA256SUMS" .build/release/
