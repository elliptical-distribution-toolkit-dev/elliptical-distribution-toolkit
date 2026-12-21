# elliptical-distribution-toolkit

Tools for multivariate elliptical distributions (Gaussian and Student-t), published as
`elliptical-distribution-toolkit` on PyPI. The import name is `elliptical_distribution_toolkit`.

## Plans

Each issue's plan is its issue description. A run copies it to
`docs/development/<name>-plan.md` on the feature branch and ticks its progress checklist there.
Before the MR merges, the plan's Notes are posted as a comment on the issue and the plan file is
deleted, so `main` holds no plans. The launch prompt names the issue and the plan. This file holds
only lasting conventions.

## Package Structure

Package under `src/elliptical_distribution_toolkit/`:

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
- `types.py` — the result dataclasses (`CorrelationDecomposition`,
  `CenteredStudentTFit`, `EllipticalStudentTFit`) and the named array types
  (`DataPanel`, `Location`, `ScatterMatrix`, `CorrelationMatrix`,
  `WeightVector`, `DistanceVector`).
- `_validate.py` — private input checks; each raises a `ValueError` that
  names the argument.

`__init__.py` re-exports the public functions and types.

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
- Reference implementation for layout, CI, release and docs conventions: thucyd
  (`gitlab.com/thucyd-dev/thucyd`).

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
`PUBLISH`, `DEV_VERSION` and `RELEASE_SHA_INPUT` variables.

| `publish` | jobs after `build` |
|---|---|
| (empty) | none |
| `testpypi` | `publish-testpypi` → `verify-testpypi` |
| `pypi` | `publish-testpypi` → `verify-testpypi` → `publish-pypi` → `release` |
| `release` | only `release-notes` → `verify-published` → `release` (no lint, tests or build) |

- **Order:** `testpypi` first, then `pypi`, on the same `main` commit. `verify-testpypi` installs
  the release from TestPyPI into a clean venv and runs the tests and metadata checks;
  `publish-pypi` uploads only files whose sha256 matches TestPyPI's and refuses pre-releases.
  `--check-url` makes re-runs idempotent. PyPI is irreversible: never run `publish: pypi`
  unless `verify-testpypi` and the identity check can pass in that same pipeline.
- **Proof uploads:** add the input `dev_version: X.Y.Z.devN` with `publish: testpypi`; the
  `build` job builds that version without committing it. Each `N` can be used only once.
- **Tags and Releases:** after `publish-pypi` succeeds, `release` creates the tag
  `elliptical-distribution-toolkit-<version>` at the published commit and a GitLab Release whose
  notes are the version's `## <version> (` section of `CHANGELOG.md` (the `release-notes` job
  fails if it is empty), with a link to PyPI. Never tag a release by hand.
- **Release-only:** for a version already on PyPI, run `publish: release` with
  `release_sha: <40-hex main commit it was published from>`. The version comes from
  `pyproject.toml` at that commit; `verify-published` checks that PyPI's files match TestPyPI's,
  and the commit must be an ancestor of `main`.
