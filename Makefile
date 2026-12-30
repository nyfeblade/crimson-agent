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
	python3 tests/verify.py
	python3 tests/source.py "$(CB)"
	python3 tests/negotiate.py "$(CB)"
	python3 tests/response_policy.py "$(CB)"
	python3 tests/session_checks.py "$(CB)"
	python3 tests/caption.py
	python3 tests/pool_test.py "$(CB)"
ifeq ($(shell uname -s),Darwin)
	python3 tests/permissions.py "$(CB)"
endif
