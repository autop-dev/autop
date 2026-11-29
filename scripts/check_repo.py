#!/usr/bin/env python3
"""Check the canonical Autop repository's public-file contract."""

from __future__ import annotations

import argparse
import html
import re
import sys
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

REQUIRED_FILES = (
    "README.md",
    "LICENSE",
    "NOTICE",
    "SECURITY.md",
    "CONTRIBUTING.md",
    "AGENTS.md",
    "docs/release-scope.md",
)
README_HEADINGS = (
    "Demo: one issue, from the board to a merged pull request",
    "Why I built Autop",
    "How it fits together",
    "Repositories",
    "Getting started",
    "Feedback",
    "Security",
)
SKIPPED_PARTS = {".git", ".autop", "__pycache__"}
REFERENCE_LINK_RE = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*(?:<([^>\n]+)>|(\S+))", re.MULTILINE)
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
ATX_HEADING_RE = re.compile(r"^ {0,3}#{1,6}(?:[ \t]+|$)(.*)$")
SETEXT_HEADING_RE = re.compile(r"^ {0,3}(?:=+|-+)[ \t]*$")
HTML_ANCHOR_RE = re.compile(
    r"<a\b[^>]*\b(?:id|name)\s*=\s*(?:\"([^\"]+)\"|'([^']+)'|([^\s\"'=<>`]+))",
    re.IGNORECASE,
)
HTML_TAG_RE = re.compile(r"<[^>]+>")
INLINE_LINK_RE = re.compile(r"!?\[([^\]]*)\]\([^)]+\)")
REFERENCE_LABEL_RE = re.compile(r"!?\[([^\]]*)\]\[[^\]]*\]")
IPV4_RE = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")
EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
ALLOWED_IPS = {"127.0.0.1", "0.0.0.0"}
GUIDE_FILES = ("docs/connect-a-runner.md", "docs/self-hosting.md")
GUIDE_ALLOWED_HOSTS = {
    "autop.dev",
    "api.autop.dev",
    "app.autop.dev",
    "github.com",
    "ghcr.io",
    "pypi.org",
    "127.0.0.1",
    "localhost",
}
GUIDE_HOST_RE = re.compile(
    r"(?<![\w/.-])(?:(?P<scheme>https?)://)?(?P<host>localhost|(?:\d{1,3}\.){3}\d{1,3}|"
    r"(?:[a-z0-9-]+\.)+[a-z]{2,})(?::\d+)?",
    re.IGNORECASE,
)
PATH_SUFFIXES = {"env", "json", "md", "pem", "py", "sh", "toml", "txt", "yaml", "yml"}
LAUNCH_REPOSITORIES = ("autop", "runner", "atc", "web", "landing", "skills", "control")
TOPIC_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,49}$")
FEEDBACK_QUESTION = (
    "Which step between picking up an issue and merging the PR do you still handle by hand?"
)
CLAIMS = (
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
HANDOFF_HEADINGS = (
    "What changed",
    "What was verified",
    "Publication blockers",
    "Before making anything public",
    "Publish",
    "After",
)


class HTMLLinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.targets: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        target_attribute = {"a": "href", "img": "src"}.get(tag)
        if target_attribute:
            self.targets.extend(
                value for name, value in attrs if name == target_attribute and value is not None
            )


def markdown_inline_targets(text: str):
    """Yield inline destinations with nested labels and balanced parentheses."""
    label_depth = 0
    index = 0
    while index < len(text):
        character = text[index]
        if character == "\\":
            index += 2
            continue
        if character == "[":
            label_depth += 1
        if character != "]" or not label_depth:
            index += 1
            continue
        label_depth -= 1
        if text[index + 1 : index + 2] != "(":
            index += 1
            continue

        start = index + 2
        depth = 1
        escaped = False
        for end in range(start, len(text)):
            character = text[end]
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == "(":
                depth += 1
            elif character == ")":
                depth -= 1
                if depth == 0:
                    yield text[start:end]
                    index = end
                    break
        # A failed candidate must not hide later links in its unfinished text.
        index += 1


def rendered_markdown_lines(text: str):
    """Yield Markdown lines with fenced code and HTML comments removed."""
    fence_character = ""
    fence_length = 0
    in_comment = False

    for raw_line in text.splitlines():
        if fence_character:
            fence_match = FENCE_RE.match(raw_line)
            if fence_match:
                marker = fence_match.group(1)
                if marker[0] == fence_character and len(marker) >= fence_length:
                    fence_character = ""
                    fence_length = 0
            continue

        line = raw_line
        visible_parts = []
        while line:
            if in_comment:
                comment_end = line.find("-->")
                if comment_end == -1:
                    line = ""
                    break
                line = line[comment_end + 3 :]
                in_comment = False
                continue

            comment_start = line.find("<!--")
            if comment_start == -1:
                visible_parts.append(line)
                break
            visible_parts.append(line[:comment_start])
            line = line[comment_start + 4 :]
            in_comment = True

        visible_line = "".join(visible_parts)
        fence_match = FENCE_RE.match(visible_line)
        if fence_match:
            marker = fence_match.group(1)
            fence_character = marker[0]
            fence_length = len(marker)
            continue
        yield visible_line


def check_required_files(root: Path) -> list[str]:
    return [f"{name}: required file is missing" for name in REQUIRED_FILES if not (root / name).is_file()]


def check_license(root: Path) -> list[str]:
    path = root / "LICENSE"
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    problems = []
    if lines[:2] != ["Apache License", "Version 2.0, January 2004"]:
        problems.append("LICENSE: expected the Apache License 2.0 header")
    if "END OF TERMS AND CONDITIONS" not in text:
        problems.append("LICENSE: expected END OF TERMS AND CONDITIONS")
    return problems


def check_readme_headings(root: Path) -> list[str]:
    path = root / "README.md"
    if not path.is_file():
        return []
    text = "\n".join(rendered_markdown_lines(path.read_text(encoding="utf-8")))
    problems = []
    cursor = -1
    for heading in README_HEADINGS:
        match = re.search(rf"^## {re.escape(heading)}\s*$", text, re.MULTILINE)
        if match is None:
            problems.append(f"README.md: missing section '{heading}'")
        elif match.start() < cursor:
            problems.append(f"README.md: section out of order '{heading}'")
        else:
            cursor = match.start()
    return problems


def issue_form_elements(path: Path) -> list[tuple[str, bool]]:
    """Return top-level form element types and whether each is required."""
    elements: list[tuple[str, bool]] = []
    current_type: str | None = None
    required = False
    for line in path.read_text(encoding="utf-8").splitlines():
        type_match = re.match(r"^  - type:\s*(\S+)\s*$", line)
        if type_match:
            if current_type is not None:
                elements.append((current_type, required))
            current_type = type_match.group(1)
            required = False
        elif re.match(r"^  -(?:\s|$)", line):
            if current_type is not None:
                elements.append((current_type, required))
            elements.append(("<unrecognized>", False))
            current_type = None
            required = False
        elif current_type is not None and re.match(r"^\s+required:\s*true\s*$", line):
            required = True
    if current_type is not None:
        elements.append((current_type, required))
    return elements


def form_has_label(path: Path, expected: str) -> bool:
    match = re.search(r"^labels:\s*\[([^\]]*)\]\s*$", path.read_text(encoding="utf-8"), re.MULTILINE)
    if match is None:
        return False
    labels = [label.strip().strip("'\"") for label in match.group(1).split(",")]
    return expected in labels


def check_issue_forms(root: Path) -> list[str]:
    problems = []
    forms = (
        (".github/ISSUE_TEMPLATE/feature-idea.yml", ["textarea", "textarea", "textarea"], [True, False, False], "idea"),
        (".github/ISSUE_TEMPLATE/setup-problem.yml", ["markdown", "dropdown", "input", "textarea"], [False, False, True, False], "setup"),
    )
    for name, expected_types, expected_required, expected_label in forms:
        path = root / name
        if not path.is_file():
            problems.append(f"{name}: issue form is missing")
            continue
        elements = issue_form_elements(path)
        types = [element_type for element_type, _required in elements]
        required = [is_required for _element_type, is_required in elements]
        if types != expected_types:
            problems.append(f"{name}: expected form element types {expected_types}")
        if required != expected_required:
            problems.append(f"{name}: required questions do not match the contract")
        if not form_has_label(path, expected_label):
            problems.append(f"{name}: expected label '{expected_label}'")
    return problems


def check_issue_chooser(root: Path) -> list[str]:
    name = ".github/ISSUE_TEMPLATE/config.yml"
    path = root / name
    if not path.is_file():
        return [f"{name}: issue chooser configuration is missing"]
    text = path.read_text(encoding="utf-8")
    problems = []
    if re.search(r"^blank_issues_enabled:\s*false\s*$", text, re.MULTILINE) is None:
        problems.append(f"{name}: blank issues must be disabled")
    contact_names = re.findall(r"^  - name:\s*(.+?)\s*$", text, re.MULTILINE)
    contact_urls = re.findall(r"^    url:\s*(\S+)\s*$", text, re.MULTILINE)
    if contact_names != ["Report a security vulnerability"] or len(contact_urls) != 1:
        problems.append(f"{name}: expected one private security contact link")
    elif not contact_urls[0].endswith("/security/advisories/new"):
        problems.append(f"{name}: security contact must use the private security channel")
    return problems


def check_feedback_and_security_routes(root: Path) -> list[str]:
    expected_urls = {
        "CONTRIBUTING.md": "https://github.com/autop-dev/autop/issues/new/choose",
        "SECURITY.md": "https://github.com/autop-dev/autop/security/advisories/new",
    }
    problems = []
    for name, expected_url in expected_urls.items():
        path = root / name
        if path.is_file() and expected_url not in path.read_text(encoding="utf-8"):
            problems.append(f"{name}: missing required route {expected_url}")
    return problems


def public_files(root: Path):
    for path in root.rglob("*"):
        if not path.is_file() or any(part in SKIPPED_PARTS for part in path.relative_to(root).parts):
            continue
        yield path


def read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return None


def github_heading_slug(heading: str) -> str:
    heading = INLINE_LINK_RE.sub(r"\1", heading)
    heading = REFERENCE_LABEL_RE.sub(r"\1", heading)
    heading = HTML_TAG_RE.sub("", heading)
    heading = html.unescape(heading).replace("`", "").strip().lower()
    heading = "".join(
        character
        for character in heading
        if character in "-_" or unicodedata.category(character)[0] not in {"P", "S"}
    )
    return re.sub(r"\s+", "-", heading)


def markdown_anchors(text: str) -> set[str]:
    anchors = set()
    slug_counts: dict[str, int] = {}
    previous_line = ""

    for line in rendered_markdown_lines(text):
        anchors.update(
            html.unescape(next(group for group in match.groups() if group))
            for match in HTML_ANCHOR_RE.finditer(line)
        )

        heading = None
        atx_match = ATX_HEADING_RE.match(line)
        if atx_match:
            heading = re.sub(r"[ \t]+#+[ \t]*$", "", atx_match.group(1)).strip()
        elif SETEXT_HEADING_RE.match(line) and previous_line.strip():
            heading = previous_line.strip()

        if heading:
            base_slug = github_heading_slug(heading)
            if base_slug:
                duplicate_number = slug_counts.get(base_slug, 0)
                slug_counts[base_slug] = duplicate_number + 1
                anchors.add(base_slug if duplicate_number == 0 else f"{base_slug}-{duplicate_number}")

        previous_line = line

    return anchors


def check_relative_links(root: Path) -> list[str]:
    problems = []
    anchor_cache: dict[Path, set[str]] = {}
    for path in public_files(root):
        if path.suffix.lower() != ".md":
            continue
        text = read_text(path)
        if text is None:
            continue
        raw_targets = list(markdown_inline_targets(text))
        raw_targets.extend(
            next(group for group in match.groups() if group) for match in REFERENCE_LINK_RE.finditer(text)
        )
        html_link_parser = HTMLLinkParser()
        html_link_parser.feed("\n".join(rendered_markdown_lines(text)))
        raw_targets.extend(html_link_parser.targets)
        for raw_target in raw_targets:
            raw_target = raw_target.strip()
            if raw_target.startswith("<") and ">" in raw_target:
                target = raw_target[1 : raw_target.index(">")]
            else:
                target = raw_target.split(maxsplit=1)[0]
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc:
                continue
            relative = unquote(parsed.path)
            resolved = (path.parent / relative).resolve() if relative else path.resolve()
            try:
                resolved.relative_to(root.resolve())
            except ValueError:
                problems.append(f"{path.relative_to(root)}: relative link escapes repository: {target}")
                continue
            if not resolved.exists():
                problems.append(f"{path.relative_to(root)}: broken relative link: {target}")
                continue
            if parsed.fragment:
                if resolved not in anchor_cache:
                    destination_text = read_text(resolved)
                    anchor_cache[resolved] = (
                        markdown_anchors(destination_text) if destination_text is not None else set()
                    )
                fragment = html.unescape(unquote(parsed.fragment))
                if fragment not in anchor_cache[resolved]:
                    problems.append(f"{path.relative_to(root)}: broken relative link fragment: {target}")
    return problems


def forbidden_matches(text: str):
    literals = (
        "~" + "/Projects",
        "/" + "Users/",
        "All rights " + "reserved",
        "pro" + "prietary",
    )
    lowered = text.lower()
    for literal in literals:
        if literal.lower() in lowered:
            yield "forbidden wording"
    if re.search(r"autopilot-" + r"[0-9a-f]{5}", text, re.IGNORECASE):
        yield "host identifier"
    for address in IPV4_RE.findall(text):
        if address not in ALLOWED_IPS and all(int(part) <= 255 for part in address.split(".")):
            yield "IP address"
    for address in EMAIL_RE.findall(text):
        lowered_address = address.lower()
        if lowered_address != "noreply@anthropic.com" and not lowered_address.endswith("@users.noreply.github.com"):
            yield "email address"


def check_forbidden_strings(root: Path) -> list[str]:
    problems = []
    for path in public_files(root):
        text = read_text(path)
        if text is None:
            continue
        for line_number, line in enumerate(text.splitlines(), start=1):
            for kind in dict.fromkeys(forbidden_matches(line)):
                problems.append(f"{path.relative_to(root)}:{line_number}: {kind} is forbidden")
    return problems


def verified_fenced_commands(text: str):
    """Yield commands from fenced blocks in top-level steps marked verified."""
    sections: list[tuple[str, list[str]]] = []
    heading = ""
    body: list[str] = []
    fence_character = ""
    fence_length = 0
    for line in text.splitlines():
        fence_match = FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)
            if not fence_character:
                fence_character, fence_length = marker[0], len(marker)
            elif marker[0] == fence_character and len(marker) >= fence_length:
                fence_character, fence_length = "", 0
            body.append(line)
            continue
        if not fence_character and re.match(r"^\d+\. ", line):
            if heading:
                sections.append((heading, body))
            heading, body = line, []
        elif heading:
            body.append(line)
    if heading:
        sections.append((heading, body))

    for heading, body in sections:
        if not any(line.startswith("Verified:") for line in body):
            continue
        in_fence = False
        for line in body:
            if FENCE_RE.match(line):
                in_fence = not in_fence
            elif in_fence and line.strip() and not line.lstrip().startswith("#"):
                yield heading, line.strip()


