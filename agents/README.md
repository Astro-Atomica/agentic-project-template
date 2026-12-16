# Agents

Shared operating context for coding agents and humans working with them.

## Contents

- [security watchouts](rules/security-watchouts.md) - transport, injection, adversarial APIs, stored data, and deployment exposure checks with a reusable regression matrix

- [PRINCIPLES.md](PRINCIPLES.md) - shared coding principles for project work
- [DESIGN.md](DESIGN.md) - project visual identity for coding agents
- [code](code) - language, platform, environment, and pattern guidance with a project checklist
- [design](design) - supporting design guidance and artifacts
- [rules](rules) - durable repo conventions and safety rules
- [model selection](workflows/model-routing.md) - optional preferences and task comparisons
- [privacy-policy.json](privacy-policy.json) - project publication allowlists and sensitive-pattern policy
- [workflows](workflows) - repeatable task procedures
- [web readiness](skills/web-readiness/SKILL.md) - task-scoped routing for website/app quality, prototype review, and release checks
- [skills](skills) - reusable capability notes and native skill setup guidance
- [tools](tools) - reusable repo-local tools, scripts, and command wrappers for agents

## Convention

Keep this folder visible. Hidden dotfolders are reserved for tools that require them or local ignored state.

Read the documents relevant to the task. This index is not a startup checklist; root `AGENTS.md` provides the shared working contract and task-specific routes.

Publication safety is operationalized by [rules/privacy-and-publication.md](rules/privacy-and-publication.md) and [tools/privacy_preflight.py](tools/privacy_preflight.py).

See [Agent Compatibility](rules/agent-compatibility.md) for dated client setup notes and the difference between documented discovery and runtime verification.
