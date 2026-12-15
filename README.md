<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/life-reset-dark.svg">
    <img src="assets/life-reset-light.svg" width="100%" alt="Life Reset · 人生重启训练">
  </picture>
</p>

<p align="center">
  <strong>如果什么都不变，五年后的那个周二，你会在哪里吃晚饭？</strong><br>
  适用于 Codex 和 Claude Code 的目标教练。跟着 <a href="https://letters.thedankoe.com/p/how-to-fix-your-entire-life-in-1">Dan Koe 的一日重启练习</a> 排好明天，下周再复盘。
</p>

<p align="center">
  <a href="skills/life-reset/SKILL.md"><img src="assets/skill.svg" alt="Agent Skills · SKILL.md"></a>
  <a href="https://github.com/wispig66/life-reset-skill/actions/workflows/test.yml"><img src="assets/tests.svg" alt="CI · GitHub Actions"></a>
  <a href="LICENSE"><img src="assets/license.svg" alt="MIT License"></a>
</p>

<p align="center">
  中文 · <a href="README.en.md">English</a> &nbsp; | &nbsp; <a href="#开始使用">安装</a> · <a href="docs/worksheet.md">纸笔体验</a> · <a href="examples/dialogue.md">对话实录</a> · <a href="docs/privacy.md">隐私</a>
</p>

**「简历改了六版，我还是没投。」** 单程 95 分钟。他怕赶不上回家陪妈妈吃饭。询问到岗天数的消息没发出去。

[![通用助手帮他把问题写好。Life Reset 问，如果想知道能不能赶上晚饭，他会怎么处理那条消息？](assets/conversation.svg)](examples/dialogue.md)

<sub>两个独立的 GPT-6.2 Sol 会话，同一组虚构用户输入。上图节选第三轮。<a href="examples/dialogue.md">读完四轮原话 →</a></sub>

两边最后都建议发出询问。求职者自己给出了想发的理由。

> 我怕别人觉得我太麻烦，所以我抢先替对方说了不行。我想做个会先问清条件再决定的人。

## 开始使用

只聊天无需 Python。想先关掉屏幕，直接拿走[一页纸笔练习](docs/worksheet.md)。

有仓库访问权限且已登录 GitHub CLI 的用户，可以从终端安装。

```bash
gh repo clone wispig66/life-reset-skill
npx skills add ./life-reset-skill/skills/life-reset -g
```

打开新对话，选你用的工具，换成自己最近一次卡住的事。

| 工具 | 第一句 |
| --- | --- |
| Codex | `$life-reset 简历改了六版，我还是没投。` |
| Claude Code | `/life-reset 我又买了一门课，上次动手却是两个月前。` |

[下载 ZIP](https://github.com/wispig66/life-reset-skill/archive/refs/heads/main.zip) · [手动安装与排错](docs/install.md) · [常见问题](docs/faq.md)

## 一天里会发生什么

![醒后写下两种周二，白天观察六次，睡前排好明天。复盘时比较行动与结果，一次调一处。](assets/day.svg)

**早晨**，把五年后一切照旧的周二写到晚上十点。再写三年后自己真想过的周二。两张纸都可以留在你手上。

**白天**，在六个不同的时刻停一下。又一次把光标移回简历时，你本来想弄清的是什么？

**睡前**，拿今天发生的事检验早上的猜测。如果一年后拿到了更好的工作，依然天天在便利店吃饭，这个目标还值得追吗？

第一次默认走完整天。想简化可以直说，想停随时停。已经有计划的人从上次的进度接着聊。

[一页计划里的六个决定](examples/session.md#一页计划) · [身份怎样改变选择](docs/methodology.md) · [第三周，三次没做](examples/session.md#第三周--三次没做)

## 可以带走什么

![三份脚本生成的文件摘要。周二两项行动、跨午夜的八次提醒、五次午休的一周记录。](assets/outputs.svg)

上图所用数据来自三个独立的虚构场景，文件均由本仓库脚本生成。

- **明天具体做什么**　[看行动清单](examples/plan.md)。早上用十分钟核实岗位要求，忙时只圈出一个关键条件。
- **夜班怎么安排**　[看八个时点](docs/calendar.md) · [ICS 文件](examples/field/night.ics)。从下午四点到次日早七点。生成文件后，还需要导入并确认通知。
- **漏了三次要不要重来**　[看复盘](docs/tracking.md) · [CSV](examples/field/week.csv) · [XLSX](examples/field/week.xlsx)。五个午休中三次按约免做，一次没记。下周只换时间。

## 已经有计划了？

> 说好午休练十分钟琴，这周已经连续三天没练了。算了，我果然又要半途而废了。

上周五他弹完了整段。这周学校临时排了三次值班。他准备保留十分钟，把明天的练习换到琴房空着的下午四点。[读这两轮对话](examples/return.md)

## 哪些事可以只留给自己

告诉教练「早晨我自己写完了，内容不分享」，就能继续。默认不另建档案，聊天记录由宿主管理。可选的本地档案为明文，保留修订历史。若练习让你越来越难受，先停下来。[隐私与安全边界](docs/privacy.md)

## 开发与贡献

[技能入口](skills/life-reset/SKILL.md) · [脚本协议](skills/life-reset/playbook/local.md) · [重跑示例和测试](docs/verification.md) · [更新记录](CHANGELOG.md) · [贡献指南](CONTRIBUTING.md)

Life Reset 是受 Dan Koe [How to fix your entire life in 1 day](https://x.com/thedankoe/status/2010751592346030461) 启发的独立项目。代码和配套文件采用 [MIT 许可](LICENSE)。
