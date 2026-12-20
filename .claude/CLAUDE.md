# elliptical-distribution-toolkit

Tools for multivariate elliptical distributions (Gaussian and Student-t), published as
`elliptical-distribution-toolkit` on PyPI. The import name is `elliptical_distribution_toolkit`.

## Active work

Issue #6 releases 0.3.0: CI publishes to TestPyPI, verifies the release there, then publishes
byte-identical files to PyPI through trusted publishing. The plan and its progress checklist are
in `docs/development/release-0.3.0-plan.md` on the newest `feature/issue-6.MM` branch (or `main`).
Resume from the first unticked item in §9 of the plan.

Completed: issue #3 (MIT relicense and modernization), `docs/development/modernization-plan.md`;
issue #4 (docstrings and typing), `docs/development/docstrings-and-typing-plan.md`; issue #5
(TestPyPI publishing from CI), `docs/development/testpypi-publishing-plan.md`.

## Package Structure

Single-module package under `src/elliptical_distribution_toolkit/`:

- `toolkit.py` — all public functions:
  - `covariance_to_correlation`
  - `infer_data_dimension`
  - `mahal_estimated`, `mahal_explicit`
  - `minimum_sample_count_for_statistical_variance_bounds`
  - `mv_studentt_elliptical_fit`
  - `point_weights_tdist_parametric`
  - `studentt_to_gaussian_conversion`
  - `t_distribution_samplecount_loss_factor`
  - `uv_studentt_centered_fit`
  - `z_score`

Tests live in `tests/test_toolkit.py` and import the installed package.

## Conventions

- **No conda** anywhere in the dev, test or CI path. Dependencies come from uv and `uv.lock`.
- Python >= 3.12. Runtime dependencies: numpy, scipy.
- `pyproject.toml` lists dependencies by name only, one per line with a comment to the right.
  Versions come from `uv lock`; a constraint is added only when the code needs it, with a
  comment saying why.
- Lint and format: ruff, line length 80.
- Docstrings: numpy style, enforced by ruff `D` (numpy convention). Every public function has a
  runnable, deterministic Examples section; the examples and `README.md` run as doctests under pytest.
- Executable scripts have no file extension (`scripts/make-venv`). The shebang identifies the
  language.
- The dev venv lives outside the repo at `~/venvs/venv-elltk`, symlinked in as `venv`. All
  checkouts share that one venv.
- Stay conda-forge compatible: pure Python (`noarch`), runtime dependencies available on
  conda-forge, uv dev-only.
- License: MIT (from 0.3.0; earlier releases are Apache-2.0).

## Git

- Default branch: `main` (protected).
- Work happens on branches named `feature/issue-NNN.MM`: `NNN` is the issue number and `MM` is a
  two-digit sequence for successive branches on the same issue (`01`, `02`, …).
- Changes reach `main` only through an MR. Claude may merge an MR once its pipeline is green,
  as a squash commit (the GitLab project requires squash), deleting the source branch. The MR
  title is `issue #NNN: description`; it becomes the squash commit message, followed by the
  `Co-Authored-By` trailer. The MR keeps the individual commits.
- Every commit message begins with the issue number: `issue #NNN: description`.
  `environment/git-env/commit-msg-hook` enforces this locally.

## Publishing

TestPyPI and PyPI both publish from CI through trusted publishing (OIDC); no token is stored.
Run a pipeline on `main` with the pipeline input `publish`: from a cloud session with the
connector's `save_pipeline` (ref `main`, `inputs`), or from the GitLab UI (Build → Pipelines →
New pipeline). The project doesn't allow pipeline variables, so use inputs; they set the
`PUBLISH` and `DEV_VERSION` variables.

| `publish` | jobs after `build` |
|---|---|
| (empty) | none |
| `testpypi` | `publish-testpypi` → `verify-testpypi` |
| `pypi` | `publish-testpypi` → `verify-testpypi` → `publish-pypi` |

- **Order:** `testpypi` first, then `pypi`, on the same `main` commit. `verify-testpypi` installs
  the release from TestPyPI into a clean venv and runs the tests and metadata checks;
  `publish-pypi` uploads only files whose sha256 matches TestPyPI's and refuses pre-releases.
  `--check-url` makes re-runs idempotent. PyPI is irreversible: never run `publish: pypi`
  unless `verify-testpypi` and the identity check can pass in that same pipeline.
- **Proof uploads:** add the input `dev_version: X.Y.Z.devN` with `publish: testpypi`; the
  `build` job builds that version without committing it. Each `N` can be used only once.
- **Fallback:** the manual scripts `environment/publish/publish-to-testpypi` and
  `publish-to-pypi`, using credentials in `~/.pypirc` (see `.pypirc-template`).
- Details: `environment/publish/pypi-upload-details.md`.
