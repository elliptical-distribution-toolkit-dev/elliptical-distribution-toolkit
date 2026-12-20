# elliptical-distribution-toolkit: relicense and modernization

GitLab issue **#3** · branch `feature/issue-3.01`

This relicenses the package to MIT, then modernizes the build, dev environment and CI, starting from the released 0.2.0 code. The library code and its public API are unchanged. There is no conda anywhere in the dev, test or CI path. PyPI is the primary distribution channel; conda-forge is a future, secondary channel (§11).

---

## 1. Current state

- **License:** Apache-2.0 for releases 0.0.1 and 0.2.0.
- **Packaging:** metadata is duplicated and inconsistent across `pyproject.toml` (setuptools backend, `[project]` table) and `setup.py`. For example, numpy is unversioned in one and `>=1.23` in the other. `MANIFEST.in` lists `setup.py`.
- **Stale extras:** `[project.optional-dependencies]` lists `dev = [setuptools, bump-my-version]` and `testing = [parameterized]`, but the tests don't use `parameterized`.
- **Python:** `>=3.7`.
- **CI:** a `continuumio/miniconda3` image that runs `conda update` on every pipeline, then `unittest` + `coverage`, plus GitLab secret detection. flake8 is installed but never run. `.gitlab-ci.secret-detection.yml` is not included anywhere and is unused.
- **Dev environment:** a conda file, `environment/python/environment.yml`.
- **Leftovers from an earlier sync setup:** `.version` and `environment/publish/publish-to-elltk`.
- **Publish scripts:** `environment/publish/publish-to-{pypi,testpypi}` read the version by importing from `src/`, then upload with twine. That import stops working once the version comes from installed package metadata (§4).
- **`.dockerignore`** excludes `pyproject.toml`, `README.md`, `LICENSE` and `environment/`, so any Docker build of the package would fail.
- **README:**
  - tells users to install from conda-forge, and shows a conda-forge badge, but the package has never been published there;
  - the Python badge says `>=3.7`;
  - there's a black badge.
- **Conda recipe:**
  - its `summary` belongs to another project;
  - its `home` and `dev_url` have the wrong group path (underscores instead of hyphens);
  - its `sha256` is a TODO.
- **Tests:** they already import the installed package (`import elliptical_distribution_toolkit`).
- **Default branch:** `main`, protected. The last pipelines (Jan 2026) passed.

## 2. Workflow

1. **Git conventions:**
   1. Branch `feature/issue-3.01`, cut from `main`.
   2. Changes reach `main` only through an MR.
   3. Commit messages start with `issue #3: ` and end with the `Co-Authored-By` trailer.
2. **Merging:** once the MR pipeline is green, Claude merges with a **merge commit (not squash)**, so the relicensing commit stays visible in `main`'s history. The source branch is deleted afterwards.
3. **Progress:** recorded in the §15 checklist of this file. Ticking an item means committing the updated file to the branch.
4. **Cloud session:**
   1. The repo is public, so a session clones it directly.
   2. A cloud session's built-in `git push` works only for GitHub. Commits therefore go through the GitLab connector (`add_commit`).
   3. Alternatively, a project access token stored as a network secret for `gitlab.com` allows a plain `git push` over HTTPS.
5. **Local:** use a separate clone with SSH push.

## 3. Target layout

```
elliptical-distribution-toolkit/
├── pyproject.toml               # single source of truth
├── uv.lock                      # committed, universal lock
├── .python-version              # 3.12
├── venv -> ~/venvs/venv-elltk   # symlink, gitignored
├── .envrc                       # direnv: tells uv where the venv is (§5)
├── scripts/make-venv            # build / rebuild / upgrade the venv (§5)
├── Dockerfile                   # reproduces the CI environment (§8)
├── .dockerignore                # rewritten (§8)
├── .gitignore                   # + .uv-cache
├── .gitlab-ci.yml               # uv-based (§7)
├── .claude/CLAUDE.md            # working rules for coding agents; skills go in .claude/skills/
├── docs/development/modernization-plan.md
├── environment/
│   ├── git-env/commit-msg-hook  # unchanged
│   └── publish/                 # publish-to-pypi, publish-to-testpypi, pypi-upload-details.md (§10)
├── conda-forge.recipe/meta.yaml # corrected reference recipe (§11)
├── src/elliptical_distribution_toolkit/...
└── tests/...
```

