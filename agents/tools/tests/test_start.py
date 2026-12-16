import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


START = Path(__file__).resolve().parents[1] / "start.py"


class StarterTests(unittest.TestCase):
    def test_review_skills_and_first_commit(self):
        import shlex

        source = START.parents[2]
        for flags in (["--with-council"], ["--with-review-gate"],
                      ["--with-council", "--with-review-gate", "--with-random"]):
            with self.subTest(flags=flags), tempfile.TemporaryDirectory() as temp:
                root = Path(temp) / "project"
                subprocess.run([sys.executable, START, *flags, root], check=True, capture_output=True)
                self.assertFalse((root / ".claude").exists())
                for name in ("council", "high-council", "review-gate", "random"):
                    path = f"agents/skills/{name}/SKILL.md"
                    adapter = root / f".agents/skills/{name}/SKILL.md"
                    if f"--with-{name.removeprefix('high-')}" not in flags:
                        self.assertFalse((root / path).exists() or adapter.exists())
                        continue
                    full = (root / path).read_text(encoding="utf-8")
                    self.assertEqual(full, (source / path).read_text(encoding="utf-8"))
                    header, body = adapter.read_text(encoding="utf-8").split("\n---\n", 1)
                    self.assertEqual(header, full.split("\n---\n", 1)[0])
                    target, = re.findall(r"\]\(([^)]+)\)", body)
                    self.assertEqual((adapter.parent / target).resolve(), (root / path).resolve())
                env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
                env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
                subprocess.run(["git", "init", "-q"], cwd=root, env=env, check=True)
                for line in (root / "README.md").read_text(encoding="utf-8").splitlines():
                    if line.startswith("git add "):
                        subprocess.run(shlex.split(line), cwd=root, env=env, check=True)
                tracked = subprocess.check_output(["git", "ls-files"], cwd=root, env=env, text=True)
                expected = {p.relative_to(root).as_posix() for p in root.rglob("*")
                            if p.is_file() and ".git" not in p.parts}
                self.assertEqual(set(tracked.splitlines()), expected)
                for private in (".claude/settings.json", ".claude/skills/council/SKILL.md",
                                ".claude/skills/local/SKILL.md"):
                    subprocess.run(["git", "check-ignore", "-q", private], cwd=root, env=env, check=True)

    def test_new_project(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "new project"

            env = {k: v for k, v in os.environ.items()
                   if not k.startswith(("GIT_", "PRIVACY_PREFLIGHT_"))}
            env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

            def run(*args, success=True, cwd=temp):
                result = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
                return result.stdout

            run(sys.executable, START, root)
            self.assertEqual({
                path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()
            }, {
                ".gitignore", "AGENTS.md", "README.md", "workspace/AGENTS.md",
                "agents/privacy-policy.json", "agents/tools/privacy_preflight.py",
            })
            for path in root.rglob("*.md"):
                for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                    name, _, anchor = link.partition("#")
                    target = path.parent / name
                    self.assertTrue(target.is_file(), link)
                    if anchor:
                        headings = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.M)
                        self.assertIn(anchor, [h.lower().replace(" ", "-") for h in headings])
            policy = json.loads((root / "agents/privacy-policy.json").read_text(encoding="utf-8"))
            self.assertFalse(any("gmail" in p for p in policy["identity"]["allowedEmailPatterns"]))

            def git(*args):
                return run("git", "-C", root, *args)

            git("init", "-b", "main")
            git("config", "user.name", "Project Contributor")
            git("config", "user.email", "project@example.org")
            tool = [sys.executable, "agents/tools/privacy_preflight.py"]

            def scan(mode, success=True):
                return run(*tool, mode, cwd=root, success=success)

            plan = root / "_roadmap" / "plan.md"
            plan.write_text("Private plans", encoding="utf-8")
            git("check-ignore", "_roadmap/plan.md")
            scan("working")
            for path in ("_private/note", ".env", "_logs/run", "screenshots/test.png"):
                git("check-ignore", path)
            for path in ("workspace/bin/cli", "workspace/models/item.py", "workspace/build/generate.py", "workspace/vendor/README.md"):
                run("git", "-C", root, "check-ignore", path, success=False)
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_text("# source", encoding="utf-8")
            scan("working")
            for path in ("workspace/obj/a.dll", "workspace/.godot/temp", "DerivedData/result"):
                git("check-ignore", path)
            git("add", ".")
            scan("staged")
            git("-c", "commit.gpgSign=false", "commit", "-m", "Start project")
            scan("push")
            git("-c", "user.email=noreply@" + "github.com", "commit", "--allow-empty",
                "--author=dependabot[bot] <123+dependabot[bot]@" + "users.noreply.github.com>",
                "-m", "Merge dependency update", "-m", "Signed-off-by: Support <support@" + "github.com>")
            scan("push")
            run(*tool, "push", "--all-head", cwd=root)
            self.assertEqual("", git("ls-files", "_roadmap"))
            git("add", "-f", "_roadmap/plan.md")
            self.assertIn("private-roadmap", scan("staged", success=False))
            git("restore", "--staged", "_roadmap/plan.md")
            git("config", "user.email", "project@" + "unapproved.invalid")
            self.assertIn("git_identity", scan("working", success=False))
            readme = root / "README.md"
            readme.write_text("User content", encoding="utf-8")
            run(sys.executable, START, root, success=False)
            self.assertEqual(readme.read_text(encoding="utf-8"), "User content")
