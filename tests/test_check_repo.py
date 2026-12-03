from __future__ import annotations

import hashlib
import re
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

    def test_readme_opens_with_copy_and_fictional_lifecycle(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        opening = (
            "# Autop\n\n"
            "Autop is a development autopilot: put an issue on your GitHub Projects board, a coding agent on "
            "your own machine implements it, a second model reviews it, the agent revises, and you get a pull "
            "request that is ready to merge.\n\n"
            "You decide what gets merged and when something needs your attention."
        )
        self.assertTrue(readme.startswith(opening))
        self.assertIn(
            "This is a demo with fictional names. It shows the stages a real issue goes through.",
            readme,
        )
        for fictional_detail in (
            "`acme/shop#42`",
            "Add CSV export to the invoices page",
            "`acme/shop#43`",
        ):
            self.assertIn(fictional_detail, readme)
        stages = ("Board", "Implementation", "Draft pull request", "Review", "Revision", "Ready", "Merge")
        positions = [readme.index(f"**{stage}.**") for stage in stages]
        self.assertEqual(positions, sorted(positions))
        for lifecycle_detail in (
            "Status `Todo` and a priority label. Autop picks Todo cards in priority order.",
            "claims the job, creates a worktree, and runs your coding-agent CLI on it",
            "opens a draft pull request, `acme/shop#43`, as the Autop Coder app",
            "findings are graded blocking, should or nit, and the verdict is posted on the pull request as the "
            "Autop Reviewer app",
            "the first review finds that the export ignores the date filter; the revision fixes it and adds a test",
            "Required checks and approvals still gate the merge",
            "Autop merges it if you turned automerge on for the project",
            "the issue is labelled `needs-human` and waits for you",
        ):
            self.assertIn(lifecycle_detail, readme)

    def test_readme_has_founder_copy(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        founder_copy = (
            "I built Autop for my own projects. I wanted to be able to put an issue on my GitHub board, let a "
            "coding agent on my machine pick it up, and come back to a pull request that had already been through "
            "review and revision. I still wanted to decide what gets merged and when something needs my attention.\n\n"
            "I use Autop for my own work, and that's enough reason for me to keep building it. I'm opening the "
            "source because I'd like other developers to be able to run it, see how it works, and change the parts "
            "that don't fit how they work. I'm also curious what I've missed by building it around my own projects.\n\n"
            "Suggestions and feature ideas are welcome, even if you don't plan to write the code yourself. If you "
            "try Autop and get stuck, I'd like to know where. If you want it to do something new, tell me what you "
            "were trying to get done and how you handle it today. That gives me something concrete to design around."
        )
        self.assertIn(founder_copy, readme)

    def test_readme_has_architecture_and_credential_boundaries(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        architecture = """```
 GitHub (your organisation)
   issues · Projects board · pull requests
        │  webhooks                      ▲  push / pull request / review verdict
        ▼                                │  as the Autop GitHub Apps
 Control plane (atc)                     │
   schedules jobs · holds leases · moves the board
   posts review verdicts · merges · no model calls, no clones
        ▲
        │  outbound long-poll (the runner only connects out)
        │
 Your machine (runner, `autop`)
   clones and worktrees · your coding-agent CLI · hooks and command guards
   your provider login stays here
```"""
        self.assertIn(architecture, readme)
        for boundary in (
            "**On your machine.** The runner (`autop`), the repository clones and worktrees",
            "Claude Code, Codex or Gemini CLI—run on your machine. Every model call happens here.",
            "**In the control plane.** Scheduling, leases, the board, review-verdict posting, merges, and the "
            "private keys of the three GitHub Apps live in the control plane.",
            "It never clones a repository and never calls a model. State lives in PostgreSQL.",
            "**Where credentials stay.** Your provider CLI login and keys stay on your machine; the runner does "
            "not read, copy or proxy them, and they are never sent to the control plane.",
            "Publishing uses short-lived, per-job GitHub App tokens that the runner fetches on demand and does not store.",
        ):
            self.assertIn(boundary, readme)

    def test_readme_has_repository_roles_urls_and_user_paths(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        repository_rows = (
            "| [`runner`](https://github.com/autop-dev/runner) | runs the jobs on your machine |",
            "| [`atc`](https://github.com/autop-dev/atc) | control plane and API |",
            "| [`web`](https://github.com/autop-dev/web) | console |",
            "| [`landing`](https://github.com/autop-dev/landing) | public site |",
            "| [`skills`](https://github.com/autop-dev/skills) | skills for filing work from your own agent |",
            "| [`control`](https://github.com/autop-dev/control) | how Autop develops itself |",
        )
        for row in repository_rows:
            self.assertIn(row, readme)
        self.assertIn(
            "There are two paths: connect a runner on your machine to an existing Autop instance, or host Autop "
            "independently from source.",
            readme,
        )
        self.assertIn("https://github.com/autop-dev/autop/issues/new/choose", readme)
        self.assertIn("https://github.com/autop-dev/autop/security/advisories/new", readme)

    def test_notice_and_release_scope_match_contract(self):
        self.assertEqual((ROOT / "NOTICE").read_text(encoding="utf-8"), "Autop\nCopyright 2026 The Autop Authors\n")
        expected_scope = """# Release scope

This is the planned public-release scope for the Autop repositories.

| Repository | Public at launch | Reason |
|---|---|---|
| `autop` | yes | canonical entry point for product documentation, architecture and feedback |
| `runner` | yes | the component every user installs; it is already distributed |
| `atc` | yes | control plane source, needed to understand scheduling, leases and review posting and to host independently |
| `web` | yes | console source, needed for an independent installation |
| `landing` | yes | source of the public website |
| `skills` | yes (already) | public authoring skills |
| `control` | yes | development playbook and specifications showing how Autop develops itself |
| `skills_old` | no | a superseded copy, archived |
"""
        self.assertEqual((ROOT / "docs" / "release-scope.md").read_text(encoding="utf-8"), expected_scope)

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

    def test_readme_section_in_fenced_code_is_missing(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "README.md"
            text = path.read_text(encoding="utf-8").replace(
                "## Feedback",
                "```markdown\n## Feedback\n```",
            )
            path.write_text(text, encoding="utf-8")
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("README.md: missing section 'Feedback'", result.stdout)

    def test_readme_section_in_html_comment_is_missing(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "README.md"
            text = path.read_text(encoding="utf-8").replace(
                "## Feedback",
                "<!--\n## Feedback\n-->",
            )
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

    def test_broken_link_after_unterminated_candidate_named(self):
        for separator in (" ", "\n"):
            with self.subTest(separator=separator):
                temporary, root = self.mutated_repository()
                with temporary:
                    path = root / "README.md"
                    path.write_text(
                        path.read_text(encoding="utf-8")
                        + f"\n[unfinished]({separator}[guide](docs/missing.md)\n",
                        encoding="utf-8",
                    )
                    result = self.run_check(root)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("README.md: broken relative link: docs/missing.md", result.stdout)

    def test_broken_outer_destination_in_nested_image_link_named(self):
        for label in (
            "![badge](https://autop.dev/badge.svg)",
            "[status] ![badge](https://autop.dev/badge.svg)",
            r"![badge \[status\]](https://autop.dev/badge.svg)",
        ):
            with self.subTest(label=label):
                temporary, root = self.mutated_repository()
                with temporary:
                    path = root / "README.md"
                    path.write_text(
                        path.read_text(encoding="utf-8") + f"\n[{label}](docs/missing.md)\n",
                        encoding="utf-8",
                    )
                    result = self.run_check(root)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("README.md: broken relative link: docs/missing.md", result.stdout)

    def test_broken_inner_image_in_nested_link_named(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "README.md"
            path.write_text(
                path.read_text(encoding="utf-8") + "\n[![badge](docs/missing.svg)](https://autop.dev)\n",
                encoding="utf-8",
            )
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("README.md: broken relative link: docs/missing.svg", result.stdout)

    def test_nested_image_link_with_existing_destinations_passes(self):
        temporary, root = self.mutated_repository()
        with temporary:
            (root / "docs" / "badge.svg").write_text("<svg></svg>\n", encoding="utf-8")
            (root / "docs" / "guide(v2).md").write_text("# Guide\n", encoding="utf-8")
            path = root / "README.md"
            path.write_text(
                path.read_text(encoding="utf-8") + "\n[![badge](docs/badge.svg)](docs/guide(v2).md#guide)\n",
                encoding="utf-8",
            )
            result = self.run_check(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_relative_link_with_balanced_parentheses_passes(self):
        temporary, root = self.mutated_repository()
        with temporary:
            destination = root / "docs" / "guide(v2).md"
            destination.write_text("# Guide\n", encoding="utf-8")
            path = root / "README.md"
            path.write_text(
                path.read_text(encoding="utf-8") + "\n[Guide](docs/guide(v2).md)\n",
                encoding="utf-8",
            )
            result = self.run_check(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_broken_reference_link_named(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "README.md"
            path.write_text(
                path.read_text(encoding="utf-8") + "\n[Guide][setup]\n\n[setup]: docs/missing.md\n",
                encoding="utf-8",
            )
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("README.md: broken relative link: docs/missing.md", result.stdout)

    def test_broken_html_relative_link_named(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "README.md"
            path.write_text(
                path.read_text(encoding="utf-8") + '\n<a href="docs/missing.md">Guide</a>\n',
                encoding="utf-8",
            )
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("README.md: broken relative link: docs/missing.md", result.stdout)

    def test_broken_html_relative_image_named(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "README.md"
            path.write_text(
                path.read_text(encoding="utf-8") + '\n<img src="docs/missing.png" alt="Missing">\n',
                encoding="utf-8",
            )
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("README.md: broken relative link: docs/missing.png", result.stdout)

    def test_missing_same_file_fragment_named(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "README.md"
            path.write_text(path.read_text(encoding="utf-8") + "\n[Missing](#nonexistent)\n", encoding="utf-8")
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("README.md: broken relative link fragment: #nonexistent", result.stdout)

    def test_heading_in_html_comment_does_not_resolve_fragment(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "README.md"
            path.write_text(
                path.read_text(encoding="utf-8") + "\n<!--\n## Hidden\n-->\n[Missing](#hidden)\n",
                encoding="utf-8",
            )
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("README.md: broken relative link fragment: #hidden", result.stdout)

    def test_missing_destination_fragment_named(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "README.md"
            path.write_text(
                path.read_text(encoding="utf-8") + "\n[Missing](docs/release-scope.md#nonexistent)\n",
                encoding="utf-8",
            )
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(
                "README.md: broken relative link fragment: docs/release-scope.md#nonexistent",
                result.stdout,
            )

    def test_heading_and_explicit_anchor_fragments_resolve(self):
        temporary, root = self.mutated_repository()
        with temporary:
            destination = root / "docs" / "anchors.md"
            destination.write_text(
                "# Repeated heading\n\n# Repeated heading\n\n<a id=\"named-anchor\"></a>\n",
                encoding="utf-8",
            )
            path = root / "README.md"
            path.write_text(
                path.read_text(encoding="utf-8")
                + "\n[Heading](docs/anchors.md#repeated-heading)\n"
                + "[Duplicate](docs/anchors.md#repeated-heading-1)\n"
                + "[Explicit](docs/anchors.md#named-anchor)\n",
                encoding="utf-8",
            )
            result = self.run_check(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_forbidden_string_named(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "NOTICE"
            path.write_text(path.read_text(encoding="utf-8") + "~" + "/Projects/example\n", encoding="utf-8")
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("NOTICE:3: forbidden wording is forbidden", result.stdout)

    def test_forbidden_string_in_lock_file_named(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "dependencies.lock"
            path.write_text("All rights " + "reserved\n", encoding="utf-8")
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("dependencies.lock:1: forbidden wording is forbidden", result.stdout)

    def test_license_is_unmodified_apache(self):
        digest = hashlib.sha256((ROOT / "LICENSE").read_bytes()).hexdigest()
        self.assertEqual(digest, "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30")

    def test_agents_states_gate_and_no_runtime_code(self):
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("carries no runtime code", agents)
        self.assertIn("python3 scripts/check_repo.py", agents)
        self.assertIn("python3 -m unittest discover -s tests -v", agents)
        self.assertIn("copy contract", agents)

    def test_connect_guide_covers_steps_in_order(self):
        text = (ROOT / "docs" / "connect-a-runner.md").read_text(encoding="utf-8")
        headings = (
            "1. **Prerequisites**",
            "2. **Sign in to the console**",
            "3. **Install the three GitHub Apps**",
            "4. **Create the project**",
            "5. **Install the runner**",
            "6. **Enrol the runner**",
            "7. **File a first issue**",
        )
        positions = [text.index(heading) for heading in headings]
        self.assertEqual(positions, sorted(positions))
        for required in (
            "GitHub organisation you own",
            "Projects v2 board",
            "curl -fsSL https://autop.dev/install.sh | sh",
            "manual package path",
            "Status to **Todo**",
        ):
            self.assertIn(required, text)

    def test_connect_guide_requires_admission_before_app_installation(self):
        text = (ROOT / "docs" / "connect-a-runner.md").read_text(encoding="utf-8")
        prerequisites, rest = text.split("2. **Sign in to the console**", 1)
        sign_in, _ = rest.split("3. **Install the three GitHub Apps**", 1)
        self.assertIn("invitation-only during alpha", prerequisites)
        self.assertIn("must be admitted before you can install the Apps", prerequisites)
        self.assertIn("use the sign-in step below to join the waitlist", prerequisites)
        for instruction in (
            "https://app.autop.dev",
            "**Sign in with GitHub**",
            "signing in records it on the waitlist",
            "sign-in alone does not grant access",
            "Wait for admission at the console before proceeding to App installation",
            "Once admitted, continue with the organisation you own",
        ):
            self.assertIn(instruction, sign_in)

    def test_self_hosting_guide_covers_requirements(self):
        text = (ROOT / "docs" / "self-hosting.md").read_text(encoding="utf-8")
        for required in (
            "PostgreSQL 17",
            "public HTTPS endpoint",
            "ATC_CODER_BOT_USER_ID",
            "`check_run`; `check_suite`; `issues`",
            "No webhook events",
            "docker compose -f deploy/compose.yml",
            "VITE_API_URL",
            "AUTOP_URL",
            "Independent hosting is not yet packaged",
        ):
            self.assertIn(required, text)
        self.assertNotRegex(text, r"`ATC_[A-Z0-9_]+=.+`")

    def test_guides_name_provider_clis_and_local_login(self):
        for name in ("connect-a-runner.md", "self-hosting.md"):
            with self.subTest(name=name):
                text = (ROOT / "docs" / name).read_text(encoding="utf-8")
                for cli in ("Claude Code", "Codex", "Gemini CLI"):
                    self.assertIn(cli, text)
                self.assertRegex(text, r"login(?:s)? stay|login stays|login remains")

    def test_manual_runner_enrolment_uses_virtualenv_command(self):
        text = (ROOT / "docs" / "connect-a-runner.md").read_text(encoding="utf-8")
        enrolment = text.split("6. **Enrol the runner**", 1)[1].split(
            "7. **File a first issue**", 1
        )[0]
        self.assertIn("`.venv/bin/autop runner setup`", enrolment)

    def test_every_step_has_marker(self):
        for name in ("connect-a-runner.md", "self-hosting.md"):
            with self.subTest(name=name):
                text = (ROOT / "docs" / name).read_text(encoding="utf-8")
                starts = list(re.finditer(r"^\d+\. .+$", text, re.MULTILINE))
                self.assertGreater(len(starts), 0)
                for index, start in enumerate(starts):
                    end = starts[index + 1].start() if index + 1 < len(starts) else len(text)
                    step = text[start.end() : end]
                    self.assertRegex(step, r"(?m)^(?:Verified:|Not verified here:)")

    def test_verification_page_names_both_guides(self):
        text = (ROOT / "docs" / "verification.md").read_text(encoding="utf-8")
        for guide in ("docs/connect-a-runner.md", "docs/self-hosting.md"):
            self.assertIn(guide, text)
        self.assertEqual(text.count("Last verified step:"), 2)
        self.assertEqual(text.count("First unverified step:"), 2)

    def test_step_without_marker_fails(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "docs" / "connect-a-runner.md"
            text = path.read_text(encoding="utf-8")
            marker = next(
                line + "\n"
                for line in text.splitlines()
                if line.startswith("Verified: 2026-12-03 — the maintainer's own setup meets these prerequisites")
            )
            path.write_text(text.replace(marker, "", 1), encoding="utf-8")
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("docs/connect-a-runner.md: step '1. **Prerequisites**'", result.stdout)

    def test_unlisted_host_fails(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "docs" / "self-hosting.md"
            path.write_text(
                path.read_text(encoding="utf-8") + "\nUse https://control.internal.example for testing.\n",
                encoding="utf-8",
            )
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("docs/self-hosting.md", result.stdout)
            self.assertIn("unlisted host 'control.internal.example'", result.stdout)

    def test_unlisted_url_host_with_filename_extension_fails(self):
        for host in ("example.sh", "example.md"):
            with self.subTest(host=host):
                temporary, root = self.mutated_repository()
                with temporary:
                    path = root / "docs" / "self-hosting.md"
                    path.write_text(
                        path.read_text(encoding="utf-8")
                        + f"\nUse https://{host} for testing.\n",
                        encoding="utf-8",
                    )
                    result = self.run_check(root)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(f"unlisted host '{host}'", result.stdout)

    def test_verified_fenced_command_requires_verification_log(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "docs" / "connect-a-runner.md"
            text = path.read_text(encoding="utf-8").replace(
                "Verified: 2026-12-03 — the manual path",
                "```sh\nautop example-command\n```\n\nVerified: 2026-12-03 — the manual path",
                1,
            )
            path.write_text(text, encoding="utf-8")
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("verified command in step '5. **Install the runner**'", result.stdout)

    def test_verified_command_is_not_satisfied_by_help_inspection(self):
        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "docs" / "connect-a-runner.md"
            text = path.read_text(encoding="utf-8").replace(
                "Verified: 2026-12-03 — the manual path",
                "```sh\nautop runner setup\n```\n\nVerified: 2026-12-03 — the manual path",
                1,
            )
            path.write_text(text, encoding="utf-8")
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("verified command in step '5. **Install the runner**'", result.stdout)

    def test_feature_idea_form_three_questions_first_required_label_idea(self):
        text = (ROOT / ".github" / "ISSUE_TEMPLATE" / "feature-idea.yml").read_text(encoding="utf-8")
        self.assertEqual(text.count("  - type:"), 3)
        self.assertEqual(text.count("required: true"), 1)
        self.assertIn('labels: ["idea"]', text)
        for label in (
            "What were you trying to get done?",
            "How do you handle it today?",
            "What outcome would help?",
        ):
            self.assertIn(f"label: {label}", text)

    def test_setup_form_step_required_and_secret_warning(self):
        text = (ROOT / ".github" / "ISSUE_TEMPLATE" / "setup-problem.yml").read_text(encoding="utf-8")
        self.assertIn("  - type: markdown", text)
        self.assertIn("Do not paste tokens, keys or enrolment values.", text)
        self.assertIn('labels: ["setup"]', text)
        self.assertIn("- Connecting a runner to an existing Autop instance", text)
        self.assertIn("- Hosting Autop myself", text)
        self.assertEqual(text.count("required: true"), 1)
        self.assertRegex(text, r"label: Which step did it stop at\?\n    validations:\n      required: true")

    def test_blank_issues_disabled_and_security_contact_link(self):
        text = (ROOT / ".github" / "ISSUE_TEMPLATE" / "config.yml").read_text(encoding="utf-8")
        self.assertIn("blank_issues_enabled: false", text)
        self.assertEqual(text.count("  - name:"), 1)
        self.assertIn("name: Report a security vulnerability", text)
        self.assertIn("url: https://github.com/autop-dev/autop/security/advisories/new", text)

    def test_contributing_routes_feedback_and_states_optional_code(self):
        text = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
        for expected in (
            "Feedback is the most useful contribution, and you do not need to write code.",
            "A step in the setup confused you, a workflow is missing, or you want Autop to",
            "https://github.com/autop-dev/autop/issues/new/choose",
            "A security problem: see [SECURITY.md](SECURITY.md).",
            "The maintainer reads every idea.",
            "maintained by one person alongside their own projects, so replies can\ntake a while.",
            "Propose a code change in the repository that holds the component:",
        ):
            self.assertIn(expected, text)
        for repository in ("runner", "atc", "web", "landing", "skills", "control", "autop"):
            self.assertIn(f"https://github.com/autop-dev/{repository}", text)

    def test_security_names_private_channel_without_address_or_host(self):
        text = (ROOT / "SECURITY.md").read_text(encoding="utf-8")
        self.assertIn("https://github.com/autop-dev/autop/security/advisories/new", text)
        self.assertIn("Do not open a public issue, discussion or pull request for it.", text)
        self.assertIn("the component and version or commit, what you did, what", text)
        self.assertNotRegex(text, r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b")
        self.assertNotRegex(text, r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")

    def test_fourth_required_question_missing_label_and_blank_issues_fail(self):
        cases = (
            (
                ".github/ISSUE_TEMPLATE/feature-idea.yml",
                lambda text: text
                + "  - type: input\n    id: extra\n    validations:\n      required: true\n",
            ),
            (
                ".github/ISSUE_TEMPLATE/feature-idea.yml",
                lambda text: text
                + "  - {type: input, id: extra, attributes: {label: Extra}, validations: {required: true}}\n",
            ),
            (
                ".github/ISSUE_TEMPLATE/feature-idea.yml",
                lambda text: text.replace('labels: ["idea"]', "labels: []"),
            ),
            (
                ".github/ISSUE_TEMPLATE/config.yml",
                lambda text: text.replace("blank_issues_enabled: false", "blank_issues_enabled: true"),
            ),
        )
        for name, mutate in cases:
            with self.subTest(name=name):
                temporary, root = self.mutated_repository()
                with temporary:
                    path = root / name
                    path.write_text(mutate(path.read_text(encoding="utf-8")), encoding="utf-8")
                    result = self.run_check(root)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(name, result.stdout)

    def test_about_texts_and_topics_within_limits(self):
        text = (ROOT / "launch" / "github-about.md").read_text(encoding="utf-8")
        records = re.findall(r"^## (\S+)\nDescription: (.+)\nWebsite: (.+)\nTopics: (.+)$", text, re.MULTILINE)
        self.assertEqual([record[0] for record in records], ["autop", "runner", "atc", "web", "landing", "skills", "control"])
        for _repository, description, website, raw_topics in records:
            self.assertLessEqual(len(description), 350)
            self.assertEqual(website, "https://autop.dev")
            topics = [topic.strip() for topic in raw_topics.split(",")]
            self.assertLessEqual(len(topics), 20)
            for topic in topics:
                self.assertRegex(topic, r"^[a-z0-9][a-z0-9-]{0,49}$")

    def test_discovery_records_four_phrases_and_tag_distinction(self):
        text = (ROOT / "launch" / "discovery.md").read_text(encoding="utf-8")
        for phrase, verdict in (
            ("coding agent orchestration", "accurate"),
            ("GitHub Projects automation", "accurate"),
            ("AI code review", "partly accurate"),
            ("self-hosted coding agent", "partly accurate"),
        ):
            self.assertRegex(text, rf"(?m)^\| {re.escape(phrase)} \| {verdict} \| .+ \| .+ \| .+ \|$")
        self.assertIn("Topics aid discovery", text)
        self.assertIn("Version tags name releases", text)

    def test_org_profile_and_pin_order(self):
        profile = (ROOT / "launch" / "org-profile" / "README.md").read_text(encoding="utf-8")
        for expected in ("Autop is a development autopilot", "**Start here:", "Tell us here", "autop-dev/autop/issues/new/choose"):
            self.assertIn(expected, profile)
        for repository in ("autop", "runner", "atc", "web", "skills", "control", "landing"):
            self.assertIn(f"https://github.com/autop-dev/{repository}", profile)
        pins = (ROOT / "launch" / "pins.md").read_text(encoding="utf-8")
        positions = [pins.index(f"`{repository}`") for repository in ("autop", "runner", "atc", "web", "skills", "control")]
        self.assertEqual(positions, sorted(positions))

    def test_release_records_tags_and_recommendation(self):
        text = (ROOT / "launch" / "release.md").read_text(encoding="utf-8")
        for repository in ("autop", "runner", "atc", "web", "landing", "skills", "control"):
            self.assertRegex(text, rf"(?m)^\| `{repository}` \|")
        for expected in ("`v0.2.48`", "`2026.12`", "Autop is open source", "0.2.48", "`bdfc724`", "`7b5ac8d`"):
            self.assertIn(expected, text)
        self.assertIn("each component keeps its own versioning", text)

    def test_announcements_within_limits_and_end_with_question(self):
        text = (ROOT / "launch" / "announcements.md").read_text(encoding="utf-8")
        blocks = dict(re.findall(r"^## (LinkedIn|X|Show HN title|Show HN text)\s*\n+```[^\n]*\n(.*?)\n```", text, re.MULTILINE | re.DOTALL))
        self.assertLessEqual(len(blocks["LinkedIn"]), 1300)
        self.assertLessEqual(len(blocks["X"]), 280)
        self.assertTrue(blocks["Show HN title"].startswith("Show HN:"))
        self.assertLessEqual(len(blocks["Show HN title"]), 80)
        self.assertIn("I built Autop for my projects", blocks["X"])
        self.assertIn("I opened it so others can run it, change it", blocks["X"])
        question = "Which step between picking up an issue and merging the PR do you still handle by hand?"
        for heading in ("LinkedIn", "X", "Show HN text"):
            self.assertEqual([line for line in blocks[heading].splitlines() if line.strip()][-1], question)

    def test_every_claim_has_a_row(self):
        text = (ROOT / "launch" / "claims.md").read_text(encoding="utf-8")
        claims = (
            "the runner only makes outbound connections",
            "provider login is never read, copied or proxied",
            "the control plane never clones and never calls a model",
            "which coding-agent CLIs are driven (expected: Claude Code, Codex, Gemini CLI)",
            "a second model reviews and the agent revises",
            "Todo cards with a priority label are eligible and picked in priority order",
            "epics use native sub-issues and blocked-by links set work order",
            "control-plane leases use PostgreSQL fencing epochs",
            "the control plane uses FastAPI and PostgreSQL",
            "the console uses React and TypeScript",
            "automerge is optional and per project",
            "three GitHub Apps and what each does",
            "how someone gets access to the hosted instance (open sign-in, or waitlist)",
            "what is and is not packaged for independent hosting",
            "Autop is open source under the Apache-2.0 licence",
            "issues needing a human decision are labelled and wait",
        )
        for claim in claims:
            self.assertRegex(text, rf"(?m)^\| {re.escape(claim)} \| (?:Supported|Waitlist|The source)")
        for claim, sources in (
            ("the control plane uses FastAPI and PostgreSQL", ("`atc/pyproject.toml`", "`atc/deploy/compose.yml`")),
            ("the console uses React and TypeScript", ("`web/package.json`", "`web/tsconfig.json`")),
            ("issues needing a human decision are labelled and wait", ("`runner/README.md`", "`control/AGENTS.md`")),
        ):
            row = next(line for line in text.splitlines() if line.startswith(f"| {claim} |"))
            for source in sources:
                self.assertIn(source, row)
        self.assertIn("No contract claim was removed", text)

    def test_handoff_sections_in_order(self):
        headings = (
            "What changed",
            "What was verified",
            "Publication blockers",
            "Before making anything public",
            "Publish",
            "After",
        )
        text = (ROOT / "launch" / "HANDOFF.md").read_text(encoding="utf-8")
        positions = [text.index(f"## {heading}") for heading in headings]
        self.assertEqual(positions, sorted(positions))

        temporary, root = self.mutated_repository()
        with temporary:
            path = root / "launch" / "HANDOFF.md"
            changed = path.read_text(encoding="utf-8")
            changed = changed.replace("## What was verified", "## TEMP", 1)
            changed = changed.replace("## Publication blockers", "## What was verified", 1)
            path.write_text(changed.replace("## TEMP", "## Publication blockers", 1), encoding="utf-8")
            result = self.run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("launch/HANDOFF.md: section out of order", result.stdout)

    def test_handoff_lists_operator_steps(self):
        text = (ROOT / "launch" / "HANDOFF.md").read_text(encoding="utf-8")
        numbered_actions = (
            r"create `idea` and `setup` at \*\*Issues → Labels → New label\*\*",
            r"Settings → General → Features → Discussions",
            r"Repositories → New repository.*name it `.github`",
            r"Archive `skills_old` at .*Settings → General → Danger Zone → Archive this repository",
            r"Settings → Code security → Private vulnerability reporting → Enable",
            r"Upload `landing/brand/github-social-preview.png` at .*Settings → General → Social preview → Edit",
            r"Customize your pins",
        )
        for action in numbered_actions:
            self.assertRegex(text, rf"(?m)^\d+\. .*{action}")
        self.assertEqual(text.count("Settings → Code security → Private vulnerability reporting → Enable"), 7)
        order = ("`skills` already public", "`autop`", "`runner`", "`atc`", "`web`", "`landing`", "`control`")
        visibility_line = next(line for line in text.splitlines() if line.startswith("The visibility order is:"))
        positions = [visibility_line.index(repository) for repository in order]
        self.assertEqual(positions, sorted(positions))

    def test_handoff_has_no_finding_or_host(self):
        text = (ROOT / "launch" / "HANDOFF.md").read_text(encoding="utf-8")
        self.assertNotRegex(text, r"(?i)\bfinding\b")
        self.assertNotRegex(text, r"(?i)(?:credential|token|secret).*(?:path|file|directory|location)")
        self.assertNotRegex(text, r"(?i)autopilot-[0-9a-f]{5}")
        self.assertNotRegex(text, r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")
        self.assertNotRegex(text, r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b")
        self.assertNotIn("/" + "Users/", text)

    def test_overlong_about_bad_topic_long_title_missing_question_fail(self):
        question = "Which step between picking up an issue and merging the PR do you still handle by hand?"
        cases = (
            ("launch/github-about.md", lambda text: re.sub(r"(?m)^Description: .+$", "Description: " + "x" * 351, text, count=1)),
            ("launch/github-about.md", lambda text: text.replace("coding-agents", "Bad_topic", 1)),
            ("launch/announcements.md", lambda text: text.replace("Show HN: Autop – GitHub issues to reviewed PRs, run by agents on your machine", "Show HN: " + "x" * 72, 1)),
            ("launch/announcements.md", lambda text: text.replace(question, "What do you still handle by hand?", 1)),
        )
        for name, mutate in cases:
            with self.subTest(name=name):
                temporary, root = self.mutated_repository()
                with temporary:
                    path = root / name
                    path.write_text(mutate(path.read_text(encoding="utf-8")), encoding="utf-8")
                    result = self.run_check(root)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(name, result.stdout)


if __name__ == "__main__":
    unittest.main()
