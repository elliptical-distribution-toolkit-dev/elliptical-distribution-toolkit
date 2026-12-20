# elliptical-distribution-toolkit: TestPyPI publishing from CI

GitLab issue **#5** · branch `feature/issue-5.01`

A `publish-testpypi` CI job uploads the sdist and wheel built by the pipeline to TestPyPI through GitLab trusted publishing (OIDC). No token is stored in GitLab, in the repo or in the job. The job runs only on `main`, from an `api` or `web` pipeline, when `PUBLISH == "testpypi"`. A cloud session triggers it with the GitLab connector's `save_pipeline`. A dev-version upload proves the job end to end, followed by an install from TestPyPI into a clean venv. The library code is unchanged.

---

## 1. Current state

1. **TestPyPI project:** `elliptical-distribution-toolkit` exists, with releases 0.0.1 and 0.2.0, both uploaded manually.
2. **Trusted publisher on test.pypi.org:** configured by the author.
   1. Type: GitLab.
   2. Namespace: `elliptical-distribution-toolkit-dev`.
   3. Project: `elliptical-distribution-toolkit`.
   4. Pipeline file: `.gitlab-ci.yml`.
   5. Environment: `testpypi`.
3. **Manual scripts:** `environment/publish/publish-to-{testpypi,pypi}` build with `uv build` and upload with `uvx twine` from `~/.pypirc` credentials. They stay as they are.
4. **CI:**
   1. Stages: `lint`, `test`, `build`, `secret-detection`.
   2. The `build` job produces `dist/` as an artifact and smoke-tests the wheel.
   3. `workflow:rules` admit `web`, `merge_request_event`, branch and tag pipelines, but not `api`.
5. **Version:** `pyproject.toml` says 0.2.0, which is already on TestPyPI, so re-uploading it is rejected.
6. **Prerequisite:** this branch is rebased onto `main` after issue #4 merges. Both issues edit `.claude/CLAUDE.md` and the CHANGELOG's Unreleased section.

## 2. Workflow

1. **Git:**
   1. Branch `feature/issue-5.01`, rebased onto `main` once #4 has merged.
   2. Changes reach `main` only through an MR.
   3. Commit messages start with `issue #5: ` and end with the `Co-Authored-By` trailer.
2. **Merging:** once the MR pipeline is green, Claude merges with a **squash commit** (the project requires squash) and deletes the source branch. The squash commit message is the MR title, `issue #5: …`, followed by the `Co-Authored-By` trailer. The MR description contains `Closes #5`.
3. **Progress:** recorded in the §9 checklist of this file. Ticking an item means committing the updated file to the branch, in the same commit as the work it ticks. Items ticked after the merge (§9 E–F) go straight to `main` through the connector. `main` is protected, so if that's refused, they go in the final report instead, and Notes says so.
4. **Cloud session:**
   1. Commits go through the GitLab connector (`add_commit`). Its tools are deferred, so load them with ToolSearch.
   2. After each connector commit, run `git fetch origin && git reset --hard origin/feature/issue-5.01`.
   3. Don't prompt the author. Decide, and record each decision or deviation under §9 Notes.

## 3. Job design

1. **Stage:** a new `publish` stage after `build`. `secret-detection` stays last.
2. **Job `publish-testpypi`:**
   ```yaml
   publish-testpypi:
     stage: publish
     needs:
       - job: build
         artifacts: true
     environment:
       name: testpypi
       url: https://test.pypi.org/project/elliptical-distribution-toolkit/
       deployment_tier: testing
     id_tokens:
       PYPI_ID_TOKEN:
         aud: testpypi
     rules:
       - if: >
           $PUBLISH == "testpypi" &&
           $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH &&
           ($CI_PIPELINE_SOURCE == "api" || $CI_PIPELINE_SOURCE == "web")
     script:
       - uv publish
         --trusted-publishing always
         --publish-url https://test.pypi.org/legacy/
         --check-url https://test.pypi.org/simple/
         dist/*
   ```
   1. The job runs on the default uv image, with the cache and `after_script` from `default`.
   2. `--check-url` makes a re-run idempotent: files already on TestPyPI are skipped instead of failing the upload.
