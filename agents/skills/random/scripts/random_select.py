"""Draw indexed samples and emit one JSON result."""

import argparse
import json
import platform
import random
import secrets
import sys


def draw(rng, size, count, replace, weights):
    if count < 1:
        raise ValueError("count must be positive")
    if weights is None:
        if replace:
            return [rng.randrange(size) for _ in range(count)]
        return rng.sample(range(size), count)

    if len(weights) != size or min(weights) < 0:
        raise ValueError("supply one nonnegative integer weight per entry")
    if sum(w > 0 for w in weights) < (1 if replace else count):
        raise ValueError("too few positive weights for this draw")

    # Integer tickets avoid floating-point rounding for unequal weights.
    remaining = weights.copy()
    indices = []
    for _ in range(count):
        ticket = rng.randrange(sum(remaining))
        for index, weight in enumerate(remaining):
            ticket -= weight
            if ticket < 0:
                indices.append(index)
                if not replace:
                    remaining[index] = 0
                break
    return indices


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--range", nargs=2, type=int, metavar=("LOW", "HIGH"))
    source.add_argument("--items", nargs="+")
    source.add_argument("--stdin", action="store_true", help="read a JSON array")
    parser.add_argument("--exclusive", action="store_true", help="exclude HIGH")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--count", type=int, default=1)
    mode.add_argument("--shuffle", action="store_true")
    parser.add_argument("--replace", action="store_true", help="allow repeated indices")
    parser.add_argument("--weights", type=int, nargs="+")
    parser.add_argument("--seed", help="integer or auto for replayable tests")
    args = parser.parse_args()

    try:
        if args.range:
            low, high = args.range
            population = range(low, high if args.exclusive else high + 1)
        else:
            if args.exclusive:
                parser.error("--exclusive requires --range")
            population = json.load(sys.stdin) if args.stdin else args.items
            if not isinstance(population, list):
                parser.error("expected a JSON array")
        if not population:
            parser.error("empty population")
        if args.shuffle and (args.replace or args.weights):
            parser.error("--shuffle requires uniform sampling without replacement")

        seed = args.seed
        if seed is not None:
            seed = secrets.randbits(53) if seed == "auto" else int(seed)
        rng = random.SystemRandom() if seed is None else random.Random(seed)
        size = len(population)
        count = size if args.shuffle else args.count
        indices = draw(rng, size, count, args.replace, args.weights)
        print(json.dumps({
            "indices": indices,
            "values": [population[i] for i in indices],
            "rng": type(rng).__name__,
            "python": platform.python_version(),
            "seed": seed,
        }, allow_nan=False))
    except (ValueError, OverflowError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
