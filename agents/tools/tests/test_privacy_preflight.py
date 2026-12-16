import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


TOOL = Path(__file__).resolve().parents[1] / "privacy_preflight.py"


def run(command, cwd, check=True):
    result = subprocess.run(
        command,
        cwd=cwd,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if check and result.returncode != 0:
        raise AssertionError(result.stdout + result.stderr)
    return result


class PrivacyPreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name)
        run(["git", "init", "-q"], self.repo)
        run(["git", "config", "user.name", "Project Contributor"], self.repo)
        run(
            ["git", "config", "user.email", "contributor@users.noreply.github.com"],
            self.repo,
        )
        (self.repo / "agents").mkdir()
        policy = {
            "version": 1,
            "identity": {
                "allowedAuthorNames": ["Project Contributor"],
                "allowedAuthorNamePatterns": [],
                "allowedEmailPatterns": [
                    r"^[A-Za-z0-9._%+-]+@users\.noreply\.github\.com$"
                ],
                "disallowedPersonalIdentifiers": ["Example " + "Personal Name"],
                "disallowedFixtureNames": ["Careless " + "Demo User"],
            },
            "secrets": {
                "allowedPlaceholderSecrets": [
                    {
                        "pathPatterns": ["**/.env.example"],
                        "valuePatterns": [r"^replace-me(?:-[a-z-]+)?$"],
                    }
                ],
                "allowedCredentialFilePatterns": ["**/.env.example"],
            },
            "paths": {
                "sensitivePatterns": [
                    {
                        "id": "windows-user-home",
                        "pattern": r"(?i)\b[A-Z]:\\Users\\(?!<name>\\|username\\|user\\|example\\)[^\\\s]+\\",
                    },
                    {
                        "id": "posix-user-home",
                        "pattern": r"/(?:Users|home)/(?!<name>/|username/|user/|example/)[^/\s]+/",
                    },
                ]
            },
            "artifacts": {
                "patterns": [
                    {"id": "playwright-cli", "pattern": "**/.playwright-cli/**"},
                    {"id": "video", "pattern": "**/*.webm"},
                ]
            },
            "localPolicyFiles": [],
            "scan": {
                "maxTextBytes": 1048576,
                "ruleDefinitionPaths": ["agents/privacy-policy.json"],
            },
        }
        (self.repo / "agents" / "privacy-policy.json").write_text(
            json.dumps(policy), encoding="utf-8"
        )

    def tearDown(self):
        self.temp.cleanup()

    def preflight(self, *args):
        return run(
            [
                sys.executable,
                str(TOOL),
                *args,
                "--policy",
                "agents/privacy-policy.json",
            ],
            self.repo,
            check=False,
        )

    def commit_all(self, message="test commit"):
        run(["git", "add", "-A"], self.repo)
        run(["git", "commit", "-q", "-m", message], self.repo)

    def test_common_credentials_and_email_punctuation(self):
        value = "synthetic" + "123456789"
        lines = [key + "=" + value for key in (
            "SECRET_KEY_BASE", "DB_PASSWORD_PROD", "API_KEY_2", "PASSPHRASE", "DB_PWD", "AccountKey",
            "PRIVATE_KEY", "DB_PASS", "JWT_SIGNING_KEY", "ENCRYPTION_KEY", "SECRET_KEY", "dbPassword", "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "DB_PASSWORD", "AWS_SECRET_ACCESS_KEY"
        )]
        lines.extend(json.dumps({key: value}) for key in ("password", "api_key"))
        lines.extend(prefix + value * 3 for prefix in ("github_pat_", "sk-proj-", "sk-ant-", "sk-svcacct-"))
        lines.extend("-----BEGIN " + kind + "-----" for kind in ("ENCRYPTED PRIVATE KEY", "PGP PRIVATE KEY BLOCK"))
        lines.extend(prefix + value * 3 for prefix in ("npm_", "Authorization: Bearer "))
        lines.append("redis://:" + value + "@host")
        lines.append("password=" + "abc(d8f7example")
        lines.append("Email: reader@" + "unapproved.invalid.")
        (self.repo / "sample.txt").write_text("\n".join(lines), encoding="utf-8")
        run(["git", "add", "sample.txt"], self.repo)
        result = self.preflight("staged")
        self.assertEqual(1, result.returncode)
        self.assertNotIn(value, result.stdout + result.stderr)
        for number in range(1, len(lines) + 1):
            with self.subTest(number=number):
                self.assertIn(f"sample.txt:{number}:", result.stdout)

    def test_skipped_content_warns_without_blocking(self):
        (self.repo / "binary.dat").write_bytes(b"a\x00b")
        (self.repo / "large.txt").write_bytes(b"x" * 1048577)
        run(["git", "add", "binary.dat", "large.txt"], self.repo)
        result = self.preflight("staged")
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("WARNING [content_skipped/nul-byte] binary.dat", result.stdout)
        self.assertIn("WARNING [content_skipped/oversized] large.txt", result.stdout)

    def test_code_references_are_not_literal_credentials(self):
        (self.repo / "app.ts").write_text("\n".join((
            "const token " + "= process.env.API_TOKEN",
            "password" + ": string, token" + ": AuthToken",
            "const secret " + "= getSecret()",
            "token" + ": this.config.token",
        )), encoding="utf-8")
        (self.repo / "config.py").write_text("\n".join((
            "token " + '= os.environ["API_TOKEN"]',
            "password " + '= os.getenv("API_TOKEN")',
            "token " + '= os.environ.get("API_TOKEN")',
            "password" + ": Optional[str]",
        )), encoding="utf-8")
        (self.repo / "app.js").write_text(
            "token " + "= import.meta.env.VITE_X;\n" + "token " + "= req.body.token;",
            encoding="utf-8",
        )
        (self.repo / "deploy.yaml").write_text("\n".join((
            "POSTGRES_PASSWORD" + ': "${POSTGRES_PASSWORD}"',
            "token" + ': "${{ secrets.GITHUB_TOKEN }}"',
            "TOKEN" + '="$GITHUB_TOKEN"',
            "logo" + "@2x.png", "git" + "@gitlab.com:org/repo.git",
        )), encoding="utf-8")
        (self.repo / "app.css").write_text(".sk-loading-indicator-component-x {}", encoding="utf-8")
        result = self.preflight("working")
        self.assertEqual(0, result.returncode, result.stdout)

    def test_auth_expressions_and_literal_controls(self):
        examples = {
            "py": ["password", "hash_password(raw)", "secrets.token_urlsafe(32)", 'request.headers.get("Authorization")'],
            "ts": ["jwt.sign(payload, key)", "process.env.API_KEY!", "z.string().min(12)"],
            "go": ['os.Getenv("API_TOKEN")'], "rs": ['env::var("API_TOKEN")?'],
            "rb": ['ENV.fetch("API_TOKEN")'], "vue": ["process.env.API_TOKEN"],
            "svelte": ["import.meta.env.API_TOKEN"], "tf": ["var.db_password"],
            "yaml": ["${POSTGRES_PASSWORD}"],
        }
        for suffix, values in examples.items():
            op = {"go": ":=", "rb": "=>", "yaml": ":"}.get(suffix, "=")
            lines = [f"password {op} {v}" for v in values]
            lines.append(f'password {op} "syntheticFixture123"')
            (self.repo / f"auth.{suffix}").write_text("\n".join(lines), encoding="utf-8")
        result = self.preflight("working")
        self.assertEqual(1, result.returncode, result.stderr)
        self.assertEqual(len(examples), result.stdout.count("BLOCK"), result.stdout)
        for suffix, values in examples.items():
            self.assertIn(f"auth.{suffix}:{len(values)+1}:", result.stdout)

    def test_working_scans_link_text_without_reading_target(self):
        with tempfile.TemporaryDirectory() as outside:
            target = Path(outside) / "external.txt"
            target.write_text("DB_PASS=" + "syntheticFixture123")
            try:
                (self.repo / "link.txt").symlink_to(target)
            except OSError as error:
                self.skipTest(str(error))
            result = self.preflight("working")
            self.assertNotIn("credential-assignment", result.stdout)
            self.assertIn(result.returncode, (0, 1), result.stderr)

    def test_pre_push_uses_outgoing_branches(self):
        tool = self.repo / "agents/tools/privacy_preflight.py"
        tool.parent.mkdir()
        shutil.copyfile(TOOL, tool)
        self.commit_all()
        run(["git", "branch", "-M", "main"], self.repo)
        run(["git", "switch", "-c", "other"], self.repo)
        (self.repo / "config.txt").write_text("PRIVATE_KEY=" + "syntheticFixture123")
        self.commit_all()
        run(["git", "switch", "main"], self.repo)
        self.assertEqual(0, self.preflight("install-hooks").returncode)
        with tempfile.TemporaryDirectory() as remote:
            run(["git", "init", "--bare", remote], self.repo)
            run(["git", "push", remote, "main"], self.repo)
            run(["git", "tag", "-a", "release", "-m", "public"], self.repo)
            run(["git", "push", remote, "release"], self.repo)
            run(["git", "push", remote, ":refs/tags/release"], self.repo)
            run(["git", "tag", "-a", "unsafe", "-m", "DB_PASS=" + "syntheticFixture123"], self.repo)
            for refs in (["unsafe"], ["other"], ["main:clean", "other:main"]):
                result = run(["git", "push", remote, *refs], self.repo, check=False)
                self.assertNotEqual(0, result.returncode)
                self.assertIn("credential-assignment", result.stdout + result.stderr)

    def test_staged_literal_credentials_in_calls(self):
        value = "synthetic" + "123456789"
        examples = {
            "config.py": [
                "password " + f'= os.getenv("DB_PASSWORD", "{value}")',
                "password " + f'= os.environ.get("DB_PASSWORD", "{value}")',
                "password " + f'= SecretStr("{value}")',
            ],
            "auth.ts": ["const token " + f'= getToken("{value}");'],
        }
        for name, lines in examples.items():
            (self.repo / name).write_text("\n".join(lines), encoding="utf-8")
        run(["git", "add", *examples], self.repo)
        result = self.preflight("staged")
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertNotIn(value, result.stdout + result.stderr)
        for name, lines in examples.items():
            for number in range(1, len(lines) + 1):
                self.assertIn(f"{name}:{number}:", result.stdout)

    def test_typed_literal_assignments(self):
        for name, declaration in (("api.py", "password: str"), ("api.ts", "const dbPassword: string")):
            (self.repo / name).write_text(declaration + ' = "synthetic123456"', encoding="utf-8")
        result = self.preflight("working")
        self.assertEqual(1, result.returncode)
        for name in ("api.py", "api.ts"):
            self.assertIn(name + ":1", result.stdout)

    def test_push_checks_merge_resolution(self):
        self.commit_all("base")
        base = run(["git", "rev-parse", "HEAD"], self.repo).stdout.strip()
        run(["git", "checkout", "-b", "side"], self.repo)
        (self.repo / "side.txt").write_text("safe", encoding="utf-8")
        self.commit_all("side")
        run(["git", "checkout", "-b", "other", base], self.repo)
        run(["git", "merge", "--no-ff", "--no-commit", "side"], self.repo)
        (self.repo / "resolution.txt").write_text("password=" + "synthetic1234", encoding="utf-8")
        self.commit_all("merge")
        result = self.preflight("push", "--upstream", base)
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn("resolution.txt:1", result.stdout)

    def test_push_skips_unchanged_upstream_merge_content(self):
        self.commit_all("base")
        base = run(["git", "rev-parse", "HEAD"], self.repo).stdout.strip()
        run(["git", "checkout", "-b", "published"], self.repo)
        (self.repo / "old.txt").write_text("old@" + "unapproved.invalid", encoding="utf-8")
        self.commit_all("published")
        run(["git", "checkout", "-b", "feature", base], self.repo)
        (self.repo / "new.txt").write_text("safe", encoding="utf-8")
        self.commit_all("feature")
        run(["git", "merge", "--no-ff", "-m", "merge", "published"], self.repo)
        result = self.preflight("push", "--upstream", "published")
        self.assertEqual(0, result.returncode, result.stdout)

    def test_first_publication_with_other_remote(self):
        (self.repo / "old.txt").write_text("old@" + "unapproved.invalid", encoding="utf-8")
        self.commit_all("private upstream")
        run(["git", "update-ref", "refs/remotes/private/main", "HEAD"], self.repo)
        run(["git", "remote", "add", "public", "../new.git"], self.repo)
        result = self.preflight("push")
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn("old.txt", result.stdout)
        run(["git", "remote", "add", "private", "../private.git"], self.repo)
        run(["git", "branch", "--set-upstream-to=private/main"], self.repo)
        self.assertEqual(0, self.preflight("push").returncode)
        self.assertEqual(1, self.preflight("push", "--all-head").returncode)

    def test_staged_secret_is_blocked_and_never_printed(self):
        leaked_value = "ghp_1234567890" + "abcdefghijklmnopqrstuvwxyzAB"
        (self.repo / "unsafe.txt").write_text("token=" + leaked_value + "\n", encoding="utf-8")
        run(["git", "add", "unsafe.txt"], self.repo)

        result = self.preflight(
            "staged", "--report", "_tool_results/privacy/staged.json"
        )

        self.assertEqual(1, result.returncode)
        self.assertIn("secret", result.stdout.lower())
        self.assertIn("unsafe.txt:1", result.stdout)
        self.assertNotIn(leaked_value, result.stdout + result.stderr)
        report = (self.repo / "_tool_results" / "privacy" / "staged.json").read_text(
            encoding="utf-8"
        )
        self.assertIn('"category": "secret"', report)
        self.assertNotIn(leaked_value, report)

    def test_env_example_placeholder_is_allowed(self):
        (self.repo / ".env.example").write_text(
            "API_" + "KEY=replace-me-project-key\n", encoding="utf-8"
        )
        run(["git", "add", "-f", ".env.example"], self.repo)

        result = self.preflight("staged")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_machine_paths_and_configured_identities_are_classified(self):
        (self.repo / "notes.txt").write_text(
            "C:\\" + "Users\\actual-user\\App" + "Data\\Roaming\n"
            "/" + "Users/actual-user/Library/" + "Application Support\n"
            "Example " + "Personal Name\n"
            "Careless " + "Demo User\n",
            encoding="utf-8",
        )
        run(["git", "add", "notes.txt"], self.repo)

        result = self.preflight("staged")

        self.assertEqual(1, result.returncode)
        self.assertIn("machine_path", result.stdout)
        self.assertIn("personal_identifier", result.stdout)
        self.assertIn("fixture_identity", result.stdout)

    def test_disallowed_fixture_name_is_blocked_in_git_identity(self):
        run(["git", "config", "user.name", "Careless " + "Demo User"], self.repo)
        (self.repo / "safe.txt").write_text("safe\n", encoding="utf-8")
        run(["git", "add", "safe.txt"], self.repo)

        result = self.preflight("staged")

        self.assertEqual(1, result.returncode)
        self.assertIn("fixture_identity", result.stdout)
        self.assertIn("<git-metadata>", result.stdout)

    def test_nested_playwright_capture_is_blocked_when_tracked(self):
        capture = self.repo / "workspace" / "tmp" / ".playwright-cli" / "shot.webm"
        capture.parent.mkdir(parents=True)
        capture.write_bytes(b"not-a-real-video")
        run(["git", "add", "-f", str(capture.relative_to(self.repo))], self.repo)

        result = self.preflight("staged")

        self.assertEqual(1, result.returncode)
        self.assertIn("generated_artifact", result.stdout)
        self.assertIn("playwright-cli", result.stdout)

    def test_tracked_file_that_is_now_ignored_is_blocked(self):
        (self.repo / "capture.log").write_text("safe log\n", encoding="utf-8")
        self.commit_all("track log")
        (self.repo / ".gitignore").write_text("*.log\n", encoding="utf-8")
        run(["git", "add", ".gitignore"], self.repo)

        result = self.preflight("staged")

        self.assertEqual(1, result.returncode)
        self.assertIn("tracked_ignored", result.stdout)
        self.assertIn("capture.log", result.stdout)

    def test_non_branch_codex_ref_history_is_audited(self):
        self.commit_all("safe root")
        leaked_value = "AKIA12345678" + "90ABCDEF"
        (self.repo / "old.txt").write_text(leaked_value + "\n", encoding="utf-8")
        self.commit_all("unsafe auxiliary history")
        unsafe_commit = run(["git", "rev-parse", "HEAD"], self.repo).stdout.strip()
        run(["git", "update-ref", "refs/codex/archive", unsafe_commit], self.repo)
        run(["git", "reset", "-q", "--hard", "HEAD~1"], self.repo)

        result = self.preflight("local-refs")

        self.assertEqual(1, result.returncode)
        self.assertIn("refs/codex/archive", result.stdout)
        self.assertIn("old.txt:1", result.stdout)
        self.assertNotIn(leaked_value, result.stdout + result.stderr)

    def test_push_audits_only_commits_ahead_of_upstream(self):
        self.commit_all("safe upstream")
        upstream = run(["git", "rev-parse", "HEAD"], self.repo).stdout.strip()
        run(["git", "update-ref", "refs/remotes/origin/main", upstream], self.repo)
        leaked_value = "glpat-" + "1234567890abcdefghijklmnop"
        (self.repo / "pushed.txt").write_text(leaked_value + "\n", encoding="utf-8")
        self.commit_all("unsafe push")

        result = self.preflight("push", "--upstream", "refs/remotes/origin/main")

        self.assertEqual(1, result.returncode)
        self.assertIn("HEAD vs refs/remotes/origin/main", result.stdout)
        self.assertIn("pushed.txt:1", result.stdout)
        self.assertNotIn(leaked_value, result.stdout + result.stderr)

    def test_fetched_remote_history_is_audited_on_request(self):
        self.commit_all("safe root")
        leaked_value = "AIza" + "123456789abcdefghijklmnopqrstuvwxyz"
        (self.repo / "remote.txt").write_text(leaked_value + "\n", encoding="utf-8")
        self.commit_all("unsafe remote")
        unsafe_commit = run(["git", "rev-parse", "HEAD"], self.repo).stdout.strip()
        run(["git", "update-ref", "refs/remotes/origin/leaked", unsafe_commit], self.repo)
        run(["git", "reset", "-q", "--hard", "HEAD~1"], self.repo)

        result = self.preflight("remote-history")

        self.assertEqual(1, result.returncode)
        self.assertIn("refs/remotes/origin/leaked", result.stdout)
        self.assertIn("remote.txt:1", result.stdout)
        self.assertNotIn(leaked_value, result.stdout + result.stderr)

    def test_commit_subject_and_body_are_scanned_in_every_history_mode(self):
        self.commit_all("safe upstream")
        upstream = run(["git", "rev-parse", "HEAD"], self.repo).stdout.strip()
        run(["git", "update-ref", "refs/remotes/origin/main", upstream], self.repo)
        leaked_value = "ghp_" + "1234567890abcdefghijklmnopqrstuvwxyzAB"
        private_email = "synthetic" + "@example.test"
        private_path = "C:\\" + "Users\\actual-user\\project"
        private_name = "Example " + "Personal Name"
        message = "diagnostic " + leaked_value + "\n\n" + "\n".join(
            [private_email, private_path, private_name]
        )
        run(["git", "commit", "-q", "--allow-empty", "-m", message], self.repo)
        unsafe_commit = run(["git", "rev-parse", "HEAD"], self.repo).stdout.strip()
        run(["git", "update-ref", "refs/remotes/origin/probe", unsafe_commit], self.repo)
        run(["git", "update-ref", "refs/codex/probe", unsafe_commit], self.repo)

        cases = [
            ("push", "--upstream", "refs/remotes/origin/main"),
            ("remote-history",),
            ("local-refs",),
        ]
        for args in cases:
            with self.subTest(mode=args[0]):
                report_path = "_tool_results/privacy/" + args[0] + ".json"
                result = self.preflight(*args, "--report", report_path)
                self.assertEqual(1, result.returncode, result.stdout + result.stderr)
                self.assertIn("<commit-message>:1", result.stdout)
                self.assertIn("<commit-message>:3", result.stdout)
                self.assertIn("<commit-message>:4", result.stdout)
                self.assertIn("<commit-message>:5", result.stdout)
                self.assertIn(unsafe_commit[:12], result.stdout)
                self.assertIn("secret", result.stdout)
                self.assertIn("personal_email", result.stdout)
                self.assertIn("machine_path", result.stdout)
                self.assertIn("personal_identifier", result.stdout)
                report = (self.repo / report_path).read_text(encoding="utf-8")
                findings = json.loads(report)["findings"]
                self.assertTrue(any(
                    item["path"] == "<commit-message>"
                    and item["commit"] == unsafe_commit
                    for item in findings
                ))
                for private_value in [leaked_value, private_email, private_path, private_name]:
                    self.assertNotIn(private_value, result.stdout + result.stderr + report)

    def test_public_email_in_commit_message_is_allowed(self):
        self.commit_all("Document contributor@users.noreply.github.com\n\nPublic contact.")
        result = self.preflight("push")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_push_excludes_commit_message_before_upstream(self):
        leaked_value = "glpat-" + "1234567890abcdefghijklmnop"
        self.commit_all("synthetic prior message " + leaked_value)
        upstream = run(["git", "rev-parse", "HEAD"], self.repo).stdout.strip()
        run(["git", "update-ref", "refs/remotes/origin/main", upstream], self.repo)
        run(["git", "commit", "-q", "--allow-empty", "-m", "safe followup"], self.repo)
        result = self.preflight("push", "--upstream", "refs/remotes/origin/main")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_hook_installation_is_explicit_and_preserves_unrelated_hooks(self):
        result = self.preflight("install-hooks")
        hooks = Path(run(["git", "rev-parse", "--git-path", "hooks"], self.repo).stdout.strip())
        if not hooks.is_absolute():
            hooks = self.repo / hooks

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("managed-by-agentic-privacy-preflight", (hooks / "pre-commit").read_text(encoding="utf-8"))
        self.assertIn("staged", (hooks / "pre-commit").read_text(encoding="utf-8"))
        self.assertIn("push", (hooks / "pre-push").read_text(encoding="utf-8"))

        (hooks / "pre-commit").write_text("#!/bin/sh\necho existing\n", encoding="utf-8")
        refused = self.preflight("install-hooks")
        self.assertEqual(2, refused.returncode)
        self.assertIn("refusing to replace", refused.stderr)
        self.assertIn("echo existing", (hooks / "pre-commit").read_text(encoding="utf-8"))

    def test_report_and_fragment_cannot_escape_checkout(self):
        with tempfile.TemporaryDirectory() as folder:
            outside = Path(folder)
            policy = self.repo / "agents/privacy-policy.json"
            data = json.loads(policy.read_text())
            data["localPolicyFiles"] = [str(outside / "extra.json")]
            policy.write_text(json.dumps(data))
            self.assertIn("fragment must stay", self.preflight("working").stderr)
            data["localPolicyFiles"] = []
            policy.write_text(json.dumps(data))
            try:
                (self.repo / "_code_review").symlink_to(outside, target_is_directory=True)
            except OSError as error:
                self.skipTest(str(error))
            result = self.preflight("working", "--report", "_code_review/report.json")
            self.assertEqual(2, result.returncode)
            self.assertFalse((outside / "report.json").exists())

    def test_manual_push_rejects_shallow_history_and_redacts_errors(self):
        self.commit_all()
        marker = "private-missing-ref"
        result = self.preflight("push", "--upstream", marker)
        self.assertEqual(2, result.returncode)
        self.assertNotIn(marker, result.stderr)
        with tempfile.TemporaryDirectory() as folder:
            run(["git", "clone", "--depth=1", self.repo.as_uri(), folder], self.repo)
            run(["git", "branch", "--unset-upstream"], folder)
            result = run([sys.executable, str(TOOL), "push"], folder, check=False)
            self.assertEqual(2, result.returncode)
            self.assertIn("full history", result.stderr)

    def test_exact_asset_exception_keeps_content_checks(self):
        policy = self.repo / "agents/privacy-policy.json"
        data = json.loads(policy.read_text())
        data["artifacts"]["allowedPaths"] = ["intro.webm"]
        policy.write_text(json.dumps(data))
        asset = self.repo / "intro.webm"
        asset.write_text("public")
        self.assertEqual(0, self.preflight("working").returncode)
        asset.write_text("DB_PWD=" + "syntheticFixture123")
        (self.repo / "private.webm").write_text("private")
        result = self.preflight("working")
        self.assertIn("credential-assignment", result.stdout)
        self.assertIn("generated_artifact/video", result.stdout)

    def test_report_must_stay_in_private_review_or_tool_folder(self):
        result = self.preflight("working", "--report", "public-report.json")

        self.assertEqual(2, result.returncode)
        self.assertFalse((self.repo / "public-report.json").exists())


if __name__ == "__main__":
    unittest.main()
