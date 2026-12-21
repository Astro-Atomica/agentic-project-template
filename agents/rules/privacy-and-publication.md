# Privacy And Publication Safety

Use the versioned declarative policy at [`agents/privacy-policy.json`](../privacy-policy.json) and Git publication checks before committing or pushing. This template ships no Python, Node, or shell scripts.

For release signing and certificate migration, see [post-quantum cryptography](post-quantum-cryptography.md). Keep the risk register private.

## Project Setup

Customize `agents/privacy-policy.json` before the first project commit:

1. Add only approved public Git author names or narrow name patterns under `identity.allowedAuthorNames` and `identity.allowedAuthorNamePatterns`.
2. Prefer a professional project address or a Git-host noreply address under `identity.allowedEmailPatterns`. Remove this template repository's maintainer email (`^jdavid\.net@gmail\.com$`), and replace the reserved `example.com`, `example.org`, and `example.net` patterns once the project has a real publication policy.
3. Replace synthetic `disallowedPersonalIdentifiers` and `disallowedFixtureNames` with project rules. Never place real private names, usernames, addresses, or account identifiers into a public policy merely to detect them.
4. Put actual private identifiers in ignored `_private/privacy-policy.local.json` (using the same JavaScript Object Notation (JSON) structure) so coding agents and local checks can enforce them without tracking them in Git.
5. Keep only unmistakably fake placeholder formats in `secrets.allowedPlaceholderSecrets`. An example file is not permission to commit a working test or development credential.
6. Add project media roots, account-specific application paths, generated folders, and any intentionally public `artifacts.allowedPaths` exceptions narrowly.

The `scan.ruleDefinitionPaths` list (`["agents/privacy-policy.json"]`) marks policy definition files that naturally name path expressions and synthetic fixture identifiers; secret and email checks still apply to those files.

## Git Publication Checks

Run standalone Git commands from the repository root with **Git 2.28+**. Never echo or paste a matched secret value into terminal summaries, commit notes, or reports; report only the rule category, file path, and line number.

### 1. Working tree (`working`)

```text
git config user.name
git config user.email
git status --short --ignored
git diff --check
git grep -I -l -E "BEGIN [A-Z0-9 ]*PRIVATE KEY|gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|xox[baprs]-[A-Za-z0-9-]{10,}"
```

(`git grep -l` lists only matching filenames and exits `1` when zero files match.)

### 2. Staged commit gate (`staged`)

Before `git commit`, inspect the staged index, confirm no artifact or private path from `agents/privacy-policy.json` (`artifacts.patterns`) is staged, verify author/committer identity, and scan staged blobs:

```text
git var GIT_AUTHOR_IDENT
git var GIT_COMMITTER_IDENT
git diff --cached --name-status
git diff --cached --check
git grep --cached -I -l -E "BEGIN [A-Z0-9 ]*PRIVATE KEY|gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|xox[baprs]-[A-Za-z0-9-]{10,}"
```

Manually inspect binary files (`git grep -I` skips null-byte (NUL)-containing blobs) and any blob exceeding `scan.maxTextBytes` (`1048576` bytes by default).

### 3. Outgoing push gate (`push`)

Before `git push`, fetch the destination and inspect every outgoing commit's author/committer identities, full commit messages, changed paths (including merge resolutions via `-c`), and patches against `<upstream>..HEAD` (default `origin/main..HEAD`; use `HEAD` alone when pushing to an empty remote):

```text
git log --format="%H %an <%ae> | %cn <%ce>%n%B" origin/main..HEAD
git log -c --name-status --format="commit %h" origin/main..HEAD
git diff --check origin/main..HEAD
git log -G"BEGIN [A-Z0-9 ]*PRIVATE KEY|gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|xox[baprs]-[A-Za-z0-9-]{10,}" --stat origin/main..HEAD
```

### 4. Remote history and auxiliary refs (`remote-history`, `local-refs`)

Before making a repository public, creating a mirror, or exporting a `git bundle`, fetch all remotes and audit reachable remote history and auxiliary namespaces (such as `refs/codex/**`):

```text
git fetch --all --prune
git for-each-ref --format="%(refname) %(objectname:short) %(authorname) <%(authoremail)>" refs/remotes refs/codex
git log --all --format="%h %an <%ae> | %cn <%ce> %s"
```

## Generating An Optional Local Scanner Or Git Hooks On First Use

If a project wants an automated policy scanner or opt-in `.git/hooks/pre-commit` and `.git/hooks/pre-push` enforcement, follow the root [script-language selection rule](../../AGENTS.md) before writing any code:

1. Check [`workspace/AGENTS.md`](../../workspace/AGENTS.md) for a recorded script language; if unset, **ask the user first** whether they want helper/hook scripts in a particular language (**Yes** -> user's choice; **No** -> best language already configured for the project and environment; **None configured** -> recommend a language and wait for approval).
2. Implement the scanner/hook against `agents/privacy-policy.json` (plus optional `_private/privacy-policy.local.json`) using this pseudo code contract:

Pseudo code:

```text
1. Load agents/privacy-policy.json merged with optional _private/privacy-policy.local.json.
2. Check Git author and committer name/email against allowed identity patterns.
3. Gather paths and blobs for mode (working files, staged index, or <upstream>..HEAD commits, messages, and merge diffs).
4. Block disallowed artifact or credential paths unless explicitly allowlisted.
5. Warn on binary (NUL) or > maxTextBytes blobs; scan text lines for keys, tokens, non-allowlisted emails, personal/fixture names, and local user paths.
6. Report only rule identifier (ID), path, line, and short commit—never print matched secrets—and exit non-zero on blockers.
```

## What The Policy Treats As Unsafe

Blocking findings include likely keys, tokens, private keys, credential assignments and `.env` files, non-allowlisted emails and Git identities, configured personal or careless fixture identities, absolute user/account paths, media and transcript artifacts, face/profile images, exports, browser captures, logs, dependencies, caches, build output, and ignored files that remain versioned.

Browser profiles, Playwright storage state, cookies, Hypertext Transfer Protocol Archive (HAR) files, traces, screenshots, and videos cross a trust boundary: they can contain authenticated sessions, private page content, local filesystem paths, or user data. Never treat a capture from a signed-in browser or local app as a safe fixture merely because it was generated by a test tool.

## Git History And Ignore Limits

`.gitignore` is preventive, not retroactive. It does not remove:

- a file already tracked in the index;
- a blob in an earlier commit;
- author or committer metadata;
- remote-tracking history already fetched;
- auxiliary refs such as `refs/codex/**` that bundles, mirrors, backups, or broad refspecs may retain.

A normal `git push origin main` does not send `refs/codex/**`, but that is not a privacy guarantee for bundles, mirrors, backups, or later wildcard pushes. Audit and delete or rewrite unsafe refs deliberately.

If a real credential is found, do not print or paste it into a report. Revoke or rotate it, remove public evidence, inspect reachable and auxiliary history, coordinate any rewrite, and verify both credential containment and information containment.