def verified_log_commands(text: str) -> set[str]:
    """Return complete commands recorded by Verified entries in the log."""
    commands = set()
    for line in text.splitlines():
        if not line.startswith("Verified:") or " — " not in line:
            continue
        entry = line.split(" — ", 1)[1]
        commands.add(entry.split(";", 1)[0].strip())
    return commands


def check_guides(root: Path) -> list[str]:
    problems = []
    connect_text = ""
    for name in GUIDE_FILES:
        path = root / name
        if not path.is_file():
            problems.append(f"{name}: required guide is missing")
            continue
        text = path.read_text(encoding="utf-8")
        if name == "docs/connect-a-runner.md":
            connect_text = text
        lines = list(rendered_markdown_lines(text))
        steps = [index for index, line in enumerate(lines) if re.match(r"^\d+\. ", line)]
        for position, start in enumerate(steps):
            end = steps[position + 1] if position + 1 < len(steps) else len(lines)
            if not any(
                line.startswith(("Verified:", "Not verified here:"))
                for line in lines[start + 1 : end]
            ):
                problems.append(f"{name}: step '{lines[start]}' has no verification marker")

        for line_number, line in enumerate(text.splitlines(), start=1):
            for match in GUIDE_HOST_RE.finditer(line):
                host = match.group("host").lower()
                if match.group("scheme") is None and host.rsplit(".", 1)[-1] in PATH_SUFFIXES:
                    continue
                if host not in GUIDE_ALLOWED_HOSTS:
                    problems.append(f"{name}:{line_number}: unlisted host '{host}'")

    verification = root / "docs" / "verification.md"
    if not verification.is_file():
        problems.append("docs/verification.md: verification page is missing")
    else:
        text = verification.read_text(encoding="utf-8")
        logged_commands = verified_log_commands(text)
        for name in GUIDE_FILES:
            if name not in text:
                problems.append(f"docs/verification.md: does not name {name}")
        for step, command in verified_fenced_commands(connect_text):
            if command not in logged_commands:
                problems.append(
                    f"docs/connect-a-runner.md: verified command in step '{step}' "
                    "is absent from docs/verification.md"
                )
    return problems


