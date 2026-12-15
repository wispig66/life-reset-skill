"""Shared, fail-closed wire format. Only machine codes cross the CLI on failure."""

import json
import re
import unicodedata
from datetime import date
from zoneinfo import ZoneInfo


def need(condition, code="invalid"):
    if not condition:
        raise ValueError(code)


def keys(obj, required, optional=()):
    need(
        type(obj) is dict
        and set(required) <= set(obj) <= set(required) | set(optional),
        "fields",
    )


def integer(n, low, high):
    need(type(n) is int and low <= n <= high, "integer")
    return n


def label(s):
    need(type(s) is str and s.strip() == s and 1 <= len(s) <= 160, "text")
    need(
        not any(
            c in "\ufffe\uffff"
            or unicodedata.category(c) in ("Cc", "Cs", "Zp", "Zl")
            or unicodedata.bidirectional(c)
            in ("LRE", "RLE", "LRO", "RLO", "PDF", "RLI", "LRI", "PDI", "FSI")
            for c in s
        ),
        "text",
    )
    return s


def day(s):
    need(type(s) is str and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", s), "date")
    try:
        d = date.fromisoformat(s)
    except ValueError:
        raise ValueError("date") from None
    need(1900 <= d.year <= 2200, "date")
    return d


def zone(s):
    need(type(s) is str and re.fullmatch(r"[A-Za-z0-9_+/-]{1,70}", s), "zone")
    try:
        return ZoneInfo(s)
    except (ValueError, KeyError, OSError):
        raise ValueError("zone") from None


def check_plan(plan):
    keys(plan, ("year", "month", "guard", "levers"))
    for field in ("year", "month", "guard"):
        label(plan[field])
    actions = plan["levers"]
    need(type(actions) is list and 1 <= len(actions) <= 3, "levers")
    ids = set()
    for a in actions:
        keys(a, ("id", "task", "cue", "days", "minimum", "proof"))
        lid = label(a["id"])
        need(re.fullmatch("[a-z][a-z0-9_]{0,15}", lid) and lid not in ids, "lever")
        ids.add(lid)
        for field in ("task", "cue", "minimum", "proof"):
            label(a[field])
        week = a["days"]
        need(type(week) is list and 1 <= len(week) <= 7, "weekday")
        need(len({integer(n, 1, 7) for n in week}) == len(week), "weekday")
    return plan


def dumps(obj):
    return json.dumps(
        obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )


def _distinct(pairs):
    obj = dict(pairs)
    need(len(pairs) == len(obj), "duplicate_key")
    return obj


def loads(raw):
    return json.loads(
        raw, object_pairs_hook=_distinct, parse_constant=lambda _: need(False)
    )
