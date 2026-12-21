# Contributing To Agentic Project Template

This guide covers contributions to **Astro-Atomica/agentic-project-template**: its shared agent guidance, reusable profiles, documentation, publication policy, skills, and repository infrastructure. Repositories created from this template should provide their own contributor guide.

Contributions that make the template easier to adopt, inspect, and maintain are welcome. Keep it useful across languages, platforms, and coding agents with **zero pre-bundled scripts, language runtimes, or third-party dependencies**.

## Develop The Template

Fork this repository on GitHub, then clone your fork. Replace `YOUR-OWNER` with your GitHub account or organization:

```text
git clone https://github.com/YOUR-OWNER/agentic-project-template.git
cd agentic-project-template
git remote add upstream https://github.com/Astro-Atomica/agentic-project-template.git
git fetch upstream
```

Keep the template's Git history and scaffold structure. Create a contribution branch from `upstream/main`. The README's fresh-project workflow is for users creating their own project; template contributors work in this fork without resetting history or running project customization.

Read [AGENTS.md](AGENTS.md), [README.md](README.md), and [agents/README.md](agents/README.md). For rule, skill, or workflow changes, read the relevant shared rules before editing.

Only **Git 2.28+** is required (`Git 2.38+` optional if using `git merge-tree --write-tree` for prospective merge checks). Do not commit Python, Node, shell scripts (`.sh`, `.ps1`, `.bat`), or package-manager lockfiles into this template repository; skills and rules that need local machine execution specify language-agnostic pseudo code and generate helpers on first use in the adopter's chosen language.

Use a Git name and email you intend to publish in this template's history, and check them against [the template's publication policy](agents/privacy-policy.json). Configure them for this checkout with `git config --local user.name` and `git config --local user.email`. For an intentionally public address not already covered, a narrow local allowance can go in ignored `_private/privacy-policy.local.json`; a shared policy change belongs in a prerequisite pull request and needs maintainer review.

## Scope And Style

- Improve the template itself: shared workflows, reusable profile notes, adoption documentation, declarative policy, skills, or GitHub governance files.
- Keep generated applications and personal project configuration in their own repositories. Template examples should be small, synthetic, and directly demonstrate a reusable convention.
- Keep shared agent instructions in `AGENTS.md` and `agents/`; avoid duplicating them into client-specific files.
- Preserve platform and language neutrality in this template repository with zero pre-bundled scripts or runtime dependencies. Express reusable executable logic here as concise, explicitly labeled **pseudo code** + invariants rather than concrete code so greenfield projects synthesize idiomatic helpers at first use instead of inheriting stale habits (once an adopter starts their own project, real code and scripts aligned with their project goals are expected). Mark stack-specific tools in profiles as project-owned choices.
- Update documentation and relative links whenever setup steps, skill adapters, or workflow expectations change. Define acronyms on first use in each document (for example, `Random Number Generator (RNG)`). Keep `.agents/skills/<name>/SKILL.md` frontmatter identical to `agents/skills/<name>/SKILL.md`.
- Keep local notes, reports, logs, and captures in the ignored underscore folders described in the README (`/_*/` plus `_private/`, `_roadmap/`, `_code_review/`, `_logs/`, `_exports/`, `_tool_results/`, `_build/`, and `_cache/` at any depth). Note that this template repository's root `.gitignore` ignores unanchored `data/`, `models/`, `bin/`, `build/`, and `vendor/`, whereas starter projects (`templates/ignore.in`) anchor `/bin/`, `/build/`, and `/vendor/` to the project root so source paths under `workspace/` remain visible.
- When updating agent compatibility, cite current vendor documentation, record the review date, and distinguish documentation checks from runtime verification.

## Verify Changes

Run from the repository root using Git:

```text
git status --short --ignored
git diff --check
```

Review and stage only the intended changes, then audit staged files, formatting, identities, and content against [agents/privacy-policy.json](agents/privacy-policy.json) (see [Privacy And Publication Safety](agents/rules/privacy-and-publication.md)):

```text
git var GIT_AUTHOR_IDENT
git var GIT_COMMITTER_IDENT
git diff --cached --name-status
git diff --cached --check
git grep --cached -I -l -E "BEGIN [A-Z0-9 ]*PRIVATE KEY|gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|xox[baprs]-[A-Za-z0-9-]{10,}"
```

(`git grep -l` exits `1` when clean and `0` when a file matches; never print matched secret values.)

Before pushing commits, check the complete contribution range against `upstream/main`:

```text
git log --format="%h %an <%ae> | %cn <%ce>%n%B" upstream/main..HEAD
git log -c --name-status --format="commit %h" upstream/main..HEAD
git diff --check upstream/main..HEAD
git log -G"BEGIN [A-Z0-9 ]*PRIVATE KEY|gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|xox[baprs]-[A-Za-z0-9-]{10,}" --stat upstream/main..HEAD
```

Pair `.github/CODEOWNERS` (using a personal `@username` or `@org/team-slug` with write access—never a bare `@org` handle) with repository rulesets requiring Code Owner review on instruction entrypoints, ignore templates, skills, and `agents/privacy-policy.json`. Land any legitimately wider public allowlist in `agents/privacy-policy.json` in a separate maintainer-reviewed prerequisite Pull Request (PR) first.

Run checks individually and resolve blockers before proceeding. A local successful check is evidence for its tested scope, not proof of every client's runtime behavior.

## Issues And Pull Requests

Open template issues in [Astro-Atomica/agentic-project-template](https://github.com/Astro-Atomica/agentic-project-template/issues). Include expected and actual behavior, relevant Git, Operating System (OS), and client versions, and a minimal synthetic reproduction. For a feature request, describe the adoption problem and why the change belongs in the shared scaffold. Reports about an application built from this template belong in that application's issue tracker.

Open a pull request from your contribution branch to this template's `main` branch. Keep it focused, explain the resulting behavior, document verification performed, and identify any relevant limitations. Use the repository's PR template. Agent-assisted contributions have the same review and verification expectations as other contributions.

Do not include real credentials, private identities, authenticated browser state, or raw private logs in an issue or pull request. If a report needs sensitive evidence, request a private reporting route without posting the evidence publicly.

## License

Contributions are made under the repository's [MIT No Attribution license](LICENSE) (Massachusetts Institute of Technology, MIT-0).
