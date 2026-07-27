#!/usr/bin/env python3
"""Preventive repository guard for the sanitised documentary case study."""

from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
APPROVED_NOTICE = (
    "Synthetic demonstration data. Not derived from Sunshine Holiday Group "
    "production records."
)
HTML_NOTICE = (
    "Synthetic demonstration data — not derived from Sunshine Holiday Group "
    "production records."
)
PROHIBITED_EXTENSIONS = {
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
MAX_BYTES = 2 * 1024 * 1024
MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


class VisibleTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.hidden_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"style", "script", "template"}:
            self.hidden_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in {"style", "script", "template"} and self.hidden_depth:
            self.hidden_depth -= 1

    def handle_data(self, data: str) -> None:
        if not self.hidden_depth:
            self.parts.append(data)

    @property
    def text(self) -> str:
        return " ".join(" ".join(self.parts).split())


def repository_files() -> list[Path]:
    return sorted(
        path for path in ROOT.rglob("*")
        if path.is_file() and ".git" not in path.relative_to(ROOT).parts
    )


def display(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def load_json_examples(errors: list[str]) -> list[tuple[Path, object]]:
    loaded: list[tuple[Path, object]] = []
    for path in sorted(EXAMPLES.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            errors.append(f"{display(path)}: invalid JSON ({exc.__class__.__name__})")
            continue
        loaded.append((path, data))
        if not isinstance(data, dict):
            errors.append(f"{display(path)}: top-level JSON value must be an object")
            continue
        if data.get("synthetic_notice") != APPROVED_NOTICE:
            errors.append(f"{display(path)}: missing or unapproved synthetic_notice")
    if not loaded:
        errors.append("examples/: no JSON examples found")
    return loaded


def check_demo_references(
    loaded: list[tuple[Path, object]], errors: list[str]
) -> None:
    identifier_keys = {
        "booking_reference", "voucher_reference", "invoice_reference",
        "control_reference", "rules_reference", "rule_id", "period_id",
        "check_id", "exception_id", "code",
    }
    entity_keys = {"agency", "hotel", "market", "room_type", "name"}

    def walk(path: Path, value: object, key: str = "") -> None:
        if isinstance(value, dict):
            for child_key, child_value in value.items():
                walk(path, child_value, child_key)
        elif isinstance(value, list):
            for child in value:
                walk(path, child, key)
        elif isinstance(value, str):
            if key in identifier_keys and not value.upper().startswith("DEMO"):
                errors.append(f"{display(path)}: {key} must use a DEMO identifier")
            if key in entity_keys and key != "name" and "demo" not in value.lower():
                errors.append(f"{display(path)}: {key} must identify a Demo entity")

    for path, data in loaded:
        walk(path, data)


def check_html(errors: list[str]) -> None:
    path = EXAMPLES / "sample-report.html"
    if not path.is_file():
        errors.append("examples/sample-report.html: required file is missing")
        return
    parser = VisibleTextParser()
    try:
        parser.feed(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError) as exc:
        errors.append(f"{display(path)}: could not be read ({exc.__class__.__name__})")
        return
    if HTML_NOTICE not in parser.text:
        errors.append(f"{display(path)}: visible approved synthetic-data notice not found")


def check_markdown_links(files: list[Path], errors: list[str]) -> None:
    for path in (item for item in files if item.suffix.lower() == ".md"):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            errors.append(f"{display(path)}: Markdown file is not readable as UTF-8")
            continue
        for raw_target in MARKDOWN_LINK.findall(text):
            target = raw_target.strip().split(maxsplit=1)[0].strip("<>")
            if (
                not target
                or target.startswith(("#", "http://", "https://", "mailto:"))
            ):
                continue
            target_path = (path.parent / unquote(target.split("#", 1)[0])).resolve()
            try:
                target_path.relative_to(ROOT)
            except ValueError:
                errors.append(f"{display(path)}: relative link escapes repository: {target}")
                continue
            if not target_path.exists():
                errors.append(f"{display(path)}: broken relative link: {target}")


def check_mermaid(errors: list[str]) -> None:
    paths = sorted((ROOT / "diagrams").glob("*.mmd"))
    if not paths:
        errors.append("diagrams/: no Mermaid sources found")
    for path in paths:
        text = path.read_text(encoding="utf-8").strip()
        if not text:
            errors.append(f"{display(path)}: Mermaid source is empty")
        elif not re.match(r"^(?:flowchart|graph|sequenceDiagram)\b", text):
            errors.append(f"{display(path)}: Mermaid source lacks a recognised declaration")


def check_repository_files(files: list[Path], errors: list[str]) -> None:
    for path in files:
        relative = display(path)
        lower_name = path.name.lower()
        if path.suffix.lower() in PROHIBITED_EXTENSIONS:
            errors.append(f"{relative}: prohibited file extension")
        if path.name != "SECURITY.md" and any(
            part in lower_name for part in PROHIBITED_NAME_PARTS
        ):
            errors.append(f"{relative}: prohibited filename pattern")
        if path.stat().st_size > MAX_BYTES:
            errors.append(f"{relative}: exceeds the 2 MB repository limit")
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        for label, pattern in SECRET_PATTERNS.items():
            if pattern.search(content):
                errors.append(f"{relative}: possible {label} detected (value withheld)")


def main() -> int:
    errors: list[str] = []
    files = repository_files()
    loaded = load_json_examples(errors)
    check_demo_references(loaded, errors)
    check_html(errors)
    check_markdown_links(files, errors)
    check_mermaid(errors)
    check_repository_files(files, errors)

    print("Case-study repository validation")
    print(f"Files checked: {len(files)}")
    print(f"JSON examples parsed: {len(loaded)}")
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
