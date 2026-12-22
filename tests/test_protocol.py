"""Strict reset protocol, tested with local synthetic inputs only."""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "skills" / "life-reset"
sys.path.insert(0, str(ROOT / "scripts"))
from reset import run

DATE = "2024-02-26"
ACTION = {
    "id": "a",
    "task": "记录",
    "days": [1, 2],
    "cue": "早餐后五分钟",
    "minimum": "圈词",
    "proof": "留一个词",
}
SINGLE = {"year": "年成果", "month": "月项目", "guard": "不挪睡眠", "levers": [ACTION]}
PLAN = {**SINGLE, "levers": [ACTION, {**ACTION, "id": "b", "task": "回看"}]}

MORNING = [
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
]
FIELD = [
    "avoid",
    "replay",
    "direction",
    "priority",
    "protect",
    "energy",
    "role",
    "safety",
    "small",
]
EVENING = ["cause", "pattern", "anti", "vision", "year", "month", "tomorrow", "guard"]


class ProtocolTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = str(Path(tmp.name) / "reset.db")
        self.create = {"op": "create", "db": self.db, "tz": "UTC", "date": DATE}

    def new(self, **kw):
        r = run({**self.create, **kw}, True)
        self.uid, self.rev = r["uid"], r["rev"]

    def request(self, op, **kw):
        return {
            "op": op,
            "db": self.db,
            "uid": self.uid,
            "rev": self.rev,
            "eid": f"step-{self.rev:04d}",
            "date": DATE,
            **kw,
        }

    def save(self, op, **kw):
        r = run(self.request(op, **kw), True)
        self.rev = r["rev"]
        return r

    def view(self, **kw):
        return run({"op": "show", "db": self.db, **kw})

    def test_bare_create_cannot_launch(self):
        with self.assertRaises(ValueError):
            run({**self.create, "plan": PLAN}, True)
        self.assertFalse(Path(self.db).exists())

    def test_phase_cannot_skip(self):
        self.new()
        with self.assertRaises(ValueError):
            self.save("phase", stage="evening")

    def test_trial_cannot_launch(self):
        self.new()
        self.save("phase", stage="trial")
        with self.assertRaises(ValueError):
            self.save("plan", plan=PLAN)

    def progress(self, *steps):
        return self.save("progress", done=list(steps))

    def reach_evening(self):
        self.progress(*MORNING)
        self.progress(*FIELD)

    def test_full_progress_is_ordered_and_can_resume(self):
        self.new()
        before = self.view()["protocol"]
        self.assertEqual(before["origin"], "full")
        self.assertEqual(before["next"], "morning")
        self.assertEqual(len(before["pending"]), 32)
        self.assertFalse(before["complete"])
        self.progress("ground", "complaints")
        self.save("phase", stage="trial", check="明早再看")
        self.assertEqual(self.view()["protocol"]["next"], "morning")
        self.assertEqual(self.view()["protocol"]["done"], ["ground", "complaints"])
        self.progress(*MORNING[2:])
        self.assertEqual(self.view()["stage"], "field")
        self.assertEqual(self.view()["check"], "明早再看")
        self.save("phase", stage="field", check=None)
        self.assertIsNone(self.view()["check"])
        self.progress(*(key for key in FIELD if key != "replay"))
        self.assertEqual(self.view()["protocol"]["pending"][0], "replay")
        with self.assertRaisesRegex(ValueError, "stage_order"):
            self.progress("pattern")
        self.progress("replay")
        self.assertEqual(self.view()["protocol"]["next"], "evening")
        self.progress(*EVENING)
        self.progress("link")
        p = self.view()["protocol"]
        self.assertTrue(p["complete"])
        self.assertEqual(p["waived"], [])
        self.assertIsNone(p["next"])
        self.assertEqual(p["done"], before["pending"])
        with self.assertRaisesRegex(ValueError, "tomorrow"):
            self.save("plan", plan=SINGLE)
        self.assertEqual(self.save("plan", plan=PLAN)["version"], 1)
        self.assertEqual(self.view()["protocol"], p)
        self.assertEqual(self.view(rev=1)["protocol"], before)
        self.save(
            "review",
            decision="tune",
            result="只够一个动作",
            check="下周看记录",
            plan=SINGLE,
        )
        self.save("review", decision="pause", result="休息")
        self.save("plan", plan=SINGLE)
        self.assertEqual(self.view()["protocol"], p)
        self.assertEqual(self.view()["version"], 3)

    def test_anything_waived_stays_incomplete(self):
        self.new()
        self.save("progress", done=[k for k in MORNING if k != "ten"], waive=["ten"])
        self.progress(*FIELD)
        self.progress(*EVENING)
        self.progress("link")
        with self.assertRaisesRegex(ValueError, "tomorrow"):
            self.save("plan", plan=SINGLE)
        self.save("plan", plan=PLAN)
        p = self.view()["protocol"]
        self.assertFalse(p["complete"])
        self.assertEqual(p["waived"], ["ten"])
        self.assertNotIn("ten", p["done"])
        self.assertEqual(p["pending"], [])

    def test_specific_waiver_can_shorten_tomorrow(self):
        self.new(origin="full")
        self.reach_evening()
        self.progress(*(k for k in EVENING if k != "tomorrow"))
        with self.assertRaisesRegex(ValueError, "unfinished"):
            self.save("plan", plan=PLAN)
        self.save("progress", waive=["tomorrow"])
        self.progress("link")
        self.save("plan", plan=SINGLE)
        self.assertEqual(self.view()["protocol"]["waived"], ["tomorrow"])
        self.assertFalse(self.view()["protocol"]["complete"])

    def test_step_input_closed_to_payload_and_ambiguity(self):
        self.new()
        for inputs in (
            {},
            {"done": [], "waive": []},
            {"done": "ground"},
            {"done": [["ground"]]},
            {"done": ["private-answer"]},
            {"done": [None]},
            {"done": ["ground", "ground"]},
            {"done": ["ground"], "waive": ["ground"]},
            {"done": ["ground"], "check": "not an allowed answer"},
            {"done": ["ground", "avoid"]},
            {"waive": ["ground", "complaints", "identity", "lens", "avoid"]},
            {"waive": ["avoid"]},
            {"done": ["ground"], "date": "2024-02-25"},
        ):
            with self.subTest(inputs=inputs), self.assertRaises(ValueError):
                self.save("progress", **inputs)
        self.assertEqual(self.view()["rev"], 1)
        self.assertNotIn(b"private-answer", Path(self.db).read_bytes())

    def test_replay_duplicate_and_partial_commit(self):
        self.new()
        q = self.request("progress", done=["ground"])
        self.assertEqual(run(q)["mode"], "preview")
        self.assertEqual(self.view()["protocol"]["done"], [])
        self.rev = run(q, True)["rev"]
        self.assertEqual(run(q, True)["mode"], "replay")
        with self.assertRaisesRegex(ValueError, "eid_reuse"):
            run({**q, "done": ["ten"]}, True)
        with self.assertRaisesRegex(ValueError, "not_pending"):
            self.progress("identity", "ground")
        with self.assertRaisesRegex(ValueError, "not_pending"):
            self.save("progress", waive=["ground"])
        self.assertEqual(self.view()["protocol"]["done"], ["ground"])
        self.assertEqual(self.view()["rev"], 2)

    def test_progress_never_records_tomorrow(self):
        from unittest.mock import PropertyMock, patch

        from ledger import Ledger

        self.new()
        with patch.object(
            Ledger, "today", new_callable=PropertyMock, return_value=DATE
        ):
            with self.assertRaisesRegex(ValueError, "future"):
                self.save("progress", date="2024-02-27", done=["ground"])
            self.assertEqual(self.view()["rev"], 1)
        self.save("progress", date="2024-02-27", done=["ground"])
        self.assertEqual(self.view()["protocol"]["done"], ["ground"])

    def test_only_explicit_sources_can_activate(self):
        for inputs in (
            {"origin": "existing"},
            {"origin": "unknown"},
            {"origin": "legacy", "plan": PLAN},
            {"origin": None},
            {"origin": "full", "plan": PLAN},
        ):
            with self.subTest(inputs=inputs), self.assertRaises(ValueError):
                run({**self.create, **inputs}, True)
        self.new(origin="existing", plan=SINGLE)
        self.assertFalse(self.view()["protocol"]["complete"])
        self.assertEqual(self.view()["protocol"]["origin"], "existing")
        with self.assertRaisesRegex(ValueError, "phase"):
            self.progress("ground")

    def test_short_is_never_described_as_full(self):
        self.assertEqual(
            run({**self.create, "origin": "short", "plan": SINGLE})["stage"], "active"
        )
        self.new(origin="short")
        self.save("phase", stage="trial")
        self.save("plan", plan=SINGLE)
        self.assertEqual(self.view()["protocol"]["origin"], "short")
        self.assertFalse(self.view()["protocol"]["complete"])

    def test_legacy_running_not_backfilled_as_a_full_reset(self):
        from ledger import Ledger

        event = {"op": "create", "uid": "a" * 32, "date": DATE, "tz": "UTC"}
        active = Ledger()
        active.apply({**event, "plan": SINGLE})
        self.assertEqual(active.summary()["protocol"]["origin"], "legacy")
        old = Ledger()
        old.apply(event)
        old.apply({"op": "phase", "date": DATE, "stage": "evening"})
        self.assertEqual(old.summary()["protocol"]["next"], "morning")
        with self.assertRaisesRegex(ValueError, "unfinished"):
            old.apply({"op": "plan", "date": DATE, "plan": PLAN}, live=True)
        old.apply({"op": "plan", "date": DATE, "plan": SINGLE})
        self.assertEqual(old.summary()["protocol"]["origin"], "legacy")
        self.assertFalse(old.summary()["protocol"]["complete"])

    def test_historical_draft_can_take_new_progress(self):
        from ledger import Ledger

        old = Ledger()
        old.apply({"op": "create", "uid": "a" * 32, "date": DATE, "tz": "UTC"})
        old.apply({"op": "phase", "date": DATE, "stage": "field"})
        old.apply({"op": "progress", "date": DATE, "done": ["ground"]}, live=True)
        self.assertEqual(old.stage, "morning")
        self.assertEqual(old.summary()["protocol"]["pending"][0], "complaints")
        with self.assertRaisesRegex(ValueError, "unfinished"):
            old.apply({"op": "plan", "date": DATE, "plan": PLAN})

    def test_ten_alone_can_be_waived(self):
        self.new()
        self.save("progress", done=["five", "lifetime"], waive=["ten"])
        self.assertEqual(self.view()["protocol"]["waived"], ["ten"])

    def test_link_not_accepted_before_the_rest(self):
        self.new()
        self.reach_evening()
        with self.assertRaisesRegex(ValueError, "link_last"):
            self.progress("link")

    def test_two_distinct_weekdays_do_not_make_a_launch_day(self):
        self.new()
        self.reach_evening()
        self.progress(*EVENING)
        self.progress("link")
        split = {
            **PLAN,
            "levers": [{**a, "days": [i]} for i, a in enumerate(PLAN["levers"], 1)],
        }
        with self.assertRaisesRegex(ValueError, "tomorrow"):
            self.save("plan", plan=split)

    def test_progress_does_not_drop_trial_note(self):
        self.new()
        self.save("phase", stage="trial", check="周一回看")
        self.progress("ground")
        self.assertEqual(self.view()["check"], "周一回看")

    def test_reopen_pending_and_replay(self):
        self.new()
        self.progress("ground")
        q = self.request("reopen", step="ground", was="done")
        self.assertEqual(run(q, True)["stage"], "morning")
        self.assertEqual(run(q, True)["mode"], "replay")
        self.assertEqual(self.view()["protocol"]["pending"][0], "ground")

    def test_one_space_waiver_keeps_the_other_two(self):
        self.new()
        self.progress(*MORNING)
        self.save("progress", done=FIELD[:7], waive=["safety"])
        p = self.view()["protocol"]
        self.assertEqual(p["waived"], ["safety"])
        self.assertEqual(p["next"], "field")
        self.assertEqual(p["pending"][0], "small")
        self.progress("small")
        self.assertEqual(self.view()["stage"], "evening")

    def test_link_is_a_final_confirmation(self):
        self.new()
        self.reach_evening()
        with self.assertRaisesRegex(ValueError, "link_last"):
            self.progress(*EVENING, "link")
        self.progress(*EVENING[1:])
        with self.assertRaisesRegex(ValueError, "link_last"):
            self.save("progress", waive=["link"])
        self.progress("cause")
        self.progress("link")
        self.assertTrue(self.view()["protocol"]["complete"])

    def test_reopen_repairs_only_affected_claim_and_synthesis(self):
        self.new()
        self.save("phase", stage="trial", check="明天回看")
        self.save("progress", done=[k for k in MORNING if k != "ten"], waive=["ten"])
        self.progress(*FIELD)
        self.progress(*EVENING)
        self.progress("link")
        before = self.rev
        self.save("reopen", step="ten", was="waived")
        after = self.view()
        self.assertEqual(after["stage"], "morning")
        self.assertEqual(after["check"], "明天回看")
        self.assertEqual(after["protocol"]["pending"], ["ten", "link"])
        self.assertEqual(self.view(rev=before)["protocol"]["waived"], ["ten"])
        self.save("reopen", step="priority", was="done")
        self.assertEqual(
            self.view()["protocol"]["pending"], ["ten", "priority", "link"]
        )
        with self.assertRaisesRegex(ValueError, "stage_order"):
            self.progress("priority")
        self.progress("ten")
        self.assertEqual(self.view()["stage"], "field")
        self.progress("priority")
        with self.assertRaisesRegex(ValueError, "unfinished"):
            self.save("plan", plan=PLAN)
        self.progress("link")
        self.assertTrue(self.view()["protocol"]["complete"])
        self.save("plan", plan=PLAN)
        with self.assertRaisesRegex(ValueError, "phase"):
            self.save("reopen", step="ten", was="done")
        self.save("review", decision="pause", result="暂缓")
        with self.assertRaisesRegex(ValueError, "phase"):
            self.save("reopen", step="ten", was="done")

    def test_reopen_requires_current_revision_prior_status_and_no_answers(self):
        self.new()
        self.progress("ground")
        q = self.request("reopen", step="ground", was="done")
        for variant in (
            {"was": "waived"},
            {"was": "invalid"},
            {"step": "five"},
            {"check": "private"},
            {"step": ["ground"]},
            {"date": "2199-01-01"},
        ):
            with self.subTest(variant=variant), self.assertRaises(ValueError):
                run({**q, **variant}, True)
        self.assertEqual(run(q)["mode"], "preview")
        self.assertEqual(self.view()["protocol"]["done"], ["ground"])
        self.save("progress", done=["actions"], eid="another-revision")
        with self.assertRaisesRegex(ValueError, "stale"):
            run(q, True)
        self.assertEqual(self.view()["protocol"]["done"], ["ground", "actions"])

    def test_phase_check_legacy_omission_and_new_retention(self):
        from ledger import Ledger

        events = [
            {"op": "create", "uid": "a" * 32, "date": DATE, "tz": "UTC"},
            {"op": "phase", "stage": "trial", "date": DATE, "check": "旧的提示"},
            {"op": "phase", "stage": "field", "date": DATE},
        ]
        old = Ledger()
        for e in events:
            old.apply(e)
        self.assertIsNone(old.check)
        self.new()
        self.save("phase", stage="trial", check="先观察")
        q = self.request("phase", stage="morning")
        self.rev = run(q, True)["rev"]
        self.assertEqual(run(q, True)["mode"], "replay")
        self.assertEqual(self.view()["check"], "先观察")
        self.save("phase", stage="trial", check=None)
        self.assertIsNone(self.view()["check"])

    def test_first_day_matches_the_actual_schedule(self):
        self.new()
        self.reach_evening()
        self.progress(*EVENING)
        self.progress("link")
        second_day = {**PLAN, "levers": [{**a, "days": [2]} for a in PLAN["levers"]]}
        with self.assertRaisesRegex(ValueError, "tomorrow"):
            self.save("plan", plan=second_day)
        self.save("plan", date="2024-02-27", plan=second_day)
        self.assertEqual(self.view()["stage"], "active")
