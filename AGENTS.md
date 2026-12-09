# AGENTS.md

## Project Overview

Public JSON schemas defining Slack's `manifest.json` file structure. Used by IDEs to provide validation and autocomplete when developers edit `manifest.json` files.

## Commands

```bash
# Create and activate a virtual environment (first time only)
python -m venv .venv
source .venv/bin/activate

# Install dependencies (first time or after changes)
pip install -U -e .

# Run all tests
./scripts/test.sh

# Run a single test file
./scripts/test.sh tests/test_manifest_v2_schema.py

# Lint (ruff for Python, Prettier for JSON)
./scripts/lint.sh

# Format (ruff for Python, Prettier for JSON)
./scripts/format.sh
```

## Architecture

The root `manifest.schema.json` is a version router — it uses `oneOf` to dispatch to versioned schemas based on `_metadata.major_version`. When the version is absent or unset, it defaults to v1.

Versioned schemas live in `schemas/` (e.g., `manifest.schema.1.0.0.json`, `manifest.schema.2.0.0.json`). These are self-contained files with inline `definitions` — no external `$ref` beyond the version routing in the root schema.

Tests validate manifests against the schema using `jsonschema.validate()` with the registry from `tests/utils.py`, which resolves the `$ref` URLs at the `package.json` version from the local `schemas/` files, so tests pass before that tag exists. Each version has `manifest.valid.json` and `manifest.invalid.json` fixtures under `tests/manifests/v{1,2}/`.

## Style

- Python: ruff (lint + format), line length 100, config in `pyproject.toml`
- JSON: Prettier, 2-space indent, LF line endings (see `.editorconfig`)
- Tests use pytest, with a blank line between the setup, the call under test, and the assertions

## Release Process

Releases tag `$ref` URLs to a specific version (e.g., `raw.githubusercontent.com/.../v1.2.3/schemas/...`). The `main` branch is production — the root schema URL always points to `main`.

Releases use [Changesets](https://github.com/changesets/changesets). Schema changes that affect consumers add a changeset with `npx changeset add` after `npm ci` (the package name is `manifest-schema`), while docs, tests, and CI changes usually don't. The release workflow keeps a release PR open that bumps `package.json`, updates `CHANGELOG.md`, and runs `scripts/sync_versions.py` to point the `$ref` URLs at the next tag. Merging it creates the `v<version>` tag and GitHub release. See `.github/maintainers_guide.md`.
