# PyPI Upload Instructions

This document describes how to upload the elliptical-distribution-toolkit package to TestPyPI and PyPI. Publishing is manual, from a local checkout.

## Prerequisites

1. A TestPyPI account: https://test.pypi.org/account/register/
2. A PyPI account: https://pypi.org/account/register/
3. [uv](https://docs.astral.sh/uv/) installed. The scripts run twine through `uvx`, so twine is not a project dependency.
4. API tokens in `~/.pypirc`. Copy `.pypirc-template` from the repo root to `~/.pypirc`, fill in the tokens and run `chmod 600 ~/.pypirc`. The scripts use the repository names `testpypi_elltk` and `pypi_elltk` defined there.

## Upload Process

Each script reads the version with `uv version --short`, builds the sdist and wheel with `uv build`, and uploads the files for that version from `dist/` with `uvx twine upload`.

### 1. Upload to TestPyPI first

```bash
environment/publish/publish-to-testpypi
```

Verify the package at https://test.pypi.org/project/elliptical-distribution-toolkit/ and test installation from TestPyPI:

```bash
pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ elliptical-distribution-toolkit
```

### 2. Upload to PyPI

Once the TestPyPI upload checks out:

```bash
environment/publish/publish-to-pypi
```

Verify the package at https://pypi.org/project/elliptical-distribution-toolkit/ and install it with:

```bash
pip install elliptical-distribution-toolkit
```

## Troubleshooting

- **Version already exists.** PyPI never accepts the same version twice. The version has a single source, `pyproject.toml`; bump it with `uv version --bump patch|minor|major`. The package reads its `__version__` from installed metadata, so nothing else needs editing. Also update `version` in `conda-forge.recipe/meta.yaml` if the recipe is in use.
- **Authentication errors.** Check the token in `~/.pypirc` and that it is scoped to this project.
- **Other issues.** See the twine documentation: https://twine.readthedocs.io/
