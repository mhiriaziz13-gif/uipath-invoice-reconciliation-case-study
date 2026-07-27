from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts import validate_case_study as validator


class ValidatorHardeningTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self._create_valid_repository()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def _write(self, relative: str, content: str) -> None:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def _write_json(self, relative: str, data: dict[str, object]) -> None:
        self._write(relative, json.dumps(data, indent=2))

    def _create_valid_repository(self) -> None:
        self._write("README.md", "# Synthetic case study\n")
        self._write("examples/README.md", "# Synthetic examples\n")
        self._write(
            "examples/sample-report.html",
            "<!doctype html><html><body>"
            "Synthetic demonstration data — not derived from Sunshine Holiday Group production records."
            "</body></html>",
        )
        self._write_json(
            "examples/fictional-booking.json",
            {
                "synthetic_notice": validator.APPROVED_NOTICE,
                "booking_reference": "DEMO-BOOKING-001",
                "agency": "Demo Agency",
                "hotel": "Demo Hotel",
                "room_type": "Demo Room",
                "meal_plan": "Demo Meal Plan",
            },
        )
        self._write_json(
            "examples/fictional-commercial-rules.json",
            {
                "synthetic_notice": validator.APPROVED_NOTICE,
                "rules_reference": "DEMO-RULESET-001",
                "hotel": "Demo Hotel",
                "market": "Demo Market",
            },
        )
        self._write_json(
            "examples/fictional-control-result.json",
            {
                "synthetic_notice": validator.APPROVED_NOTICE,
                "control_reference": "DEMO-CONTROL-001",
                "reviewed_by": "Demo Reviewer",
            },
        )
        for relative in validator.DIAGRAM_FILES:
            self._write(relative, "flowchart LR\n    A[Demo] --> B[Review]\n")

    def _errors(self) -> list[str]:
        errors, _, _ = validator.validate_repository(self.root)
        return errors

    def assert_error_contains(self, text: str) -> None:
        errors = self._errors()
        self.assertTrue(
            any(text in error for error in errors),
            msg=f"Expected an error containing {text!r}, got: {errors}",
        )

    def test_valid_minimal_repository_passes(self) -> None:
        self.assertEqual(self._errors(), [])


    def test_ignores_transient_python_cache_files(self) -> None:
        self._write("scripts/__pycache__/validate_case_study.cpython-312.pyc", "cache")
        self._write("tests/__pycache__/test_validate_case_study.cpython-312.pyc", "cache")
        self.assertEqual(self._errors(), [])

    def test_rejects_json_outside_examples(self) -> None:
        self._write_json("data/real.json", {"synthetic_notice": validator.APPROVED_NOTICE})
        self.assert_error_contains("JSON file is not on the approved examples allowlist")

    def test_rejects_json_without_notice(self) -> None:
        self._write_json("examples/fictional-booking.json", {"booking_reference": "DEMO-1"})
        self.assert_error_contains("missing or unapproved synthetic_notice")

    def test_rejects_png_file(self) -> None:
        self._write("examples/internal-screen.png", "not really an image")
        self.assert_error_contains("prohibited file type")

    def test_rejects_database_file(self) -> None:
        self._write("examples/cache.sqlite", "not really a database")
        self.assert_error_contains("prohibited file type")

    def test_rejects_additional_html_report(self) -> None:
        self._write("examples/second-report.html", "<p>Demo</p>")
        self.assert_error_contains("additional HTML files are not allowed")

    def test_rejects_real_looking_reviewer(self) -> None:
        self._write_json(
            "examples/fictional-control-result.json",
            {
                "synthetic_notice": validator.APPROVED_NOTICE,
                "control_reference": "DEMO-CONTROL-001",
                "reviewed_by": "Alice Smith",
            },
        )
        self.assert_error_contains("reviewed_by must identify a synthetic entity")

    def test_rejects_secret_pattern(self) -> None:
        self._write("README.md", "# Demo\napi_key = abcdefghijklmnop\n")
        self.assert_error_contains("possible assigned secret detected")

    def test_rejects_broken_relative_markdown_link(self) -> None:
        self._write("README.md", "# Demo\n[Missing](docs/missing.md)\n")
        self.assert_error_contains("broken relative link")


if __name__ == "__main__":
    unittest.main()
