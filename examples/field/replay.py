"""Replay two fictional examples and compare them with the published outputs.

Usage: python3 -B examples/field/replay.py /path/to/new-directory
Dependencies: openpyxl, defusedxml, icalendar, IANA time zone data.
"""

import argparse
import csv
import hashlib
import json
import subprocess
import sys
from datetime import timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import openpyxl
from icalendar import Calendar

HERE = Path(__file__).resolve().parent
WEEK = {"start": "2026-12-07", "days": 7}
STATES = ["完成", "", "免做", "免做", "免做"]
RESULT = "五次午休，一次发出询问，一次未知，三次因临时会议按约免做。"
CHECK = "12 月 18 日回看。若有两个早晨各发出一次询问就保留，否则重新检查时间。"


def verify(ok, label):
    if not ok:
        raise RuntimeError(label)


def plan(time):
    return {
        "year": "连续四周，每周至少四个工作日按时到家",
        "month": "根据实际答复，整理岗位作息和通勤时间对照表",
        "guard": "晚饭时间不处理求职消息。临时会议占满时段可免做。",
        "levers": [
            {
                "id": "ask",
                "task": "确认到岗要求",
                "days": [1, 2, 3, 4, 5],
                "cue": time + " 开始，最多 10 分钟",
                "minimum": "写下一句待确认的问题",
                "proof": "发出询问，回复另记",
            }
        ],
    }


def calendar_events(path, tz):
    events = Calendar.from_ical(path.read_bytes()).walk("VEVENT")
    verify(len(events) == len({event["UID"] for event in events}) == 8, "events")
    timeline = []
    for event in events:
        stamp = event.decoded("dtstart")
        local = stamp.astimezone(ZoneInfo(tz)).strftime("%Y-%m-%d %H:%M")
        (alarm,) = event.walk("VALARM")
        verify(
            alarm["ACTION"] == "DISPLAY" and alarm.decoded("trigger") == timedelta(),
            "alarm",
        )
        verify(alarm["DESCRIPTION"] == event["DESCRIPTION"], "description")
        verify(event.decoded("dtend") - stamp == timedelta(minutes=1), "duration")
        verify(
            event["CLASS"] == "PRIVATE" and event["TRANSP"] == "TRANSPARENT", "flags"
        )
        timeline.append([local, str(event["DESCRIPTION"])])
    return events, timeline


