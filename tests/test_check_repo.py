from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "scripts" / "check_repo.py"
HEADINGS = (
    "Demo: one issue, from the board to a merged pull request",
    "Why I built Autop",
    "How it fits together",
    "Repositories",
    "Getting started",
    "Feedback",
    "Security",
)


class RepositoryCheckTests(unittest.TestCase):
    def run_check(self, root: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(CHECK), "--root", str(root)],
            check=False,
            capture_output=True,
            text=True,
        )

    def copy_repository(self, destination: Path) -> None:
        shutil.copytree(
            ROOT,
            destination,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns(".git", ".autop", "__pycache__"),
        )

    def mutated_repository(self):
        temporary = tempfile.TemporaryDirectory()
        root = Path(temporary.name) / "repository"
        self.copy_repository(root)
        return temporary, root

    def test_repository_passes(self):
        result = self.run_check(ROOT)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.strip(), "ok")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        positions = [readme.index(f"## {heading}") for heading in HEADINGS]
        self.assertEqual(positions, sorted(positions))

    def test_missing_required_file_named(self):
        temporary, root = self.mutated_repository()
        with temporary:
            (root / "NOTICE").unlink()
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("NOTICE: required file is missing", result.stdout)

    def test_missing_readme_section_named(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "README.md"
            text = path.read_text(encoding="utf-8").replace("## Feedback", "## Contact")
            path.write_text(text, encoding="utf-8")
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("README.md: missing section 'Feedback'", result.stdout)

    def test_broken_relative_link_named(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "README.md"
            path.write_text(path.read_text(encoding="utf-8") + "\n[Missing](docs/not-there.md)\n", encoding="utf-8")
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("README.md: broken relative link: docs/not-there.md", result.stdout)

    def test_forbidden_string_named(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "NOTICE"
            path.write_text(path.read_text(encoding="utf-8") + "~" + "/Projects/example\n", encoding="utf-8")
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("NOTICE:3: forbidden wording is forbidden", result.stdout)

    def test_license_is_unmodified_apache(self):
        digest = hashlib.sha256((ROOT / "LICENSE").read_bytes()).hexdigest()
        self.assertEqual(digest, "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30")

    def test_agents_states_gate_and_no_runtime_code(self):
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("carries no runtime code", agents)
        self.assertIn("python3 scripts/check_repo.py", agents)
        self.assertIn("python3 -m unittest discover -s tests -v", agents)
        self.assertIn("copy contract", agents)


if __name__ == "__main__":
    unittest.main()
