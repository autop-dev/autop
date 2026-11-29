#!/usr/bin/env python3
"""Check links and public-file consistency across the Autop repositories."""

from __future__ import annotations

import argparse
import hashlib
import html
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_repo

PUBLIC_REPOSITORIES = ("autop", "atc", "runner", "web", "landing", "skills", "control")
SIBLINGS = PUBLIC_REPOSITORIES[1:]
ALLOWED_HOSTS = {
    "autop.dev",
    "api.autop.dev",
    "app.autop.dev",
    "github.com",
    "docs.github.com",
    "ghcr.io",
    "pypi.org",
    "www.apache.org",
    "openfontlicense.org",
    "127.0.0.1",
    "localhost",
}
CANONICAL_URL = "https://github.com/autop-dev/autop"
FEEDBACK_URL = f"{CANONICAL_URL}/issues/new/choose"
LINK_FILES = ("README.md", "SECURITY.md", "CONTRIBUTING.md", "NOTICE")
APACHE_LICENSE_SHA256 = (
    "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30"
)


def tracked_files(root: Path) -> list[Path]:
    """Return tracked and newly added, non-ignored files, with a tree fallback."""
    result = subprocess.run(
        ["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        check=False,
        capture_output=True,
    )
    if result.returncode == 0 and result.stdout:
        return [
            root / name
            for name in result.stdout.decode("utf-8", errors="surrogateescape").rstrip("\0").split("\0")
            if name
        ]
    return [
        path
        for path in root.rglob("*")
        if path.is_file()
        and not any(part in check_repo.SKIPPED_PARTS for part in path.relative_to(root).parts)
    ]


def link_targets(text: str) -> list[str]:
    targets = list(check_repo.markdown_inline_targets(text))
    targets.extend(
        next(group for group in match.groups() if group)
        for match in check_repo.REFERENCE_LINK_RE.finditer(text)
    )
    parser = check_repo.HTMLLinkParser()
    parser.feed("\n".join(check_repo.rendered_markdown_lines(text)))
    targets.extend(parser.targets)
    targets.extend(
        match.group(0).rstrip(".,;:`'\"")
        for match in re.finditer(r"https?://[^\s<>()\]]+", text)
    )
    return list(dict.fromkeys(targets))


def displayed_target(raw_target: str) -> str:
    raw_target = raw_target.strip()
    if not raw_target:
        return ""
    if raw_target.startswith("<") and ">" in raw_target:
        return raw_target[1 : raw_target.index(">")]
    return raw_target.split(maxsplit=1)[0]


def readme_link_targets(text: str) -> set[str]:
    """Collect README routes outside fenced code, comments and code spans."""
    visible = "\n".join(check_repo.rendered_markdown_lines(text))
    visible = re.sub(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)", " ", visible, flags=re.DOTALL)
    return {displayed_target(target) for target in link_targets(visible)}


def check_document_links(repository: str, root: Path, paths: list[Path]) -> list[str]:
    problems = []
    anchor_cache: dict[Path, set[str]] = {}
    for path in paths:
        text = check_repo.read_text(path)
        if text is None:
            continue
        for target in dict.fromkeys(displayed_target(raw_target) for raw_target in link_targets(text)):
            location = f"{repository}/{path.relative_to(root)}"
            try:
                parsed = urlsplit(target)
                host = (parsed.hostname or "").lower()
            except ValueError:
                problems.append(f"{location}: malformed link: {target}")
                continue
            if parsed.scheme or parsed.netloc:
                if host not in ALLOWED_HOSTS:
                    problems.append(f"{location}: unlisted host in link: {target}")
                elif host == "github.com":
                    parts = [part for part in parsed.path.split("/") if part]
                    if len(parts) >= 2 and parts[0].lower() == "autop-dev" and parts[1] not in PUBLIC_REPOSITORIES:
                        problems.append(f"{location}: unknown autop-dev repository in link: {target}")
                continue

            relative = unquote(parsed.path)
            resolved = (path.parent / relative).resolve() if relative else path.resolve()
            try:
                resolved.relative_to(root.resolve())
            except ValueError:
                problems.append(f"{location}: relative link escapes repository: {target}")
                continue
            if not resolved.exists():
                problems.append(f"{location}: broken relative link: {target}")
                continue
            if parsed.fragment:
                if resolved not in anchor_cache:
                    destination = check_repo.read_text(resolved)
                    anchor_cache[resolved] = check_repo.markdown_anchors(destination) if destination else set()
                fragment = html.unescape(unquote(parsed.fragment))
                if fragment not in anchor_cache[resolved]:
                    problems.append(f"{location}: broken relative link fragment: {target}")
    return problems


def check_forbidden(repository: str, root: Path, files: list[Path]) -> list[str]:
    problems = []
    for path in files:
        text = check_repo.read_text(path)
        if text is None:
            continue
        for line_number, line in enumerate(text.splitlines(), start=1):
            for kind in dict.fromkeys(check_repo.forbidden_matches(line)):
                problems.append(f"{repository}/{path.relative_to(root)}:{line_number}: {kind} is forbidden")
    return problems


def repository_report(repository: str, root: Path, files: list[Path]) -> tuple[str, list[str]]:
    problems = []
    license_path = root / "LICENSE"
    apache = (
        license_path.is_file()
        and hashlib.sha256(license_path.read_bytes()).hexdigest() == APACHE_LICENSE_SHA256
    )
    if not apache:
        problems.append(f"{repository}/LICENSE: expected Apache-2.0 licence")

    states = {name: (root / name).is_file() for name in ("NOTICE", "SECURITY.md", "CONTRIBUTING.md")}
    for name, present in states.items():
        if not present:
            problems.append(f"{repository}/{name}: required file is missing")

    readme = check_repo.read_text(root / "README.md") or ""
    readme_targets = readme_link_targets(readme)
    canonical = CANONICAL_URL in readme_targets
    feedback = FEEDBACK_URL in readme_targets
    if not canonical:
        problems.append(f"{repository}/README.md: missing canonical repository link: {CANONICAL_URL}")
    if not feedback:
        problems.append(f"{repository}/README.md: missing feedback home link: {FEEDBACK_URL}")

    forbidden = check_forbidden(repository, root, files)
    problems.extend(forbidden)
    report = (
        f"{repository}: LICENSE={'Apache-2.0' if apache else 'FAIL'}; "
        + "; ".join(f"{name}={'present' if present else 'missing'}" for name, present in states.items())
        + f"; README canonical={'ok' if canonical else 'missing'}; README feedback={'ok' if feedback else 'missing'}; "
        + f"forbidden strings={'clear' if not forbidden else 'found'}"
    )
    return report, problems


def check_repository(repository: str, root: Path) -> tuple[str, list[str]]:
    files = tracked_files(root)
    documents = list(
        dict.fromkeys(
            [path for path in files if path.suffix.lower() == ".md"]
            + [root / name for name in LINK_FILES if (root / name).is_file()]
        )
    )
    report, problems = repository_report(repository, root, files)
    problems.extend(check_document_links(repository, root, documents))
    return report, problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--sibling", action="append", default=[], metavar="NAME=PATH")
    args = parser.parse_args(argv)

    siblings = {}
    for value in args.sibling:
        if "=" not in value:
            parser.error("--sibling must be NAME=PATH")
        name, raw_path = value.split("=", 1)
        if name not in SIBLINGS or name in siblings:
            parser.error(f"unexpected or duplicate sibling: {name}")
        siblings[name] = Path(raw_path).resolve()

    reports = []
    problems = []
    root = args.root.resolve()
    if root.is_dir():
        report, repository_problems = check_repository("autop", root)
        reports.append(report)
        problems.extend(repository_problems)
    else:
        problems.append("autop: not checked (canonical checkout is unreachable)")
    for name in SIBLINGS:
        path = siblings.get(name)
        if path is None or not path.is_dir():
            problems.append(f"{name}: not checked (sibling checkout is unreachable)")
            continue
        report, repository_problems = check_repository(name, path)
        reports.append(report)
        problems.extend(repository_problems)

    print("\n".join(reports + problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