3. **Trusted-publishing mechanism:**
   1. **Primary:** uv's own trusted publishing on GitLab CI, which reads the OIDC token from the `PYPI_ID_TOKEN` variable.
   2. Before committing the job, the session checks against the uv documentation or the `uv publish --help` text for the pinned uv 0.11.32 that this release supports GitLab. If it doesn't, or the first run fails at authentication, the fallback in item 3 is used.
   3. **Fallback:** PyPI's documented GitLab token exchange.
      1. An executable script `scripts/mint-pypi-token` (no extension, Python 3 standard library only, shebang `#!/usr/bin/env python3`) POSTs `{"token": $PYPI_ID_TOKEN}` to `https://test.pypi.org/_/oidc/mint-token` and prints the short-lived API token.
      2. The job then runs `uv publish --token "$(scripts/mint-pypi-token)" ...` with the same URLs.
      3. The token is never echoed, and the script fails without printing anything on a non-200 response.
   4. The path taken is recorded in Notes.
4. **Pipeline admission:** `workflow:rules` gain `- if: $CI_PIPELINE_SOURCE == "api"`, placed next to the `web` rule. An `api` or `web` pipeline on `main` without `PUBLISH` runs the normal lint, test and build jobs and nothing else.
5. **Dev-version override:**
   1. The `build` job reads an optional variable `DEV_VERSION`. When it is set, the job runs `uv version --frozen "$DEV_VERSION"` before `uv build`, and the change is never committed.
   2. The build smoke test prints `__version__`, so the job log shows the version that was built.
   3. Without `DEV_VERSION`, the build is unchanged and uses the `pyproject.toml` version.
   4. `DEV_VERSION` must be a PEP 440 dev release of the next version (`0.3.0.devN`). Each `N` can be used only once on TestPyPI; the numbers used are recorded in Notes.
6. **Triggering, for this issue and later releases:**
   1. The cloud session uses `save_pipeline` on ref `main` with the variables `PUBLISH=testpypi` and, for proof runs, `DEV_VERSION=0.3.0.devN`.
   2. The author can do the same from the GitLab UI: **Build → Pipelines → New pipeline**, ref `main`, with the same variables.
7. **Validation:** `.gitlab-ci.yml` passes the connector's `validate_ci_file` before it is committed.

## 4. Documentation

1. **CLAUDE.md, Publishing section:**
   1. TestPyPI goes through CI trusted publishing: the trigger and its variables, as in §3.6.
   2. Real PyPI stays manual through `environment/publish/publish-to-pypi` until the author decides otherwise.
   3. Active work is updated to issue #5.
2. **`environment/publish/pypi-upload-details.md`:** gains a short section that names the CI path, its trigger variables, and the test.pypi.org publisher settings from §1.2.
3. **CHANGELOG, Unreleased:** a bullet records that TestPyPI uploads run from CI through trusted publishing.

## 5. Out of scope

1. A PyPI trusted publisher with environment `pypi`, which is the author's decision (handoff release step).
2. The 0.3.0 version bump and release, which is the next issue.
3. Tags, which the author creates in the GitLab UI.
4. Changes to the library code.

## 6. Commit sequence

