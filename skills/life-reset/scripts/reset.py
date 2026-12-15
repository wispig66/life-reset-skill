#!/usr/bin/env python3
"""One request on stdin, one reply on stdout. See playbook/local.md."""

import argparse
import re
import sqlite3
import sys
from collections import Counter
from uuid import uuid4

from agenda import build_ics
from core import check_plan, dumps, integer, keys, label, loads, need, zone
from grid import build_grid, parse_grid
from ledger import Ledger, dates, due
from store import create, digest, journal, regular, target, write_new


def inline(s):
    # Restrict plain rendering to non-markup characters. Keep arbitrary input literal.
    if re.fullmatch(r"[a-zA-Z0-9\u3400-\u9fff ，。、：？！；（）「」《》–—·:]+", s):
        return s
    fence = "\x60" * (1 + max((len(t) for t in re.findall("\x60+", s)), default=0))
    return fence + " " + s + " " + fence


def markdown(plan, rows, tz, version, check):
    names = {
        "done": "完成",
        "minimum": "保底",
        "partial": "部分",
        "missed": "未做",
        "excused": "免做",
        "": "待记录",
    }
    lines = ["# 行动清单", "", f"第 {version} 版 · {tz}", ""]
    for r in rows:
        status = r["status"]
        box = "[x] " if status == "done" else ("[ ] " if not status else "")
        lines.append(
            f"- {box}{r['date']}  " + inline(r["task"]) + " · " + names[status]
        )
    for a in plan["levers"]:
        lines.extend(
            [
                "",
                "## " + inline(a["task"]),
                "",
                "- **时段** " + inline(a["cue"]),
                "- **完成** " + inline(a["proof"]),
                "- **忙时** " + inline(a["minimum"]),
            ]
        )
    lines.extend(
        [
            "",
            "## 这段时间要守住的事",
            "",
            "- **一年后** " + inline(plan["year"]),
            "- **本月** " + inline(plan["month"]),
            "- **底线** " + inline(plan["guard"]),
        ]
    )
    if check:
        lines.append("- **下次回看** " + inline(check))
    return ("\n".join(lines) + "\n").encode()


def projection(q, commit, state=None):
    required = ["op", "format", "start", "days", "out"]
    fmt, start, length = q["format"], q["start"], q["days"]
    need(fmt in ("ics", "csv", "xlsx", "md"), "format")
    path = target(q["out"])
    need(path.suffix.lower() == "." + fmt and not path.exists(), "output")
    window = list(dates(start, length))
    extra = ["options"] if fmt == "ics" else []
    entries, check = {}, None
    if state:
        keys(q, required + extra + ["db", "rev", "uid"])
        compare(state, q)
        need(
            state.stage == "active" and start >= state.periods[-1]["start"], "inactive"
        )
        uid, v, tz, plan = state.uid, state.version, state.tz, state.periods[-1]["plan"]
        entries, check = state.entries, state.check
    else:
        keys(q, required + extra + ["tz"], ["plan"])
        tz = q["tz"]
        zone(tz)
        plan = check_plan(q["plan"]) if "plan" in q else None
        uid, v = uuid4().hex, int(bool(plan))
    if fmt == "ics":
        coverage = {}
        blob, n = build_ics(
            uid, v, tz, start, length, plan, q["options"], coverage=coverage
        )
    else:
        need(plan, "no_plan")
        rows = [
            {
                "uid": uid,
                "version": v,
                "date": d,
                "lever": a["id"],
                "task": a["task"],
                "status": entries.get((d, a["id"]), ""),
            }
            for d in window
            for a in due(plan, d)
        ]
        n = len(rows)
        need(n, "empty_range")
        if fmt == "md":
            blob = markdown(plan, rows, tz, v, check)
        elif fmt == "xlsx" and not commit:
            from grid import _dependencies

            _dependencies()
            build_grid(rows, "csv")
        else:
            blob = build_grid(rows, fmt)
            need(parse_grid(blob, fmt) == rows, "roundtrip")
    result = {
        "mode": "written" if commit else "preview",
        "format": fmt,
        "count": n,
        "start": start,
        "end": window[-1],
        "tz": tz,
        "version": v,
    }
    if fmt == "ics":
        result["coverage"] = coverage
    if commit:
        write_new(path, blob)
        result.update(sha256=digest(blob), bytes=len(blob))
    return result


def batch(event, commit):
    keys(event, ("op", "file", "start", "days"), ("sha256",))
    window = set(dates(event["start"], event["days"]))
    path = target(event["file"])
    regular(path)
    fmt = path.suffix.lower()[1:]
    need(fmt in ("csv", "xlsx"), "format")
    with path.open("rb") as f:
        raw = f.read(2 * 1024 * 1024 + 1)
    fingerprint = digest(raw)
    need(not commit or fingerprint == event.get("sha256"), "fingerprint")
    rows = parse_grid(raw, fmt)
    need(all(r["date"] in window for r in rows), "outside_window")
    return fingerprint, rows


def reconcile(state, fingerprint, rows):
    need(state.stage == "active", "inactive")
    p = state.periods[-1]
    found, changes = set(), []
    for row in rows:
        d, k, status = row["date"], row["lever"], row["status"]
        need((d, k) not in found, "duplicate_row")
        found.add((d, k))
        need(
            row["uid"] == state.uid
            and row["version"] == state.version
            and d >= p["start"],
            "old_grid",
        )
        tasks = {a["id"]: a["task"] for a in due(p["plan"], d)}
        need(tasks.get(k) == row["task"], "task_mismatch")
        if not status:
            continue
        old = state.entries.get((d, k))
        need(old in (None, status), "conflict")
        if old is None:
            changes.append({"op": "mark", "date": d, "lever": k, "status": status})
    return {"op": "import", "marks": changes, "sha256": fingerprint}