def read_grid(folder):
    with (folder / "week.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    book = openpyxl.load_workbook(folder / "week.xlsx", read_only=True)
    try:
        verify(book.sheetnames == ["行动"], "sheets")
        verify(
            rows
            == [
                [v if v is not None else "" for v in row] for row in book["行动"].values
            ],
            "CSV/XLSX rows",
        )
    finally:
        book.close()
    verify([row[2] for row in rows[1:]] == STATES, "statuses")
    code = rows[1][5]
    verify(
        code.startswith("P_") and all(row[5] == code for row in rows[1:]), "plan code"
    )
    # Each run creates a fresh fictional plan, so only its plan code varies.
    return [row[:5] for row in rows]


def run(skill, folder):
    def cli(request, commit=False):
        command = [sys.executable, "-B", "scripts/reset.py"]
        result = subprocess.run(
            command + (["--commit"] if commit else []),
            cwd=skill,
            input=json.dumps(request).encode(),
            stdout=subprocess.PIPE,
            check=False,
        )
        verify(result.returncode == 0, (request["op"], result.stdout))
        return json.loads(result.stdout)

    def write(request, expected):
        preview = cli(request)
        verify(preview["mode"] == "preview", request["op"])
        for field, value in expected.items():
            verify(preview[field] == value, field)
        if request["op"] in {"create", "export"}:
            destination = (
                request.get("db") if request["op"] == "create" else request["out"]
            )
            verify(not Path(destination).exists(), "preview created a file")
        if request["op"] == "import":
            digest = hashlib.sha256(Path(request["file"]).read_bytes()).hexdigest()
            verify(digest == preview["sha256"], "fingerprint")
            request = dict(request, sha256=digest)
        reply = cli(request, commit=True)
        mode = "written" if request["op"] == "export" else "saved"
        verify(reply["mode"] == mode, request["op"])
        for field, value in preview.items():
            if field != "mode":
                verify(reply[field] == value, field)
        if mode == "written":
            data = Path(request["out"]).read_bytes()
            verify(hashlib.sha256(data).hexdigest() == reply["sha256"], "export")
        print(request["op"], request.get("format", ""), "preview ->", mode)
        return reply

    folder.mkdir(mode=0o700)
    source = json.loads((HERE / "night.json").read_text(encoding="utf-8"))
    schedule = folder / "night.ics"
    slots = source["options"]["full_day"]
    write(
        dict(source, out=str(schedule)),
        {"count": 8, "coverage": dict.fromkeys(slots, 1)},
    )
    events, timeline = calendar_events(schedule, source["tz"])
    reference_events, reference_timeline = calendar_events(
        HERE / "night.ics", source["tz"]
    )
    dates = ["2027-01-05"] * 4 + ["2027-01-06"] * 4
    verify(
        [row[0] for row in timeline]
        == [date + " " + time for date, time in zip(dates, slots.values())],
        "local dates",
    )
    verify(timeline == reference_timeline, "published timeline")
    fields = ("SUMMARY", "SEQUENCE")
    verify(
        [[event[field] for field in fields] for event in events]
        == [[event[field] for field in fields] for event in reference_events],
        "published events",
    )

    db = str(folder / "example.db")
    created = write(
        {
            "op": "create",
            "db": db,
            "origin": "existing",
            "date": WEEK["start"],
            "tz": "Asia/Taipei",
            "plan": plan("12:20"),
        },
        {"rev": 1, "version": 1},
    )
    ref = {"db": db, "rev": 1, "uid": created["uid"]}
    for fmt in ("csv", "xlsx"):
        write(
            dict(
                op="export",
                **ref,
                **WEEK,
                format=fmt,
                out=str(folder / ("blank." + fmt)),
            ),
            {"count": 5},
        )
    book = openpyxl.load_workbook(folder / "blank.xlsx")
    for index, status in enumerate(STATES, 2):
        if status:
            book["行动"].cell(index, 3).value = status
    edited = folder / "edited.xlsx"
    book.save(edited)
    book.close()
    change = dict(op="import", **ref, **WEEK, file=str(edited), eid="week-one")
    changes = [
        {"date": "2026-12-" + d, "lever": "ask", "status": status}
        for d, status in (
            ("07", "done"),
            ("09", "excused"),
            ("10", "excused"),
            ("11", "excused"),
        )
    ]
    imported = write(change, {"new": 4, "rev": 2, "changes": changes})
    ref["rev"] = imported["rev"]
    report = dict(op="report", db=db, **WEEK, detail=True)
    observed = cli(report)
    (group,) = observed["groups"]
    verify(group["counts"] == {"done": 1, "excused": 3, "unknown": 1}, "counts")
    verify(group["planned"] == 5 and group["opportunities"] == 2, "opportunities")
    for fmt in ("csv", "xlsx"):
        path = folder / ("week." + fmt)
        write(dict(op="export", **ref, **WEEK, format=fmt, out=str(path)), {"count": 5})
        repeat = cli(
            dict(op="import", **ref, **WEEK, file=str(path), eid="repeat-" + fmt)
        )
        verify(repeat["mode"] == "unchanged" and not repeat["new"], "duplicate")
    verify(read_grid(folder) == read_grid(HERE), "published grid")

    review = dict(
        op="review",
        **ref,
        eid="move-to-morning",
        date="2026-12-14",
        decision="tune",
        plan=plan("08:10"),
        result=RESULT,
        check=CHECK,
    )
    write(review, {"rev": 3, "version": 2})
    current = cli({"op": "show", "db": db})
    verify(current["plan"] == plan("08:10") and current["check"] == CHECK, "new plan")
    prior = cli({"op": "show", "db": db, "rev": 2})
    verify(current["version"] == 2 and current["rev"] == 3, "current revision")
    verify(
        prior["plan"] == plan("12:20") and prior["version"] == 1 and prior["rev"] == 2,
        "prior plan",
    )
    after = cli(report)
    verify(
        after["rows"] == observed["rows"] and after["groups"] == observed["groups"],
        "history",
    )
    summary = {
        "timeline": timeline,
        "week": group,
        "review": current["last_review"],
        "version": current["version"],
        "cue": current["plan"]["levers"][0]["cue"],
        "check": current["check"],
    }
    expected = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    verify(summary == expected, "published results")
    (folder / "results.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        "OK: 8 local times, 5 rows, 4 marks, 1 unknown, plan v2, prior history intact"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New scratch directory")
    parser.add_argument(
        "--skill", type=Path, default=HERE.parents[1] / "skills" / "life-reset"
    )
    args = parser.parse_args()
    run(args.skill.resolve(strict=True), args.output.resolve())
