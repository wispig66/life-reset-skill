<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/life-reset-dark.svg">
    <img alt="Life Reset · 人生重启训练" src="assets/life-reset-light.svg" width="100%">
  </picture>
</p>

<p align="center">
  <strong>What would you like an ordinary Tuesday to look like?</strong><br>
  Life Reset brings <a href="https://letters.thedankoe.com/p/how-to-fix-your-entire-life-in-1">Dan Koe’s one-day reset</a> to Codex and Claude Code, with follow-ups when plans slip.
</p>

<p align="center">
  <a href="skills/life-reset/SKILL.md"><img src="assets/skill.svg" alt="Agent Skills · SKILL.md"></a>
  <a href="docs/verification.md"><img src="assets/tests.svg" alt="88 test cases"></a>
  <a href="LICENSE"><img src="assets/license.svg" alt="MIT License"></a>
</p>

<p align="center">
  <a href="README.md">中文</a> · English &nbsp; | &nbsp; <a href="examples/session.md">Walkthrough</a> · <a href="examples/plan.md">Sample plan</a> · <a href="#privacy">Privacy</a>
</p>

## Quick start

From the root of the unpacked repository, run this command and choose your agent.

```bash
npx skills add ./skills/life-reset -g
```

Open a fresh chat in Codex. In Claude Code, start with `/life-reset` instead.

```text
$life-reset Six résumé drafts. I still haven’t applied.
```

You can [install by hand](docs/install.md#manual-install) and use chat without Python. The skill follows your language in conversation. The detailed guides, extended example and export labels are in Chinese.

## What it sounds like

> **You**　Six résumé drafts. I still haven’t applied.
>
> **Coach**　What did you do right after you saved the last one?
>
> **You**　Checked the train. Ninety-five minutes each way. I’d still miss dinner with Mom.
>
> **Coach**　If they offered you the job tomorrow, what would you want to know before you said yes?
>
> **You**　How many days I’d have to go in. I was afraid asking would make me sound difficult.

Over lunch, he asks. “Flexible” means he can start half an hour later. He still has to commute five days a week. That evening, he adds a new first column to his job search spreadsheet. **What time would I get home?**

<sub>Fictional exchange. <a href="examples/session.md">Read the full example, including a check-in three weeks later →</a></sub>

## The first day and beyond

| When | Your part | How the skill helps |
| --- | --- | --- |
| Morning | Take 15–30 minutes. Write two Tuesdays, one five years from now if nothing changes, one three years out if things go well. | Look at a choice you keep making. You decide who you want to become, in your own words. |
| Daytime | Pause six times to catch a habit in the act. Keep three more questions for a walk or a quiet moment. | Fit the pauses around your day, including overnight shifts. If you miss one, try at the next real opportunity. |
| Evening | Check your morning hunch against what actually happened. | Put the future you fear, the life you want, a one-year goal, a month-long project, tomorrow’s actions and a boundary on [one page](examples/session.md#一页计划). |
| Next week | Check what changed and what you never had a chance to try. | Adjust one condition at a time. A blank entry stays unknown. |

A new reset starts with the [full exercise](docs/worksheet.md). Ask for a shorter version if you want one. Already following a plan? Start with “I missed three days. Help me figure out what happened.”

## What you can take away

- **[Calendar](skills/life-reset/playbook/calendar.md)** · Generate an ICS file for the day or a single reminder. Import it and check notifications on your device.
- **[Checklist](examples/plan.md)** · Export Markdown, or edit status in [CSV or XLSX](skills/life-reset/playbook/table.md). Preview changes before applying them.
- **[Resume later](skills/life-reset/playbook/bridge.md)** · Keep a one-line note or opt into a local record. Pick up in a fresh chat.

## Privacy

**You can keep the hard part on paper.** Saying “I did the morning exercise privately” is enough to continue. The skill creates no separate archive by default. Your chat provider’s retention rules still apply.

Optional SQLite records are unencrypted and retain past revisions. Keep them in a private folder outside the repository. Pause if the exercise becomes distressing. Seek appropriate real-world help for emergencies, health concerns or financial decisions. [Safety guidance](skills/life-reset/playbook/care.md)

## Development

[Skill entry point](skills/life-reset/SKILL.md) · [CLI reference](skills/life-reset/playbook/local.md) · [Test results](docs/verification.md) · [Contributing](CONTRIBUTING.md)

```bash
python3 -B -m unittest discover -s skills/life-reset/tests -v
```

Local scripts need Python 3.9+, SQLite and IANA time zone data. See the [test notes](docs/verification.md) for optional packages.

---

Life Reset is an independent project inspired by Dan Koe’s [How to fix your entire life in 1 day](https://x.com/thedankoe/status/2010751592346030461). [MIT License](LICENSE).
