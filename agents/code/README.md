# Code guidance

Record applicable answers once in [workspace instructions](../../workspace/AGENTS.md). Create a dedicated reference only when the project has enough detail to warrant one. A target is supported only when the project selects it and records how to verify it.

| Area | Decisions to record |
| --- | --- |
| Language or framework | Version floor, package manager, formatting, typing, error handling, build, lint and test commands |
| Browser and extensions | Browser versions, permissions, storage, signing, store review and representative device checks |
| Desktop, mobile and games | OS and SDK versions, device constraints, distribution channels, certification and hardware checks. Keep restricted material private. |
| Local environment | Setup, synthetic fixtures, service ownership, observation and cleanup |
| CI | Runner matrix, least privilege, caches, required checks, diagnostics and artifact retention |
| Production | Release authority, configuration sources, migrations, rollback and health checks |

Consult [shared principles](../PRINCIPLES.md), [CSS](lang/css.md), [architecture patterns](patterns) when applicable. Date vendor constraints and cite public sources.

## Portable paths

Use stable short names, avoid case-only differences and quote paths in scripts. Test packaging on the target filesystem.

| Target | Constraints |
| --- | --- |
| Windows | Avoid reserved characters, trailing dots or spaces, device names such as CON, NUL, AUX, PRN, COM1–9 and LPT1–9 even with extensions, and alternate stream syntax. Check path length in the actual toolchain. |
| Linux | Respect case. Avoid NUL, separators, leading dashes, newlines and shell metacharacters in generated names. |
| Apple and iOS | Avoid colons and ambiguous Unicode normalization. Match bundle resource case exactly and use container APIs for user files. |
| Android | Use stable lowercase ASCII resource names. Check Gradle, packaging and device paths and use platform storage APIs. |