1. `issue #5: testpypi publishing plan` (on the branch before the run; rebased onto `main` after #4).
2. `issue #5: CLAUDE.md active work`
3. `issue #5: CI publish stage, publish-testpypi job, api pipelines, DEV_VERSION build override`
4. `issue #5: mint-pypi-token fallback`, only if §3.3 needs it.
5. `issue #5: publishing docs in CLAUDE.md, pypi-upload-details and CHANGELOG`

## 7. Verification

### Before the MR

1. `validate_ci_file` passes.
2. The branch pipeline is green, and `publish-testpypi` is **absent** from it, because a branch push isn't `main`/`api`/`web`.
3. A `web`/`api`-style run can't be triggered on a branch for this job by design. The rule is checked by reading it: `PUBLISH`, the default branch and the source are all required.

### After the merge, against `main`

4. A `save_pipeline` on `main` **without** `PUBLISH` gives a pipeline with no `publish-testpypi` job.
5. A `save_pipeline` on `main` with `PUBLISH=testpypi` and `DEV_VERSION=0.3.0.dev1` passes:
   1. The `build` log shows `0.3.0.dev1`.
   2. `publish-testpypi` succeeds, and its log shows trusted-publishing authentication and both files uploaded.
   3. The `testpypi` environment shows a deployment.
6. `https://test.pypi.org/pypi/elliptical-distribution-toolkit/0.3.0.dev1/json` returns 200, with a wheel and an sdist.
7. A clean-venv install works:
   ```bash
   uv venv /tmp/tp
   uv pip install --python /tmp/tp/bin/python --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ --index-strategy unsafe-best-match "elliptical-distribution-toolkit==0.3.0.dev1"
   /tmp/tp/bin/python -c "import numpy as np, elliptical_distribution_toolkit as e; print(e.__version__, e.z_score(np.array([1.0, 2.0, 3.0]), 2.0, 1.0))"
   ```
   It prints `0.3.0.dev1` and the z-scores.
8. Re-running the publish pipeline with the same `DEV_VERSION` succeeds without uploading anything, which proves `--check-url`.
9. `pyproject.toml` on `main` still says the version it had before; `DEV_VERSION` never leaks into a commit.

## 8. Failure handling

1. **Authentication errors** (`invalid-publisher`, a 403 from mint-token): the session compares the job's claims with the §1.2 publisher settings, which must match exactly: namespace, project, the `.gitlab-ci.yml` path and environment `testpypi`. It doesn't change the publisher, since that is web-UI only. If the claims match and the upload still fails, it stops and reports the job log excerpt and the claim values. That is the one case where the author is needed.
2. **`DEV_VERSION` collision** (the file already exists and `--check-url` is skipped): increment `N` and re-run.

## 9. Progress checklist

To resume:
1. Read this file from `feature/issue-5.01`.
2. Check the branch's commits and its latest pipeline, or `main`'s pipelines after the merge.
3. Continue from the first unticked item.

### A. Prerequisites
- [x] Issue #5 opened
- [x] Trusted publisher added on test.pypi.org (author)
- [x] 1. Plan on the branch
- [x] Issue #4 merged; branch rebased onto `main` (author, before the run)

### B. Commits (§6)
- [x] 2. CLAUDE.md active work
- [x] 3. CI publish stage and job, api pipelines, `DEV_VERSION`
- [x] 4. mint-pypi-token fallback (or n/a) — n/a, see Notes
- [x] 5. publishing docs and CHANGELOG

### C. Before the MR (§7)
- [x] 1. `validate_ci_file` passes
- [x] 2. Branch pipeline green; no `publish-testpypi` job

### D. GitLab
- [x] MR opened into `main` with `Closes #5`
- [x] MR pipeline green
- [x] MR squash-merged; source branch deleted; #5 closed by the MR

### E. After the merge (§7)
- [x] 4. `main` pipeline without `PUBLISH` has no publish job
- [x] 5. `PUBLISH=testpypi`, `DEV_VERSION=0.3.0.dev1` pipeline green
- [x] 6. TestPyPI JSON shows 0.3.0.dev1 with a wheel and an sdist
- [x] 7. Clean-venv install from TestPyPI works
- [x] 8. Re-run is idempotent
- [x] 9. `pyproject.toml` version unchanged on `main`

### F. Hand-off
- [x] Report for #5 (commits, pipeline URLs, deviations), then continue in the same session with `docs/development/release-0.3.0-plan.md` (issue #6), which reaches `main` with this MR

### Notes
<!-- deviations, decisions, pipeline URLs, commit SHAs, DEV_VERSION numbers used -->

- **Rebase onto `main`:** done by the author before the session; ticked on the author's word.
- **Trusted-publishing path: uv-native (§3.3 primary).** uv 0.11.32 supports GitLab CI trusted publishing (`uv publish --help` lists GitLab CI/CD; it uses the `ambient-id` 0.0.11 crate). The mint-token fallback (§6 commit 4) is not needed unless the first run fails at authentication.
- **Deviation from §3.2: the ID-token variable is `TESTPYPI_ID_TOKEN`, not `PYPI_ID_TOKEN`.** `ambient-id`'s GitLab detector reads `<AUD>_ID_TOKEN`, with the audience uppercased and non-alphanumerics replaced by `_` (`src/gitlab.rs`). uv asks the index for its audience, and test.pypi.org's is `testpypi`, so the variable has to be `TESTPYPI_ID_TOKEN`. For pypi.org (aud `pypi`) it is `PYPI_ID_TOKEN`.
- **`validate_ci_file`:** valid, no errors or warnings, against ref `feature/issue-5.01`.
- `publish-testpypi` also runs `ls -l dist/` before uploading, so the log names the files.
- **Branch pipeline** at `bbdf86f8` (commit 5): https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/-/pipelines/3225069075 — success; jobs lint, pytest 3.12–3.14, pytest-3.15, build, secret_detection; no `publish-testpypi`.
- Commits: `bdc9bca7` CLAUDE.md active work; `45a2966f` CI; `bbdf86f8` docs and CHANGELOG.
- **MR:** !3, https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/-/merge_requests/3 (squash, delete source branch, `Closes #5`).
- **Where the remaining ticks go:** every commit to the branch starts a new MR pipeline, so "MR pipeline green" and the later items can't be ticked on `feature/issue-5.01`. CLAUDE.md allows changes to `main` only through an MR, so they are committed on `feature/issue-5.02` (see below) and reach `main` with its MR.
- **MR !3 pipeline** at `b2f0e1ef`: https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/-/pipelines/3225073238 — success.
- **MR !3 merged:** squash commit `a2f0122e` (`issue #5: publish to TestPyPI from CI through trusted publishing`), merge commit `9fab8b4d` on `main` (the project adds a merge commit after the squash). Source branch deleted; #5 closed by the MR.
- **§7.4, `main` without `PUBLISH`:** `save_pipeline` on `main`, source `api`: https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/-/pipelines/3225076846 — success; jobs lint, pytest 3.12–3.14, pytest-3.15, build, secret_detection; no `publish-testpypi`. This also proves `api` pipelines are admitted.
- **Deviation: pipeline variables are not allowed in this project.** `save_pipeline` on `main` with `PUBLISH=testpypi`, `DEV_VERSION=0.3.0.dev1` was refused: "Insufficient permissions to set pipeline variables" (the project's minimum role for pipeline variables). Rather than loosen that project security setting, `.gitlab-ci.yml` gains `spec:inputs` `publish` and `dev_version`, which set the global `PUBLISH` and `DEV_VERSION` variables; the job rules and the build override are unchanged. Inputs are validated (`publish` must be empty or `testpypi`; `dev_version` empty or `X.Y.Z.devN`). This goes through `feature/issue-5.02` and its own MR (`Related to #5`, #5 is already closed). A run is now `save_pipeline` on `main` with `inputs: {publish: testpypi, dev_version: 0.3.0.devN}`, or the same inputs in the GitLab UI's New pipeline form.
- **MR !4** (`feature/issue-5.02`), pipeline https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/-/pipelines/3225088134 — success; squash commit `bb025096`, merge commit `008fdfda` on `main`; branch deleted.
- **§7.5, proof upload, `DEV_VERSION` 0.3.0.dev1** (inputs `publish: testpypi`, `dev_version: 0.3.0.dev1`): https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/-/pipelines/3225091821 — success at `008fdfda`. The `build` log prints `0.3.0.dev1 [-1.  0.  1.]`. `publish-testpypi` (job 19160847259) uploaded both files with no token configured, so authentication was uv-native trusted publishing; at default verbosity uv doesn't print the authentication method. The `testpypi` environment shows deployment 1757572310 (success).
- **§7.6:** https://test.pypi.org/pypi/elliptical-distribution-toolkit/0.3.0.dev1/json returns 200 with `elliptical_distribution_toolkit-0.3.0.dev1-py3-none-any.whl` (sha256 `3617e885…`) and `elliptical_distribution_toolkit-0.3.0.dev1.tar.gz` (sha256 `745a8454…`).
- **§7.7:** clean-venv install from TestPyPI in the session printed `0.3.0.dev1 [-1.  0.  1.]`.
- **§7.8, re-run:** https://gitlab.com/elliptical-distribution-toolkit-dev/elliptical-distribution-toolkit/-/pipelines/3225096648 — success. uv logged `File …tar.gz already exists, skipping`; the wheel re-upload was accepted without a new file (TestPyPI still lists the two files with their 16:44 upload times). The rebuilt files had the same sizes, and `--check-url` matched the sdist's hash, so the build is reproducible across pipelines.
- **§7.9:** `pyproject.toml` on `main` still says 0.2.0.
- **DEV_VERSION numbers used:** `0.3.0.dev1` only.
- **Hand-off:** at the author's request, the report for #5 is combined with #6's in one final report; the session continues with `docs/development/release-0.3.0-plan.md`. #6 uses inputs (`publish`, `dev_version`) in place of the pipeline variables its plan names.
