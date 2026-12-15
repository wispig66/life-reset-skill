"""Neutral progress only. A bookmark, an exemption and a completed step differ."""

from core import keys, need

GROUPS = {
    "morning": (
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
    ),
    "field": (
        "avoid",
        "replay",
        "direction",
        "priority",
        "protect",
        "energy",
        "role",
        "safety",
        "small",
    ),
    "evening": (
        "cause",
        "pattern",
        "anti",
        "vision",
        "year",
        "month",
        "tomorrow",
        "guard",
        "link",
    ),
}
STEPS = tuple(step for group in GROUPS.values() for step in group)


class Protocol:
    def __init__(self, creation, *, live):
        # Old streams predate origin. Missing origin in new requests always means full.
        self.legacy = not live and "origin" not in creation
        self.origin = creation.get("origin", "full")
        has_plan = "plan" in creation
        need(self.origin in ("full", "existing", "short"), "origin")
        if self.legacy and has_plan:
            self.origin = "legacy"
        need(self.origin != "existing" or has_plan, "no_plan")
        need(not has_plan or self.origin != "full", "origin")
        self.done = set()
        self.waived = set()

    @property
    def pending(self):
        if self.origin != "full":
            return []
        return [k for k in STEPS if k not in self.done and k not in self.waived]

    @property
    def next_group(self):
        pending = self.pending
        if not pending:
            return None
        return next(name for name, group in GROUPS.items() if pending[0] in group)

    def summary(self):
        return {
            "origin": self.origin,
            "done": [k for k in STEPS if k in self.done],
            "waived": [k for k in STEPS if k in self.waived],
            "pending": self.pending,
            "next": self.next_group,
            "complete": len(self.done) == len(STEPS),
        }

    def bookmark(self, stage, *, live):
        need(stage in (*GROUPS, "trial"), "phase")
        if self.origin == "full" and (live or not self.legacy):
            need(stage in ("trial", self.next_group or "evening"), "phase")

    def record(self, event):
        keys(event, ("op", "date"), ("done", "waive"))
        completed, skipped = event.get("done", []), event.get("waive", [])
        need(type(completed) is list and type(skipped) is list, "steps")
        batch = completed + skipped
        need(batch and all(type(k) is str and k in STEPS for k in batch), "steps")
        need(
            len(set(batch)) == len(batch) and set(batch) <= set(self.pending),
            "not_pending",
        )
        need(set(batch) <= set(GROUPS[self.next_group]), "stage_order")
        need("link" not in batch or self.pending == ["link"], "link_last")
        self.legacy = False
        self.done.update(completed)
        self.waived.update(skipped)
        return self.next_group or "evening"

    def reopen(self, event):
        keys(event, ("op", "date", "step", "was"))
        step, was = event["step"], event["was"]
        need(type(step) is str and step in STEPS and was in ("done", "waived"), "steps")
        selected = self.done if was == "done" else self.waived
        need(step in selected, "stale_step")
        selected.remove(step)
        # The final synthesis depended on the old answer. Keep independent observations.
        self.done.discard("link")
        return self.next_group

    def first_plan(self, count_today, *, live):
        if self.legacy and not live:
            # Replay a genuinely old activation, without inventing a completed reset.
            self.origin = "legacy"
        if self.origin == "full":
            need(not self.pending, "unfinished")
            need(count_today >= (1 if "tomorrow" in self.waived else 2), "tomorrow")
