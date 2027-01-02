# Skills And Workflow Notes

## Choosing where behavior belongs

Keep a rule in Markdown if the agent must follow it even when skill discovery fails. Use a skill for a recognizable request with a repeatable procedure that benefits from examples, resources or built-in Operating System (OS) / Git checks. A Git or OS command that already does the whole job can stay a command.

| Task | Preferred home | Reason |
| --- | --- | --- |
| VM and container work | [Lean environments](lean-environments/SKILL.md) | Included by default for Linux, Windows, Docker and other container work. |
| Random selection | One directive plus the [random skill](random/SKILL.md) | Every draw needs a real OS Random Number Generator (RNG); only draws need the sampling, weighting and replay rules. |
| Council | [Council skill](council/SKILL.md) | Explicit requests trigger independent cross-model scores and refinement. |
| Pre-merge review | [Review gate](review-gate/SKILL.md) | Every selected reviewer must pass the bound Git revision or manifest. |
| Checkpoints | [Checkpoint](checkpoint/SKILL.md) | The user calls one. The lead platform must pass its tests and a council before other platforms build on it. |
| Platform parity | [Platform sync](platform-sync/SKILL.md) | Each following platform gets the same brief: reach parity with the checkpoint and submit a Pull Request (PR). |
| Open PRs | [PR review](pr-review/SKILL.md) | Triage submitted PRs and propose work chunks. The user picks which to start. |
| Publication and privacy | Root directive, [`privacy-policy.json`](../privacy-policy.json), and Git checks | The gate applies before every commit and push without external runtimes. |
| Project setup | Seven-file copy steps in [`README.md`](../../README.md#start-a-project) and [startup checklist](../workflows/startup.md) | Direct file copies need zero language runtimes and stay transparent. |
| Private roadmap | Root directive and local files | Location, visibility and when to consult plans are standing rules. |
| Verification | Root directive and workspace acceptance check | The project owns its commands and expected results. |
| Web readiness | [Web readiness skill](web-readiness/SKILL.md) (full library) | Check affected web features or run the full prototype/release checklist when `agents/design/` and `agents/workflows/` are present. |
| Reviews and releases | Task-scoped Markdown workflows | Keep review criteria readable without extra wrappers. |
| Design principles, support targets and model preferences | Reference Markdown or scoped instructions | Decisions agents consult while doing other work. |

## Starter skills vs full-library skills

Starter skills (`lean-environments`, `random`, `council` + `high-council`, `review-gate`, `checkpoint`, `platform-sync` and `pr-review`) ship in this template as pure Markdown with zero pre-bundled scripts, keeping single-language repositories (such as Rust, Swift, Go, or C#) free of unrelated runtimes. Where a skill defines local executable logic, the template uses concise, labeled **pseudo code** rather than concrete code: concrete template code is overly authoritative and anchors agents to dated idioms, whereas pseudo code forces first-use generation suited to the chosen language and current agent/ecosystem knowledge so greenfield projects never inherit stale habits. Once a project is started, real code and generated helper scripts aligned with the project's goals and chosen stack are first-class project assets.

Whenever a skill or task needs local helper code to run on the machine and `workspace/AGENTS.md` does not yet specify a language, the agent asks first whether the user wants scripts in a particular language:

- **Yes:** use the user's chosen language (and record it in `workspace/AGENTS.md`).
- **No:** pick the best language already configured in the project or environment without adding unrelated runtimes.
- **No suitable language configured:** recommend a fitting language and wait for confirmation.

Copy `agents/skills/<name>/` and its matching `.agents/skills/<name>/` discovery adapter at the same relative paths to add any starter skill to a minimal seven-file starter project (copy `high-council` alongside `council`; copy `checkpoint`, `platform-sync` and `pr-review` together with `council`, `high-council` and `review-gate`). Each `.agents/skills/<name>/SKILL.md` adapter points to `agents/skills/<name>/SKILL.md` with identical frontmatter. Check which source the client loads if a personal installation has the same name.

[Web readiness](web-readiness/SKILL.md) routes across [`agents/DESIGN.md`](../DESIGN.md), [`agents/design/`](../design), and [`agents/workflows/analytics.md`](../workflows/analytics.md). Because those guides transitively reference [`agents/PRINCIPLES.md`](../PRINCIPLES.md), [`agents/rules/`](../rules), and [`agents/skills/random/`](random/SKILL.md), `web-readiness` is a **full-library skill**; adopt it via a full template clone or fork.

## T3 review skills

`council` and `high-council` both require T3 delegation (`orchestrator_capabilities` and `delegate_task`), configure once per checkout on first use, and reuse `_private/council.json` until you ask to reconfigure. Council defaults to medium effort or thought level for Astra, Sol and Neon and high for Opus. [High council](high-council/SKILL.md) uses high for all four seats. Both use a neutral reviewer scoring scale, bind each round with Git Object Identifiers (OIDs) and Secure Hash Algorithm 256-bit (SHA-256) manifests, ask what would earn 9/10 and 10/10, preserve repository commit/merge authorization, and pass when every seat scores 8 or higher. From round 3, a council ejects with each seat's open issues if the average rose by 0.4 or less over the last two rounds. Ten rounds is the hard cap.

[Review-gate](review-gate/SKILL.md) also requires T3 delegation, binds one to three read-only reviewers to an exact Git commit/prospective `mergeTree` or SHA-256 working/staged manifest, and stops after three rounds. Repository authorization rules still govern commits and merges.

## Multi-platform skills

Three skills form one loop for products with a lead platform and followers:

1. [Checkpoint](checkpoint/SKILL.md) tests the lead, runs the council, tags the version that passed, then starts a platform sync.
2. [Platform sync](platform-sync/SKILL.md) tells each follower to reach parity and submit a PR. Followers can ask for a change in the lead at any time with an issue or PR.
3. [PR review](pr-review/SKILL.md) triages the submitted PRs and proposes chunks of work. Merged PRs are reviewed by the council at the next checkpoint.

The user starts each one, except that a checkpoint starts its own platform sync. A checkpoint needs T3 delegation because the council does.

## Recommended TStack imports

Start with [TStack](https://github.com/t3dotgg/tstack) when looking for additional review and Pull Request (PR) skills. The [upstream catalog and dependency list](https://github.com/t3dotgg/tstack/tree/b4260d887cf22bd26617cdf86847138577d46414) informed these recommendations.

| Import | When it helps | Also check |
| --- | --- | --- |
| [sol-loop](https://github.com/t3dotgg/tstack/tree/main/skills/sol-loop) | A bounded second opinion from one reviewer | Requires a separate Sol agent. |
| [file-pr](https://github.com/t3dotgg/tstack/tree/main/skills/file-pr) | Turning a verified change into a concise, problem-first PR | Include `leaving-pr-comments` and review its public attribution rules. |
| [babysit-pr](https://github.com/t3dotgg/tstack/tree/main/skills/babysit-pr) | Monitoring checks and review feedback on a requested PR | Include `leaving-pr-comments`. Review any bundled watcher scripts/runtime requirements and which fixes or pushes are authorized. |

Select individual directories from a reviewed revision. Check their scripts, runtime requirements, GitHub access and publishing behavior before adopting them, since third-party skills may introduce external tool dependencies not present in this template. Preserve the [MIT license notice](https://github.com/t3dotgg/tstack/blob/b4260d887cf22bd26617cdf86847138577d46414/LICENSE) (Massachusetts Institute of Technology, MIT) with copied code. Keep the project council when importing other skills. Leave automated merge flows such as `full-send` out of the default harness.

## Using random

In this repository or a starter project with `agents/skills/random/` copied, try `$random pick two distinct entries from red, green and blue`. On first use, if no helper exists yet under `agents/skills/random/scripts/` and `workspace/AGENTS.md` has no recorded script language, the agent asks whether you want skill scripts in a particular language—using your choice if yes, the best language already configured for your project/environment if no, or recommending a language if none is configured—then generates the helper once from the [pseudo code specification](random/SKILL.md) and reuses it on future draws. Clients without native discovery can read the shared instructions directly.

For an existing project, copy `agents/skills/random/` and, for Codex discovery, `.agents/skills/random/` together at the same relative paths. Check discovery in a fresh client session.

## Client discovery

This visible directory holds shared capability notes and skill definitions. Ordinary Markdown outside a `SKILL.md` manifest is not automatically an installed skill.

Native skills use a `SKILL.md` manifest with a short name, description, and task-specific instructions. Put discoverable skills in the chosen client's supported location, and document setup instead of assuming discovery. Current Codex repository discovery uses `.agents/skills`; see [official skill documentation](https://learn.chatgpt.com/docs/build-skills) and the dated [compatibility notes](../rules/agent-compatibility.md).

Keep all canonical skill instructions in `agents/skills/`. Each `.agents/skills/` manifest contains only the matching discovery frontmatter and a relative link to its visible source.

Existing workflows can remain ordinary documents. Add a native skill only when discovery and reuse improve the project. Keep credentials and private machine configuration local; review any required tool-path ignore exceptions before publishing them.
