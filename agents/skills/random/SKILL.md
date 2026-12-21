---
name: random
description: Draw random integers, choose or sample options, shuffle a list, or roll dice when a user or task calls for an actual random result. Skip for recommendations, Random Number Generator (RNG) explanations, and application implementation.
---

Fix the eligible population, order, exclusions, weights and repetition policy before drawing. Execute an actual programmatic RNG—never invent a result or reroll because a draw is inconvenient. Report execution failures if no programmatic RNG can run.

## First-use code generation

This skill uses labeled pseudo code rather than a pre-bundled script so greenfield projects stay free of unrequested runtimes and dated idioms—generating idiomatic code on first use for the chosen stack and current runtime capabilities.

1. Reuse any existing helper under `agents/skills/random/scripts/`.
2. On first use, check [`workspace/AGENTS.md`](../../../workspace/AGENTS.md) or follow the root [script-language selection rule](../../../AGENTS.md): ask whether the user wants skill scripts in a particular language (**yes** -> user's choice; **no** -> best language configured for the project/environment; **none configured** -> recommend one and wait for approval).
3. Generate the helper once under `agents/skills/random/scripts/` from the pseudo code below, record the language and command in `workspace/AGENTS.md` (when authorized), smoke-test boundary and seeded cases, and reuse it on future draws.

## Pseudo code

```text
1. Build 0-indexed pool from range (low..high, or low..high-1 if exclusive) or items (args / stdin JavaScript Object Notation (JSON)).
2. Apply integer weights (default 1; drop 0-weight items; exit non-zero on empty pool, negative weight, or count > pool without replacement).
3. Select RNG: Operating System (OS) Cryptographically Secure Pseudorandom Number Generator (CSPRNG) by default, or seeded Pseudorandom Number Generator (PRNG) when seed is given ("auto" draws a CSPRNG seed to record).
4. Repeat (pool size for shuffle, else count):
     draw ticket uniformly in 0 .. total_weight - 1 (rejection-sampled, no modulo bias)
     pick item where cumulative weight > ticket
     if without replacement, remove picked item from pool
5. Emit JSON: picks [{index, value}], values, integer sum (when numeric), mode flags, and seed (when seeded).
```

## Rules

- Ranges are inclusive unless `exclusive` drops the upper bound. For dice, draw with replacement and report `sum` when a total is requested.
- Read structured, dash-prefixed, or untrusted options as `stdin` JavaScript Object Notation (JSON) data; use opaque labels (`candidate-0`, ...) when candidates are private.
- Duplicate items remain distinct tickets unless deduplicated first.
- For replayable tests, record the input, seed, runtime version, and JSON output in `_code_review/` or `_tool_results/`. Generate real secrets directly in their destination store without printing them.