def check_launch_kit(root: Path) -> list[str]:
    required = (
        "launch/github-about.md",
        "launch/discovery.md",
        "launch/org-profile/README.md",
        "launch/pins.md",
        "launch/release.md",
        "launch/announcements.md",
        "launch/claims.md",
    )
    problems = [f"{name}: required launch file is missing" for name in required if not (root / name).is_file()]

    about_path = root / "launch/github-about.md"
    if about_path.is_file():
        records = {}
        names = []
        for match in re.finditer(r"^## (\S+)\n(.*?)(?=^## |\Z)", about_path.read_text(encoding="utf-8"), re.MULTILINE | re.DOTALL):
            fields = dict(re.findall(r"^(Description|Website|Topics):\s*(.*)$", match.group(2), re.MULTILINE))
            names.append(match.group(1))
            records[match.group(1)] = fields
        if tuple(names) != LAUNCH_REPOSITORIES:
            problems.append("launch/github-about.md: expected one ordered entry for every public repository")
        for repository, fields in records.items():
            description = fields.get("Description", "")
            topics = [topic.strip().strip("`") for topic in fields.get("Topics", "").split(",") if topic.strip()]
            if set(fields) != {"Description", "Website", "Topics"} or not description or not topics:
                problems.append(f"launch/github-about.md: {repository} must have description, website and topics")
            if len(description) > 350:
                problems.append(f"launch/github-about.md: {repository} description exceeds 350 characters")
            if fields.get("Website") != "https://autop.dev":
                problems.append(f"launch/github-about.md: {repository} website must be https://autop.dev")
            if len(topics) > 20:
                problems.append(f"launch/github-about.md: {repository} has more than 20 topics")
            for topic in topics:
                if TOPIC_RE.fullmatch(topic) is None:
                    problems.append(f"launch/github-about.md: {repository} has malformed topic '{topic}'")

    announcements_path = root / "launch/announcements.md"
    if announcements_path.is_file():
        text = announcements_path.read_text(encoding="utf-8")
        blocks = dict(re.findall(r"^## (LinkedIn|X|Show HN title|Show HN text)\s*\n+```[^\n]*\n(.*?)\n```", text, re.MULTILINE | re.DOTALL))
        for heading in ("LinkedIn", "X", "Show HN title", "Show HN text"):
            if heading not in blocks:
                problems.append(f"launch/announcements.md: missing fenced {heading} block")
        for heading, limit in (("LinkedIn", 1300), ("X", 280)):
            if heading in blocks and len(blocks[heading]) > limit:
                problems.append(f"launch/announcements.md: {heading} post exceeds {limit} characters")
        title = blocks.get("Show HN title", "")
        if not title or not title.startswith("Show HN:") or len(title) > 80:
            problems.append("launch/announcements.md: Show HN title must start 'Show HN:' and be at most 80 characters")
        for heading in ("LinkedIn", "X", "Show HN text"):
            lines = [line for line in blocks.get(heading, "").splitlines() if line.strip()]
            if not lines or lines[-1] != FEEDBACK_QUESTION:
                problems.append(f"launch/announcements.md: {heading} must end with the feedback question")

    claims_path = root / "launch/claims.md"
    if claims_path.is_file():
        rows = {
            cells[0]
            for line in claims_path.read_text(encoding="utf-8").splitlines()
            if line.startswith("|") and not line.startswith("|---")
            if len(cells := [cell.strip() for cell in line.strip("|").split("|")]) >= 3
        }
        for claim in CLAIMS:
            if claim not in rows:
                problems.append(f"launch/claims.md: missing claim row '{claim}'")
    return problems


