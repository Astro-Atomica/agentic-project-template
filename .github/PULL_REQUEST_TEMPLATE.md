## Summary

- 

## Verification

- [ ] `git status --short --ignored` and `git diff --check` passed with zero unexpected dependencies or tracked local artifacts.
- [ ] Staged paths, formatting, identities, and `git grep --cached` checks passed against `agents/privacy-policy.json`.
- [ ] Outgoing commit identities, commit messages, and patches (`<base-ref>..HEAD`) passed the Git publication audit in `agents/rules/privacy-and-publication.md`.
- [ ] `.agents/skills/*/SKILL.md` frontmatter matches `agents/skills/*/SKILL.md` and relative Markdown links resolve.

## Agent Notes

- Did you update `AGENTS.md`, `agents/`, or project docs if the workflow changed?
- Did you avoid committing local/private/generated files or introducing runtime dependencies?
- Did you review browser captures, local-app state, credentials, media, transcripts, exports, and Git identity metadata as trust-boundary material?
