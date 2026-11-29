from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "scripts" / "check_links.py"
SIBLINGS = ("atc", "runner", "web", "landing", "skills", "control")
CANONICAL = "https://github.com/autop-dev/autop"
FEEDBACK = f"{CANONICAL}/issues/new/choose"
APACHE_LICENSE = (ROOT / "LICENSE").read_bytes()


class LinkCheckTests(unittest.TestCase):
    def make_repository(self, root: Path) -> None:
        root.mkdir(parents=True)
        (root / "LICENSE").write_bytes(APACHE_LICENSE)
        (root / "NOTICE").write_text("Autop\nCopyright 2026 The Autop Authors\n", encoding="utf-8")
        (root / "SECURITY.md").write_text("# Security policy\n", encoding="utf-8")
        (root / "CONTRIBUTING.md").write_text("# Contributing\n", encoding="utf-8")
        (root / "README.md").write_text(
            f"# Repository\n\n[Autop]({CANONICAL})\n\n[Feedback]({FEEDBACK})\n\n[Same file]()\n",
            encoding="utf-8",
        )

    def make_tree(self, parent: Path) -> tuple[Path, dict[str, Path]]:
        canonical = parent / "autop"
        self.make_repository(canonical)
        siblings = {name: parent / name for name in SIBLINGS}
        for path in siblings.values():
            self.make_repository(path)
        return canonical, siblings

    def run_check(self, canonical: Path, siblings: dict[str, Path]) -> subprocess.CompletedProcess[str]:
        command = [sys.executable, str(CHECK), "--root", str(canonical)]
        for name, path in siblings.items():
            command.extend(("--sibling", f"{name}={path}"))
        return subprocess.run(command, check=False, capture_output=True, text=True)

    def test_relative_org_and_host_rules(self):
        with tempfile.TemporaryDirectory() as temporary:
            canonical, siblings = self.make_tree(Path(temporary))
            bad_links = (
                "[broken](missing.md)\n"
                "[unknown](https://github.com/autop-dev/not-public)\n"
                "[host](https://example.invalid/docs)\n"
            )
            with (canonical / "README.md").open("a", encoding="utf-8") as readme:
                readme.write(bad_links)

            result = self.run_check(canonical, siblings)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("autop/README.md: broken relative link: missing.md", result.stdout)
            self.assertIn("unknown autop-dev repository in link: https://github.com/autop-dev/not-public", result.stdout)
            self.assertIn("unlisted host in link: https://example.invalid/docs", result.stdout)

    def test_nested_sibling_documents_obey_relative_org_and_host_rules(self):
        with tempfile.TemporaryDirectory() as temporary:
            canonical, siblings = self.make_tree(Path(temporary))
            docs = siblings["runner"] / "docs"
            docs.mkdir()
            (docs / "nested.md").write_text(
                "[broken](missing.md)\n"
                "[unknown](https://github.com/autop-dev/not-public)\n"
                "[host](https://example.invalid/docs)\n",
                encoding="utf-8",
            )

            result = self.run_check(canonical, siblings)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("runner/docs/nested.md: broken relative link: missing.md", result.stdout)
            self.assertIn("unknown autop-dev repository in link: https://github.com/autop-dev/not-public", result.stdout)
            self.assertIn("unlisted host in link: https://example.invalid/docs", result.stdout)

    def test_non_http_absolute_url_host_is_validated(self):
        with tempfile.TemporaryDirectory() as temporary:
            canonical, siblings = self.make_tree(Path(temporary))
            with (siblings["web"] / "README.md").open("a", encoding="utf-8") as readme:
                readme.write("[download](ftp://example.invalid/file)\n")

            result = self.run_check(canonical, siblings)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unlisted host in link: ftp://example.invalid/file", result.stdout)

    def test_malformed_urls_report_links_and_continue_checking(self):
        with tempfile.TemporaryDirectory() as temporary:
            canonical, siblings = self.make_tree(Path(temporary))
            for root in (canonical, siblings["runner"]):
                with (root / "README.md").open("a", encoding="utf-8") as readme:
                    readme.write(
                        "[before](before.md)\n"
                        "[malformed](https://[broken)\n"
                        "[also malformed](https://[invalid]/docs)\n"
                        "[after](after.md)\n"
                    )

            result = self.run_check(canonical, siblings)

            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stderr, "")
            for repository in ("autop", *SIBLINGS):
                self.assertIn(f"{repository}: LICENSE=Apache-2.0", result.stdout)
            for repository in ("autop", "runner"):
                for target in ("https://[broken", "https://[invalid]/docs"):
                    self.assertIn(f"{repository}/README.md: malformed link: {target}", result.stdout)
                for target in ("before.md", "after.md"):
                    self.assertIn(f"{repository}/README.md: broken relative link: {target}", result.stdout)

    def test_sibling_report_covers_licence_policy_links_and_forbidden_strings(self):
        with tempfile.TemporaryDirectory() as temporary:
            canonical, siblings = self.make_tree(Path(temporary))
            passing = self.run_check(canonical, siblings)
            self.assertEqual(passing.returncode, 0, passing.stdout + passing.stderr)
            for repository in ("autop", *SIBLINGS):
                self.assertIn(f"{repository}: LICENSE=Apache-2.0", passing.stdout)
                self.assertIn("NOTICE=present", passing.stdout)
                self.assertIn("SECURITY.md=present", passing.stdout)
                self.assertIn("CONTRIBUTING.md=present", passing.stdout)
                self.assertIn("README canonical=ok", passing.stdout)
                self.assertIn("README feedback=ok", passing.stdout)
                self.assertIn("forbidden strings=clear", passing.stdout)

            (siblings["atc"] / "LICENSE").write_text("not a licence\n", encoding="utf-8")
            (siblings["atc"] / "NOTICE").unlink()
            (siblings["runner"] / "SECURITY.md").unlink()
            (siblings["web"] / "CONTRIBUTING.md").unlink()
            (siblings["landing"] / "README.md").write_text("# Landing\n", encoding="utf-8")
            (siblings["skills"] / "notes.txt").write_text("pro" + "prietary\n", encoding="utf-8")

            result = self.run_check(canonical, siblings)

            self.assertNotEqual(result.returncode, 0)
            for expected in (
                "atc/LICENSE: expected Apache-2.0 licence",
                "atc/NOTICE: required file is missing",
                "runner/SECURITY.md: required file is missing",
                "web/CONTRIBUTING.md: required file is missing",
                "landing/README.md: missing canonical repository link",
                "landing/README.md: missing feedback home link",
                "skills/notes.txt:1: forbidden wording is forbidden",
            ):
                self.assertIn(expected, result.stdout)

    def test_truncated_and_altered_licences_fail(self):
        with tempfile.TemporaryDirectory() as temporary:
            canonical, siblings = self.make_tree(Path(temporary))
            (siblings["atc"] / "LICENSE").write_bytes(APACHE_LICENSE[:-1])
            (siblings["runner"] / "LICENSE").write_bytes(
                APACHE_LICENSE.replace(b"limitations", b"limitationx", 1)
            )

            result = self.run_check(canonical, siblings)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("atc/LICENSE: expected Apache-2.0 licence", result.stdout)
            self.assertIn("runner/LICENSE: expected Apache-2.0 licence", result.stdout)

    def test_feedback_url_does_not_satisfy_canonical_link(self):
        with tempfile.TemporaryDirectory() as temporary:
            canonical, siblings = self.make_tree(Path(temporary))
            (siblings["landing"] / "README.md").write_text(
                f"# Landing\n\n[Feedback]({FEEDBACK})\n",
                encoding="utf-8",
            )

            result = self.run_check(canonical, siblings)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("landing/README.md: missing canonical repository link", result.stdout)
            self.assertNotIn("landing/README.md: missing feedback home link", result.stdout)

    def test_code_only_readme_urls_do_not_satisfy_required_routes(self):
        examples = (
            f"`{CANONICAL}` and `{FEEDBACK}`",
            f"``example `{CANONICAL}` `` and ``example `{FEEDBACK}` ``",
            f"```text\n{CANONICAL}\n{FEEDBACK}\n```",
            f"~~~markdown\n[Autop]({CANONICAL})\n[Feedback]({FEEDBACK})\n~~~",
            f"`[Autop]({CANONICAL})` and `[Feedback]({FEEDBACK})`",
            f"<!-- [Autop]({CANONICAL}) [Feedback]({FEEDBACK}) -->",
        )
        for example in examples:
            with self.subTest(example=example), tempfile.TemporaryDirectory() as temporary:
                canonical, siblings = self.make_tree(Path(temporary))
                (siblings["landing"] / "README.md").write_text(
                    f"# Landing\n\n{example}\n", encoding="utf-8"
                )

                result = self.run_check(canonical, siblings)

                self.assertEqual(result.returncode, 1)
                self.assertIn("README canonical=missing; README feedback=missing", result.stdout)
                self.assertIn("landing/README.md: missing canonical repository link", result.stdout)
                self.assertIn("landing/README.md: missing feedback home link", result.stdout)

    def test_visible_readme_links_satisfy_required_routes_alongside_code(self):
        links = (
            f"[`Autop`]({CANONICAL})\n[Feedback]({FEEDBACK})",
            f"[Autop][home]\n[Feedback][feedback]\n\n[home]: {CANONICAL}\n[feedback]: {FEEDBACK}",
            f'<a href="{CANONICAL}">Autop</a>\n<a href="{FEEDBACK}">Feedback</a>',
            f"<{CANONICAL}>\n<{FEEDBACK}>",
            f"{CANONICAL}\n{FEEDBACK}",
        )
        for example in links:
            with self.subTest(example=example), tempfile.TemporaryDirectory() as temporary:
                canonical, siblings = self.make_tree(Path(temporary))
                (siblings["landing"] / "README.md").write_text(
                    f"# Landing\n\n`example`\n\n```text\nexample\n```\n\n{example}\n",
                    encoding="utf-8",
                )

                result = self.run_check(canonical, siblings)

                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                landing_report = next(line for line in result.stdout.splitlines() if line.startswith("landing:"))
                self.assertIn("README canonical=ok; README feedback=ok", landing_report)

    def test_missing_sibling_is_not_checked_and_fails(self):
        with tempfile.TemporaryDirectory() as temporary:
            canonical, siblings = self.make_tree(Path(temporary))
            del siblings["control"]

            result = self.run_check(canonical, siblings)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("control: not checked", result.stdout)


if __name__ == "__main__":
    unittest.main()
