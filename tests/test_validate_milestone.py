"""Tests for the milestone plan and verification gates."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from importlib import import_module
from pathlib import Path
from unittest.mock import patch

milestone = import_module("skills.sdd-implement.scripts.validate_milestone")

PLAN = """\
- **Milestone:** M1
- **Status:** Completed
- **Baseline:** NO_GIT
- **Branch:** main

## 1. Scope & Traceability
- **Functional Requirements:** FR-1
- **Out of Scope:** FR-2

## 2. Write Allowlist
### Create
- `src/app.py`
### Modify
- None
### Delete
- None

## 3. Ordered Tasks
- [x] **T1 — Parse input**
  - **Traces to:** FR-1
  - **Files:** `src/app.py`
  - **Tests / Verification:** Reject empty input.
"""

REPORT = """\
- **Milestone:** M1
- **Baseline:** NO_GIT
- **Gate Verdict:** READY_FOR_CODE_REVIEW

## 1. Requirement Traceability Matrix
| Requirement | Task | Status |
| :--- | :--- | :--- |
| FR-1 | T1 | PASS |

## 2. Scope & File Boundary Check
- **Write Allowlist Compliance:** PASS

## 3. Fresh Verification Evidence
| Check | Command | Exit Code |
| :--- | :--- | :--- |
| Tests | `python -m unittest` | `0` |
"""


class ParsingTests(unittest.TestCase):
    def test_in_scope_text(self):
        for section, expected in [
            ("", ""),
            ("### Requirements\nFR-1", "### Requirements\nFR-1"),
            ("### Out of Scope\nFR-2", ""),
            ("FR-1\n### Out of Scope\nFR-2\n### Quality\nNFR-1", "FR-1\n### Quality\nNFR-1"),
            ("- **Out of Scope:** FR-2\n  - FR-3\n* **ADRs:** ADR-0001", "* **ADRs:** ADR-0001"),
        ]:
            with self.subTest(section=section):
                self.assertEqual(milestone.extract_in_scope_text(section), expected)

    def test_allowlist_markdown(self):
        plan = r"""## 2. `Write Allowlist`
