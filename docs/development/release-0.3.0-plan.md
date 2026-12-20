# elliptical-distribution-toolkit: release 0.3.0

GitLab issue **#6** · branches `feature/issue-6.01` (the release) and `feature/issue-6.02` (post-release record)

Version 0.3.0 is on TestPyPI and PyPI. It is the first release under MIT, requiring Python ≥ 3.12, and it includes the modernization (#3), the docstrings and typing (#4) and CI publishing (#5).

One CI build produces the sdist and wheel. CI publishes them to TestPyPI, verifies them there (a clean-venv install plus the test suite against the installed package), then publishes **byte-identical** files to PyPI through a second trusted publisher. No tokens are stored anywhere. The CHANGELOG has a dated 0.3.0 entry, and the conda-forge recipe carries version 0.3.0. Its `sha256` is filled in by the conda-forge submission issue.

---

## 1. Current state

1. **Version:** `pyproject.toml` says 0.2.0. PyPI's latest is 0.2.0 (Apache-2.0). TestPyPI has 0.0.1, 0.2.0 and the `0.3.0.devN` proof upload(s) from #5.
2. **CI after #5:**
   1. The `build` job (with the optional `DEV_VERSION`) feeds `publish-testpypi`.
   2. `publish-testpypi` runs on `main`, from an `api` or `web` pipeline, when `PUBLISH == "testpypi"`.
   3. It authenticates through trusted publishing (`aud: testpypi`, environment `testpypi`) and uses `--check-url`.
   4. The path #5 took, uv-native or `scripts/mint-pypi-token`, is recorded in its plan's Notes; this plan follows it.
3. **Trusted publishers:**
   1. test.pypi.org: configured (environment `testpypi`).
   2. pypi.org: **added by the author before the run.** Type GitLab, namespace `elliptical-distribution-toolkit-dev`, project `elliptical-distribution-toolkit`, file `.gitlab-ci.yml`, environment `pypi`.
4. **CHANGELOG:** the Unreleased section holds the entries from #3, #4 and #5.
5. **Recipe:** `conda-forge.recipe/meta.yaml` says version 0.2.0, and its `sha256` is a TODO comment.
6. **Tags:** none in the repo. The connector can't create tags, so the author creates `v0.3.0` in the GitLab UI.
7. **Prerequisites:** #4 and #5 are merged. This plan reaches `main` through #5's MR.
8. **Same session as #5:** the cloud session that runs #5 continues straight into this plan once #5's MR has merged. It doesn't wait for the author in between.

## 2. Workflow

1. **Git:**
   1. `feature/issue-6.01` carries the release changes. The session creates it from `main` with the connector's `add_branch` after #5 merges, so it already contains #4, #5 and this plan.
   2. `feature/issue-6.02` is cut from `main` after publishing. It records the publish results (checklist ticks, Notes, URLs), because `main` is protected.
   3. Changes reach `main` only through an MR.
   4. Commit messages start with `issue #6: ` and end with the `Co-Authored-By` trailer.
2. **Merging:** once each MR's pipeline is green, Claude merges with a **squash commit** (the project requires squash) and deletes the source branch. The squash commit message is the MR title, `issue #6: …`, followed by the `Co-Authored-By` trailer.
   1. The 6.01 MR says `Related to #6`.
   2. The 6.02 MR says `Closes #6`.
3. **Progress:** recorded in the §9 checklist. Ticking an item means committing this file in the same commit as the work. Ticks for steps that run on `main` (§9 D–E) are committed on `feature/issue-6.02`.
4. **Cloud session:**
   1. Commits go through the GitLab connector (`add_commit`). Its tools are deferred, so load them with ToolSearch.
   2. After each connector commit, run `git fetch origin && git reset --hard origin/<branch>`.
   3. Pipelines on `main` are triggered with `save_pipeline` and pipeline variables.
   4. Don't prompt the author. Decide, and record each decision or deviation under §9 Notes.

## 3. Release content

1. **Version:** `uv version --bump minor` sets `pyproject.toml` to 0.3.0 and updates `uv.lock`. Both are in the same commit, so the CI check `uv lock --check` stays green.
2. **CHANGELOG:**
   1. The Unreleased section becomes `## 0.3.0 (YYYY-MM-DD)`, dated the day the session makes the commit. Its bullets are grouped as License, Python, Packaging and tooling, Documentation and typing, and Publishing.
   2. A new empty `## Unreleased` sits above it.
   3. The bullets say that 0.0.1 and 0.2.0 remain Apache-2.0.
3. **Recipe:** `{% set version = "0.3.0" %}`. The `sha256` TODO comment stays; the conda-forge issue fills it in from the PyPI sdist.
4. **README:** no change. The PyPI version badge updates itself.

## 4. CI: verify on TestPyPI, then publish to PyPI

1. **The `PUBLISH` variable selects how far a `main` pipeline goes:**

   | `PUBLISH` | jobs after `build` |
   |---|---|
   | unset | none |
   | `testpypi` | `publish-testpypi` → `verify-testpypi` |
   | `pypi` | `publish-testpypi` → `verify-testpypi` → `publish-pypi` |

   1. `publish-testpypi`'s rule widens to `$PUBLISH == "testpypi" || $PUBLISH == "pypi"`, with the same branch and source conditions.
   2. Because of `--check-url`, a `pypi` run after a `testpypi` run uploads nothing new to TestPyPI. If the rebuilt files' contents differed from what is on TestPyPI, the upload fails, and `publish-pypi` never runs.
2. **Job `verify-testpypi`:** in the `publish` stage, `needs: [publish-testpypi]`, same rules.
   1. `VERSION=$(uv version --short)`, honouring `DEV_VERSION` the same way the `build` job does.
   2. It polls `https://test.pypi.org/pypi/elliptical-distribution-toolkit/$VERSION/json` until it returns 200, for at most 5 minutes.
   3. It creates a clean venv, outside the project, on the job's Python.
   4. It installs `elliptical-distribution-toolkit==$VERSION` with `--index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ --index-strategy unsafe-best-match --refresh`.
   5. It installs pytest into the same venv, then runs `pytest tests` from the checkout with `-p no:cacheprovider`. The tests import the installed package, as they always do. The README and `src/` doctests aren't part of this step; they ran in the `pytest` jobs.
   6. It checks the installed metadata:
      1. `importlib.metadata.version` equals `$VERSION`;
      2. `License-Expression` is `MIT`;
      3. `Requires-Python` is `>=3.12`;
      4. `py.typed` is present in the installed package.
3. **Job `publish-pypi`:** in the `publish` stage, `needs: [build (artifacts), verify-testpypi]`.
   1. Rule: `$PUBLISH == "pypi"`, on the default branch, from an `api` or `web` pipeline.
   2. Settings: `environment: { name: pypi, url: https://pypi.org/project/elliptical-distribution-toolkit/, deployment_tier: production }` and `id_tokens: { PYPI_ID_TOKEN: { aud: pypi } }`.
   3. **Identity check before uploading:** for each file in `dist/`, its sha256 equals the digest TestPyPI's JSON API lists for the file of the same name. Any mismatch or missing file fails the job.
   4. **Guard:** it refuses any version that isn't a final release. If `uv version --short` contains `dev`, `a`, `b` or `rc`, or `DEV_VERSION` is set, the job fails.
   5. Upload: `uv publish` with trusted publishing, the default PyPI URL, and `--check-url https://pypi.org/simple/`. It uses the same authentication mechanism as `publish-testpypi`; if that is the mint-token script, the script takes the index host as an argument.
4. **Validation:** `.gitlab-ci.yml` passes `validate_ci_file` before it is committed.

## 5. Documentation

1. **CLAUDE.md:**
   1. Active work points to issue #6.
   2. The Publishing section says that PyPI and TestPyPI both publish from CI through trusted publishing. It gives the `PUBLISH` values and the order (`testpypi`, then `pypi`), and says the manual scripts in `environment/publish/` are a fallback.
2. **`environment/publish/pypi-upload-details.md`:** gains the pypi.org publisher settings and the `PUBLISH=pypi` flow.

## 6. Commit sequence

### `feature/issue-6.01`

1. `issue #6: release 0.3.0 plan`. This commit is on `feature/issue-5.01` and reaches `main` with #5.
2. `issue #6: CLAUDE.md active work`
3. `issue #6: verify-testpypi and publish-pypi jobs`
4. `issue #6: bump version to 0.3.0`, which changes `pyproject.toml` and `uv.lock`.
5. `issue #6: CHANGELOG 0.3.0 and conda-forge recipe version`
6. `issue #6: publishing docs`

### `feature/issue-6.02`

7. `issue #6: record 0.3.0 release results`, which ticks §9 D–E and adds the Notes with pipeline and PyPI URLs.

## 7. Release sequence (after the 6.01 merge)

1. **Normal pipeline:** the `main` pipeline from the merge is green, and it has no publish jobs.
2. **TestPyPI:** `save_pipeline` on `main` with `PUBLISH=testpypi`. `publish-testpypi` and `verify-testpypi` both succeed, and https://test.pypi.org/project/elliptical-distribution-toolkit/0.3.0/ exists.
3. **PyPI:** `save_pipeline` on `main` with `PUBLISH=pypi`.
   1. `publish-testpypi` skips the existing files and `verify-testpypi` passes again.
   2. The identity check passes and `publish-pypi` succeeds.
   3. https://pypi.org/project/elliptical-distribution-toolkit/0.3.0/ exists.
4. **Independent PyPI check** from the session's shell:
   ```bash
   uv venv /tmp/pypi-check
   uv pip install --python /tmp/pypi-check/bin/python --refresh "elliptical-distribution-toolkit==0.3.0"
   /tmp/pypi-check/bin/python -c "import numpy as np, elliptical_distribution_toolkit as e; print(e.__version__, e.z_score(np.array([1.0, 2.0, 3.0]), 2.0, 1.0))"
   ```
   It prints `0.3.0`. PyPI's JSON lists `license_expression: MIT` and `requires_python: >=3.12`.
5. **Record:** the `feature/issue-6.02` MR records the results and closes #6.
6. **For the author:** the final report names the commit on `main` to tag as `v0.3.0` (the 6.01 squash commit) and gives the GitLab UI steps.

## 8. Failure handling

1. **`publish-pypi` authentication error:** compare the job's claims with the §1.3 pypi.org publisher settings. If the claims match, stop and report the log excerpt and the claim values. That is the one case where the author is needed.
2. **Identity-check mismatch:** don't publish. Record both digests, and check whether the build is reproducible (hatchling builds reproducibly by default). If it isn't, change `publish-pypi` to download the exact files from TestPyPI and upload those, through a follow-up branch `feature/issue-6.03` with its own MR. Record this in Notes.
3. **A bad 0.3.0 on TestPyPI**, found by `verify-testpypi`: TestPyPI file names can't be reused. Fix the defect through an MR, release **0.3.1** instead, and update the CHANGELOG and recipe to match. 0.3.0 is never published to PyPI in that case.
4. **PyPI is irreversible:** a published 0.3.0 can't be replaced. Every check before it must pass on the same pipeline.

## 9. Progress checklist

To resume:
1. Read this file from the newest `feature/issue-6.MM` branch, or from `main`.
2. Check the branch's commits and the latest pipelines on the branch and on `main`.
3. Continue from the first unticked item.

### A. Prerequisites
- [x] Issue #6 opened
- [x] 1. Plan committed (on `feature/issue-5.01`)
- [x] pypi.org trusted publisher added, environment `pypi` (author, before the run)
- [x] #5 merged; `feature/issue-6.01` created from `main` with `add_branch`

### B. Commits on `feature/issue-6.01` (§6)
- [x] 2. CLAUDE.md active work
- [x] 3. verify-testpypi and publish-pypi jobs; `validate_ci_file` passes
- [x] 4. version 0.3.0 (`pyproject.toml`, `uv.lock`)
- [x] 5. CHANGELOG 0.3.0 and recipe version
- [x] 6. publishing docs

### C. GitLab (6.01)
- [x] Branch pipeline green; no publish jobs in it
- [ ] MR opened into `main` (`Related to #6`)
- [ ] MR pipeline green
- [ ] MR squash-merged; source branch deleted

### D. Release (§7)
- [ ] 1. Post-merge `main` pipeline green, without publish jobs
- [ ] 2. `PUBLISH=testpypi`: publish and verify green; 0.3.0 on TestPyPI
- [ ] 3. `PUBLISH=pypi`: identity check passed; 0.3.0 on PyPI
- [ ] 4. Independent clean-venv install from PyPI works; metadata correct

### E. Record (6.02)
- [ ] 7. Results committed on `feature/issue-6.02`
- [ ] MR (`Closes #6`) green and squash-merged; branch deleted

### F. Hand-off
- [ ] Final report to the author, with the commit to tag `v0.3.0` and any deviations from this plan

### Notes
<!-- deviations, decisions, pipeline URLs, commit SHAs, file digests -->

- **pypi.org trusted publisher:** added by the author before the run; ticked on the author's word.
- **`feature/issue-6.01`** created with `add_branch` from `main` at `3aae1725` (after #5's MRs !3, !4 and !5).
- **Pipeline inputs, not variables (carried over from #5).** The project doesn't allow pipeline variables to be set, so #5 switched to `spec:inputs` (`publish`, `dev_version`) that set `PUBLISH` and `DEV_VERSION`. Wherever this plan says `PUBLISH=…`, the run uses the input `publish: …`; the jobs' rules still read `$PUBLISH`.
- **Trusted-publishing path (from #5's Notes): uv-native.** uv reads the OIDC token from `<AUD>_ID_TOKEN`; pypi.org's audience is `pypi`, so `publish-pypi` uses `PYPI_ID_TOKEN` as §4.3 says, and `publish-testpypi` keeps `TESTPYPI_ID_TOKEN`.
- **Checks as a script.** The TestPyPI poll, the installed-metadata check and the identity check live in `scripts/testpypi-check` (executable, no extension, Python standard library only) with subcommands `wait`, `metadata` and `identity`, rather than inline shell: the uv image has no `curl`, and the checks are easier to read and test as Python. Tried in the session against 0.3.0.dev1: `wait` and `metadata` pass; `identity` passes for the CI-built wheel and fails, as it should, for an sdist built from a different tree.
- **Identity check scope:** it fails on any file name that is in `dist/` but not on TestPyPI, or on TestPyPI but not in `dist/`, as well as on any digest mismatch.
- **pytest in `verify-testpypi`** is installed from PyPI in a separate `uv pip install`, so the TestPyPI index (searched with `unsafe-best-match`) only supplies the package itself.
- **Pre-release guard:** `publish-pypi` fails if `DEV_VERSION` is non-empty, or if the version contains `dev`, `a`, `b` or `rc`.
- **`validate_ci_file`:** valid, no errors or warnings, against `feature/issue-6.01`.
- **Version bump:** `uv version --bump minor` in the session changed one line in each of `pyproject.toml` and `uv.lock` (0.2.0 → 0.3.0); `uv lock --check` passes. The same two edits were committed through the connector.
- **Commits on `feature/issue-6.01`:** `678d28e6` CLAUDE.md active work; `81b7ab86` verify-testpypi and publish-pypi jobs (+ `scripts/testpypi-check`); `f7621cba` version 0.3.0; `76560274` CHANGELOG 0.3.0 (dated 2026-12-20) and recipe version; `a94e9382` publishing docs.
- **Branch pipeline** at `a94e9382`: https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/-/pipelines/3225117297 — success; jobs lint, pytest 3.12–3.14, pytest-3.15, build, secret_detection; no publish jobs.
- **Ticks after the MR opens** (MR pipeline green, merged) and §9 D–E are committed on `feature/issue-6.02`, since each commit here starts a new MR pipeline and `main` takes changes only through an MR.

## 10. Out of scope

1. The `v0.3.0` tag, which the author creates in the GitLab UI.
2. The conda-forge submission and the recipe's `sha256`, which are the next issue.
3. Retiring the manual publish scripts.
