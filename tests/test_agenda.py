"""iCalendar contract and optional independent parser check."""

import json
import re
import sys
import unittest
from datetime import timedelta
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "skills" / "life-reset" / "scripts")
)
from agenda import _fold, _text, build_ics
from core import check_plan

try:
    import icalendar
except ImportError:
    icalendar = None


UID = "00abcdef" * 4
PLAN = check_plan(
    {
        "year": "私人目标",
        "month": "私人项目",
        "guard": "私人约束",
        "levers": [
            {
                "id": "hearing",
                "task": "私密任务",
                "cue": "私密线索",
                "days": [1, 2, 4],
                "minimum": "私密缩量",
                "proof": "私人证据",
            },
            {
                "id": "secret",
                "task": "私密内容",
                "cue": "私密日期",
                "days": [1, 7],
                "minimum": "私人约定",
                "proof": "个人邮箱",
            },
        ],
    }
)


def export(
    options, uid=UID, version=1, tz="Asia/Taipei", start="2026-12-14", days=7, plan=PLAN
):
    return build_ics(uid, version, tz, start, days, plan, options)


def values(raw, name):
    lines = raw.replace(b"\r\n ", b"").decode("utf8").split("\r\n")
    return [line[len(name) + 1 :] for line in lines if line.startswith(name + ":")]


