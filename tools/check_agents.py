"""Replay the documented personal installs against a local Skills CLI, offline."""

import argparse
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/life-reset"


def targets():
    guide = (ROOT / "docs/install.md").read_text(encoding="utf-8")
    rows = guide.split("## Manual install\n", 1)[1].split("\n## ", 1)[0]
    result = {}
    for line in rows.splitlines():
        if not line.startswith("| ") or "`" not in line:
            continue
        match = re.fullmatch(
            r"\| [^|]+ \| `([a-z0-9-]+)` \| `~/([.a-z0-9/-]+/)` \|", line
        )
        if not match:
            raise ValueError(f"Invalid install row: {line}")
        agent, parent = match.groups()
        if agent in result or ".." in Path(parent).parts or Path(parent).is_absolute():
            raise ValueError(line)
        result[agent] = parent
    if not result:
        raise ValueError("Missing agent table")
    return result


def snapshot(folder):
    files = {}
    for path in folder.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"Expected a copy, got a link: {path}")
        if path.is_file():
            files[path.relative_to(folder)] = path.read_bytes()
    return files


def check(cli, agent, parent, expected):
    with tempfile.TemporaryDirectory(prefix="skills-test-") as tmp:
        home = Path(tmp).resolve()
        env = {
            "PATH": os.environ["PATH"],
            "HOME": str(home),
            "XDG_CONFIG_HOME": str(home / ".config"),
            "DISABLE_TELEMETRY": "1",
            "DO_NOT_TRACK": "1",
            "GIT_TERMINAL_PROMPT": "0",
            "SKILLS_NO_CONFIG": "1",
        }
        run = subprocess.run(
            ["node", cli, "add", SKILL, "-g", "-a", agent, "--copy", "-y"],
            cwd=home,
            check=False,
            env=env,
            capture_output=True,
            text=True,
            timeout=45,
        )
        dest = home / parent / "life-reset"
        if run.returncode:
            raise RuntimeError(f"{agent}: {run.stderr[-300:]} {run.stdout[-300:]}")
        if dest.is_symlink() or not dest.resolve().is_relative_to(home):
            raise ValueError(f"Unexpected install path: {dest}")
        actual = snapshot(dest)
        if actual != expected:
            diff = [
                str(p)
                for p in actual.keys() | expected.keys()
                if actual.get(p) != expected.get(p)
            ]
            raise ValueError(f"{agent}: {len(actual)} files, mismatches: {diff[:4]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cli", type=Path, help="skills/dist/cli.mjs from skills@1.11.0")
    args = parser.parse_args()
    cli = args.cli.resolve(strict=True)
    package = json.loads((cli.parents[1] / "package.json").read_text(encoding="utf-8"))
    if (package["name"], package["version"]) != ("skills", "1.11.0"):
        parser.error("Expected the locally installed skills@1.11.0")
    agents = targets()
    source = snapshot(SKILL)
    for name, directory in agents.items():
        check(cli, name, directory, source)
        print(f"OK {name} ~/{directory}life-reset")
    print(f"Verified {len(agents)} installs with {len(source)} identical files each.")
