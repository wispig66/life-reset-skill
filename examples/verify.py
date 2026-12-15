"""Check local documentation links and regenerate the public Markdown sample."""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


def links():
    for doc in ROOT.rglob("*.md"):
        if any(part.startswith(".") for part in doc.relative_to(ROOT).parts):
            continue
        body = doc.read_text(encoding="utf-8")
        for link in re.findall(r'(?:\]\(|(?:src|srcset|href)=")([^\s")]+)', body):
            parsed = urlsplit(link)
            if parsed.scheme or parsed.netloc:
                continue
            target = (
                (doc.parent / unquote(parsed.path)).resolve() if parsed.path else doc
            )
            if not target.is_relative_to(ROOT) or not target.exists():
                raise ValueError(f"{doc.name} has a broken link to {link}")
    for image in (ROOT / "assets").glob("*.svg"):
        ElementTree.parse(image)


def plan():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp).resolve() / "plan.md"
        data = {
            "op": "export",
            "format": "md",
            "start": "2027-01-05",
            "days": 1,
            "tz": "Asia/Taipei",
            "out": str(out),
            "plan": json.loads((EXAMPLES / "input.json").read_text(encoding="utf-8")),
        }
        cmd = [sys.executable, "-B", str(ROOT / "skills/life-reset/scripts/reset.py")]
        for args, mode in [([], "preview"), (["--commit"], "written")]:
            reply = subprocess.check_output(cmd + args, input=json.dumps(data).encode())
            if json.loads(reply)["mode"] != mode:
                raise ValueError(mode)
        if out.read_bytes() != (EXAMPLES / "plan.md").read_bytes():
            raise ValueError("Please regenerate examples/plan.md")


if __name__ == "__main__":
    links()
    plan()
    print("OK: local links, SVG syntax and Markdown output")
