<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/life-reset-dark.svg">
    <img src="assets/life-reset-light.svg" width="100%" alt="Life Reset · 人生重启训练">
  </picture>
</p>

<p align="center">
  <strong>If nothing changes, where will you eat dinner on a Tuesday five years from now?</strong><br>
  A coaching skill for Codex and Claude Code. Try <a href="https://letters.thedankoe.com/p/how-to-fix-your-entire-life-in-1">Dan Koe’s one-day reset</a>, plan tomorrow and check back next week.
</p>

<p align="center">
  <a href="skills/life-reset/SKILL.md"><img src="assets/skill.svg" alt="Agent Skills · SKILL.md"></a>
  <a href="https://github.com/wispig66/life-reset-skill/actions/workflows/test.yml"><img src="assets/tests.svg" alt="CI · GitHub Actions"></a>
  <a href="LICENSE"><img src="assets/license.svg" alt="MIT License"></a>
</p>

<p align="center">
  <a href="README.md">中文</a> · English &nbsp; | &nbsp; <a href="#get-started">Install</a> · <a href="docs/worksheet.md">Worksheet</a> · <a href="examples/dialogue.md">Transcript</a> · <a href="docs/privacy.md">Privacy</a>
</p>

**“Six versions of my résumé and I still haven’t applied.”** It’s nearly 10 pm. Dinner is heating up at a convenience store. The new job is 95 minutes away. A message asking about office days sits unsent.

[![One assistant offers wording. Life Reset asks what the applicant would do if getting home for dinner were the deciding factor.](assets/conversation-en.svg)](examples/dialogue.md)

<sub>Translated excerpts from turn three of two independent GPT-6.2 Sol conversations with the same fictional user inputs. <a href="examples/dialogue.md">See all four turns in Chinese →</a></sub>

Both assistants eventually suggest sending the message. The applicant supplies the reason in their own words.

> I was so worried they’d find me difficult that I said no on their behalf. I want to be someone who checks the terms first and then decides.

## Get started

With repository access and an authenticated GitHub CLI, run the following in a terminal. Pick your agent when prompted. Chat requires no Python.

```bash
gh repo clone wispig66/life-reset-skill
npx skills add ./life-reset-skill/skills/life-reset -g
```

| Agent | Start a fresh chat |
| --- | --- |
| Codex | `$life-reset Six versions of my résumé and I still haven’t applied.` |
| Claude Code | `/life-reset I keep buying courses. I last made something two months ago.` |

[Download ZIP](https://github.com/wispig66/life-reset-skill/archive/refs/heads/main.zip) · [Manual install](docs/install.md#manual-install) · [FAQ](docs/faq.md)

The coach follows your language. The detailed guides, transcripts and export labels are in Chinese.

## How the day works

![Write privately in the morning, observe six real decisions, plan tomorrow and adjust one thing after review.](assets/day-en.svg)

**Morning** · Write two ordinary Tuesdays. Five years out if nothing changes, then three years out if life goes the way you want. You can keep both on paper.

**During the day** · Pause six times. When the cursor drifts back to your résumé, what did you want to find out before you started editing?

**Evening** · Check the morning’s hunch against what happened. If you got the new job but still ate dinner at the convenience store every night, would that count as a win?

Start with the full day, ask for less or pause anytime. If you already have a plan, pick up where you left off.

[Six decisions on one page](examples/session.md#一页计划) · [Method](docs/methodology.md) · [Three weeks later](examples/session.md#第三周--三次没做)

## What you can take away

![Three independent sample exports show two Tuesday tasks, an overnight calendar and a weekly log.](assets/outputs.svg)

The summaries above use three fictional examples generated with the included scripts.

- [Action plan](examples/plan.md) · Two time slots with a smaller action for busy days.
- [Night shift](docs/calendar.md) · Eight reminders from 4 pm to 7 am. Import the [ICS file](examples/field/night.ics) separately and check device notifications.
- [Weekly review](docs/tracking.md) · Five planned sessions, three excused, one unknown. Move the next attempt to the morning. [CSV](examples/field/week.csv) · [XLSX](examples/field/week.xlsx)

## Already following a plan?

“I’ve missed three days of piano practice. I knew I’d quit again.” Last Friday the whole piece went fine. This week, lunch duty took all three breaks. The next experiment keeps the ten minutes and moves them to 4 pm. [Read both turns](examples/return.md)

## Privacy

“I finished the morning exercise privately” is enough. The skill creates no separate archive by default. Your chat provider’s retention rules apply. Optional local records are unencrypted and retain revisions. Stop if the exercise becomes distressing. [Privacy and safety](docs/privacy.md)

## Development

[Skill](skills/life-reset/SKILL.md) · [Protocol](skills/life-reset/playbook/local.md) · [Replay and tests](docs/verification.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

Life Reset is an independent project inspired by Dan Koe’s [How to fix your entire life in 1 day](https://x.com/thedankoe/status/2010751592346030461). [MIT License](LICENSE).
