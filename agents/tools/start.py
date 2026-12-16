"""Create a new project from a fixed set of starter files."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def create(destination: Path, *, with_random: bool = False, with_council: bool = False,
           with_review_gate: bool = False) -> None:
    agreement, marker, _ = (ROOT / "AGENTS.md").read_text(encoding="utf-8").partition(
        "\n## Template maintenance\n"
    )
    if not marker:
        raise ValueError("Missing template maintenance boundary in AGENTS.md")

    policy = json.loads((ROOT / "agents/privacy-policy.json").read_text(encoding="utf-8"))
    # A project decides its own public identities. Never inherit maintainer exceptions.
    policy["identity"]["allowedEmailPatterns"] = [
        r"^[A-Za-z0-9._%+-]+@users\.noreply\.github\.com$",
        r"^[A-Za-z0-9._%+-]+@example\.(?:com|org|net)$",
        r"^(?:git|noreply|support)@github\.com$",
        r"^\d+\+dependabot\[bot\]@users\.noreply\.github\.com$",
    ]
    # Match the starter's root-only output directories. Nested names can be source.
    for rule in policy["artifacts"]["patterns"]:
        if rule["pattern"] in ("**/build/**", "**/vendor/**"):
            rule["pattern"] = rule["pattern"].removeprefix("**/")
    files = {
        "AGENTS.md": agreement.rstrip() + "\n",
        "README.md": (ROOT / "templates/project.md.in").read_text(encoding="utf-8"),
        "agents/privacy-policy.json": json.dumps(policy, indent=2) + "\n",
    }
    for name in ("workspace/AGENTS.md", "agents/tools/privacy_preflight.py"):
        files[name] = (ROOT / name).read_text(encoding="utf-8")

    files[".gitignore"] = (ROOT / "templates/ignore.in").read_text(encoding="utf-8")
    # Explicit resource lists keep private files out of generated projects.
    for enabled, skill, source, extras in (
        (with_random, "random", "agents/skills/random", ("agents/skills/random/scripts/random_select.py",)),
        (with_council, "council", "agents/skills/council", ()),
        (with_council, "high-council", "agents/skills/high-council", ()),
        (with_review_gate, "review-gate", "agents/skills/review-gate", ()),
    ):
        if not enabled:
            continue
        resources = (f"{source}/SKILL.md", *extras, f".agents/skills/{skill}/SKILL.md")
        for name in resources:
            files[name] = (ROOT / name).read_text(encoding="utf-8")
        files["AGENTS.md"] += f"\nOptional [{skill} skill]({source}/SKILL.md).\n"
        files["README.md"] = files["README.md"].replace(
            "git add .gitignore", "git add " + " ".join(resources) + "\ngit add .gitignore"
        )

    destination.mkdir()
    (destination / "_roadmap").mkdir()
    for name, content in files.items():
        path = destination / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(content, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new directory under an existing parent")
    parser.add_argument("--with-random", action="store_true", help="include the random skill and Codex adapter")
    parser.add_argument("--with-council", action="store_true", help="include council, high council and their adapters")
    parser.add_argument("--with-review-gate", action="store_true", help="include the pre-merge review gate and adapter")
    args = parser.parse_args()
    try:
        create(args.destination, with_random=args.with_random, with_council=args.with_council,
               with_review_gate=args.with_review_gate)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Created {args.destination}. Follow its README.md before committing.")
