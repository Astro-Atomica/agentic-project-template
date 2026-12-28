# Agentic Project Template

Start a project with one shared agent agreement, a place for project commands and a declarative Git publication policy. The minimal scaffold is a **seven-file starter**, while this repository also holds the optional reference library and skills.

## Start a project

From a trusted checkout or extracted source archive, copy the seven starter files below into a **new** destination folder, create an empty local `_roadmap/` folder, and initialize Git with `git init -b main`. A fork or GitHub template copy includes the entire reference library.

| Source in template | Destination in new project | Purpose |
| --- | --- | --- |
| `AGENTS.md` | `AGENTS.md` | Shared working agreement for coding agents (trim `## Template maintenance` in minimal copies) |
| `workspace/AGENTS.md` | `workspace/AGENTS.md` | Project stack, commands, script-language choice, and first acceptance check |
| `templates/project.md.in` | `README.md` | Project onboarding, monthly crypto review, and Git publication checks |
| `templates/ignore.in` | `.gitignore` | Local private folders (`/_*/`, `_roadmap/`, `_private/`, etc.) and build/artifact ignores |
| `agents/privacy-policy.json` | `agents/privacy-policy.json` | Declarative publication policy for identities, placeholders, paths, and artifacts |
| `agents/skills/lean-environments/SKILL.md` | `agents/skills/lean-environments/SKILL.md` | Default VM and container workflow |
| `.agents/skills/lean-environments/SKILL.md` | `.agents/skills/lean-environments/SKILL.md` | Skill discovery adapter |

Before the first commit, follow the new project's `README.md`: remove the `## Template maintenance` section from `AGENTS.md` if you did not copy the full `agents/` library, replace the template maintainer's email in `agents/privacy-policy.json` with your project's approved public identities, and verify Git identity (`git config user.name`, `git config user.email`). Git ignores `_roadmap/`, so recreate it locally after cloning. The starter creates no history, hooks, remote, license, Continuous Integration (CI) or provider configuration; choose a license before sharing.

Open the new folder in your client and try this prompt:

> Read AGENTS.md and workspace/AGENTS.md. Help me record the project goal, supported targets and one runnable acceptance check. Run it and tell me what remains unverified.

Confirm the client actually used those instructions. See [client setup](agents/rules/agent-compatibility.md) for dated discovery notes; client behavior requires verification on the installed version.

## Prerequisites

Only **Git 2.28+** is required (`git init -b` and Git publication checks; **Git 2.38+** when using `git merge-tree --write-tree` for prospective merge checks in [review-gate](agents/skills/review-gate/SKILL.md)). This repository ships **no Python, Node, shell scripts, or third-party package dependencies**, so single-language projects (such as Rust, Swift, Go or C#) stay free of unrelated scripts and runtimes. Check `git --version`.

Whenever a skill or check needs executable code on the machine (such as generating the [random](agents/skills/random/SKILL.md) draw helper or an optional local policy scanner) and `workspace/AGENTS.md` does not yet specify a language, the agent asks first whether you want scripts in a particular languageâ€”using your choice if yes, the best language already configured for your project and environment if no, or recommending a language if none is configured. Once a project is started, write and maintain real code and scripts freely according to your project's goals and chosen stack.

## Working on this template

Start with [AGENTS.md](AGENTS.md). Run Git checks from the repository root:

```text
git status --short --ignored
git diff --check
```

Audit working, staged and outgoing commit ranges against [agents/privacy-policy.json](agents/privacy-policy.json) using the Git commands in [CONTRIBUTING.md](CONTRIBUTING.md) and the [privacy guide](agents/rules/privacy-and-publication.md). Keep private notes, logs and exports in the [ignored local folders](agents/rules/local-output-conventions.md).

## Optional references

Add [council](agents/skills/council/SKILL.md) (with [high-council](agents/skills/high-council/SKILL.md)) for explicitly requested multi-model refinement, [review-gate](agents/skills/review-gate/SKILL.md) for read-only pre-merge review, [checkpoint](agents/skills/checkpoint/SKILL.md), [platform-sync](agents/skills/platform-sync/SKILL.md) and [pr-review](agents/skills/pr-review/SKILL.md) for [multi-platform work](agents/skills/README.md#multi-platform-skills), or [random](agents/skills/random/SKILL.md) for unbiased programmatic draws, weighted samples, shuffles and dice.

Each starter skill is pure Markdown with zero pre-bundled scripts. To include an additional skill in a starter project, copy `agents/skills/<name>/` and its matching `.agents/skills/<name>/` discovery adapter at the same relative paths (copy `high-council` alongside `council`, and the three multi-platform skills together with `council`, `high-council` and `review-gate`). `council`, `review-gate` and `checkpoint` use T3 delegation; check the roster against the providers available in your project. The [skill guide](agents/skills/README.md) explains which behaviors belong in instructions and skills.

We recommend [TStack](https://github.com/t3dotgg/tstack) for additional skills. See [recommended imports and their dependencies](agents/skills/README.md#recommended-tstack-imports) before selecting any.

Use the [index](agents/README.md) to find design, security, review and coding guidance or browse [project profiles](templates/profiles/README.md). Full-library skills such as [web-readiness](agents/skills/web-readiness/SKILL.md) depend on `agents/design/` and `agents/workflows/`, so run them from a full template checkout or fork.

## Monthly crypto review

Follow the [monthly assessment](agents/rules/post-quantum-cryptography.md#monthly-legacy-cryptography-assessment) for this template. Starter projects carry a short procedure in their own README.