def compare(state, q):
    need(q["uid"] == state.uid, "uid")
    need(integer(q["rev"], 1, 2147483647) == state.rev, "stale")


def mutate(q, commit):
    common = ("db", "uid", "rev", "eid")
    eid = label(q["eid"])
    need(re.fullmatch(r"[A-Za-z0-9_-]{8,64}", eid), "eid")
    event = {k: v for k, v in q.items() if k not in common}
    if event["op"] == "phase":
        keys(event, ("op", "date", "stage"), ("check",))
    incoming = batch(event, commit) if q["op"] == "import" else None
    with journal(target(q["db"]), write=commit) as (state, seen, append):
        need(q["uid"] == state.uid, "uid")
        rev = integer(q["rev"], 1, 2147483647)
        if eid in seen:
            seq, prior = seen[eid]
            if prior["op"] == "phase":
                prior = {key: value for key, value in prior.items() if key != "retain"}
            same = (
                (
                    prior.get("sha256") == incoming[0]
                    and all(prior.get(k) == event[k] for k in ("start", "days"))
                )
                if incoming
                else dumps(prior) == dumps(event)
            )
            need(rev == seq - 1 and same, "eid_reuse")
            metadata = {}
            if prior["op"] in ("mark", "correct"):
                p = state.period(prior["date"])
                if p and p["since_rev"] <= seq:
                    metadata["target_version"] = p["version"]
                else:
                    metadata["target_version"] = next(
                        old["version"]
                        for old in reversed(state.periods)
                        if old["since_rev"] <= seq and old["start"] <= prior["date"]
                    )
            return {
                **metadata,
                "mode": "replay",
                "applied_rev": seq,
                "rev": state.rev,
                "version": state.version,
            }
        compare(state, q)
        extra = {}
        if event["op"] == "phase" and "check" not in event:
            event["retain"] = True
        if incoming:
            event = {
                **reconcile(state, *incoming),
                "start": event["start"],
                "days": event["days"],
            }
            extra = {
                "sha256": incoming[0],
                "new": len(event["marks"]),
                "changes": [
                    {k: m[k] for k in ("date", "lever", "status")}
                    for m in event["marks"]
                ],
                "counts": dict(Counter(m["status"] for m in event["marks"])),
            }
            if not extra["new"]:
                return dict(mode="unchanged", rev=rev, **extra)
        state.apply(event, live=True)
        if q["op"] in ("mark", "correct"):
            extra.update(
                target_version=state.period(event["date"])["version"],
                date=event["date"],
                lever=event["lever"],
            )
        if commit:
            append(eid, event)
        return dict(
            mode="saved" if commit else "preview",
            rev=state.rev,
            version=state.version,
            stage=state.stage,
            **extra,
        )


def run(q, commit=False):
    need(type(q) is dict, "request")
    op = q["op"]
    if op == "create":
        path = target(q["db"])
        need(not path.exists(), "exists")
        keys(q, ("op", "db", "tz", "date"), ("plan", "check", "origin"))
        event = {"origin": "full", **q, "uid": uuid4().hex}
        del event["db"]
        state = Ledger()
        state.apply(event, live=True)
        if commit:
            create(path, event)
        return dict(
            mode="saved" if commit else "preview",
            rev=1,
            stage=state.stage,
            version=state.version,
            **({"uid": state.uid} if commit else {}),
        )
    if op == "show":
        keys(q, ("op", "db"), ("rev",))
        if "rev" in q:
            integer(q["rev"], 1, 2147483647)
        with journal(target(q["db"]), revision=q.get("rev")) as (state, _, __):
            return dict(mode="read", **state.summary())
    if op == "report":
        keys(q, ("op", "db", "start", "days"), ("detail",))
        with journal(target(q["db"])) as (state, _, __):
            return dict(
                mode="read",
                **state.report(q["start"], q["days"], q.get("detail", False)),
            )
    if op == "export":
        if isinstance(q.get("options"), dict) and "once" in q["options"]:
            need("db" not in q and "plan" not in q, "once_scope")
        if "db" in q:
            with journal(target(q["db"])) as (state, _, __):
                return projection(q, commit, state)
        return projection(q, commit)
    need(
        op
        in (
            "mark",
            "correct",
            "phase",
            "progress",
            "reopen",
            "plan",
            "review",
            "import",
        ),
        "operation",
    )
    return mutate(q, commit)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--commit", action="store_true", help="apply authorized writes")
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read(131073)
        need(len(raw) <= 131072, "size")
        result = run(loads(raw.decode("utf-8")), args.commit)
        sys.stdout.buffer.write((dumps(result) + "\n").encode())
        return 0
    except Exception as e:  # noqa: BLE001 - never print external parser diagnostics
        if type(e) is ValueError and re.fullmatch(r"[a-z_]{2,48}", str(e)):
            code = str(e)
        elif isinstance(e, (sqlite3.Error, OSError)):
            code = "storage"
        else:
            code = "invalid"
        print(dumps({"error": code}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