class Agenda(unittest.TestCase):
    def test_docs_and_standalone(self):
        doc = (
            Path(__file__).resolve().parents[1]
            / "skills"
            / "life-reset"
            / "references"
            / "calendar.md"
        )
        example = json.loads(
            doc.read_text(encoding="utf8").split("```json\n")[1].split("```")[0]
        )
        raw, count = export({"reset": example["reset"]}, days=1, plan=None, version=0)
        self.assertEqual(count, 8)
        self.assertEqual(values(raw, "DTSTART")[0], "20261214T000000Z")
        self.assertEqual(values(raw, "DTEND")[-1], "20261214T133100Z")
        self.assertEqual(values(raw, "SEQUENCE"), ["0"] * 8)
        self.assertEqual(values(raw, "CLASS"), ["PRIVATE"] * 8)
        self.assertEqual(values(raw, "ACTION"), ["DISPLAY"] * 8)
        self.assertEqual(values(raw, "TRIGGER"), ["PT0S"] * 8)
        plan = {**PLAN, "levers": [{**PLAN["levers"][0], "id": "a"}]}
        self.assertEqual(export(example, plan=plan)[1], 12)

    def test_subset_and_limits(self):
        opts = {
            "tasks": {"hearing": {"2": "09:20", "4": "15:10"}, "secret": "22:00"},
            "review": {"weekday": 7, "at": "20:00"},
        }
        raw, count = export(opts)
        self.assertEqual(count, 5)
        self.assertEqual(
            values(raw, "DTSTART"),
            [
                "20261214T140000Z",
                "20261215T012000Z",
                "20261217T071000Z",
                "20261220T120000Z",
                "20261220T140000Z",
            ],
        )
        self.assertNotIn(b"RRULE", raw)
        _, count = export({"tasks": {"hearing": "00:00"}}, days=93)
        self.assertEqual(count, 41)

    def test_leap_and_year_end(self):
        args = {"review": {"weekday": 4, "at": "00:15"}}
        raw, _ = export(args, start="2024-02-29", days=1)
        self.assertEqual(values(raw, "DTSTART"), ["20240228T161500Z"])
        raw, _ = export({"reset": {"write": "23:59"}}, tz="UTC", start="2026-12-31")
        self.assertEqual(values(raw, "DTEND"), ["20270101T000000Z"])

    def test_relative_identity_and_privacy(self):
        opts = {"tasks": {"hearing": "13:00"}, "review": {"weekday": 2, "at": "15:30"}}
        raw, count = export(opts)
        self.assertEqual(count, 4)
        ids = values(raw, "UID")
        self.assertEqual(len(set(ids)), count)
        for value in ("私人", "私密", "个人邮箱", "hearing", "secret", "？", UID):
            self.assertNotIn(value.encode(), raw)
        again, _ = export(
            {**opts, "tasks": {"hearing": "14:30"}, "questions": True}, version=2
        )
        self.assertEqual(ids, values(again, "UID"))
        self.assertEqual(values(again, "SEQUENCE"), ["2"] * count)
        self.assertEqual(values(again, "SUMMARY"), values(raw, "SUMMARY"))
        self.assertTrue(all(s.endswith("？") for s in values(again, "DESCRIPTION")))
        separate, _ = export(opts, uid="3" * 32)
        self.assertFalse(set(ids) & set(values(separate, "UID")))

    def test_clock_changes(self):
        raw, _ = export(
            {"review": {"weekday": 1, "at": "09:00"}},
            start="2026-03-02",
            days=8,
            tz="America/New_York",
        )
        self.assertEqual(
            values(raw, "DTSTART"), ["20260302T140000Z", "20260309T130000Z"]
        )
        for date, clock, code in [
            ("2026-03-08", "02:30", "nonexistent_time"),
            ("2026-11-01", "01:15", "ambiguous_time"),
        ]:
            with self.subTest(date=date), self.assertRaisesRegex(ValueError, code):
                export({"reset": {"avoid": clock}}, tz="America/New_York", start=date)
        with self.assertRaisesRegex(ValueError, "nonexistent_time"):
            export(
                {"reset": {"energy": "12:00"}}, tz="Pacific/Apia", start="2011-12-30"
            )

    def test_invalid_parameters(self):
        for kwargs in (
            {"version": True},
            {"uid": "bad"},
            {"days": 0},
            {"days": 94},
            {"start": "2200-12-31"},
            {"start": "2026-02-29"},
            {"tz": "XX/XX"},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                export({"reset": {"write": "08:00"}}, **kwargs)

    def test_fail_closed(self):
        for opts in (
            None,
            {},
            {"questions": True},
            {"questions": "True", "reset": {"avoid": "13:10"}},
            {"review": {"weekday": True, "at": "12:30"}},
            {"review": {"weekday": 0, "at": "12:30"}},
            {"review": {"at": "12:30"}},
            {"reset": []},
            {"reset": {}},
            {"reset": {"review": "13:10"}},
            {"reset": {"avoid": "07:15", "write": "07:30"}},
            {"reset": {"close": "07:15", "write": "07:30"}},
            {"reset": {"close": "07:15", "avoid": "07:30"}},
            {"tasks": {"bad": "12:00"}},
            {"tasks": {"secret": {"3": "15:00"}}},
            {"tasks": {"secret": {}}},
            {"tasks": {"secret": 0}},
            {"tasks": {"secret": "08:30"}, "reset": {"write": "08:30"}},
            {"tasks": {"hearing": "08:30", "secret": "08:30"}},
            {"review": {"weekday": 1, "at": "10:00"}, "body": "sensitive"},
        ):
            with self.subTest(opts=opts), self.assertRaises(ValueError):
                export(opts)
        for s in (
            "9:00",
            "９９:００",
            "24:00",
            "12:03:15",
            "23:60",
            None,
            "09:20\nBEGIN:VEVENT",
        ):
            with (
                self.subTest(time=s),
                self.assertRaisesRegex(ValueError, "^invalid_clock$"),
            ):
                export({"reset": {"avoid": s}})
        with self.assertRaisesRegex(ValueError, "empty_calendar"):
            export({"review": {"weekday": 5, "at": "20:00"}}, days=1)
        with self.assertRaises(ValueError):
            export({"tasks": {"secret": "12:00"}}, plan=None)

    def test_utf8_wire(self):
        raw, _ = export({"questions": True, "reset": {"replay": "09:00"}})
        self.assertTrue(raw.endswith(b"END:VCALENDAR\r\n"))
        self.assertFalse(re.search(rb"(?<!\r)\n|\r(?!\n)", raw))
        self.assertIn(b"\r\n ", raw)
        for part in raw.split(b"\r\n"):
            self.assertLessEqual(len(part), 75)
            part.decode("utf8")
        sample = "中😀" * 26
        self.assertEqual(
            b"".join(piece.lstrip(b" ") for piece in _fold(sample)), sample.encode()
        )
        self.assertEqual(_text("A,B;C\\D\r\nE"), r"A\,B\;C\\D\nE")

    @unittest.skipUnless(icalendar, "optional icalendar parser")
    def test_external_parser(self):
        blob, count = export(
            {
                "questions": True,
                "reset": {"replay": "09:00"},
                "review": {"weekday": 7, "at": "18:00"},
            }
        )
        calendar = icalendar.Calendar.from_ical(blob)
        self.assertEqual(len(calendar.walk("VEVENT")), count)
        self.assertIn("无声录像", str(calendar.walk("VEVENT")[0]["DESCRIPTION"]))
        for event in calendar.walk("VEVENT"):
            self.assertFalse(event.errors)
            self.assertEqual(
                event.decoded("DTEND") - event.decoded("DTSTART"), timedelta(minutes=1)
            )
            self.assertEqual(event.decoded("DTSTART").utcoffset(), timedelta(0))
            self.assertEqual(len(event.walk("VALARM")), 1)
            alarm = event.walk("VALARM")[0]
            self.assertEqual(alarm.decoded("TRIGGER"), timedelta(0))
            self.assertEqual(alarm["DESCRIPTION"], event["DESCRIPTION"])


if __name__ == "__main__":
    unittest.main()
