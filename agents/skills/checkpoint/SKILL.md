---
name: checkpoint
description: >-
  Checkpoint a product's lead platform: test it, pass a council review, tag that exact
  version, then run platform-sync for the following platforms. Use only when the user asks
  for a checkpoint or its status. Never start one on a schedule or on your own. Not for
  undoing or rewinding a session.
---

# Checkpoint: council, tag, then platform sync

Features land on one lead platform first. A checkpoint is a version of the lead that a council has approved for the other platforms to build on. The user decides when. Never propose fixed times or start the next one yourself.

`checkpoint status` is read-only: show the last checkpoint, what landed since, and where each platform is behind. It starts no council.

## Project records

`docs/platforms.md` names the lead, the followers, and the check command for each platform. If it is missing, propose one from the project's own documentation and confirm the lead and followers with the user. A project with one platform has no followers.

`docs/features/<name>.md` is the log, with one file per feature so that agents rarely edit the same one:

```markdown
# Fast copy

What it does: Copies large folders in parallel
Landed: checkpoint/2026-01-15-1
Shared test: path or test name
Watch out for: Uses a file lock that only the lead platform has

- Windows: done
- macOS: behind
- Linux: lead-only, reason, who decided and when

Workarounds:
```

A platform is `done`, `behind`, `off everywhere` or `lead-only`. Only the user may choose `lead-only`. Log what a user would notice, not every fix. In a public repository, leave out private plans, thread IDs and machine names.

## Boundaries

- The project's own instructions win, including on checks, privacy and pushing.
- Asking for a checkpoint is an explicit request for the council. It also authorizes committing the log and council fixes, merging them into the default branch, and pushing that branch and the tag. If direct pushes are not allowed, use a Pull Request (PR). It never authorizes a release, a deployment, a force push or a skipped check.
- Work from committed code in a separate worktree. Never commit, stash, move or test the user's uncommitted work.
- Ask the user before a council fix changes a file format, a public interface, the boundary between shared and platform code, or code that deletes, moves or overwrites users' files.

## 1. Look

1. Fetch. Find the newest `checkpoint/*` tag and list everything merged into the default branch since: lead features, follower ports, lead changes, bug fixes and other PRs.
2. If nothing changed, say so and stop. Report unpushed commits and uncommitted work, because neither is included.
3. If a platform is still `behind` from the last checkpoint, tell the user before going on. They choose: finish that port, change the design, switch the feature off everywhere, or make it lead-only. If its PR is open, suggest [pr-review](../pr-review/SKILL.md).

For the first checkpoint, log only the features the user wants to track from now on.

## 2. Prepare a candidate

1. Create a worktree and local branch `checkpoint-candidate/YYYY-MM-DD-N` from the remote default branch. N counts up within the day. Work merged after this waits for the next checkpoint.
2. Write the missing feature files and mark each follower `behind`. Fill in "Watch out for" from the code itself: system calls, paths, permissions, file metadata, signing, timing.
3. Commit, then run the lead's check. If it fails, stop and report. Do not spend a council on code that fails its own tests.

## 3. Council

Run the [council](../council/SKILL.md) on the committed candidate with its own roster and pass rule. Use [high council](../high-council/SKILL.md) only if the user asks. Give every seat this goal: "These changes are ready for the other platforms to build on." Include the full range since the last checkpoint, the feature files, the check results and these questions:

- Does each feature do what its file says, and does its shared test prove it?
- Are the ports, lead changes, fixes and other PRs merged since the last checkpoint sound?
- Is shared behavior in shared code, with system calls kept in platform code?
- Do visible changes pass the [native look gate](../platform-sync/SKILL.md#native-look-gate) on the lead, and does shared code avoid fixing one system's layout for all?
- What will be hard on each follower, and does "Watch out for" say so?
- Is anything unfinished, unsafe for users' files, or about to be rewritten?

Fix findings on the candidate branch, commit, and rerun the lead's check before each new round. If a fix touches a follower's code, run that platform's check too. Real findings that this checkpoint does not need go to the project's debt list.

If the council ejects or reaches its cap, pause and show the scores and each seat's open issues. The user chooses: continue, take a feature out of this checkpoint, or stop. Never lower the bar or drop a seat. If the council cannot run, there is no checkpoint.

## 4. Tag

1. Merge the passed candidate into the default branch. If that branch moved, run the lead's check on the merged result before pushing. The council pass covers this merge, so it needs no separate [review gate](../review-gate/SKILL.md).
2. Tag the exact commit the council passed as `checkpoint/YYYY-MM-DD-N` and push the tag.
3. Remove the candidate worktree and branch.

## 5. Sync and report

Run [platform-sync](../platform-sync/SKILL.md) from the new tag, unless there are no followers. Then report briefly: the tag, council rounds with the lowest score and reviewer thread links, each feature's state on each platform, the open PRs, what was not tested, and any decision the user needs to make.

Before a release, make one more checkpoint after the last port merges, so that a council has reviewed the ports. Then test that exact version, including the [native look gate](../platform-sync/SKILL.md#native-look-gate), on every platform that ships.