**Deleted:**
- `setup.py` and `MANIFEST.in`
- `.version`, `environment/publish/publish-to-elltk` and `environment/python/environment.yml`
- `.gitlab-ci.secret-detection.yml`
- in `pyproject.toml`: the `[tool.black]` and `[tool.bumpversion]` sections and the stale `dev` / `testing` extras

**Unchanged:** `.pypirc-template`, `.gitattributes`, `images/`, and the manual release process.

## 4. `pyproject.toml`

Runtime dependencies are the `dependencies` array inside `[project]`, and dev tools go in `[dependency-groups]`. Dependencies are listed by **name only, with no versions**. `pyproject.toml` says *what* the package needs; `uv lock` decides *which versions*, always the newest that satisfy everything, and writes them to `uv.lock`. A version constraint goes in only when the code needs it, with a comment saying why.

`uv add <pkg>` writes a `>=` version by default, so dependencies are added by editing this file directly, followed by `uv lock`.

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "elliptical-distribution-toolkit"
version = "0.2.0"
description = "Tools related to multivariate elliptical distributions."
readme = "README.md"
license = "MIT"
license-files = ["LICENSE"]
authors = [{ name = "Jay Damask", email = "jaydamask@buell-lane-press.co" }]
requires-python = ">=3.12"
keywords = ["multivariate statistics", "elliptical distributions", "mahalanobis"]
classifiers = [
    "Development Status :: 4 - Beta",
    "Intended Audience :: Science/Research",
    "Operating System :: OS Independent",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3 :: Only",
    "Programming Language :: Python :: 3.12",
    "Programming Language :: Python :: 3.13",
    "Programming Language :: Python :: 3.14",
    "Topic :: Scientific/Engineering",
]
dependencies = [
    "numpy",                    # array math throughout
    "scipy",                    # stats distributions, special functions, optimizers
]

[project.urls]
Homepage = "https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit"
Changelog = "https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/-/blob/main/CHANGELOG.md"
Issues = "https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/-/issues"

[dependency-groups]
dev = [
    "pytest",                   # test runner; collects the unittest.TestCase classes as-is
    "pytest-cov",               # coverage reports for CI and MR widgets
    "ruff",                     # lint + format
]

[tool.hatch.build.targets.wheel]
packages = ["src/elliptical_distribution_toolkit"]

