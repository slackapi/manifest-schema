# Maintainers Guide

This document describes tools, tasks and workflow that one needs to be familiar with in order to effectively maintain
this project. If you use this package within your own software as is but don't plan on modifying it, this guide is
**not** for you.

## Tools

### Python

We recommend using [pyenv](https://github.com/pyenv/pyenv) for Python runtime management. If you use macOS, follow the following steps:

```bash
brew update
brew install pyenv
```

Install necessary Python runtimes for development/testing. You can rely on Travis CI builds for testing with various major versions. <https://github.com/slackapi/bolt-python/blob/main/.travis.yml>

```bash
pyenv install -l | grep -v "-e[conda|stackless|pypy]"

pyenv install 3.10.7 # select the latest patch version
pyenv local 3.10.7

pyenv versions
   system
   3.7.13
 * 3.10.7 (set by /path-to-bolt-python/.python-version)

pyenv rehash
```

Then, you can create a new Virtual Environment this way:

```bash
python -m venv env_3.10.7
source env_3.10.7/bin/activate
```

### JSON

You need a supported version of [Node.js](https://nodejs.org/en/) (see `package.json` field "engines") and `npx` (which is distributed with Node.js).

This project contains an [`.editorconfig`](../.editorconfig) file. It is used by [Prettier](https://prettier.io/) to lint and format the JSON files

### Linting & Formatting

```zsh
# Run ruff & prettier from root directory for linting
./scripts/lint.sh

# Run ruff & prettier from root directory for code formatting
./scripts/format.sh
```

## Testing

Ensure the virtual environment is activated and dependencies are installed before running scripts:

```bash
source .venv/bin/activate
pip install -U -e .
```

### Run All the Unit Tests

If you make some changes to this SDK, please write corresponding unit tests as much as possible. You can easily run all the tests by running the following script.

If this is your first time to run tests, although it may take a bit long time, running the following script is the easiest.

```bash
./scripts/install_all_and_run_tests.sh
```

Once you installed all the required dependencies, you can use the following one.

```bash
./scripts/test.sh
```

## Versioning

### Updating Changesets

This project uses [Changesets](https://github.com/changesets/changesets) to track changes and automate releases.

Each changeset describes a change to the schema and its [semantic version](http://semver.org/) impact, and a new changeset should be added when updating the schema with some change that affects consumers:

```bash
npm ci
npx changeset add
```

Alternatively, hand-write a file named `.changeset/<anything>.md`, with this format:

```md
---
"manifest-schema": minor
---

Add the user_connections feature to the manifest schema
```

The frontmatter key is always `"manifest-schema"`; the value is the [semantic version](http://semver.org/) bump level, like `patch`, `minor`, or `major`. The body becomes the changelog entry, so write it for a reader of the release notes.

Updates to documentation, tests, or CI might not require new entries.

When a PR containing changesets is merged to `main`, a different PR is opened or updated using [changesets/action](https://github.com/changesets/action) which consumes the pending changesets, bumps the version in `package.json`, updates the `CHANGELOG`, and points the `$ref` URLs of `manifest.schema.json` at the next release tag in preparation to release.

### Releases

> Note: The [`manifest.schema.json`](https://github.com/slackapi/manifest-schema/blob/main/manifest.schema.json) file on the `main` branch is production!

New versions are released when the release PR created from changesets is merged:

1. **Check GitHub**: Check if issues or pull requests are still open and either decide to postpone the release or save those changes for a future update.

2. **Review the release PR**: Verify that the version bump matches expectations, the `$ref` URLs of `manifest.schema.json` point at the next release tag, `CHANGELOG` entries are clear, and CI checks pass.

3. **Approve and merge**: Merge the release PR after getting an approval from at least one maintainer. The release workflow then creates the `v<version>` tag and a GitHub release for it.

4. **Confirm the release**: Your changes are now live on <https://raw.githubusercontent.com/slackapi/manifest-schema/main/manifest.schema.json> and the `$ref` URLs resolve at the new tag.

If the release workflow fails, the `$ref` URLs on `main` stay broken until the tag exists. Re-run the failed [Release workflow](https://github.com/slackapi/manifest-schema/actions/workflows/release.yml) first. If it still fails, tag the release commit on `main` by hand:

```bash
git fetch origin main
git tag -a v1.2.3 <release-commit-sha> -m "v1.2.3"
git push origin v1.2.3
```

Then [draft a release](https://github.com/slackapi/manifest-schema/releases/new) for that tag with its `CHANGELOG` entry.

## Everything else

When in doubt, find the other maintainers and ask.
