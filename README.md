# Agentic Project Template

Start a project with one shared agent agreement, a place for project commands and a local privacy check. The January 2027 target is a **six-file starter**. This repository also holds the optional reference library and its tests.

## Start a project

From a trusted checkout or extracted source ZIP, run the following with a **new** destination. A fork or GitHub template copy includes the entire library.

```sh
python agents/tools/start.py ../my-project
cd ../my-project
git init -b main
```

Follow the generated README to configure Git identity and verify the project before committing. The command copies only the two instruction files, project README, ignore rules, privacy policy and scanner. It also creates an empty `_roadmap/` for private plans. Git ignores that folder, so recreate it locally after cloning. It creates no history, hooks, remote, license, CI or provider configuration. Choose a license before sharing.

Open the new folder in your client and try this prompt.

> Read AGENTS.md and workspace/AGENTS.md. Help me record the project goal, supported targets and one runnable acceptance check. Run it and tell me what remains unverified.

Confirm the client actually used those instructions. See [client setup](agents/rules/agent-compatibility.md) for dated discovery notes. January is a design target. Client behavior requires verification on the installed version.

## Prerequisites

Use Git 2.28+ for `git init -b` and Python 3.10+ with its standard library. Check `git --version` and `python --version`. Substitute `py -3` on Windows or `python3` on macOS/Linux as needed.

## Working on this template

Start with [AGENTS.md](AGENTS.md). Run these checks from the repository root.

```sh
python -m unittest discover -s agents/tools/tests -v
python agents/tools/privacy_preflight.py working
git diff --check
```

See [contributing](CONTRIBUTING.md) for publication checks. The [privacy guide](agents/rules/privacy-and-publication.md) covers optional hooks, local policy, history and ref audits. Keep private notes, logs and exports in the [ignored local folders](agents/rules/local-output-conventions.md).

## Optional references

Add [council](agents/skills/council/SKILL.md) for explicitly requested multi-model refinement and [review-gate](agents/skills/review-gate/SKILL.md) for read-only pre-merge review. Select either or both with `python agents/tools/start.py --with-council --with-review-gate ../my-project`. Both use T3 delegation. Check the roster against the providers available in your project.

We recommend [TStack](https://github.com/t3dotgg/tstack) for additional skills. See [recommended imports and their dependencies](agents/skills/README.md#recommended-tstack-imports) before selecting any.

For random draws, weighted samples, shuffles or dice, add `--with-random` to the starter command. This includes the [random skill](agents/skills/random/SKILL.md), Python helper and Codex discovery adapter. The [skill guide](agents/skills/README.md) explains which behaviors belong in instructions, tools and skills.

Use the [index](agents/README.md) to find design, security, review and coding guidance or browse [project profiles](templates/profiles/README.md). Only the requested skills and their adapters accompany the base project.

## Monthly crypto review

Follow the [monthly assessment](agents/rules/post-quantum-cryptography.md#monthly-legacy-cryptography-assessment) for this template. Generated projects carry a short procedure in their own README.