[tool.ruff]        # §6
[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "--import-mode=importlib"
```

- **Single version source.** `src/elliptical_distribution_toolkit/__init__.py` reads the version at runtime with `importlib.metadata.version("elliptical-distribution-toolkit")`. Bump it with `uv version --bump patch|minor|major`.
- **Version at release.** The version stays 0.2.0 during this work. The first release after it should be **0.3.0**: the license changes, and raising the Python floor from 3.7 to 3.12 is a breaking change for users even though the API is untouched.
- **hatchling:** mature, packaged on conda-forge, and needs no `MANIFEST.in`. The wheel target is named explicitly because the distribution name (hyphens) differs from the import name (underscores).

## 5. Lock and venv

`uv lock` writes `uv.lock`, a single universal lock across platforms and Python versions. It is committed, and CI fails if it is stale (`uv lock --check`).

`scripts/make-venv [--recreate] [--upgrade]`:

1. Checks that `uv` is installed; if not, it prints the install command.
2. Sets `UV_PROJECT_ENVIRONMENT=$HOME/venvs/venv-elltk`.
3. Sets `UV_PYTHON_PREFERENCE=only-managed`, so uv builds on its own standalone CPython 3.12 and never on a system or conda Python.
4. With `--upgrade`, runs `uv lock --upgrade` (moves every pin in `uv.lock` to the latest release) before syncing; without it, runs `uv sync --locked`.
5. Creates the symlink: `ln -sfn ~/venvs/venv-elltk venv`.

**`.envrc`.** uv's project commands (`uv add`, `uv sync`, `uv run`, `uv lock`) look for a directory named `.venv`. They ignore both the `venv/` symlink and whatever venv is activated. A two-line direnv `.envrc` exports `UV_PROJECT_ENVIRONMENT` and `UV_PYTHON_PREFERENCE` on `cd`, so hand-typed uv commands use the same venv instead of creating `.venv/`. Without direnv the script still works; only hand-typed uv commands are affected.

## 6. Ruff (replaces black + flake8)

These settings match the current black config: line length **80** and double quotes.

```toml
[tool.ruff]
line-length = 80                 # matches the former [tool.black] line-length
target-version = "py312"

[tool.ruff.lint]
select = [
    "E", "W",                    # pycodestyle
    "F",                         # pyflakes
    "I",                         # import sorting
    "B",                         # bugbear
    "UP",                        # pyupgrade to the 3.12 floor (e.g. Union[X, Y] -> X | Y)
    "NPY",                       # numpy deprecations
]
```

- **`N` (naming) stays off.** Math-style names are deliberate.
- **The reformat should be small.** Ruff's formatter matches black, so formatting at the same 80 columns should change little. The `UP` autofixes go in their own commit. If either commit turns out large, its SHA goes into `.git-blame-ignore-revs`.

## 7. GitLab CI (`.gitlab-ci.yml`)

```yaml
workflow:
  rules:
    - if: $CI_PIPELINE_SOURCE == "web"
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH && $CI_OPEN_MERGE_REQUESTS
      when: never
    - if: $CI_COMMIT_BRANCH
    - if: $CI_COMMIT_TAG
```

**When pipelines run:**
1. Pushing to a branch runs a branch pipeline.
2. Opening an MR runs an MR pipeline, which replaces the branch pipeline so jobs don't run twice.
3. Merging to `main`, pushing a tag, or a manual *Run pipeline* also runs one.

| Stage | Job | What |
|---|---|---|
| lint | `lint` | `uv lock --check`; `ruff check`; `ruff format --check` |
| test | `pytest` × {3.12, 3.13, 3.14} | `parallel: matrix` over `ghcr.io/astral-sh/uv:<pinned>-python3.X-trixie-slim` (the uv project no longer publishes bookworm tags for current releases); `uv sync --locked`; pytest with JUnit and Cobertura coverage reports; coverage regex kept for the badge |
| build | `build` | `uv build` builds the sdist and wheel; the wheel is installed into a clean env and imported as a smoke test; both are saved as artifacts |
| security | `secret_detection` | GitLab template, as today |

- **uv version:** pinned once, in a CI variable.
- **Cache:** `UV_CACHE_DIR` is cached with a key on `uv.lock`, and `uv cache prune --ci` runs at the end of each job.
- **Python 3.15:** joins the matrix as `allow_failure` if NumPy and SciPy publish 3.15 wheels.
- **Validation:** the file is checked with GitLab's CI lint (`validate_ci_file`) before each push.

## 8. Docker

CI uses the official uv images directly. The `Dockerfile` reproduces the CI environment locally:

```bash
docker build -t elltk .
docker run --rm elltk pytest
```

It follows uv's two-layer pattern:
1. Sync dependencies from `uv.lock` only (`--no-install-project`), so that layer is rebuilt only when the lock changes.
2. Copy the source and sync again.

The venv in the image is at `/opt/venv-elltk`.

`.dockerignore` is rewritten:
- it keeps out VCS, caches, build outputs, venvs (`venv`, `.venv`, `.uv-cache`), IDE files, `images/`, `conda-forge.recipe/` and `environment/`;
- it must **not** exclude `pyproject.toml`, `uv.lock`, `README.md` or `LICENSE`, because the build needs them.

## 9. Tests

- The tests already import the installed package, so no import changes are needed.
- They run with pytest, which collects the existing `unittest.TestCase` classes unchanged.
- `tests/__init__.py` can stay; `--import-mode=importlib` makes it harmless.

## 10. Publish scripts

`environment/publish/publish-to-pypi` and `publish-to-testpypi` keep their names, their twine and `~/.pypirc` credentials, and their repository names (`pypi_elltk`, `testpypi_elltk`). They change to:

```bash
VERSION=$(uv version --short)
uv build
uvx twine upload --verbose --repository pypi_elltk dist/elliptical_distribution_toolkit-${VERSION}*
```

- `uv version --short` reads the version from `pyproject.toml`, with nothing installed.
- `uvx twine` runs twine without adding it to the project.
- `pypi-upload-details.md` is updated to match: the script names, a single version source, and no `setup.py`.

## 11. conda-forge compatibility (secondary channel)

The package is **not yet on conda-forge**. Submitting it (a PR to `conda-forge/staged-recipes`) is a follow-up (§13). Until then:

1. **Stay pure Python (`noarch: python`).** No compiled extensions.
2. **Only depend on packages that conda-forge carries.** numpy and scipy both do. Check before adding any new runtime dependency.
3. **Keep uv dev-only.** Nothing at runtime or build time may need it; hatchling is the only build requirement.
4. **Correct `conda-forge.recipe/meta.yaml`** so it's ready for submission:
   1. `name: elliptical-distribution-toolkit`;
   2. the source URL points at the PyPI sdist `elliptical_distribution_toolkit-{{ version }}.tar.gz`;
   3. `hatchling` and `pip` in `host`;
   4. the `python_min` convention: `python >={{ python_min }}` in `host` and `run`, and `python_min: "3.12"` in the recipe context;
   5. unversioned `numpy` and `scipy` in `run`;
   6. `summary: Tools related to multivariate elliptical distributions.`;
   7. `home` and `dev_url` set to `https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit`;
   8. `license: MIT`;
   9. `sha256` filled in at release time.

## 12. README and CHANGELOG

1. **README:**
   1. **Badges:** the Python badge shows `>=3.12`; the numpy-version badge is removed (numpy is unversioned); the black badge is replaced with a ruff badge; the conda-forge badge is removed until the package is published there. The license badge is already MIT.
   2. **Install section:** PyPI only. The conda-forge instructions come back once the package is published there.
2. **CHANGELOG:** an **Unreleased** section with:
   1. the relicense to MIT;
   2. the Python floor of 3.12;
   3. the packaging and tooling changes;
   4. a note that the API is unchanged.

   Existing entries stay as they are.

## 13. Out of scope (follow-up issues)

1. Submitting the package to conda-forge (staged-recipes).
2. Automated publishing: `uv publish` on tag, using PyPI trusted publishing. This would retire the twine scripts and `.pypirc-template`.
3. Releasing 0.3.0.

## 14. Commit sequence

1. `issue #3: relicense from Apache-2.0 to MIT`
2. `issue #3: modernization plan and CLAUDE.md`
3. `issue #3: remove sync leftovers, conda env file and unused CI file`
4. `issue #3: pyproject to PEP 621 + hatchling; drop setup.py, MANIFEST.in; single-source version`
5. `issue #3: uv.lock, .python-version, make-venv, .envrc, gitignore`
6. `issue #3: ruff config; remove black config`
7. `issue #3: ruff format`
8. `issue #3: ruff check autofixes`
9. `issue #3: Dockerfile; rewrite dockerignore`
10. `issue #3: CI on uv images`
11. `issue #3: publish scripts use uv version, uv build and uvx twine`
12. `issue #3: conda-forge recipe corrected for submission`
13. `issue #3: README badges and install section; CHANGELOG Unreleased`

### Verification before the MR

1. `make-venv` builds `~/venvs/venv-elltk`, and the `venv` symlink resolves to it.
2. pytest passes on 3.12.
3. `ruff check` and `ruff format --check` are clean.
4. `uv build` succeeds, and the built wheel imports in a clean env (`import elliptical_distribution_toolkit` and one function call).
5. `docker build` succeeds and pytest passes inside the container.
6. `uv version --short` prints `0.2.0`, which the publish scripts depend on.
7. The branch pipeline is green.

## 15. Progress checklist

To resume:
1. Read this file from `feature/issue-3.01`.
2. Check the branch's commits and its latest pipeline.
3. Continue from the first unticked item.

### A. Prerequisites
- [x] Issue #3 opened
- [x] 1. Relicense commit
- [x] 2. Plan and `.claude/CLAUDE.md` on the branch
- [x] Author says go

### B. Setup
- [x] Repo cloned (cloud session or local)
- [x] `uv python install 3.12` works
- [x] Docker daemon usable (`docker info`); if not, check 5 is done on another machine

### C. Commits (§14)
- [x] 3. remove sync leftovers, conda env file and unused CI file
- [x] 4. pyproject to PEP 621 + hatchling; single-source version
- [x] 5. uv.lock, .python-version, make-venv, .envrc, gitignore
- [x] 6. ruff config; remove black config
- [x] 7. ruff format
- [x] 8. ruff check autofixes
- [x] 9. Dockerfile; rewrite dockerignore
- [x] 10. CI on uv images
- [x] 11. publish scripts
- [x] 12. conda-forge recipe
- [x] 13. README and CHANGELOG
- [x] `.git-blame-ignore-revs` added, if commit 7 or 8 is large (not needed: 7 and 8 are small)

### D. Verification (§14)
- [x] 1. `make-venv` builds the venv; `venv` symlink resolves
- [x] 2. pytest passes on 3.12
- [x] 3. `ruff check` + `ruff format --check` clean
- [x] 4. `uv build` succeeds; wheel imports in a clean env
- [x] 5. `docker build` succeeds; pytest passes in the container
- [x] 6. `uv version --short` prints `0.2.0`

### E. GitLab
- [x] `.gitlab-ci.yml` passes `validate_ci_file`
- [x] Branch pipeline green: lint, pytest 3.12/3.13/3.14, build, secret_detection
- [x] MR opened into `main` with `Closes #3`
- [ ] MR pipeline green
- [ ] MR merged with a merge commit (not squash); source branch deleted; #3 closed

### F. Hand-off
- [ ] Final report to the author, including deviations from this plan

### Notes
<!-- deviations, blockers, pipeline URLs, commit SHAs -->
- Commits 3–13 were made through the GitLab connector (`add_commit`), one commit per §14 item. Each commit also ticks its own checklist item; the go and setup ticks are in commit 3, the verification ticks in commit 13.
- uv is pinned at 0.11.32. Its images are `-trixie-slim`; the uv project no longer publishes `-bookworm-slim` tags for current releases (§7, §8).
- Python 3.15: NumPy and SciPy publish cp315 wheels, but there is no `python3.15` uv image yet, so `pytest-3.15` (`allow_failure`) runs on the plain uv image with a uv-managed 3.15.
- ruff: besides autofixes, commit 8 hand-wraps six E501 lines in the tests and adds per-file ignores: F401 in `__init__.py` (public re-exports) and NPY002 in `tests/` (the seeded legacy RNG keeps regression values fixed). Library code changes are limited to the `X | Y` annotations, import order and a raw docstring.
- conda-forge recipe: `host` pins `python {{ python_min }}` (exact), per the conda-forge `python_min` convention, rather than `>=`; `run` uses `>={{ python_min }}`.
- Verification check 5 was run in the cloud session with the session's proxy CA injected through a local-only build context; the committed `Dockerfile` has no such change.
- Branch pipeline (green): https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/-/pipelines/3223802409
- MR: https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/-/merge_requests/1
