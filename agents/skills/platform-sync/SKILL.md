---
name: platform-sync
description: >-
  Bring the following platforms up to the lead platform. Tells one agent per platform to
  reach parity with the newest checkpoint and submit a Pull Request (PR). Use when the
  checkpoint skill calls it, or when the user asks to sync platforms or have them catch up.
  Never start one on a schedule or on your own.
---

# Platform sync: followers reach parity and submit a PR

**Goal:** each follower does everything the lead does at the newest checkpoint, and has submitted a PR that proves it. This skill does not merge. [pr-review](../pr-review/SKILL.md) triages the PRs.

## 1. Prepare

1. Fetch. Find the newest `checkpoint/*` tag. If there is none, say so and suggest [checkpoint](../checkpoint/SKILL.md). Do not sync from an unreviewed version.
2. Read `docs/platforms.md` and `docs/features/`. For each follower, list the features marked `behind`. Skip a follower that has none, and one whose open PR already covers them.
3. Asking for a sync authorizes pushing port branches and opening PRs and issues in this project. It does not authorize merging, releasing or skipping checks. The project's own instructions win.

## 2. Tell each follower

Give each platform one agent with its own worktree, or its own clone on another machine. If the user already has a thread for that platform, use it. Run followers side by side when tools, memory and locks allow. Send each one this brief, filled in:

```text
Reach parity with the lead platform at <tag>, then submit one PR.

Platform: <platform>    Check: <command>    Branch: port/<platform>/<date-N>, starting at <tag>
Features to bring over: <links to feature files>

1. Run the check first. Some features may already work.
2. Change only this platform's own code. Never copy shared logic into it.
3. Make each feature's shared test pass on this platform. Never weaken or skip it.
   For interface changes, look at the running app.
4. If the lead's or shared code must change, submit a lead request (below). Keep working
   on everything that does not depend on it.
5. In each feature file, set this platform to done only after its check passed. Note
   anything awkward under Workarounds.
6. Bring in the current default branch, run the check again, and submit the PR.
   List what reached parity, what did not and why, and the check result.

After two failed attempts at the same problem, leave that feature behind, say why in the
PR, and finish the rest. Do not merge.
```

## Lead requests

A follower may ask the lead for a change **at any time**, during a sync or outside one:

- **PR** when it knows the fix. Keep it small and separate from the port.
- **Issue** when it needs a design decision. Say what fails, on which platform, the evidence and one suggested fix.

Look for an existing request first and add to it, so that one change serves every platform. Title it `Lead request: ...`, link it in the feature file, and say in the port PR if the port waits for it. The lead accepts, improves or declines it with a reason.

## 3. Report

Show one row per follower: PR link, features at parity, features still behind and why, open lead requests, and the check result. A platform that was skipped or could not be reached has not passed. If the same workaround appears in three or more features, say so, because the shared design may need a cleanup.

Remove worktrees this run created once their branches are pushed.
