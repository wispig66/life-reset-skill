"""Anonymous reminders must not open a diary, even in preview."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "skills" / "life-reset" / "scripts")
)
from reset import run


class ProjectionTests(unittest.TestCase):
    def test_once_never_reads_a_plan(self):
        q = {
            "op": "export",
            "format": "ics",
            "start": "2026-12-01",
            "days": 1,
            "options": {"once": ["11:00"]},
        }
        for commit in (False, True):
            for fields in ({"db": "/not-an-archive.db"}, {"plan": {}, "tz": "UTC"}):
                with (
                    self.subTest(commit=commit, fields=fields),
                    patch("reset.journal") as opened,
                    patch("reset.target") as path,
                ):
                    with self.assertRaisesRegex(ValueError, "^once_scope$"):
                        run({**q, **fields}, commit)
                    opened.assert_not_called()
                    path.assert_not_called()
