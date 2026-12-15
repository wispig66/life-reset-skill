"""Pure replay. Date intervals are local, half-open, and immutable once measured."""

import re
from collections import Counter
from datetime import datetime, timedelta

from core import check_plan, day, integer, keys, label, need, zone
from protocol import Protocol

STATUSES = ("done", "minimum", "partial", "missed", "excused")


def dates(start, length):
    first = day(start)
    for i in range(integer(length, 1, 93)):
        d = first + timedelta(days=i)
        need(d.year <= 2200, "date_range")
        yield d.isoformat()


def due(plan, date):
    weekday = day(date).isoweekday()
    return [a for a in plan["levers"] if weekday in a["days"]]


class Ledger:
    def __init__(self):
        self.rev = 0
        self.periods = []
        self.entries = {}
        self.retracted = set()
        self.last_review = None
        self.check = None

    @property
    def today(self):
        return datetime.now(zone(self.tz)).date().isoformat()

    @property
    def version(self):
        return len(self.periods)

    def summary(self):
        return {
            "uid": self.uid,
            "rev": self.rev,
            "tz": self.tz,
            "stage": self.stage,
            "protocol": self.protocol.summary(),
            "version": self.version,
            "effective": self.effective,
            "version_start": self.periods[-1]["start"] if self.periods else None,
            "check": self.check,
            "last_review": self.last_review,
            "plan": self.periods[-1]["plan"] if self.periods else None,
        }

    def period(self, date):
        for p in reversed(self.periods):
            if p["start"] <= date:
                if p["end"] is None or date < p["end"]:
                    return p
                break
        return None

    def _start(self, event, *, live):
        plan = check_plan(event["plan"])
        if not self.periods:
            self.protocol.first_plan(len(due(plan, event["date"])), live=live)
        self.periods.append(
            {
                "version": self.version + 1,
                "since_rev": self.rev + 1,
                "plan": plan,
                "start": event["date"],
                "end": None,
            }
        )
        self.stage = "active"
        self.check = label(event["check"]) if "check" in event else None

    def _transition(self, e, *, live):
        date, op = e["date"], e["op"]
        day(date)
        if op == "create":
            keys(e, ("op", "tz", "uid", "date"), ("plan", "check", "origin"))
            need(
                self.rev == 0 and re.fullmatch("[a-f0-9]{32}", label(e["uid"])),
                "bad_stream",
            )
            zone(e["tz"])
            self.protocol = Protocol(e, live=live)
            self.tz, self.uid, self.stage = e["tz"], e["uid"], "morning"
            need("check" not in e or "plan" in e, "no_plan")
            if "plan" in e:
                self._start(e, live=live)
        else:
            need(self.rev and self.stage != "closed", "closed")
            need(date >= self.effective, "date_order")
            if op == "phase":
                keys(e, ("op", "date", "stage"), ("check", "retain"))
                need(not self.periods, "phase")
                self.protocol.bookmark(e["stage"], live=live)
                self.stage = e["stage"]
                # Older stored phase events with no check cleared their reminder.
                if "retain" in e:
                    need(e["retain"] is True and "check" not in e, "fields")
                elif "check" in e or not live:
                    self.check = (
                        label(e["check"]) if e.get("check") is not None else None
                    )
            elif op in ("progress", "reopen"):
                need(not self.periods, "phase")
                if op == "progress":
                    self.stage = self.protocol.record(e)
                else:
                    self.stage = self.protocol.reopen(e)
            elif op == "plan":
                keys(e, ("op", "date", "plan"), ("check",))
                need(self.stage != "active", "use_review")
                self._start(e, live=live)
            else:
                keys(e, ("op", "date", "result", "decision"), ("check", "plan"))
                how = e["decision"]
                need(how in ("keep", "tune", "pause", "close"), "decision")
                need(self.stage == "active" or how == "close", "inactive")
                need(
                    ("plan" in e) == (how == "tune")
                    and ("check" in e) == (how in ("keep", "tune")),
                    "review_fields",
                )
                self.last_review = {
                    "date": date,
                    "result": label(e["result"]),
                    "decision": how,
                }
                if how == "keep":
                    self.check = label(e["check"])
                else:
                    if self.stage == "active":
                        current = self.periods[-1]
                        need(all(d < date for d, _ in self.entries), "recorded_day")
                        current["end"] = date
                    if how == "tune":
                        need(e["plan"] != current["plan"], "unchanged_plan")
                        self._start(e, live=live)
                    else:
                        self.check = None
                        self.stage = "paused" if how == "pause" else "closed"
        self.effective = date

    def _mark(self, e, today):
        correcting = e["op"] == "correct"
        keys(e, ("op", "date", "lever", "status"), ("was",) if correcting else ())
        d, k, val = e["date"], e["lever"], e["status"]
        day(d)
        need(today is None or d <= today, "future")
        p = self.period(d)
        need(p and k in [a["id"] for a in due(p["plan"], d)], "not_planned")
        old = self.entries.get((d, k))
        if correcting:
            need(old is not None and e.get("was") == old, "stale_correction")
            if val == "unknown":
                del self.entries[d, k]
                self.retracted.add((p["version"], d, k))
                return
        else:
            need(old is None, "already_marked")
        need(val in STATUSES and val != old, "status")
        self.retracted.discard((p["version"], d, k))
        self.entries[d, k] = val

    def apply(self, e, live=False):
        op = e["op"]
        need(self.rev > 0 or op == "create", "bad_stream")
        if op in ("create", "phase", "progress", "reopen", "plan", "review"):
            self._transition(e, live=live)
            if live:
                limit = day(self.today) + timedelta(
                    days=0 if op in ("progress", "reopen") else 1
                )
                need(day(e["date"]) <= limit, "future")
        elif op in ("mark", "correct"):
            today = self.today if live else None
            if self.stage == "closed" and live and op == "mark":
                need(today < self.effective and e["date"] == today, "closed")
            self._mark(e, today)
        elif op == "import":
            keys(e, ("op", "marks", "sha256", "start", "days"))
            window = set(dates(e["start"], e["days"]))
            need(self.stage == "active", "inactive")
            need(
                type(e["marks"]) is list and 1 <= len(e["marks"]) <= 279, "empty_batch"
            )
            need(re.fullmatch("[a-f0-9]{64}", label(e["sha256"])), "fingerprint")
            today = self.today if live else None
            for m in e["marks"]:
                need(
                    m["op"] == "mark" and m["date"] >= self.periods[-1]["start"],
                    "batch",
                )
                need(m["date"] in window, "outside_window")
                need(
                    (self.version, m["date"], m["lever"]) not in self.retracted,
                    "retracted",
                )
                self._mark(m, today)
        else:
            raise ValueError("operation")
        self.rev += 1

    def report(self, start, length, detail):
        need(type(detail) is bool, "detail")
        counts, rows = {}, []
        today = self.today
        for d in dates(start, length):
            p = self.period(d)
            if not p or d > today:
                continue
            for lever in due(p["plan"], d):
                key, v = lever["id"], p["version"]
                s = self.entries.get((d, key), "unknown")
                c = counts.setdefault((v, key), Counter())
                c[s] += 1
                if detail:
                    rows.append({"date": d, "lever": key, "version": v, "status": s})
        groups = [
            {
                "version": v,
                "lever": k,
                "planned": sum(c.values()),
                "opportunities": sum(c.values()) - c["excused"],
                "counts": dict(c),
            }
            for (v, k), c in counts.items()
        ]
        result = {"groups": groups, "rev": self.rev, "today": today, "tz": self.tz}
        if detail:
            result["rows"] = rows
        return result
