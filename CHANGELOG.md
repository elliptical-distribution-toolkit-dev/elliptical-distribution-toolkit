# Changelog

## Unreleased

- CI: `verify-testpypi` waits until TestPyPI's simple index lists the release's files, not only its JSON API, before installing from it. The index can lag the JSON API, which failed the first 0.3.0 verify run.

## 0.3.0 (2026-12-20)

### License

- Relicensed from Apache-2.0 to MIT. Releases 0.0.1 and 0.2.0 remain under Apache-2.0.

### Python

- Requires Python >= 3.12 (was >= 3.7).

### Packaging and tooling

- Packaging: all metadata in `pyproject.toml` (PEP 621) with the hatchling build backend; `setup.py` and `MANIFEST.in` removed. The version has a single source, `pyproject.toml`, and `__version__` is read from installed package metadata.
- Tooling: dependencies locked with uv (`uv.lock`); `scripts/make-venv` builds the dev venv; ruff replaces black and flake8; a `Dockerfile` reproduces the CI environment; GitLab CI runs on the official uv images (lint, tests on Python 3.12–3.14, build, secret detection); the publish scripts use `uv build` and `uvx twine`. No conda in the dev, test or CI path.

### Documentation and typing

- Every public function has a complete numpy-style docstring (shapes, formulas, See Also) with a runnable example; precise `numpy.typing` annotations, and the package ships a `py.typed` marker (`Typing :: Typed`). The docstring examples and the README usage example run as doctests in CI; ruff enforces the numpy docstring convention (`D` rules).
- The public API is unchanged.

### Publishing

- TestPyPI and PyPI uploads run from GitLab CI through trusted publishing (OIDC); no API token is stored. A `main` pipeline with the input `publish: testpypi` uploads to TestPyPI and verifies the release there (clean-venv install, test suite, metadata); `publish: pypi` then uploads byte-identical files to PyPI. An optional `dev_version` input builds a dev release for TestPyPI proof uploads.
- 0.3.0 is the first release published this way.

## 0.2.0

Added implementation and unit tests.

## 0.0.1

Skeletal package release. 

The package's contents are based on Appendix C in _Signal Processing for Algorithmic Trading_ (to be published) by Jay Damask. 



