<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/life-reset-dark.svg">
    <img src="assets/life-reset-light.svg" width="100%" alt="Life Reset · 人生重启训练">
  </picture>
</p>

<p align="center">
  <a href="README.md">中文</a> · English　·　<a href="docs/worksheet.md">Worksheet</a>　·　<a href="#get-started">Install</a>
</p>

## Why do we make the same resolution every year?

In [*How to fix your entire life in 1 day*](https://letters.thedankoe.com/p/how-to-fix-your-entire-life-in-1), Dan Koe describes someone trying to lose weight who can’t wait to hit their target so they can finally go back to enjoying life. But what happens when they return to the habits that got them here?

It’s a useful question to ask before choosing a goal.

**If I already had the result I wanted, would I still want to live the kind of life that sustains it?**

### You can want two things that pull you in opposite directions

Part of what makes old habits hard to change is that they can pay off today.

Say you want to write an essay. It’s Tuesday night and you finally have an hour. You open a draft, write two paragraphs, delete them and look up how other writers open an essay. By bedtime you’ve bookmarked three more tutorials.

The evening is gone and the draft is still unfinished. But suppose you also want to avoid the moment when someone else gets to judge your writing. Another tutorial buys you a little more time.

If going back to research brings a little relief each time, you’re more likely to do it again. Eventually you might conclude, “I’m the sort of person who needs to be fully prepared before I write.” Next Tuesday, another tutorial feels like the obvious choice.

This is what Koe means by identity. **What you repeatedly do shapes who you believe you are. That belief helps decide what you do next.**

Of course, you might simply be tired. Here’s a question adapted from the essay that can help you tell the difference.

> If someone watched a silent film of your last two hours, what would they guess you were trying to achieve?

Suppose the words come easily in private, but you reach for a tutorial the moment you imagine someone reading them. You could try sending those two paragraphs to a friend and asking where you lost them.

“I want to write a great essay” tells you what you hope to produce. “I want to be someone who lets a reader see a rough draft” gives you a different choice next Tuesday night.

## What can change in a day?

Koe sets aside one day to see what you keep repeating, where it’s taking you and who you want to become. The days after that give you a chance to test your answer.

![Write privately, pause six times, choose tomorrow’s actions and adjust after seeing the results.](assets/day-en.svg)

**Morning. Write two ordinary Tuesdays.** Start with 15–30 minutes. If nothing changes, where will you be at 10 pm five years from now? Who’s there? What are you still working on? On a fresh page, write the Tuesday you’d like to be living in three years. Look for the moment you most want to change.

**During the day. Catch the habit as it happens.** Set six reminders. When one goes off, take a few seconds to look back at what you were doing. When your hand reaches for another tutorial, what happened in the draft just before you closed it?

**Evening. Put the life you want on tomorrow’s calendar.** Check your morning hunch against what happened. Koe borrows a structure from games to connect the stakes, the challenge and the rules.

| Decision | One writer’s example |
| --- | --- |
| The future I want to avoid | Five years from now I’m still getting ready to write my first essay. |
| A day I’d like to live | On Tuesday evening I’m talking through a draft with a reader. |
| A sign of change in a year | Twelve essays, each revised after someone read it. |
| This month’s challenge | Finish the first essay, find one reader and revise it once. |
| Two moves tomorrow | Spend 15 minutes writing two paragraphs before work. At lunch, take five minutes to send them to a friend and ask what was unclear. |
| A boundary | No trading sleep for a deadline. |

[Original post](https://x.com/thedankoe/status/2010751592346030461) · [More on the method](docs/methodology.md) · [Paper worksheet](docs/worksheet.md)

## If the thinking is yours, what is AI for?

Koe asks readers to do the reflection themselves. The sentence “I want to be someone who…” means something because you wrote it.

**When you say “I gave up again,” Life Reset can help you find the few seconds when something changed.** Take this fictional writer who finishes letters but never lets anyone read them.

> **You**　Last time I pasted the letter into the chat, stared for a while at the spot where the read receipt would appear, then deleted it.
>
> **Life Reset**　Pause for a second right after you deleted it. What changed for you?
>
> **You**　I felt relieved. I didn’t have to wait for her reply anymore.
>
> **Life Reset**　If you still want someone to read it, how could you share a small piece and keep that sense of relief at not having to wait for a reply?

Finishing a letter and waiting for a reply are two very different challenges. Knowing where you get stuck changes what you might practise tomorrow.

<sub>Translated excerpts from a simulated conversation. The scenario is fictional. GPT-6.2 Sol generated the coaching replies with Life Reset loaded.</sub>

Your private answers can stay on paper. “I did the morning exercise on my own. Let’s pick up from there” is enough. Pause if the exercise becomes distressing.

## Get started

Life Reset brings Dan Koe’s one-day exercise into a conversation. [Install the skill](docs/install.md) and select `life-reset`, or [copy the chat prompt](docs/chat.md) into a private chat. Start with one thing you’ve wanted to change for a while.

```text
Every year I want to start writing. I still haven’t finished my first piece. Walk me through the full exercise.
```

Or start with a moment that keeps repeating.

```text
I keep promising myself I’ll leave work earlier. I’m still the last one out. Help me figure out what happens.
```

A fresh reset covers the full day by default. Ask for a shorter exercise if you like. Already following a plan? Start with the last time it fell through.

[Installation guide](docs/install.md) · [FAQ](docs/faq.md) · [Privacy](docs/privacy.md)

<details>
<summary>Find your agent and download the right file</summary>

| If you use | Start here |
| --- | --- |
| Kimi Work, Baidu DuMate, TRAE SOLO | Import the [standalone Markdown file](downloads/life-reset.md). Rename it to `SKILL.md` for SOLO. |
| Claude or Tencent WorkBuddy | Get the [folder ZIP](downloads/life-reset.zip). Upload the ZIP to Claude or the extracted folder to WorkBuddy. |
| TraeWork or the Qianwen AI platform | Upload the [flat ZIP](downloads/life-reset-flat.zip) with `SKILL.md` at the root. |
| Kimi Code, Qwen Code, CodeBuddy, TRAE, Qoder, Lingma, MiniMax Code | [CLI and manual install](docs/install.md#manual-install) |
| OpenClaw, Hermes, Codex, Claude Code, Cursor, Gemini CLI, OpenCode and others | [CLI and manual install](docs/install.md#manual-install) |

On GitHub, open the file and click **Download raw file**. Use `$life-reset` in Codex or `/life-reset` in Claude Code. Chat needs no Python. File exports require the full skill and a host that can run the scripts. The coach follows your language. Detailed guides, transcripts and export labels are in Chinese.

[Verified platforms and test coverage](docs/verification.md#安装范围)

</details>

<details>
<summary>Install from a terminal</summary>

With repository access and an authenticated GitHub CLI, run these commands from a directory that doesn’t already contain a copy.

```bash
gh repo clone wispig66/life-reset-skill
npx skills@1.11.0 add ./life-reset-skill/skills/life-reset -g --copy
```

</details>

<details>
<summary>See a checklist, a night shift calendar and a weekly review</summary>

![Three sample exports cover Tuesday’s actions, eight reminders across midnight and five workdays.](assets/outputs.svg)

These files were generated using fictional data. The skill creates no separate archive by default. Your chat provider’s retention rules apply. Optional local records are unencrypted and retain revisions.

- [Action plan](examples/plan.md) with time slots, a finish line and a smaller step for busy days.
- [Night shift](docs/calendar.md) from 4 pm to 7 am the next morning. Import the [ICS file](examples/field/night.ics) separately and check notifications on your device.
- [Weekly review](docs/tracking.md) that distinguishes missed, excused and unknown entries. [CSV](examples/field/week.csv) · [XLSX](examples/field/week.xlsx)

</details>

<details>
<summary>More examples and developer resources</summary>

[Three missed piano sessions](examples/return.md) · [Two conversations with the same fictional inputs](examples/dialogue.md) · [One-page job search plan](examples/session.md#一页计划) · [Three weeks later](examples/session.md#第三周--三次没做)

[Skill](skills/life-reset/SKILL.md) · [Protocol](skills/life-reset/playbook/local.md) · [Tests and reproduction](docs/verification.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

<p align="center">
  <a href="skills/life-reset/SKILL.md"><img src="assets/skill.svg" alt="Agent Skills · SKILL.md"></a>
  <a href="https://github.com/wispig66/life-reset-skill/actions/workflows/test.yml"><img src="assets/tests.svg" alt="CI · GitHub Actions"></a>
  <a href="LICENSE"><img src="assets/license.svg" alt="MIT License"></a>
</p>

</details>

---

Life Reset is an independent project inspired by Dan Koe’s essay. [MIT License](LICENSE).
