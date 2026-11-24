# Feed: one-command build, test and lint for both halves (engine = Python, web = React).
# MACH's audit and stations use these targets.
include .factory/mach.mk

.PHONY: setup build test lint format e2e

setup:
	cd engine && uv sync --frozen
	cd web && npm ci --no-audit --no-fund

build:
	cd engine && uv run --frozen python -m compileall -q src
	cd web && npm run build && npm run size

test:
	cd engine && uv run --frozen pytest
	cd web && npm test
	cd web && npm run build && npm run e2e

lint:
	cd engine && uv run --frozen ruff check . && uv run --frozen ruff format --check . && uv run --frozen mypy
	cd web && npm run lint && npm run format:check

format:
	cd engine && uv run --frozen ruff format .
	cd web && npm run format

e2e:
	cd web && npm run build && npm run e2e
