# Git Workflow

Use this workflow to decide how agents should branch, stage, commit, merge, and hand off work.

1. Inspect `git status --short --branch` before changing files.
2. Default to `origin/main`: remote `origin`, central branch `main`, and comparison base `origin/main`. Use another remote or branch when the user or project guidance explicitly specifies one.
3. Verify the remote and current branch before creating commits or pushing. For an authorized push of local `main`, use `git push origin main`. If working on another branch, follow the project's merge or pull-request workflow to reach the default target.
4. Preserve user work. Do not revert, overwrite, or stage unrelated changes unless the user explicitly asks.
5. Keep changes small enough to review, test, and revert.
6. Use the project’s commit format when specified.
7. Follow the project's established commit identity, author-role attribution, and disclosure conventions. Do not invent attribution or require a new setup interview for a routine commit.
8. Run the staged publication gate in [`agents/rules/privacy-and-publication.md`](../rules/privacy-and-publication.md) (`git var GIT_AUTHOR_IDENT`, `git diff --cached --name-status`, `git diff --cached --check`, and secret/path/policy checks) before committing.
9. Run the outgoing push gate in [`agents/rules/privacy-and-publication.md`](../rules/privacy-and-publication.md) against `origin/main..HEAD` before pushing unpublished commits to the default target. Substitute the explicitly selected comparison base when using another branch strategy, or audit `HEAD` completely for an empty remote.
10. Before first public publication, a mirror, or a bundle, fetch and audit reachable remote history plus non-branch local refs using the commands in `agents/rules/privacy-and-publication.md`.

`.gitignore` does not remove tracked files, historical blobs, commit metadata, or auxiliary refs. Fix those Git objects deliberately rather than treating a new ignore rule as remediation.

## Integration Branch Pattern

Some projects use an integration branch as the agent landing zone before work reaches `main` or another protected central branch. Integration branch names can be simple, such as `dev`, user-scoped, such as `dev-{nickname}`, or project-specific.

1. Treat the integration branch as the shared merge surface for agent-authored work.
2. Create task branches from the integration branch unless the project says otherwise.
3. Merge or Pull Request (PR) task branches back into the integration branch first.
4. Keep the integration branch passing tests and review checks so it remains safe to promote.
5. Promote from the integration branch to `origin/main`, a staged branch, or another protected target only through the project-approved path.

Record the selected branch strategy in project-specific guidance, such as `workspace/AGENTS.md`, when customizing this scaffold.
