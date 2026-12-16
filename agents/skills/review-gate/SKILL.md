---
name: review-gate
description: >-
  Read-only pre-merge code review gate run by independent reviewer agents, with a strict
  VERDICT: PASS/FAIL, a new delegate_task each round, and a hard stop after 3 rounds. Use
  before merging to main, committing on main, or handing off a branch for any code,
  schema, CI or deploy change.
---

# Review Gate (3-round pre-merge protocol)

## Reviewers
Call `orchestrator_capabilities` once per thread, then `delegate_task` with
`role: "review"`, `mode: "async"`, `isolation: "shared"`. Use `isolation: "worktree"`
only to review a clean committed SHA away from unrelated dirty edits.

| Preset | When | Reviewers |
|---|---|---|
| Default | every code change | claudeAgent / claudeAgent / claude-opus-5-5 / `{"effort":"high"}` |
| Pair | when asked, or a cross-provider check | Default + codex / codex / gpt-6.3-astra / `{"reasoningEffort":"medium"}` |
| Full | when asked, high-stakes refactors | Pair + codex / codex / gpt-6.2-sol / `{"reasoningEffort":"high"}` |

For Pair and Full, use Astra's medium default unless the user specifies an effort
or High Council is active for this review. Inherit High Council's Astra setting
(high by default). An explicit user override takes precedence.

Run multi-reviewer presets in parallel. Every active reviewer must PASS the final SHA.
Edits to docs only may use low effort or skip the gate.

## Review package (always include all 4 parts)
a. **Goal and acceptance criteria.**
b. **Where:** absolute worktree path, base commit, HEAD SHA (or the uncommitted paths),
   and `git diff <base>..HEAD --stat`. The reviewer reads the real diff on disk, plus
   sibling call sites and cross-language counterparts. Never paste snippets instead.
c. **Verification:** every command you ran with its exit code, which layer it tested,
   and what was NOT verified.
d. **Author's risk check:** edge cases, sibling callers, generated or packaged artifacts,
   and doc claims that must match the code.
Remind reviewers that the review is strictly read-only: no edits, staging or commits.

## Verdict
Reviewers reply with `VERDICT: PASS` or `VERDICT: FAIL`, plus:
- **Blocking defects:** bugs, regressions, missed sibling paths, broken contracts or CI,
  leaked secrets, false doc claims.
- **Non-blocking notes:** polish and nits. These never block.

## Loop (max 3 rounds)
1. **All PASS:** you may merge, or hand off the branch, its SHA and the reviewer thread
   links.
2. **FAIL in round 1 or 2:** fix the blocking defects yourself, re-run the tests, commit,
   then start a NEW `delegate_task` for round N+1. Include the new SHA, the previous
   findings, what changed (or your concrete objection to a finding), and the fresh test
   results. Never `t3_thread_send` an old reviewer.
3. **FAIL in round 3:** stop. Don't run a 4th round, don't merge, and keep the branch.
   Send the user an escalation: a round-by-round timeline, the current state (branch,
   worktree, SHA, thread links, tests), the remaining blockers and disagreements, and
   options for what to do next.
