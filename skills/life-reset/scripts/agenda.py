"""Bounded iCalendar projections. Never embed free-form coaching content."""

import re
from datetime import datetime, time, timedelta, timezone
from uuid import UUID, uuid5

from core import day, integer, keys, need, zone

_FULL_DAY = (
    "write",
    "avoid",
    "replay",
    "direction",
    "priority",
    "protect",
    "energy",
    "close",
)

_PROMPTS = {
    "write": "拿张纸写一行。最近哪件小事你又忍了下来？",
    "avoid": "看看手上这件事，它有没有帮你绕开另一件事？",
    "replay": "把过去两小时当成无声录像，旁人会猜你想得到什么？",
    "direction": "刚才那一步让你更接近写下的哪个周二？",
    "priority": "哪件重要的事，你一直当成没关系？",
    "protect": "今天有没有为了维持别人眼里的形象，放下自己真想做的事？",
    "energy": "今天什么时候最有劲，什么时候力气耗尽了？",
    "close": "翻回早上那页，今天哪件事让你改了想法或更确定了？",
    "task": "看看约好的那一步，现在可以从哪个动作开始？",
    "review": "翻到上次改的那一处，这周实际发生了什么？",
}


def _clock(s):
    need(
        isinstance(s, str) and re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", s),
        "invalid_clock",
    )
    return time(int(s[:2]), int(s[3:]))


def _utc(date, clock, tz):
    """Both folds must identify the same real instant. Never silently shift."""
    wall = datetime.combine(date, clock)
    candidates = set()
    for fold in (0, 1):
        stamp = wall.replace(tzinfo=tz, fold=fold).astimezone(timezone.utc)
        if stamp.astimezone(tz).replace(tzinfo=None) == wall:
            candidates.add(stamp)
    need(candidates, "nonexistent_time")
    need(len(candidates) == 1, "ambiguous_time")
    return candidates.pop()


def _full_day(slots, first, days):
    """Anchor one wall-clock cycle on write. Never guess a second midnight."""
    keys(slots, _FULL_DAY)
    clocks = {name: _clock(slots[name]) for name in _FULL_DAY}
    need(len(set(clocks.values())) == len(_FULL_DAY), "calendar_collision")
    previous = None
    for name, at in clocks.items():
        offset = int(at < clocks["write"])
        need(offset < days, "full_day_window")
        point = (offset, at)
        need(previous is None or point > previous, "full_day_order")
        previous = point
        yield first + timedelta(days=offset), at, name


def _times(options, plan, first, days):
    keys(options, (), ("once", "full_day", "reset", "tasks", "review", "questions"))
    if "once" in options:
        need(len(options) == 1 and plan is None and days == 1, "once_scope")
        times = options["once"]
        need(type(times) is list and 1 <= len(times) <= 3, "once_count")
        for i, clock in enumerate(sorted(_clock(at) for at in times), start=1):
            yield first, clock, "once", f"once/{i}", "个人时间"
        return
    need(type(options.get("questions", False)) is bool, "invalid_questions")
    if "full_day" in options:
        need("reset" not in options, "mixed_reset")
        reminders = _full_day(options["full_day"], first, days)
    elif "reset" in options:
        reset = options["reset"]
        keys(reset, (), _FULL_DAY)
        need(reset, "empty_reset")
        clocks = {slot: _clock(at) for slot, at in reset.items()}
        if "write" in clocks:
            need(clocks["write"] == min(clocks.values()), "write_order")
        if "close" in clocks:
            need(clocks["close"] == max(clocks.values()), "close_order")
        reminders = ((first, at, slot) for slot, at in clocks.items())
    else:
        reminders = ()
    for date, at, slot in reminders:
        yield (
            date,
            at,
            slot,
            slot,
            "留一点时间" if slot in ("write", "close") else "停一下",
        )

    weekly = []
    if "tasks" in options:
        tasks = options["tasks"]
        need(plan is not None and tasks, "tasks_require_plan")
        levers = {item["id"]: item for item in plan["levers"]}
        keys(tasks, (), levers.keys())
        for number, (key, lever) in enumerate(levers.items(), start=1):
            if key not in tasks:
                continue
            weekdays = {str(n) for n in lever["days"]}
            spec = tasks[key]
            if isinstance(spec, str):
                spec = dict.fromkeys(weekdays, spec)
            keys(spec, (), weekdays)
            need(spec, "empty_weekdays")
            for weekday, at in spec.items():
                weekly.append(
                    (
                        int(weekday),
                        _clock(at),
                        "task",
                        "task/" + key,
                        "个人时间 " + str(number),
                    )
                )
    if "review" in options:
        review = options["review"]
        keys(review, ("weekday", "at"))
        weekly.append(
            (
                integer(review["weekday"], 1, 7),
                _clock(review["at"]),
                "review",
                "review",
                "回看这一周",
            )
        )
    for offset in range(days):
        date = first + timedelta(days=offset)
        for weekday, at, kind, slot, title in weekly:
            if date.isoweekday() == weekday:
                yield date, at, kind, slot, title


