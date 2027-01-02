---
name: council
description: >-
  Use only for explicit requests to configure the council or run a council review.
  For high council use high-council. Reviewers score the work against the goal
  and references, and the council stops early when scores stall.
---

# Council: cross-model score-and-refine loop

Requires T3 Code orchestration (`orchestrator_capabilities` and `delegate_task`). If unavailable, report that blocker and stop without falling back to single-provider subagents. Uses Git 2.28+ with zero pre-bundled scripts; if local helper code is needed on the machine (for capability sanitization or Secure Hash Algorithm 256-bit (SHA-256) manifest hashing), generate it on first use following the root [script-language selection rule](../../../AGENTS.md) (`workspace/AGENTS.md` or ask first: user's language choice -> best configured project/environment language -> recommend one if none is configured).

## 1. Roster and deterministic resolution

Both presets share `_private/council.json` (in a linked `git worktree` where `_private/` is absent, read and save `_private/council.json` in the repository's main worktree).

1. Call `orchestrator_capabilities` with `refresh: true` at the start of every council.
2. **First use or configuration request:** display provider availability, the proposed four-seat roster, and both presets (standard below; [high council](../high-council/SKILL.md) for high). Wait for user confirmation, save `_private/council.json` with no credentials (every seat's `"model"` is `"latest"`), and stop if configuration-only.
3. **Sanitize capabilities before persisting:** never write raw `orchestrator_capabilities` output containing session metadata or free-form provider Uniform Resource Locators (URLs) / tokens to shared review files. If recording capabilities under `_code_review/council/caps.json`, keep only `providers[].{providerInstanceId, driverKind, canRunChildTask, canRunCrossProviderChildTask, constraints, models[].{id, options[].{id, values, default}}}` and normalize any non-empty `constraints` entry to `"provider-constrained"`.
4. **Deterministic seat resolution and `pausedUntil`:**
   - `_private/council.json` requires `"roster"` (`1`–`8` unique seats, each with `"family"`, `"model"`, `"providerInstanceId"`, `"driverKind"`, and `"options"` maps for `"council"` and `"high-council"`).
   - Verify each active seat's provider has `canRunChildTask: true`, empty `constraints`, and (when the seat's `providerInstanceId` differs from the coordinator's provider) explicit `canRunCrossProviderChildTask: true` on both providers.
   - **Always run the latest version of each model.** Never pin a version. Treat a version number in a saved roster as `"latest"` for its family and correct the file. Keep the resolved versions for every round of the same council, and name them in the report.
   - To resolve `"latest"`, match `models[].id` containing `"family"` as a whole case-insensitive `[a-z0-9]+` token, excluding smaller sub-tier or orchestrator tokens (`mini`, `nano`, `lite`, `micro`, `small`, `flash`, `haiku`, `fast`, `instant`, `orchestrator`) unless `"family"` explicitly names them. Pick the highest numeric version, preferring stable releases over prereleases (`rc`, `beta`, `preview`, `alpha`, `exp`, `dev`) and rolling aliases over `YYYYMMDD` date pins. Verify every configured option key and value is supported by the resolved model.
   - While an optional International Organization for Standardization (ISO) 8601 `"pausedUntil"` timestamp (with timezone) is in the future, temporarily skip that paused seat, log it in the ledger, and apply the gate across active seats (minimum 2 active seats for multi-seat rosters, 1 for a 1-seat roster). Stop on any ambiguity, tie, or unavailable seat without guessing or substituting reviewers.
   - Exclude Fable and Carbon from both rosters and substitutions.

```json
{
  "roster": [
    {
      "family": "opus",
      "model": "latest",
      "providerInstanceId": "claudeAgent",
      "driverKind": "claudeAgent",
      "options": { "council": { "effort": "high" }, "high-council": { "effort": "high" } }
    }
  ]
}
```

| Seat | family | providerInstanceId | driverKind | model | standard options |
|---|---|---|---|---|---|
| 1 | opus | claudeAgent | claudeAgent | latest | `{"effort":"high"}` |
| 2 | astra | codex | codex | latest | `{"reasoningEffort":"medium"}` |
| 3 | sol | codex | codex | latest | `{"reasoningEffort":"medium"}` |
| 4 | neon | antigravity | antigravity | latest | `{"thought_level":"medium"}` |

## 2. Access, privacy and authorization

1. **Not an Operating System (OS) sandbox:** neither prompt wording nor `isolation: "worktree"` is an OS-level filesystem sandbox—local child processes retain the OS user's read permissions if given external paths.
2. **Choose isolation to match evidence:**
   - **Committed evaluation (`isolation: "worktree"`):** gitignored `_code_review/` files do not exist in child worktrees. Pass committed repository-relative paths and inline command/digest summaries only (never parent `_code_review/` paths), and require `git rev-parse HEAD` and `git rev-parse HEAD^{tree}` confirmation.
   - **Uncommitted changes or `_code_review/` disk evidence (`isolation: "shared"`):** verify no unredacted credentials or sensitive out-of-scope secrets reside in the checkout first. Finalize all round reports/samples *before* computing the round manifest so every scored file is bound by SHA-256. Never relocate or delete user files in `_private/` or `_roadmap/` without authorization.
3. **Reviewer prohibitions:** forbid opening `_private/`, `_roadmap/`, `_code_review/crypto-risk.md`, credentials, or unlisted private folders, and forbid monthly maintenance, file edits, staging, commits, external actions, or delegation.
4. **Git authorization:** never commit, merge, push, or deploy unless explicitly authorized. Stop after Round 1 if asked for a single-round or read-only score.

## 3. Each round

1. **Finalize evidence and bind snapshot with Git + SHA-256:**
   - In `"worktree"` mode (clean committed `HEAD`): record `HEAD` (`git rev-parse HEAD`) and `TREE` (`git rev-parse HEAD^{tree}`), using `SNAPSHOT: git:<HEAD>:<TREE>`.
   - In `"shared"` mode (uncommitted work or `_code_review/` evidence): finish all checks under `_code_review/council/roundK/`, capture `git diff HEAD --binary` to `_code_review/council/roundK/working.patch`, record `git rev-parse HEAD` and `git status --porcelain=v1 -uall` (verifying no private `/_*/`, `_private/`, `_roadmap/`, `_code_review/`, `_logs/`, `_exports/`, `_tool_results/`, `_build/`, or `_cache/` path is tracked or staged), and write sorted SHA-256 hex digests of `working.patch`, every modified/untracked public file, and every scored `_code_review/council/roundK/` evidence file to `_code_review/council/roundK/manifest.sha256`. Hash `manifest.sha256` itself as `SNAPSHOT: sha256:<digest>`.
2. **Convene active seats in parallel:** launch a NEW `delegate_task` per active seat in the same turn (`role: "review"`, `mode: "async"`, `isolation: "worktree"` or verified `"shared"`). Send every seat the identical prompt: what was built, `Round K`, the goal in the user's words, `SNAPSHOT: <snapshotId>`, exact bound reference/evidence paths, the privacy/read-only prohibitions above, and (from round 2 on) what changed since the prior draft. Never share other seats' scores, your opinion, the pass threshold, or the stop rule; never `t3_thread_send` an old reviewer.
   Reviewer instructions: open every listed file before scoring. Confirm `SNAPSHOT: <snapshotId>` (via `git rev-parse HEAD` and `git rev-parse HEAD^{tree}` in `"worktree"` mode, or by recomputing the SHA-256 of `manifest.sha256` and checking listed digests in `"shared"` mode). Score 1-10 (decimals OK) honestly against the goal and evidence using a neutral scale (1-3 broken or missing core requirements, 5 functional draft with material defects, 7 solid work with notable fixes remaining, 9 strong production quality with minor polish left, 10 exemplary work with comprehensive verification). Don't edit files.
   Reply with:
   - SCORE: X.X / 10
   - SNAPSHOT: `<snapshotId>`
   - WHAT MATCHES: up to 3 bullets
   - TOP FIXES: every open issue you found, concrete and ranked by impact
   - TO REACH 9/10: What concrete changes would earn 9/10?
   - TO REACH 10/10: What additional changes or evidence would earn 10/10?
3. **Wait, verify stability, and validate replies:** end your turn and wait; don't poll. If a seat fails, times out, returns a mismatched `SNAPSHOT:`, or omits a numeric `SCORE: X.X / 10` in `[1.0, 10.0]` and required sections, call `task_cancel`, retry that seat once with a fresh `delegate_task`, and stop with a blocker report if still invalid. Once all active seats reply, re-verify `git status --porcelain=v1 -uall` and `manifest.sha256` to confirm zero workspace drift during the round before recording scores.
4. **Private gate (coordinator only):** record `Round | active seats (and paused notes) | Min | Avg | Pass?`:
   Aim fixes at 9-10. The gate is 8. Check these in order:
   - **PASS:** every active seat is at 8.0 or higher. Stop and report.
   - **EJECT:** from round 3 on, stop if the average rose by 0.4 or less across the last two rounds combined (`Avg[K] - Avg[K-2] <= 0.4`). Flat or falling scores eject too. Use unrounded averages, and compare only seats that scored in both rounds. Do not fix anything or start another round. Report the council as failed and list each seat's open issues from its latest reply, without new delegates.
   - **CAP:** after round 10, stop and report the same way as EJECT.
   - **CONTINUE:** fix multi-seat and low-seat issues, re-verify, record a fresh round manifest, and run round K+1. Past round 3, this means the average is still rising by more than 0.2 per round.

## 4. Final report

Result (PASS, EJECT or CAP), full score ledger, verified `SNAPSHOT` per round, verbatim reviewer thread links, key improvements across rounds, remaining gaps, and final output links. For EJECT or CAP, lead with each seat's score and open issues, mark the issues several seats share, and let the user choose what happens next.
