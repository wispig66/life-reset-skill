"""End-to-end contract tests, always using a fresh local temporary directory."""

import concurrent.futures
import copy
import csv
import hashlib
import io
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "skills" / "life-reset"
sys.path.insert(0, str(ROOT / "scripts"))
from reset import run

PLAN = {
    "year": "能独立交接",
    "month": "一张卡片实际交接一次",
    "guard": "不挪睡眠",
    "levers": [
        {
            "id": "a",
            "task": "写一个要点",
            "cue": "午休前五分钟",
            "minimum": "圈词",
            "proof": "留下一个例子",
            "days": [1, 2, 3, 4, 5, 6, 7],
        }
    ],
}
FIRST = "2024-02-26"  # Monday


class System(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name)
        self.path = (
            self.root / "一条线 ?#.db" if os.name != "nt" else self.root / "一条线.db"
        )
        self.db = str(self.path)
        self.uid = ""
        self.rev = 0

    def cli(self, q, commit=True, success=True):
        payload = (
            json.dumps(q, ensure_ascii=False).encode() if isinstance(q, dict) else q
        )
        call = [sys.executable, "-B", str(ROOT / "scripts" / "reset.py")]
        proc = subprocess.run(
            call + (["--commit"] if commit else []),
            input=payload,
            capture_output=True,
            timeout=20,
            check=False,
        )
        self.assertEqual(proc.stderr, b"")
        self.assertEqual(proc.returncode, 0 if success else 2, proc.stdout)
        return json.loads(proc.stdout)

    def new(self, active=True, plan=None):
        q = {"op": "create", "db": self.db, "tz": "Asia/Taipei", "date": FIRST}
        if active:
            q["origin"] = "existing"
            q["plan"] = plan or PLAN
        r = run(q, True)
        self.uid, self.rev = r["uid"], r["rev"]
        return q

    def change(self, op, **data):
        if op == "import":
            data = {"start": FIRST, "days": 7, **data}
        return {
            "op": op,
            "db": self.db,
            "uid": self.uid,
            "rev": self.rev,
            "eid": f"evt_{self.rev:08d}",
            **data,
        }

    def save(self, op, **data):
        r = run(self.change(op, **data), True)
        self.rev = r["rev"]
        return r

    def view(self, **data):
        return run({"op": "show", "db": self.db, **data})

    def export(self, fmt, filename="view", **kwargs):
        return {
            "op": "export",
            "db": self.db,
            "uid": self.uid,
            "rev": self.rev,
            "format": fmt,
            "start": FIRST,
            "days": 7,
            "out": str(self.root / (filename + "." + fmt)),
            **kwargs,
        }

    def report(self):
        return run(
            {"op": "report", "db": self.db, "start": FIRST, "days": 7, "detail": True}
        )

    def test_fresh_process_resume_and_preview(self):
        q = {
            "op": "create",
            "db": self.db,
            "tz": "UTC",
            "date": FIRST,
            "origin": "short",
        }
        self.assertEqual(self.cli(q, False)["mode"], "preview")
        self.assertFalse(self.path.exists())
        made = self.cli(q)
        self.assertEqual(self.cli(q, success=False)["error"], "exists")
        self.uid, self.rev = made["uid"], 1
        if os.name == "posix":
            self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        for stage in ("field", "evening", "trial"):
            self.rev = self.cli(self.change("phase", date=FIRST, stage=stage))["rev"]
            self.assertEqual(self.cli({"op": "show", "db": self.db})["stage"], stage)
        self.assertEqual(
            self.cli(self.change("plan", date=FIRST, plan=PLAN))["version"], 1
        )
        self.assertEqual(self.view(rev=2)["stage"], "field")
        self.assertEqual(self.view()["plan"], PLAN)

    def test_revision_and_replay(self):
        self.new()
        q = self.change("mark", lever="a", date=FIRST, status="partial")
        before = self.path.read_bytes()
        self.assertEqual(run(q)["mode"], "preview")
        self.assertEqual(before, self.path.read_bytes())
        self.assertEqual(run(q, True)["rev"], 2)
        self.assertEqual(run(q, True)["mode"], "replay")
        for changes, code in (
            ({"status": "done"}, "eid_reuse"),
            ({"eid": "second_event"}, "stale"),
            ({"uid": "a"}, "uid"),
            ({"rev": True}, "integer"),
        ):
            with self.assertRaisesRegex(ValueError, code):
                run({**q, **changes}, True)
        self.assertEqual(self.view()["rev"], 2)

    def test_two_real_writers(self):
        self.new()

        def attempt(n):
            q = self.change(
                "mark", lever="a", date=FIRST, status="done", eid=f"parallel_{n}"
            )
            p = subprocess.run(
                [sys.executable, "-B", str(ROOT / "scripts" / "reset.py"), "--commit"],
                capture_output=True,
                input=json.dumps(q).encode(),
                timeout=20,
                check=False,
            )
            return json.loads(p.stdout)

        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            rs = list(pool.map(attempt, [1, 2]))
        self.assertCountEqual(
            [r.get("mode", r.get("error")) for r in rs], ["saved", "stale"]
        )
        self.assertEqual(self.view()["rev"], 2)

    def test_versions_pause_close_and_backfill(self):
        self.new()
        self.save("mark", date=FIRST, lever="a", status="done")
        self.save(
            "review", decision="keep", result="可行", date=FIRST, check="周三看卡片"
        )
        self.assertEqual(self.view()["version"], 1)
        edited = copy.deepcopy(PLAN)
        edited["levers"][0]["id"] = "b"
        self.save(
            "review",
            decision="tune",
            result="有反馈",
            date="2024-02-28",
            check="周五验收",
            plan=edited,
        )
        self.save("mark", date="2024-02-27", lever="a", status="minimum")
        self.save("review", decision="pause", date="2024-02-29", result="暂缓")
        self.assertEqual(self.view()["stage"], "paused")
        with self.assertRaisesRegex(ValueError, "not_planned"):
            self.save("mark", date="2024-03-01", lever="b", status="done")
        self.save("plan", date="2024-03-02", plan=PLAN)
        self.save("review", decision="close", date="2024-03-03", result="完成")
        with self.assertRaisesRegex(ValueError, "closed"):
            self.save("plan", date="2024-03-04", plan=PLAN)
        g = self.report()["groups"]
        self.assertEqual(
            [(r["version"], r["lever"], r["planned"]) for r in g],
            [(1, "a", 2), (2, "b", 1), (3, "a", 1)],
        )
        self.assertEqual(self.view(rev=3)["check"], "周三看卡片")
        self.assertEqual(self.view()["stage"], "closed")
        with self.assertRaisesRegex(ValueError, "closed"):
            self.save("mark", date="2024-02-28", lever="b", status="done")

    def test_no_retroactive_swallow(self):
        self.new()
        self.save("mark", date="2024-02-29", lever="a", status="done")
        for date in ("2024-02-28", "2024-02-29"):
            with self.assertRaisesRegex(ValueError, "recorded_day"):
                self.save("review", date=date, result="暂停", decision="pause")
        self.assertEqual(self.view()["rev"], 2)

    def test_missing_excused_and_correction(self):
        self.new()
        for i, s in enumerate(["excused", "done", "partial", "missed"]):
            self.save("mark", date=f"2024-02-{26 + i}", lever="a", status=s)
        with self.assertRaisesRegex(ValueError, "stale_correction"):
            self.save("correct", date=FIRST, lever="a", was="done", status="unknown")
        self.save(
            "correct", date="2024-02-28", lever="a", was="partial", status="minimum"
        )
        self.save(
            "correct", date="2024-02-29", lever="a", was="missed", status="unknown"
        )
        g = self.report()["groups"][0]
        self.assertEqual(
            g["counts"], {"done": 1, "excused": 1, "minimum": 1, "unknown": 4}
        )
        self.assertEqual(g["opportunities"], 6)
        self.assertEqual(self.view()["rev"], 7)

    def test_rejected_input_no_leak(self):
        for raw in (
            b'{"op":"show","op":"secret"}',
            b"\xff",
            b"NaN",
            b"[" * 2000,
            b" " * 131073,
            {
                "op": "create",
                "tz": "UTC",
                "db": self.db,
                "date": FIRST,
                "diary": "secret",
            },
        ):
            r = self.cli(raw, success=False)
            self.assertEqual(list(r), ["error"])
            self.assertNotIn("secret", str(r))
        self.assertFalse(self.path.exists())

    def test_invalid_actions_and_zone(self):
        for bad in (
            {"days": [True]},
            {"days": [0]},
            {"days": [2, 2]},
            {"days": []},
            {"task": "\nfoo"},
            {"task": "\ud800"},
            {"id": "1a"},
            {"cue": "x" * 161},
        ):
            p = copy.deepcopy(PLAN)
            p["levers"][0].update(bad)
            with self.assertRaises(ValueError):
                self.new(plan=p)
        self.assertFalse(self.path.exists())
        for key, val in (
            ("tz", "Fake/Zone"),
            ("date", "2024-02-30"),
            ("date", "20240101"),
        ):
            q = {"op": "create", "tz": "UTC", "db": self.db, "date": FIRST}
            q[key] = val
            with self.assertRaises(ValueError):
                run(q, True)

    def test_unscheduled_future_and_bad_window(self):
        p = copy.deepcopy(PLAN)
        p["levers"][0]["days"] = [1]
        self.new(plan=p)
        for date in ("2024-02-27", "2024-02-25", "2200-01-01"):
            with self.assertRaises(ValueError):
                self.save("mark", lever="a", date=date, status="done")
        for length in (0, -1, 94, True, 1.5):
            with self.assertRaises(ValueError):
                run(self.export("csv", days=length))

    def test_corruption_is_not_reinitialized(self):
        self.new()
        self.save("mark", lever="a", date=FIRST, status="done")
        db = sqlite3.connect(self.db)
        try:
            db.execute("DELETE FROM events WHERE seq=2")
            db.commit()
        finally:
            db.close()
        self.assertEqual(
            self.cli({"op": "show", "db": self.db}, success=False)["error"],
            "bad_stream",
        )
        self.assertTrue(self.path.exists())

    def test_unsupported_schema(self):
        self.new()
        db = sqlite3.connect(self.db)
        try:
            db.execute("PRAGMA user_version=999")
        finally:
            db.close()
        with self.assertRaisesRegex(ValueError, "schema"):
            self.view()

    def test_markdown_plan_is_readable_and_actions_come_first(self):
        self.new()
        q = self.export("md")
        run(q, True)
        page = Path(q["out"]).read_text(encoding="utf8")
        self.assertNotIn(chr(96), page)
        self.assertLess(page.index("- [ ]"), page.index(PLAN["year"]))
        self.assertIn("**忙时** 圈词", page)

    def test_markdown_handles_literal_markup_as_inert_text(self):
        from reset import inline

        for raw in ("![x](https://example.org)", "<img src=x>", "@name", "x | y",
                    "www.example.org", "[x]", "#42", chr(96) * 3 + "html"):
            fence = chr(96) * (1 + max((len(x) for x in re.findall(chr(96) + "+", raw)), default=0))
            self.assertEqual(inline(raw), fence + " " + raw + " " + fence)

    def test_new_file_and_link_boundaries(self):
        self.new()
        q = self.export("md")
        out = Path(q["out"])
        run(q)
        self.assertFalse(out.exists())
        result = run(q, True)
        self.assertEqual(result["sha256"], hashlib.sha256(out.read_bytes()).hexdigest())
        self.assertEqual(out.read_text(encoding="utf8").count("- [ ]"), 7)
        with self.assertRaises(ValueError):
            run(q, True)
        if os.name == "posix":
            link = self.root / "via.md"
            link.symlink_to(out)
            with self.assertRaises(ValueError):
                run({**q, "out": str(link)}, True)
            os.chmod(self.path, 0o644)
            with self.assertRaisesRegex(ValueError, "private_db"):
                self.view()

    def test_without_db_calendar(self):
        q = {
            "op": "export",
            "tz": "Asia/Taipei",
            "format": "ics",
            "out": str(self.root / "a.ics"),
            "start": FIRST,
            "days": 1,
            "options": {"reset": {"avoid": "11:00"}},
        }
        self.assertEqual(self.cli(q)["count"], 1)
        self.assertIn(b"DTSTART:20240226T030000Z", Path(q["out"]).read_bytes())
        self.assertEqual(len(list(self.root.iterdir())), 1)

    def sheet(self):
        q = self.export("csv")
        run(q, True)
        path = Path(q["out"])
        data = list(csv.reader(io.StringIO(path.read_text(encoding="utf-8-sig"))))
        data[1][2], data[2][2] = "完成", "保底"
        return path, data, self.change("import", file=str(path))

    def fill(self, path, data):
        with path.open("w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows(data)

    def test_import_fingerprint_and_no_duplicate_credit(self):
        self.new()
        path, data, q = self.sheet()
        self.fill(path, data)
        preview = self.cli(q, False)
        self.assertEqual(preview["new"], 2)
        self.assertEqual(self.view()["rev"], 1)
        self.assertEqual(self.cli(q, success=False)["error"], "fingerprint")
        q["sha256"] = preview["sha256"]
        self.fill(path, data[:-1])
        with self.assertRaisesRegex(ValueError, "fingerprint"):
            run(q, True)
        self.fill(path, data)
        self.rev = self.cli(q)["rev"]
        self.assertEqual(run(q, True)["mode"], "replay")
        self.assertEqual(
            run(self.change("import", file=str(path), sha256=q["sha256"]), True)[
                "mode"
            ],
            "unchanged",
        )
        self.assertEqual(
            self.report()["groups"][0]["counts"],
            {"done": 1, "minimum": 1, "unknown": 5},
        )

    def test_conflicting_import_is_atomic(self):
        self.new()
        self.save("mark", date="2024-02-27", lever="a", status="missed")
        path, data, q = self.sheet()
        for i, v, code in (
            (1, "· 错题", "task_mismatch"),
            (4, "2", "old_grid"),
            (2, "保底", "conflict"),
        ):
            modified = copy.deepcopy(data)
            modified[2][i] = v
            self.fill(path, modified)
            with self.assertRaisesRegex(ValueError, code):
                run(
                    {**q, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}, True
                )
            self.assertEqual(self.view()["rev"], 2)
        self.fill(path, [data[0], data[1], data[1]])
        with self.assertRaisesRegex(ValueError, "duplicate_row"):
            run(q)

    def test_old_sheet_and_stale_export(self):
        self.new()
        path, data, _ = self.sheet()
        self.fill(path, data)
        old = self.export("ics", options={"tasks": {"a": "09:00"}})
        self.save(
            "review",
            date="2024-02-27",
            decision="tune",
            result="需要调整",
            plan={**PLAN, "guard": "不熬夜"},
            check="下一次再看",
        )
        with self.assertRaisesRegex(ValueError, "old_grid"):
            run(self.change("import", file=str(path)))
        with self.assertRaisesRegex(ValueError, "stale"):
            run(old, True)
        self.assertFalse(Path(old["out"]).exists())

    def test_entry_and_relative_links(self):
        entry = (ROOT / "SKILL.md").read_text(encoding="utf8")
        front = entry.split("---")[1]
        self.assertIn("name: life-reset", front.splitlines())
        self.assertIn("人生重启训练", front)
        self.assertLessEqual(len(front.split("description: ")[1]), 1024)
        for f in [ROOT / "SKILL.md", *(ROOT / "references").glob("*.md")]:
            for dest in re.findall(
                r"\]\((?!https?://)([^)]+)\)", f.read_text(encoding="utf8")
            ):
                self.assertTrue((f.parent / dest).is_file(), dest)

    def test_coach_display_and_invocation(self):
        ui = (ROOT / "agents" / "openai.yaml").read_text(encoding="utf8")
        self.assertIn('display_name: "人生重启训练 · Life Reset"', ui)
        self.assertRegex(ui, r'default_prompt: "[^\n"]*\$life-reset\b')

    def test_retracted_must_not_come_back_from_a_sheet(self):
        self.new()
        self.save("mark", date=FIRST, lever="a", status="done")
        q = self.export("csv")
        run(q, True)
        self.save("correct", date=FIRST, lever="a", status="unknown", was="done")
        with self.assertRaisesRegex(ValueError, "retracted"):
            run(self.change("import", file=q["out"]))
        self.save("mark", date=FIRST, lever="a", status="minimum")
        self.assertEqual(self.report()["rows"][0]["status"], "minimum")

    def test_explicit_import_window_and_detail(self):
        self.new()
        path, data, q = self.sheet()
        self.fill(path, data)
        with self.assertRaisesRegex(ValueError, "outside_window"):
            run({**q, "start": FIRST, "days": 1})
        r = run(q)
        self.assertEqual(
            r["changes"][0], {"date": FIRST, "lever": "a", "status": "done"}
        )

    def test_typo_cannot_block_all_future_reviews(self):
        self.new()
        with self.assertRaisesRegex(ValueError, "future"):
            self.save(
                "review",
                decision="keep",
                date="2199-01-01",
                result="误填",
                check="下周",
            )
        self.assertEqual(self.view()["rev"], 1)

    def test_invalid_xml_character_before_any_write(self):
        p = copy.deepcopy(PLAN)
        p["levers"][0]["task"] = "A\uffff"
        with self.assertRaisesRegex(ValueError, "text"):
            self.new(plan=p)

    def test_receipt_names_target_version(self):
        self.new()
        self.save(
            "review",
            decision="tune",
            date="2024-02-27",
            result="调整",
            check="下周",
            plan={**PLAN, "guard": "不挪通勤"},
        )
        self.assertEqual(
            self.save("mark", date=FIRST, lever="a", status="done")["target_version"], 1
        )

    def test_no_open_checkbox_for_excused(self):
        self.new()
        self.save("mark", date=FIRST, lever="a", status="excused")
        out = self.export("md")
        run(out, True)
        self.assertEqual(Path(out["out"]).read_text(encoding="utf8").count("- [ ]"), 6)

    def test_retractions_do_not_pollute_reused_lever_across_versions(self):
        self.new()
        self.save("mark", date=FIRST, lever="a", status="done")
        self.save("correct", date=FIRST, lever="a", was="done", status="unknown")
        edited = copy.deepcopy(PLAN)
        edited["levers"][0]["task"] = "试讲"
        self.save(
            "review",
            date=FIRST,
            decision="tune",
            plan=edited,
            result="换法",
            check="下周检查",
        )
        path, data, q = self.sheet()
        self.fill(path, data)
        self.assertEqual(run(q)["new"], 2)

    def test_change_effective_tomorrow(self):
        from unittest.mock import PropertyMock, patch

        from ledger import Ledger

        self.new()
        with patch.object(
            Ledger, "today", new_callable=PropertyMock, return_value=FIRST
        ):
            self.save(
                "review", date="2024-02-27", decision="close", result="明日起结束"
            )
            self.save("mark", date=FIRST, lever="a", status="done")
        self.assertEqual(self.report()["groups"][0]["counts"], {"done": 1})

    def test_target_version_survives_retry(self):
        self.new()
        self.save(
            "review",
            date="2024-02-27",
            decision="tune",
            plan={**PLAN, "month": "新产物"},
            result="改变",
            check="下周再看",
        )
        q = self.change("mark", date=FIRST, lever="a", status="minimum")
        self.assertEqual(run(q, True)["target_version"], 1)
        self.assertEqual(run(q, True)["target_version"], 1)

    def test_private_trial_handoff_needs_no_annual_plan(self):
        self.new(active=False)
        self.save("phase", stage="trial", date=FIRST, check="下个班次看有无空档")
        self.assertEqual(self.view()["check"], "下个班次看有无空档")
        self.assertIsNone(self.view()["plan"])
        self.save(
            "progress",
            date=FIRST,
            done=[
                "ground",
                "complaints",
                "actions",
                "truth",
                "five",
                "ten",
                "lifetime",
                "example",
                "identity",
                "reason",
                "shield",
                "lens",
                "belief",
                "week",
            ],
        )
        self.save("phase", stage="field", date=FIRST)
        self.assertEqual(self.view()["check"], "下个班次看有无空档")
        self.save("phase", stage="field", date=FIRST, check=None)
        self.assertIsNone(self.view()["check"])

    def test_short_calendar_warns_about_omitted_weekday(self):
        self.new()
        q = self.export(
            "ics",
            days=1,
            options={"tasks": {"a": "09:30"}, "review": {"weekday": 7, "at": "20:00"}},
        )
        r = run(q)
        self.assertEqual(r["count"], 1)
        self.assertEqual(r["coverage"], {"task/a": 1, "review": 0})
