# PyPI Upload Instructions

This document describes how to upload the elliptical-distribution-toolkit package to TestPyPI and PyPI. Both run from GitLab CI through trusted publishing (below). The manual scripts, from a local checkout, remain as a fallback.

## PyPI from CI (trusted publishing)

Run two pipelines on `main`, on the same commit:

1. Input `publish: testpypi`: `publish-testpypi` uploads the sdist and wheel to TestPyPI, then `verify-testpypi` waits for the release on TestPyPI, installs it into a clean venv, runs `pytest tests` against the installed package and checks its metadata (version, `License-Expression: MIT`, `Requires-Python: >=3.12`, `py.typed`).
2. Input `publish: pypi`: the same two jobs (the TestPyPI upload is skipped, files already exist), then `publish-pypi`. It refuses a pre-release or a set `DEV_VERSION`, checks that every file in `dist/` has the sha256 TestPyPI lists for it (`scripts/testpypi-check identity`), and uploads to PyPI with `--check-url`.

PyPI never accepts a version twice, so 2 runs only after 1 is green.

- **Trusted publisher on pypi.org:** type GitLab, namespace `elliptical-distribution-toolkit-dev`, project `elliptical-distribution-toolkit`, pipeline file `.gitlab-ci.yml`, environment `pypi`.
- **Token variable:** pypi.org's audience is `pypi`, so the job's `id_tokens` entry is `PYPI_ID_TOKEN` with `aud: pypi`.

## TestPyPI from CI (trusted publishing)

The `publish-testpypi` job in `.gitlab-ci.yml` uploads the sdist and wheel built by the same pipeline to TestPyPI. It authenticates with GitLab trusted publishing (OIDC): no token is stored in GitLab, in the repo or in the job.

- **Trigger:** a pipeline on `main` with the pipeline input `publish` set to `testpypi`, from the GitLab UI (Build → Pipelines → New pipeline, Inputs) or the API (a cloud session uses the GitLab connector's `save_pipeline` with `inputs`). The project doesn't allow pipeline variables to be set, so the trigger is an input; it sets the `PUBLISH` variable that the job's rule reads. The job runs only on the default branch, only from a `web` or `api` pipeline, and only when `PUBLISH` is `testpypi`.
- **Dev versions:** add the input `dev_version` (e.g. `0.3.0.dev1`, which sets `DEV_VERSION`) to build and upload that version instead of the one in `pyproject.toml`. The change is made inside the job and never committed. TestPyPI never accepts the same file twice, so each `N` can be used once.
- **Re-runs:** `uv publish --check-url` skips files that are already on TestPyPI, so re-running a pipeline uploads nothing new.
- **Trusted publisher on test.pypi.org:** type GitLab, namespace `elliptical-distribution-toolkit-dev`, project `elliptical-distribution-toolkit`, pipeline file `.gitlab-ci.yml`, environment `testpypi`. These must match the job's OIDC claims exactly.
- **Token variable:** uv reads the OIDC token from `<AUD>_ID_TOKEN`; TestPyPI's audience is `testpypi`, so the job's `id_tokens` entry is `TESTPYPI_ID_TOKEN` with `aud: testpypi`.

## Prerequisites

1. A TestPyPI account: https://test.pypi.org/account/register/
2. A PyPI account: https://pypi.org/account/register/
3. [uv](https://docs.astral.sh/uv/) installed. The scripts run twine through `uvx`, so twine is not a project dependency.
4. API tokens in `~/.pypirc`. Copy `.pypirc-template` from the repo root to `~/.pypirc`, fill in the tokens and run `chmod 600 ~/.pypirc`. The scripts use the repository names `testpypi_elltk` and `pypi_elltk` defined there.

## Manual upload (fallback)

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