### create
* `./src/My App.py` — entry point
- tests/**/*.py (unit tests)
### Modify
- docs\guide.md - update examples
### Delete
- old.py
## 3. Ordered Tasks
- unrelated.py
"""
        expected = ["src/My App.py", "tests/**/*.py", "docs/guide.md", "old.py"]
        self.assertEqual(milestone.parse_allowlist(plan), (True, expected, []))

    def test_missing_and_empty_allowlists(self):
        headings = ["Create", "Modify", "Delete"]
        title = "## 2. Write Allowlist\n"
        empty = "### Create\n- None\n### Modify\n* N/A\n### Delete\n- None."
        self.assertEqual(milestone.parse_allowlist("## Other"), (False, [], headings))
        self.assertEqual(milestone.parse_allowlist(title), (True, [], headings))
        self.assertEqual(milestone.parse_allowlist(title + empty), (True, [], []))

    def test_matches_allowlist(self):
        for path, pattern, expected in [
            ("app.py", "./app.py", True),
            ("app.py.bak", "app.py", False),
            (r"docs\api\index.md", "docs/", True),
            ("docs-old/index.md", "docs/", False),
            ("src/app.py", "src/**/*.py", True),
            ("src/a/b/app.py", r"src\**\*.py", True),
            ("src/a/app.js", "src/**/*.py", False),
        ]:
            with self.subTest(path=path, pattern=pattern):
                self.assertEqual(milestone.matches_allowlist(path, [pattern]), expected)

    def test_porcelain_paths(self):
        output = (
            " M src/app.py\n"
            "?? tests/new.py\n"
            "R  old.py -> new.py\n"
            'R  "old name.md" -> "new name.md"\n'
            ' M "docs/quick start.md"\n'
        )
        self.assertEqual(
            milestone.parse_porcelain_paths(output),
            ["src/app.py", "tests/new.py", "new.py", "new name.md", "docs/quick start.md"],
        )


class MilestoneGateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home = Path(temp.name).resolve()
        self.root = home / "project"
        self.root.mkdir()

        # Ignore inherited Git settings and never discover a repository above the fixture.
        env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "PATHEXT") if k in os.environ}
        env.update(
            HOME=str(home),
            GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CEILING_DIRECTORIES=str(home),
        )
        isolated = patch.dict(os.environ, env, clear=True)
        isolated.start()
        self.addCleanup(isolated.stop)

        self.plan = self.root / "m1-plan.md"
        self.report = self.root / "m1-verification.md"
        self.plan.write_text(PLAN, encoding="utf-8")
        self.report.write_text(REPORT, encoding="utf-8")

    def verify(self):
        return milestone.validate_verify(self.plan, self.report, self.root, None, True)

    def test_completed_milestone_without_git(self):
        valid, errors, warnings, _ = milestone.validate_plan(self.plan, None, None)
        self.assertTrue(valid, errors)
        self.assertEqual(warnings, [])
        valid, errors, warnings, _ = self.verify()
        self.assertTrue(valid, errors)
        self.assertIn("Not a git repository", "\n".join(warnings))

    @unittest.skipUnless(shutil.which("git"), "requires git")
    def test_initial_commit_checks_working_tree_and_untracked_files(self):
        subprocess.run(["git", "init", "-q", "--template="], cwd=self.root, check=True)
        (self.root / "src").mkdir()
        (self.root / "src/app.py").touch()
        (self.root / "extra.py").touch()
        subprocess.run(["git", "add", "extra.py"], cwd=self.root, check=True)
        (self.root / "extra.py").write_text("changed\n", encoding="utf-8")
        (self.root / "src/other.py").touch()

        for strict in (True, False):
            with self.subTest(strict=strict):
                errors, warnings = [], []
                milestone.check_git_allowlist(
                    root=self.root,
                    base="INITIAL_COMMIT",
                    allowlist=["src/app.py"],
                    implicit_allowed={self.plan.name, self.report.name},
                    strict=strict,
                    errors=errors,
                    warnings=warnings,
                )
                violations = [
                    "File outside Write Allowlist: extra.py",
                    "File outside Write Allowlist: src/other.py",
                ]
                self.assertIn("INITIAL_COMMIT", warnings[0])
                self.assertEqual(errors, violations if strict else [])
                self.assertEqual(warnings[1:], [] if strict else violations)

    def test_invalid_plan(self):
        for original, replacement, expected in [
            ("- **Branch:** main", "", "missing '- **Branch:**' metadata"),
            ("## 2. Write Allowlist", "", "missing required section '## 2. Write Allowlist'"),
            ("Parse input", "[TODO]", "unreplaced template placeholder"),
            ("Reject empty input", "Parse text", "Non-happy path"),
        ]:
            with self.subTest(original=original):
                self.plan.write_text(PLAN.replace(original, replacement), encoding="utf-8")
                valid, errors, _, _ = milestone.validate_plan(self.plan, None, None)
                self.assertFalse(valid)
                self.assertIn(expected, "\n".join(errors))

    def test_verification_requires_completed_tasks(self):
        plan = PLAN.replace("Completed", "Draft").replace("[x]", "[ ]")
        self.plan.write_text(plan, encoding="utf-8")
        valid, errors, _, _ = self.verify()
        self.assertFalse(valid)
        self.assertIn("Status must be 'Completed'", "\n".join(errors))
        self.assertIn("unchecked task(s) remain: T1", "\n".join(errors))

    def test_invalid_report(self):
        for original, replacement, expected in [
            ("- **Baseline:** NO_GIT", "", "missing '- **Baseline:**' metadata"),
            ("## 3. Fresh Verification Evidence", "", "missing required section '## 3. Fresh Verification Evidence'"),
            ("python -m unittest", "[exact test command]", "unreplaced template placeholder"),
            ("READY_FOR_CODE_REVIEW", "BLOCKED", "Gate Verdict is BLOCKED"),
            ("FR-1", "FR-2", "missing in-scope FR-1"),
            ("`0`", "`1`", "non-zero or invalid exit code"),
        ]:
            with self.subTest(original=original):
                self.report.write_text(REPORT.replace(original, replacement), encoding="utf-8")
                valid, errors, _, _ = self.verify()
                self.assertFalse(valid)
                self.assertIn(expected, "\n".join(errors))
