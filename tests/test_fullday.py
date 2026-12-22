"""Full reset day follows the waking cycle, independent of JSON key order."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "skills" / "life-reset" / "scripts")
)
from agenda import build_ics

try:
    import icalendar
except ImportError:
    icalendar = None

NIGHT = {
    "write": "16:00",
    "avoid": "18:40",
    "replay": "21:10",
    "direction": "23:25",
    "priority": "01:20",
    "protect": "03:10",
    "energy": "05:35",
    "close": "07:00",
}

DAY = dict(
    zip(NIGHT, ("08:00", "11:00", "13:30", "15:15", "17:00", "19:30", "21:00", "21:30"))
)


def project(full_day, *, start="2026-12-31", days=2, tz="UTC", coverage=None, **extra):
    return build_ics(
        "a" * 32,
        0,
        tz,
        start,
        days,
        None,
        {"full_day": full_day, **extra},
        coverage=coverage,
    )


def values(raw, key):
    return [
        s[len(key) + 1 :]
        for s in raw.replace(b"\r\n ", b"").decode().split("\r\n")
        if s.startswith(key + ":")
    ]


class FullDay(unittest.TestCase):
    def test_space_to_write(self):
        with self.assertRaisesRegex(ValueError, "write_gap"):
            project(dict(DAY, avoid="08:14"))

    def test_space_to_observe(self):
        with self.assertRaisesRegex(ValueError, "replay_gap"):
            project(dict(DAY, avoid="08:15", replay="09:59"))

    def test_elapsed_time_and_manual_exceptions(self):
        overnight = dict(
            zip(
                DAY,
                (
                    "23:50",
                    "00:05",
                    "01:50",
                    "04:00",
                    "06:00",
                    "08:00",
                    "09:00",
                    "09:01",
                ),
            )
        )
        self.assertEqual(project(overnight)[1], 8)
        with self.assertRaisesRegex(ValueError, "write_gap"):
            project(dict(overnight, avoid="00:04"))
        with self.assertRaisesRegex(ValueError, "replay_gap"):
            project(dict(overnight, replay="01:49"))
        custom = {"reset": {"write": "08:00", "avoid": "08:01", "replay": "08:02"}}
        self.assertEqual(
            build_ics("b" * 32, 0, "UTC", "2026-12-31", 1, None, custom)[1], 3
        )

    def test_elapsed_time_dst(self):
        spring = dict(DAY, write="01:55", avoid="03:10", replay="04:55")
        local = {"tz": "America/New_York", "start": "2026-03-08", "days": 1}
        self.assertEqual(project(spring, **local)[1], 8)
        with self.assertRaisesRegex(ValueError, "write_gap"):
            project(dict(spring, avoid="03:09"), **local)
        with self.assertRaisesRegex(ValueError, "replay_gap"):
            project(dict(spring, replay="04:54"), **local)
        autumn = dict(DAY, write="00:30", avoid="00:45", replay="02:00")
        self.assertEqual(
            project(autumn, start="2026-11-01", tz="America/New_York")[1], 8
        )

    def test_once(self):
        coverage = {}
        raw, count = build_ics(
            "b" * 32,
            0,
            "UTC",
            "2026-12-31",
            1,
            None,
            {"once": ["08:00", "11:20"]},
            coverage=coverage,
        )
        self.assertEqual(count, 2)
        self.assertEqual(coverage, {"once": 2})
        self.assertEqual(values(raw, "SUMMARY"), ["个人时间"] * 2)
        self.assertEqual(values(raw, "DESCRIPTION"), ["个人时间"] * 4)
        self.assertEqual(values(raw, "CLASS"), ["PRIVATE"] * 2)
        self.assertEqual(len(set(values(raw, "UID"))), 2)
        self.assertNotIn(b"New Year Reset", raw)
        self.assertNotIn(b"life reset", raw.lower())
        self.assertNotIn(b"life-reset", raw.lower())
        self.assertNotIn("人生重启训练".encode(), raw)
        self.assertNotIn(b"RRULE", raw)
        self.assertNotIn("？", raw.decode())
        for times in [["08:00"], ["08:10", "08:00", "08:03"]]:
            raw, n = build_ics(
                "b" * 32, 0, "Asia/Taipei", "2026-12-31", 1, None, {"once": times}
            )
            self.assertEqual(n, len(times))
            self.assertEqual(
                values(raw, "DTSTART"),
                ["20261231T00" + t[3:] + "00Z" for t in sorted(times)],
            )

    def test_once_rejections(self):
        once = {"once": ["08:10"]}
        for obj, days, plan, error in [
            (once, 2, None, "once_scope"),
            (once, 1, {}, "once_scope"),
            ({**once, "questions": False}, 1, None, "once_scope"),
            ({**once, "questions": True}, 1, None, "once_scope"),
            ({**once, "full_day": DAY}, 1, None, "once_scope"),
            ({**once, "reset": {"replay": "10:00"}}, 1, None, "once_scope"),
            ({**once, "title": "private"}, 1, None, "fields"),
            ({"once": ["08:00", "08:00"]}, 1, None, "calendar_collision"),
            ({"once": ["08:00", "08:02", "08:04", "08:06"]}, 1, None, "once_count"),
            ({"once": []}, 1, None, "once_count"),
            ({"once": "08:00"}, 1, None, "once_count"),
            ({"once": [{"title": "private"}]}, 1, None, "invalid_clock"),
            ({"once": ["08:00\nDESCRIPTION:private"]}, 1, None, "invalid_clock"),
        ]:
            with (
                self.subTest(obj=obj, days=days, plan=plan),
                self.assertRaisesRegex(ValueError, error),
            ):
                build_ics("b" * 32, 0, "UTC", "2026-12-31", days, plan, obj)

    def test_once_clock_change(self):
        for start, at, error in [
            ("2026-03-08", "02:00", "nonexistent_time"),
            ("2026-11-01", "01:05", "ambiguous_time"),
        ]:
            coverage = {}
            with self.subTest(start=start), self.assertRaisesRegex(ValueError, error):
                build_ics(
                    "b" * 32,
                    0,
                    "America/New_York",
                    start,
                    1,
                    None,
                    {"once": ["00:05", at]},
                    coverage=coverage,
                )
            self.assertEqual(coverage, {})

    def test_night(self):
        coverage = {}
        raw, count = project(dict(reversed(list(NIGHT.items()))), coverage=coverage)
        self.assertEqual(count, 8)
        self.assertEqual(coverage, dict.fromkeys(NIGHT, 1))
        self.assertEqual(
            values(raw, "DTSTART"),
            [
                "20261231T160000Z",
                "20261231T184000Z",
                "20261231T211000Z",
                "20261231T232500Z",
                "20270101T012000Z",
                "20270101T031000Z",
                "20270101T053500Z",
                "20270101T070000Z",
            ],
        )
        self.assertNotIn("？", raw.decode())
        self.assertEqual(len(set(values(raw, "UID"))), 8)
        self.assertEqual(values(raw, "CLASS"), ["PRIVATE"] * 8)

    def test_documented_options(self):
        doc = (
            Path(__file__).resolve().parents[1]
            / "skills"
            / "life-reset"
            / "references"
            / "calendar.md"
        )
        blocks = doc.read_text(encoding="utf-8").split("\n\n")
        example = json.loads(
            next(block for block in blocks if block.startswith("    {"))
        )
        self.assertEqual(example, {"full_day": NIGHT, "questions": False})
        self.assertEqual(project(**example)[1], 8)

    def test_one_day_only_and_weekly(self):
        coverage = {}
        raw, count = project(
            DAY, days=1, review={"weekday": 7, "at": "07:50"}, coverage=coverage
        )
        self.assertEqual(count, 8)
        self.assertEqual(coverage, dict(dict.fromkeys(DAY, 1), review=0))
        self.assertTrue(all(t.startswith("20261231T") for t in values(raw, "DTSTART")))
        self.assertEqual(
            project(DAY, days=14, review={"weekday": 7, "at": "07:50"})[1], 10
        )

    def test_all_questions_and_energy(self):
        raw, _ = project(NIGHT, questions=True)
        prompts = values(raw, "DESCRIPTION")
        self.assertEqual(prompts[::2], prompts[1::2])
        self.assertEqual(len(set(prompts)), 8)
        self.assertTrue(all(p.count("？") == 1 for p in prompts))
        self.assertIn("有劲", prompts[12])
        self.assertIn("耗尽", prompts[12])
        self.assertTrue(all("？" not in v for v in values(raw, "SUMMARY")))
        self.assertTrue(all(len(s) <= 75 for s in raw.split(b"\r\n")))

    def test_fail_closed(self):
        for valueset, extra, error in [
            (None, {}, "fields"),
            ({}, {}, "fields"),
            ({**NIGHT, "task": "00:05"}, {}, "fields"),
            ({**NIGHT, "priority": "24:00"}, {}, "invalid_clock"),
            (NIGHT, {"days": 1}, "full_day_window"),
            (NIGHT, {"reset": {"avoid": "18:50"}}, "mixed_reset"),
            ({**NIGHT, "close": "16:00"}, {}, "calendar_collision"),
            ({**NIGHT, "energy": "06:00", "close": "04:00"}, {}, "full_day_order"),
            ({**NIGHT, "close": "18:30"}, {"days": 3}, "full_day_order"),
            ({**DAY, "replay": "10:20"}, {}, "full_day_order"),
            (NIGHT, {"review": {"weekday": 5, "at": "07:00"}}, "calendar_collision"),
        ]:
            with (
                self.subTest(valueset=valueset, extra=extra),
                self.assertRaisesRegex(ValueError, error),
            ):
                project(valueset, **extra)
        for missing in NIGHT:
            with (
                self.subTest(slot=missing),
                self.assertRaisesRegex(ValueError, "fields"),
            ):
                project({k: v for k, v in NIGHT.items() if k != missing})

    def test_overnight_dst(self):
        for start, clock, error in [
            ("2026-03-07", "02:15", "nonexistent_time"),
            ("2026-10-31", "01:15", "ambiguous_time"),
        ]:
            with self.subTest(start=start), self.assertRaisesRegex(ValueError, error):
                project(dict(NIGHT, priority=clock), start=start, tz="America/New_York")
        raw, _ = project(NIGHT, start="2026-03-07", tz="America/New_York")
        self.assertEqual(
            values(raw, "DTSTART")[4:6], ["20260308T062000Z", "20260308T071000Z"]
        )

    @unittest.skipUnless(icalendar, "optional icalendar parser")
    def test_external_parser(self):
        from zoneinfo import ZoneInfo

        raw, _ = project(NIGHT, tz="Asia/Taipei", questions=True)
        events = icalendar.Calendar.from_ical(raw).walk("VEVENT")
        self.assertEqual(len(events), 8)
        for event, (name, clock) in zip(events, NIGHT.items()):
            self.assertFalse(event.errors)
            local = event.decoded("DTSTART").astimezone(ZoneInfo("Asia/Taipei"))
            self.assertEqual(local.strftime("%H:%M"), clock, name)
            self.assertEqual(local.year, 2027 if clock < NIGHT["write"] else 2026)
            self.assertEqual(
                event.walk("VALARM")[0]["DESCRIPTION"], event["DESCRIPTION"]
            )


if __name__ == "__main__":
    unittest.main()