def check_handoff(root: Path) -> list[str]:
    path = root / "launch" / "HANDOFF.md"
    if not path.is_file():
        return ["launch/HANDOFF.md: required handoff is missing"]
    text = "\n".join(rendered_markdown_lines(path.read_text(encoding="utf-8")))
    positions = []
    problems = []
    for heading in HANDOFF_HEADINGS:
        match = re.search(rf"^## {re.escape(heading)}\s*$", text, re.MULTILINE)
        if match is None:
            problems.append(f"launch/HANDOFF.md: missing section '{heading}'")
        else:
            positions.append((heading, match.start()))
    for (heading, position), (_next_heading, next_position) in zip(positions, positions[1:]):
        if next_position < position:
            problems.append(f"launch/HANDOFF.md: section out of order '{heading}'")
    return problems


def run_checks(root: Path) -> list[str]:
    checks = (
        check_required_files,
        check_license,
        check_readme_headings,
        check_issue_forms,
        check_issue_chooser,
        check_feedback_and_security_routes,
        check_relative_links,
        check_forbidden_strings,
        check_guides,
        check_launch_kit,
        check_handoff,
    )
    return [problem for check in checks for problem in check(root)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(argv)
    problems = run_checks(args.root.resolve())
    if problems:
        print("\n".join(problems))
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
