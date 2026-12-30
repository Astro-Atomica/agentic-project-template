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
   For visible changes, pass the native look gate in this skill and put the
   screenshots in the PR.
4. If the lead's or shared code must change, submit a lead request (below). Keep working
   on everything that does not depend on it.
5. In each feature file, set this platform to done only after its check passed. Note
   anything awkward under Workarounds.
6. Bring in the current default branch, run the check again, and submit the PR.
   List what reached parity, what did not and why, and the check result.

After two failed attempts at the same problem, leave that feature behind, say why in the
PR, and finish the rest. Do not merge.
```

## Native look gate

One system's interface patterns must not leak into another platform's build. Parity means people can do the same things, not that the screens are identical. This gate covers any change to windows, menus, controls, dialogs, shortcuts or layout, on the lead as well as the followers. A change nobody can see skips it.

On each platform the change reaches, check the running app:

- Window buttons have that platform's side, order and look. On macOS they are at the left, close first.
- The product's own title bar buttons stay clear of them. On macOS they go at the right.
- Shortcuts, menus, tray or menu bar, system words, fonts, dialogs and file pickers are that platform's own, unless the project's brand sets them.
- Controls suit its input: mouse, touch, remote or headset.

**Evidence:** a screenshot of the running app on that platform, in the PR. Another platform, or a browser imitating one, does not count. Test the side and order of window buttons automatically where possible.

**Pass:** a reviewer who did not write the change compares the evidence with this list. Missing evidence is a fail. A fail blocks that platform's merge or release, not the others.

Fix a leak in that platform's own code. If the shared design causes it, submit a lead request. A deliberate exception needs the project owner's approval and a line in `docs/platforms.md`.

## Lead requests

A follower may ask the lead for a change **at any time**, during a sync or outside one:

- **PR** when it knows the fix. Keep it small and separate from the port.
- **Issue** when it needs a design decision. Say what fails, on which platform, the evidence and one suggested fix.

Look for an existing request first and add to it, so that one change serves every platform. Title it `Lead request: ...`, link it in the feature file, and say in the port PR if the port waits for it. The lead accepts, improves or declines it with a reason.

## 3. Report

Show one row per follower: PR link, features at parity, features still behind and why, open lead requests, and the check result. A platform that was skipped or could not be reached has not passed. If the same workaround appears in three or more features, say so, because the shared design may need a cleanup.

Remove worktrees this run created once their branches are pushed.
