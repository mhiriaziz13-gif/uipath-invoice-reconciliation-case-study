#!/usr/bin/env python3
"""Preventive repository guard for the sanitised documentary case study."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

APPROVED_NOTICE = (
    "Synthetic demonstration data. Not derived from Sunshine Holiday Group "
    "production records."
)
HTML_NOTICE = (
    "Synthetic demonstration data — not derived from Sunshine Holiday Group "
    "production records."
)
MAX_BYTES = 2 * 1024 * 1024

ROOT_FILES = {
    ".gitignore",
    "CONTRIBUTING.md",
    "NOTICE.md",
    "README.md",
    "SECURITY.md",
}
OPTIONAL_LICENCE_FILES = {"LICENSE", "LICENSE.md", "LICENSE.txt"}
GITHUB_FILES = {
    ".github/ISSUE_TEMPLATE/documentation-improvement.yml",
    ".github/pull_request_template.md",
    ".github/workflows/validate-case-study.yml",
}
DOC_FILES = {
    "docs/business-context.md",
    "docs/business-rules-model.md",
    "docs/confidentiality.md",
    "docs/exception-management.md",
    "docs/limitations-and-learnings.md",
    "docs/validation-strategy.md",
    "docs/workflow-architecture.md",
}
DIAGRAM_FILES = {
    "diagrams/before-after-process.mmd",
    "diagrams/end-to-end-workflow.mmd",
    "diagrams/validation-decision-flow.mmd",
}
EXAMPLE_DOC_FILES = {"examples/README.md"}
JSON_FILES = {
    "examples/fictional-booking.json",
    "examples/fictional-commercial-rules.json",
    "examples/fictional-control-result.json",
}
HTML_FILE = "examples/sample-report.html"
SCRIPT_FILES = {"scripts/validate_case_study.py"}
TEST_FILES = {"tests/test_validate_case_study.py"}
ALLOWED_FILES = (
    ROOT_FILES
    | OPTIONAL_LICENCE_FILES
    | GITHUB_FILES
    | DOC_FILES
    | DIAGRAM_FILES
    | EXAMPLE_DOC_FILES
    | JSON_FILES
    | {HTML_FILE}
    | SCRIPT_FILES
    | TEST_FILES
)

PROHIBITED_EXTENSIONS = {
    # Images
    ".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".svg",
    # Video and audio
    ".mp4", ".mov", ".avi", ".mkv", ".webm", ".mp3", ".wav", ".m4a", ".ogg",
    # Databases and dumps
    ".db", ".sqlite", ".sqlite3", ".sql", ".dump", ".bak",
    # Executables and binary libraries
    ".exe", ".dll", ".so", ".dylib", ".bin",
    # UiPath, office, archives, credentials and environment files
    ".xaml", ".nupkg", ".xlsx", ".xls", ".csv", ".pdf", ".docx", ".zip",
    ".rar", ".7z", ".env", ".pem", ".key", ".pfx", ".p12",
}
PROHIBITED_NAME_PARTS = {
    "credential", "password", "secret", "production-export", "real-data",
    "customer-data",
}
SECRET_PATTERNS = {
    "private key marker": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "AWS access key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{30,}\b"),
    "Slack token": re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    "assigned secret": re.compile(
        r"(?im)^\s*(?:api[_-]?key|access[_-]?token|client[_-]?secret|password)"
        r"\s*[:=]\s*[\"']?[^\s\"']{8,}"
    ),
}
MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
PRIVATE_NETWORK = re.compile(
    r"(?i)(?:https?://)?(?:localhost|127\.0\.0\.1|10\.\d+\.\d+\.\d+|"
    r"192\.168\.\d+\.\d+|172\.(?:1[6-9]|2\d|3[01])\.\d+\.\d+|[^\s/]+\.local)(?::\d+)?"
)


class ReportHTMLParser(HTMLParser):
    """Collect visible text and unsafe elements from the synthetic HTML report."""

    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.hidden_depth = 0
        self.forbidden_tags: list[str] = []
        self.external_references: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        lowered = tag.lower()
        if lowered in {"style", "script", "template"}:
            self.hidden_depth += 1
        if lowered in {"script", "iframe", "form", "img", "link"}:
            self.forbidden_tags.append(lowered)
        attr_map = {key.lower(): value or "" for key, value in attrs}
        for attr_name in ("src", "href", "action"):
            value = attr_map.get(attr_name, "").strip()
            if value.startswith(("http://", "https://", "//")):
                self.external_references.append(value)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"style", "script", "template"} and self.hidden_depth:
            self.hidden_depth -= 1

    def handle_data(self, data: str) -> None:
        if not self.hidden_depth:
            self.parts.append(data)

    @property
    def text(self) -> str:
        return " ".join(" ".join(self.parts).split())


TRANSIENT_PARTS = {
    "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
}
TRANSIENT_SUFFIXES = {".pyc", ".pyo"}


def repository_files(root: Path) -> list[Path]:
    """Return tracked and relevant untracked files, excluding ignored local artefacts."""

    try:
        completed = subprocess.run(
            [
                "git", "-C", str(root), "ls-files", "--cached", "--others",
                "--exclude-standard", "-z",
            ],
            check=True,
            capture_output=True,
        )
    except (FileNotFoundError, subprocess.CalledProcessError):
        return sorted(
            path
            for path in root.rglob("*")
            if path.is_file()
            and ".git" not in path.relative_to(root).parts
            and not TRANSIENT_PARTS.intersection(path.relative_to(root).parts)
            and path.suffix.lower() not in TRANSIENT_SUFFIXES
        )

    files: list[Path] = []
    for raw in completed.stdout.split(b"\0"):
        if not raw:
            continue
        relative = raw.decode("utf-8", errors="strict")
        path = root / relative
        if path.is_file():
            files.append(path)
    return sorted(files)


def display(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def check_strict_allowlist(root: Path, files: list[Path], errors: list[str]) -> None:
    for path in files:
        relative = display(root, path)
        suffix = path.suffix.lower()
        if relative not in ALLOWED_FILES:
            if suffix in PROHIBITED_EXTENSIONS:
                errors.append(f"{relative}: prohibited file type")
            elif suffix == ".json":
                errors.append(f"{relative}: JSON file is not on the approved examples allowlist")
            elif suffix in {".html", ".htm"}:
                errors.append(f"{relative}: additional HTML files are not allowed")
            else:
                errors.append(f"{relative}: file is not on the strict repository allowlist")

        if path.stat().st_size > MAX_BYTES:
            errors.append(f"{relative}: exceeds the 2 MB repository limit")

        lower_name = path.name.lower()
        if path.name != "SECURITY.md" and any(
            part in lower_name for part in PROHIBITED_NAME_PARTS
        ):
            errors.append(f"{relative}: prohibited filename pattern")


def load_json_examples(root: Path, files: list[Path], errors: list[str]) -> list[tuple[Path, object]]:
    loaded: list[tuple[Path, object]] = []
    tracked_json = {display(root, path): path for path in files if path.suffix.lower() == ".json"}

    for relative in sorted(JSON_FILES):
        path = tracked_json.get(relative)
        if path is None:
            errors.append(f"{relative}: required synthetic JSON example is missing")
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            errors.append(f"{relative}: invalid JSON ({exc.__class__.__name__})")
            continue
        loaded.append((path, data))
        if not isinstance(data, dict):
            errors.append(f"{relative}: top-level JSON value must be an object")
            continue
        if data.get("synthetic_notice") != APPROVED_NOTICE:
            errors.append(f"{relative}: missing or unapproved synthetic_notice")

    return loaded


def check_demo_references(
    root: Path, loaded: list[tuple[Path, object]], errors: list[str]
) -> None:
    identifier_keys = {
        "booking_reference", "voucher_reference", "invoice_reference",
        "control_reference", "rules_reference", "rule_id", "period_id",
        "check_id", "exception_id", "code",
    }
    entity_keys = {
        "agency", "hotel", "market", "room_type", "meal_plan", "reviewed_by",
        "reviewer", "supplier", "customer", "passenger", "user", "organisation",
        "organization",
    }
    synthetic_markers = ("demo", "synthetic", "fictional")

    def walk(path: Path, value: object, key: str = "") -> None:
        if isinstance(value, dict):
            for child_key, child_value in value.items():
                walk(path, child_value, child_key.lower())
        elif isinstance(value, list):
            for child in value:
                walk(path, child, key)
        elif isinstance(value, str):
            if key in identifier_keys and not value.upper().startswith("DEMO"):
                errors.append(f"{display(root, path)}: {key} must use a DEMO identifier")
            if key in entity_keys and not any(marker in value.lower() for marker in synthetic_markers):
                errors.append(f"{display(root, path)}: {key} must identify a synthetic entity")

    for path, data in loaded:
        walk(path, data)


def check_html(root: Path, errors: list[str]) -> None:
    path = root / HTML_FILE
    if not path.is_file():
        errors.append(f"{HTML_FILE}: required file is missing")
        return
    try:
        source = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        errors.append(f"{HTML_FILE}: could not be read ({exc.__class__.__name__})")
        return

    parser = ReportHTMLParser()
    parser.feed(source)

    if HTML_NOTICE not in parser.text:
        errors.append(f"{HTML_FILE}: visible approved synthetic-data notice not found")
    if parser.forbidden_tags:
        tags = ", ".join(sorted(set(parser.forbidden_tags)))
        errors.append(f"{HTML_FILE}: forbidden HTML element(s): {tags}")
    if parser.external_references:
        errors.append(f"{HTML_FILE}: external references are not allowed")
    if re.search(r"(?i)@import\s|url\s*\(", source):
        errors.append(f"{HTML_FILE}: external CSS imports or URL references are not allowed")
    if PRIVATE_NETWORK.search(source):
        errors.append(f"{HTML_FILE}: possible internal or private-network URL detected")


def check_markdown_links(root: Path, files: list[Path], errors: list[str]) -> None:
    for path in (item for item in files if item.suffix.lower() == ".md"):
        relative = display(root, path)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            errors.append(f"{relative}: Markdown file is not readable as UTF-8")
            continue
        for raw_target in MARKDOWN_LINK.findall(text):
            target = raw_target.strip().split(maxsplit=1)[0].strip("<>")
            if not target or target.startswith(("#", "http://", "https://", "mailto:")):
                continue
            target_path = (path.parent / unquote(target.split("#", 1)[0])).resolve()
            try:
                target_path.relative_to(root.resolve())
            except ValueError:
                errors.append(f"{relative}: relative link escapes repository: {target}")
                continue
            if not target_path.exists():
                errors.append(f"{relative}: broken relative link: {target}")


def check_mermaid(root: Path, errors: list[str]) -> None:
    for relative in sorted(DIAGRAM_FILES):
        path = root / relative
        if not path.is_file():
            errors.append(f"{relative}: required Mermaid source is missing")
            continue
        try:
            text = path.read_text(encoding="utf-8").strip()
        except (OSError, UnicodeError):
            errors.append(f"{relative}: Mermaid source is not readable as UTF-8")
            continue
        if not text:
            errors.append(f"{relative}: Mermaid source is empty")
        elif not re.match(r"^(?:flowchart|graph|sequenceDiagram)\b", text):
            errors.append(f"{relative}: Mermaid source lacks a recognised declaration")


def check_text_and_secrets(root: Path, files: list[Path], errors: list[str]) -> None:
    for path in files:
        relative = display(root, path)
        if relative not in ALLOWED_FILES:
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            errors.append(f"{relative}: allowed repository file is not readable UTF-8 text")
            continue
        for label, pattern in SECRET_PATTERNS.items():
            if pattern.search(content):
                errors.append(f"{relative}: possible {label} detected (value withheld)")


def validate_repository(root: Path) -> tuple[list[str], int, int]:
    root = root.resolve()
    errors: list[str] = []
    files = repository_files(root)
    check_strict_allowlist(root, files, errors)
    loaded = load_json_examples(root, files, errors)
    check_demo_references(root, loaded, errors)
    check_html(root, errors)
    check_markdown_links(root, files, errors)
    check_mermaid(root, errors)
    check_text_and_secrets(root, files, errors)
    return errors, len(files), len(loaded)


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    errors, file_count, json_count = validate_repository(root)

    print("Case-study repository validation")
    print(f"Files checked: {file_count}")
    print(f"JSON examples parsed: {json_count}")
    if errors:
        print(f"Result: FAIL ({len(errors)} issue(s))")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Result: PASS")
    print("Preventive guard passed; manual confidentiality review is still required.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