def _text(s):
    return (
        s.replace("\\", "\\\\")
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\n", "\\n")
        .replace(",", "\\,")
        .replace(";", "\\;")
    )


def _fold(line):
    """Fold UTF-8 between code points, counting the continuation space."""
    buf = bytearray()
    for char in line:
        encoded = char.encode("utf-8")
        if len(buf) + len(encoded) > 75:
            yield bytes(buf)
            buf = bytearray(b" ")
        buf.extend(encoded)
    yield bytes(buf)


def _stamp(value):
    return value.strftime("%Y%m%dT%H%M%SZ")


def build_ics(uid, version, tz, start, days, plan, options, *, coverage=None):
    """Return (UTF-8 bytes, event count) with or without an execution plan."""
    need(isinstance(uid, str) and re.fullmatch("[a-f0-9]{32}", uid), "invalid_uid")
    namespace = UUID(hex=uid)
    integer(version, 0, 2147483647)
    first = day(start)
    integer(days, 1, 93)
    need((first + timedelta(days=days - 1)).year <= 2200, "date_range")
    local = zone(tz)
    events = {}
    slots = list(_times(options, plan, first, days))
    counts = {"task/" + key: 0 for key in options.get("tasks", {})}
    if "review" in options:
        counts["review"] = 0
    instants = {}
    for date, clock, kind, slot, title in slots:
        key = "once" if kind == "once" else slot
        counts[key] = counts.get(key, 0) + 1
        start_utc = _utc(date, clock, local)
        need(start_utc not in events, "calendar_collision")
        if "full_day" in options and kind in ("write", "avoid", "replay"):
            instants[kind] = start_utc
        event_id = uuid5(namespace, f"{date.isoformat()}/{slot}")
        prompt = _PROMPTS[kind] if options.get("questions", False) else title
        events[start_utc] = (event_id, _text(title), _text(prompt))
    if "full_day" in options:
        # Real elapsed time matters across midnight and clock changes.
        need(
            instants["avoid"] - instants["write"] >= timedelta(minutes=15), "write_gap"
        )
        need(instants["replay"] - instants["write"] >= timedelta(hours=2), "replay_gap")
    need(events, "empty_calendar")
    created = _stamp(datetime.now(timezone.utc))
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Personal Schedule//Local Calendar Export 1.0//ZH",
    ]
    for instant, (event_id, title, message) in sorted(events.items()):
        lines.extend(
            (
                "BEGIN:VEVENT",
                f"UID:{event_id}",
                f"DTSTAMP:{created}",
                f"SEQUENCE:{version}",
                "DTSTART:" + _stamp(instant),
                "DTEND:" + _stamp(instant + timedelta(minutes=1)),
                "CLASS:PRIVATE",
                "TRANSP:TRANSPARENT",
                "SUMMARY:" + title,
                "DESCRIPTION:" + message,
                "BEGIN:VALARM",
                "ACTION:DISPLAY",
                "TRIGGER:PT0S",
                "DESCRIPTION:" + message,
                "END:VALARM",
                "END:VEVENT",
            )
        )
    lines.append("END:VCALENDAR")
    blob = b"".join(part + b"\r\n" for line in lines for part in _fold(line))
    if coverage is not None:
        coverage.update(counts)
    return blob, len(events)
