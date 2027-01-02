---
name: review-gate
description: >-
  Read-only pre-merge code review gate run by independent reviewer agents, with a strict
  VERDICT: PASS/FAIL, a new delegate_task each round, and a hard stop after 3 rounds. Use
  before merging to main, committing on main, or handing off a branch for any code,
  schema, Continuous Integration (CI) or deploy change.
---

# Review Gate (3-round pre-merge protocol)

Requires T3 Code orchestration (`orchestrator_capabilities` and `delegate_task`). If unavailable, report that blocker and stop without falling back to self-review. Uses Git 2.28+ (`Git 2.38+` for `git merge-tree --write-tree` prospective merge checks) with zero pre-bundled scripts; if local helper code is needed on the machine (for capability sanitization or Secure Hash Algorithm 256-bit (SHA-256) manifest verification), generate it on first use following the root [script-language selection rule](../../../AGENTS.md) (`workspace/AGENTS.md` or ask first: user's language choice -> best configured project/environment language -> recommend one if none is configured).

## 1. Resolve reviewers deterministically

1. Call `orchestrator_capabilities` with `refresh: true` at the start of every review. Do not persist raw session metadata or provider constraint Uniform Resource Locators (URLs) / tokens to disk; if recording capability state under `_code_review/review-gate/caps.json`, keep only allowlisted provider/model/option fields and normalize non-empty `constraints` entries to `"provider-constrained"`.
2. Resolve the active preset deterministically: verify each target provider has `canRunChildTask: true`, empty `constraints`, and explicit `canRunCrossProviderChildTask: true` on both caller and target for cross-provider seats. Always run the latest version of each model and never pin one. Match `"latest"` family tokens as whole `[a-z0-9]+` words (excluding sub-tier modifiers such as `mini`, `nano`, `lite`, `flash`, or `haiku`), preferring highest numeric version, stable releases over prereleases, and rolling aliases over `YYYYMMDD` date pins.

| Preset | When | Reviewers (family defaults) |
|---|---|---|
| `default` | every code change | claudeAgent / claudeAgent / latest opus / `{"effort":"high"}` |
| `pair` | when asked, or cross-provider check | `default` + codex / codex / latest astra / `{"reasoningEffort":"medium"}` |
| `full` | when asked, high-stakes refactors | `pair` + codex / codex / latest sol / `{"reasoningEffort":"high"}` |

If [high council](../high-council/SKILL.md) is active for the session and the user did not specify an effort override, use `"high"` for Astra in `pair` and `full`. Stop and report a blocker if any required provider or family cannot resolve unambiguously unless the user authorizes a replacement. Docs-only edits may use low effort or skip the gate.

## 2. Access, privacy and authorization boundaries

1. **Not an Operating System (OS) sandbox:** neither prompt wording nor `isolation: "worktree"` is an OS-level filesystem sandbox—local child processes retain the OS user's permissions if given external paths.
   - Use `isolation: "worktree"` on committed revisions without private disk exports.
   - Before using `isolation: "shared"` (for uncommitted `staged` or `working` changes), verify no unredacted credentials or sensitive out-of-scope secrets reside in the checkout. Never relocate or delete user files in `_private/` or `_roadmap/` without authorization.
2. **Integrity-checksum scope:** the bound `SNAPSHOT` identifier is a deterministic Git Object Identifier (OID) / SHA-256 integrity check against accidental drift, partial staging, or base-branch advancement during review—not cryptographic authentication against an actor rewriting both the checkout and manifest.
3. **Reviewer prohibitions & Git authorization:** forbid opening `_private/`, `_roadmap/`, `_code_review/crypto-risk.md`, credentials, or unlisted private folders, and forbid file edits, staging, commits, monthly maintenance, external actions, or delegation. Never commit, merge, push, or deploy unless explicitly authorized.

## 3. Build the 4-part review package with Git

Bind the exact ship target before launching reviewers:

- **Committed branch (`isolation: "worktree"`, targeting `<baseRef>` such as `main`):**
  ```text
  git rev-parse <baseRef>
  git rev-parse HEAD
  git rev-parse HEAD^{tree}
  git merge-tree --write-tree <baseRef> HEAD
  ```
  (`git merge-tree --write-tree` requires Git 2.38+ and exits non-zero on merge conflicts.) Record `SNAPSHOT: git:<baseCommit>..<headCommit>:<mergeTree>`. When `<baseRef>` and `HEAD` have diverged, tell reviewers to inspect the prospective merge result (`git diff --binary <baseCommit> <mergeTree>`) as well as `git diff --binary <baseCommit>...HEAD`.
- **Staged or working pre-commit changes (`isolation: "shared"`):**
  - Confirm no private underscore directory (`/_*/`, `_private/`, `_roadmap/`, `_code_review/`, `_logs/`, `_exports/`, `_tool_results/`, `_build/`, `_cache/`) is tracked or staged (`git status --porcelain=v1 -uall`), and refuse mixed partial staging (`git diff --name-only` overlapping `git diff --cached --name-only`) when reviewing for an immediate commit so reviewed working files match staged index bytes.
  - Capture `git diff --cached --binary` (for staged review) or `git diff HEAD --binary` (for working review; diff against the empty tree `4b825dc642cb6eb9a060e54bf8d69288fbee4904` on an unborn branch) to `_code_review/review-gate/review.patch`.
  - Write sorted SHA-256 hex digests of `review.patch` and every changed or untracked public file to `_code_review/review-gate/manifest.sha256`, and hash `manifest.sha256` itself as `SNAPSHOT: sha256:<digest>`.

Include all four sections in every reviewer brief (never paste partial snippets instead of real files and diffs):
1. **Goal and acceptance criteria.**
2. **Where and ship-target binding:** worktree path, `SNAPSHOT`, `baseRef` / `baseCommit`, `HEAD` (or `"unborn"`), `tree` / `mergeTree`, `git diff --stat`, and (for `"shared"` reviews) `_code_review/review-gate/review.patch` + `_code_review/review-gate/manifest.sha256` (including all untracked public files).
3. **Verification:** every command run, exit code, tested layer, and unverified gaps. For a visible change in a product with more than one platform, add the [native look gate](../platform-sync/SKILL.md#native-look-gate) screenshots. A missing screenshot or a leaked pattern is a blocking defect.
4. **Author's risk check:** edge cases, sibling callers, packaged/generated outputs, and doc-to-code claims.

## 4. Convene, verify and loop (max 3 rounds)

1. Launch active reviewers in parallel via `delegate_task` (`role: "review"`, `mode: "async"`).
2. **Required reviewer reply:**
   - In `"worktree"` mode: confirm `git rev-parse HEAD` and `git merge-tree --write-tree <baseCommit> HEAD` match `HEAD` and `mergeTree`.
   - In `"shared"` mode: verify `manifest.sha256` digests and `git status --porcelain=v1 -uall` at the start and end of the review.
   - Reply with `VERDICT: PASS` or `VERDICT: FAIL`, `SNAPSHOT: <snapshotId>`, `SELF-VERIFY: ok`, **Blocking defects**, and **Non-blocking notes**.
3. **Retry once on invalid reply:** on launch failure, timeout, missing `VERDICT:`, failed self-verify, or mismatched `SNAPSHOT:`, call `task_cancel`, retry that seat once with a fresh `delegate_task`, and escalate if still unresolved.
4. **Act on verdicts:**
   - **All `PASS`:** re-verify that `manifest.sha256`, `git status --porcelain=v1 -uall`, and `git rev-parse <baseRef>` have not drifted since review started (if `<baseRef>` advanced, re-compute `mergeTree` and re-run review). Commit or merge **only if explicitly authorized**:
     - After an authorized commit: confirm `git diff --cached --quiet` and record the new `git rev-parse HEAD` and `git rev-parse HEAD^{tree}`.
     - After an authorized merge onto `<baseRef>`: confirm `git rev-parse <baseRef>` advanced past `<baseCommit>` and `git rev-parse <baseRef>^{tree}` equals the approved `<mergeTree>`.
     - Otherwise hand off the branch, verified `SNAPSHOT`, commit/tree OIDs, and verbatim reviewer thread links.
   - **Any `FAIL` in round 1 or 2:** fix blocking defects, re-verify, compute a fresh `SNAPSHOT` (commit only if authorized), and launch a NEW `delegate_task` per reviewer. Never `t3_thread_send` an old reviewer.
   - **Any `FAIL` in round 3:** stop without merging or running round 4; escalate timeline, `SNAPSHOT`, thread links, verification results, and open blockers.
