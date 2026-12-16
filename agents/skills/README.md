# Skills And Workflow Notes

## Choosing where behavior belongs

Keep a rule in Markdown if the agent must follow it even when skill discovery fails. Use a skill for a recognizable request with a repeatable procedure that benefits from examples, resources or executable checks. A command that already does the whole job can stay a command.

| Task | Preferred home | Reason |
| --- | --- | --- |
| Random selection | One directive plus the [random skill](random/SKILL.md) | Every draw needs a real RNG. Only draws need the sampling, weighting and replay procedure. |
| Council | [Council skill](council/SKILL.md) | Explicit requests trigger independent scores and refinement. |
| Pre-merge review | [Review gate](review-gate/SKILL.md) | Every selected reviewer must pass the final revision. |
| Publication and privacy | Root directive and existing preflight CLI | The gate applies before every publication. A skill wrapper adds no enforcement. |
| Project setup | Starter CLI and startup checklist | A fixed file list and explicit options are easy to test. Introduce a skill if adaptation across existing projects becomes a recurring task. |
| Private roadmap | Root directive and local files | Location, visibility and when to consult plans are standing rules. A skill could later reconcile milestones across multiple sources. |
| Verification | Root directive and workspace acceptance check | The project owns the commands and expected results. A reusable browser or hardware test procedure may merit its own skill. |
| Web readiness | [Web readiness skill](web-readiness/SKILL.md) | Check the affected web features or run the full prototype and release checklist. |
| Reviews and releases | Task-scoped Markdown workflows | Keep review criteria readable. Promote a workflow when it repeatedly gathers evidence or produces a defined artifact across projects. |
| Design principles, support targets and model preferences | Reference Markdown or scoped instructions | These are decisions agents consult while doing other work. |

## T3 review skills

Use `--with-council` or `--with-review-gate` when generating a project. Each full skill lives in `agents/skills/<name>/SKILL.md`. Its matching `.agents/skills/<name>/SKILL.md` adapter points there. Keep the frontmatter identical. Check which source the client loads if a personal installation has the same name.

`--with-council` includes both variants. Configure them once per checkout on first use. Both reuse `_private/council.json` until you ask to configure the council again. Council defaults to medium effort for Astra and Fable and high for Sol and Opus. [High council](high-council/SKILL.md) uses high effort for all four. Both ask what would earn 9/10 and 10/10 and stop after at most ten rounds.

Review-gate uses one, two or three read-only reviewers and stops after three rounds. Repository authorization rules still apply to commits and merges.

## Recommended TStack imports

Start with [TStack](https://github.com/t3dotgg/tstack) when looking for additional review and pull request skills. The [upstream catalog and dependency list](https://github.com/t3dotgg/tstack/tree/b4260d887cf22bd26617cdf86847138577d46414) informed these recommendations.

| Import | When it helps | Also check |
| --- | --- | --- |
| [sol-loop](https://github.com/t3dotgg/tstack/tree/main/skills/sol-loop) | A bounded second opinion from one reviewer | Requires a separate Sol agent. |
| [file-pr](https://github.com/t3dotgg/tstack/tree/main/skills/file-pr) | Turning a verified change into a concise, problem-first PR | Include `leaving-pr-comments` and review its public attribution rules. |
| [babysit-pr](https://github.com/t3dotgg/tstack/tree/main/skills/babysit-pr) | Monitoring checks and review feedback on a requested PR | Include `leaving-pr-comments`. Review the bundled Python watcher and which fixes or pushes are authorized. |

Select individual directories from a reviewed revision. Check their scripts, dependencies, GitHub access and publishing behavior. Preserve the [MIT notice](https://github.com/t3dotgg/tstack/blob/b4260d887cf22bd26617cdf86847138577d46414/LICENSE) with copied code. Keep the project council when importing other skills. Leave automated merge flows such as `full-send` out of the default harness.

## Using random

In this repository or a project created with `python agents/tools/start.py --with-random ../my-project`, try `$random pick two distinct entries from red, green and blue`. Clients without native discovery can read the [shared instructions](random/SKILL.md) directly. From the project root, the equivalent command is:

```sh
python agents/skills/random/scripts/random_select.py --items red green blue --count 2
```

For an existing project, copy `agents/skills/random/` and, for Codex discovery, `.agents/skills/random/` together at the same relative paths. The adapter points to the visible source. Check discovery in a fresh client session.

## Client discovery

This visible directory can hold shared capability notes and references. Ordinary Markdown here is not automatically an installed skill.

Native skills use a `SKILL.md` manifest with a short name, description, task-specific instructions, and optional resources. Put discoverable skills in the chosen client's supported location, and document setup instead of assuming discovery. Current Codex repository discovery uses `.agents/skills`; see [official skill documentation](https://learn.chatgpt.com/docs/build-skills) and the dated [compatibility notes](../rules/agent-compatibility.md).

Keep all skill instructions, scripts and resources in `agents/skills/`. Each `.agents/skills/` manifest contains only the matching discovery frontmatter and a relative link to its visible source.

Existing workflows can remain ordinary documents. Add a native skill only when discovery and reuse improve the project. Keep credentials and private machine configuration local; review any required tool-path ignore exceptions before publishing them.
