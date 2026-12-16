import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]
SCRIPT = Path("agents/skills/random/scripts/random_select.py")


class RandomSkillTests(unittest.TestCase):
    def invoke(self, *args, data=None, cwd=ROOT, invalid=False):
        result = subprocess.run(
            [sys.executable, SCRIPT, *args], cwd=cwd, capture_output=True,
            input=json.dumps(data) if data is not None else "", text=True,
        )
        if invalid:
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertEqual(result.stdout, "")
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_endpoints_and_dice(self):
        result = self.invoke("--range", "-2", "1", "--shuffle")
        self.assertEqual(sorted(result["values"]), [-2, -1, 0, 1])
        self.assertEqual(result["rng"], "SystemRandom")
        self.assertIsNone(result["seed"])
        result = self.invoke("--range", "1", "7", "--exclusive", "--count", "6")
        self.assertEqual(sorted(result["values"]), list(range(1, 7)))
        dice = self.invoke("--range", "1", "6", "--replace", "--count", "7")
        self.assertEqual(len(dice["values"]), 7)
        self.assertTrue(all(1 <= roll <= 6 for roll in dice["values"]))

    def test_weighted_replay(self):
        args = ("--items", "a", "b", "c", "--weights", "1", "0", "5", "--count", "2")
        first = self.invoke(*args, "--seed", "auto")
        self.assertEqual(sorted(first["indices"]), [0, 2])
        self.assertEqual(first, self.invoke(*args, "--seed", str(first["seed"])))
        only = self.invoke("--items", "a", "b", "--weights", "0", "1", "--replace", "--count", "3")
        self.assertEqual(only["values"], ["b"] * 3)

    def test_structured_options_preserve_indices(self):
        values = [{"id": 1}, "--seed", "same", "same", None]
        result = self.invoke("--stdin", "--shuffle", data=values)
        self.assertEqual(sorted(result["indices"]), list(range(len(values))))
        self.assertEqual(result["values"], [values[i] for i in result["indices"]])

    def test_invalid_draws(self):
        for args in (
            "--range 4 3", "--range 1 1 --exclusive", "--items a --count 2",
            "--items a --count 0", "--items a --shuffle --replace",
            "--items a b --weights 1", "--items a --weights -1",
            "--items a b --weights 0 1 --count 2", "--items a --weights 0 --replace",
            "--stdin", "--items a --seed invalid",
        ):
            with self.subTest(args=args):
                self.invoke(*args.split(), data=[], invalid=True)

    def test_opt_in_starter_is_self_contained(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp) / "random starter"
            subprocess.run(
                [sys.executable, ROOT / "agents/tools/start.py", "--with-random", project],
                check=True, capture_output=True,
            )
            adapter = project / ".agents/skills/random/SKILL.md"
            self.assertTrue(adapter.is_file())
            self.assertTrue((adapter.parent / "../../../agents/skills/random/SKILL.md").is_file())
            result = self.invoke("--items", "one", "two", "--count", "2", cwd=project)
            self.assertEqual(sorted(result["values"]), ["one", "two"])
