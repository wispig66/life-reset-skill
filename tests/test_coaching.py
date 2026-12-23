"""Check distribution and protocol coverage, not subjective coaching quality."""

import re
import sys
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/life-reset"
sys.path.insert(0, str(SKILL / "scripts"))
from agenda import _PROMPTS
from protocol import GROUPS


class Coaching(unittest.TestCase):
    def test_private_exercises_in_protocol_order(self):
        text = (SKILL / "references/offscreen.md").read_text()
        blocks = re.split(r"<!-- (morning|field|evening): ([a-z ]+) -->", text)
        seen = []
        for i in range(1, len(blocks), 3):
            group, ids, body = blocks[i : i + 3]
            self.assertTrue(body.strip())
            seen.extend((group, step) for step in ids.split())
        self.assertEqual(seen, [(g, s) for g, steps in GROUPS.items() for s in steps])
        times = re.findall(r"(?m)^- (\d{2}:\d{2})　", text)
        self.assertEqual(len(times), 6)
        self.assertEqual(len(set(times)), 6)
        worksheet = (ROOT / "docs/worksheet.md").read_text()
        self.assertEqual(
            re.sub(r"(?m)^<!-- .+ -->\n", "", text[text.index("## 醒后") :]).strip(),
            worksheet[worksheet.index("## 醒后") :].strip(),
        )

    def test_paper_and_opt_in_notifications_match(self):
        text = (SKILL / "references/offscreen.md").read_text()
        paper = re.findall(r"(?m)^- \d{2}:\d{2}　(.+)$", text)
        prompts = [_PROMPTS[key] for key in GROUPS["field"][:6]]
        self.assertEqual(paper, prompts)
        self.assertEqual(len(set(prompts)), 6)
        for prompt in [_PROMPTS["write"], *prompts, _PROMPTS["close"]]:
            self.assertIn(prompt, (ROOT / "docs/calendar.md").read_text())

    def test_coaching_is_shared(self):
        single = (ROOT / "downloads/life-reset.md").read_text()
        entry = (SKILL / "SKILL.md").read_text()
        core = entry.split("<!-- coaching -->")[-1].split("<!-- /coaching -->")[0]
        self.assertIn("<!-- coaching -->", entry)
        self.assertIn(core.strip(), single)
        # The single-file host has no ledger. Only the progress IDs are omitted.
        sheet = (ROOT / "docs/worksheet.md").read_text()
        exercises = sheet[sheet.index("## 醒后") :].strip()
        self.assertEqual(single.count(exercises), 1)
        self.assertNotRegex(
            single, r"(?:playbook/|references/|scripts/|\]\((?!https://))"
        )
        self.assertIn("不调用工具", single)

    def test_private_review_guidance_reaches_every_format(self):
        entry = (SKILL / "SKILL.md").read_text()
        single = (ROOT / "downloads/life-reset.md").read_text()
        self.assertIn("## 写完以后", entry)
        self.assertIn("## 写完以后", single)
        sheet = (SKILL / "references/offscreen.md").read_text()
        sections = re.split(r"(?m)^## ", sheet)[1:]
        self.assertEqual(len(sections), len(GROUPS))
        for section in sections:
            self.assertEqual(section.count("**自己核对"), 1, section.splitlines()[0])
        self.assertNotIn("回来只要说到哪儿了", sheet)

    def test_safety_does_not_grant_tool_access(self):
        single = (ROOT / "downloads/life-reset.md").read_text()
        self.assertNotIn("所有分支查资源时，用宿主", single)
        self.assertIn("仅在宿主允许且具备查证能力时", single)

    def test_install_tree_and_downloads(self):
        files = {
            p.relative_to(SKILL).as_posix(): p.read_bytes()
            for p in SKILL.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts
        }
        self.assertNotIn("tests", {n.split("/")[0] for n in files})
        refs = {p for p in files if p.startswith("references/")}
        self.assertTrue(refs)
        notice = (ROOT / "LICENSE").read_bytes().strip()
        self.assertEqual(files["LICENSE"].strip(), notice)
        self.assertIn(notice, (ROOT / "downloads/life-reset.md").read_bytes())
        linked = re.findall(r"\]\((references/[^)#]+)", files["SKILL.md"].decode())
        self.assertEqual(refs, set(linked))
        for name, prefix in [("life-reset", "life-reset/"), ("life-reset-flat", "")]:
            with ZipFile(ROOT / "downloads" / (name + ".zip")) as z:
                self.assertCountEqual(z.namelist(), [prefix + n for n in files])
                for n, data in files.items():
                    self.assertEqual(z.read(prefix + n), data, n)

    def test_single_file_omits_extended_examples(self):
        single = (ROOT / "downloads/life-reset.md").read_text()
        for name in ("day", "moment", "choice", "return", "care"):
            page = (SKILL / "references" / (name + ".md")).read_text()
            self.assertEqual(page.count("<!-- extended -->"), 1, name)
            core, extra = page.split("<!-- extended -->")
            self.assertTrue(core.strip() and extra.strip())
            self.assertEqual(single.count(core.strip()), 1, name)
            self.assertNotIn(extra.strip(), single, name)


if __name__ == "__main__":
    unittest.main()
