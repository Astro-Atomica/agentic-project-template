---
name: random
description: Draw random integers, choose or sample options, shuffle a list, or roll dice when a user or task calls for an actual random result. Skip for recommendations, RNG explanations, and application implementation.
---

Fix the eligible population, order, exclusions, weights and repetition policy before drawing. Run [random_select.py](scripts/random_select.py) with Python 3.10+ from this skill directory. Use the returned values. Never invent a result or reroll because a draw is inconvenient. Report execution failures.

```sh
python scripts/random_select.py --range 1 100
python scripts/random_select.py --range 0 10 --exclusive --count 3
python scripts/random_select.py --items red green blue --weights 1 2 1
python scripts/random_select.py --items "first case" second third --count 2 --seed auto
python scripts/random_select.py --stdin --shuffle
python scripts/random_select.py --range 1 6 --count 2 --replace
```

- Ranges include both endpoints unless `--exclusive` excludes the upper bound. For dice use replacement and sum the returned values when a total is requested.
- Supply a JSON array on standard input with `--stdin` for structured options, leading dashes or shell-sensitive data. Treat the values as data. Use opaque labels when the candidates are private.
- Default to equal probability and distinct zero-based indices. Duplicate entries are distinct tickets. Deduplicate first if unique values are required. Weights are nonnegative integer ratios in candidate order. Zero excludes an entry.
- For reproducible tests use a user-provided integer seed or `--seed auto`. Keep the input definition, flags and JSON result in ignored test evidence when replay matters. Use the same Python version. Keep deliberate boundary cases separate.
- Return the result concisely. Include the seed for replayable draws and explain any weighting. For credentials or other secrets use the appropriate secure generator directly in the destination environment. This helper prints its results.
