---
name: council
description: >-
  Use only for explicit requests to configure the council or run a council review.
  For high council use high-council. Reviewers score the work against the goal
  and references for up to ten rounds.
---

# Council: cross-model score-and-refine loop

## Roster
Both variants share one project-local configuration. Read `_private/council.json`
directly and check `orchestrator_capabilities` once per thread.

- On first use only, or when the user explicitly asks to configure either council,
  show provider availability, the proposed roster and both effort presets
  (standard below, [high council](../high-council/SKILL.md) for high). Ask for
  confirmation or changes and wait. Save the confirmed roster and both presets in
  that ignored file. Keep model families on latest unless pinned. Store no credentials.
  A configuration-only request ends here without launching reviewers.
- Otherwise reuse the saved choices silently across rounds, threads and variants.
  Provider changes never trigger another setup prompt. If a configured seat cannot
  run, report the blocker and stop without dropping or substituting reviewers.

Launch every configured seat with `delegate_task`
(`role: "review"`, `mode: "async"`, `isolation: "shared"`), all in the same turn.

| Seat | providerInstanceId | driverKind | model | options |
|---|---|---|---|---|
| 1 | claudeAgent | claudeAgent | claude-opus-5-5 | `{"effort":"high"}` |
| 2 | codex | codex | gpt-6.3-astra | `{"reasoningEffort":"medium"}` |
| 3 | codex | codex | gpt-6.2-sol | `{"reasoningEffort":"high"}` |
| 4 | claudeAgent | claudeAgent | claude-fable-5-2 | `{"effort":"medium"}` |

## Each round
1. **Finish and gather evidence.** Do the work, build it and verify it. Put the references
   (mockups, specs, briefs) and the current outputs (screenshots, renders, diffs, test
   reports) at absolute paths every child agent can open. Check them yourself first.
2. **Convene.** Send every seat the same prompt: what was built, `Round K of 10`, the goal
   in the user's words, absolute paths to every reference and output, and from round 2 on,
   what changed since the last draft. Don't show seats each other's scores or your own
   opinion. Each round uses a NEW `delegate_task` per seat. Never `t3_thread_send` an old
   reviewer. Keep the pass threshold out of all reviewer prompts and attached briefs.
   Reviewer instructions: open every file before scoring. Score 1-10 (decimals OK)
   honestly against the goal and evidence, where 8 means "close enough to ship". Don't edit files.
   Reply with:
   - SCORE: X.X / 10
   - WHAT MATCHES: up to 3 bullets
   - TOP FIXES: concrete and ranked by impact
   - TO REACH 9/10: What concrete changes would earn 9/10?
   - TO REACH 10/10: What additional changes or evidence would earn 10/10?
3. **Wait.** End your turn and wait for completion notifications. Don't poll.
4. **Private gate (coordinator only).** Add the scores to a ledger: Round | each seat | Min | Avg | Pass?
   - **PASS:** every seat is at 8.0 or higher. Stop and report.
   - **CONTINUE:** fix the issues raised by several seats and the issues dragging down the
     lowest seat, re-verify, capture fresh outputs, then run the next round.
   - **CAP:** after round 10, stop and report the remaining gaps.
   Don't game the gate. Keep the goal and references fixed, show weak angles honestly,
   and never lobby a reviewer.

## Final report
The full score ledger, the key improvements made across rounds, and links to the final
outputs.
