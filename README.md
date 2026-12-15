<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/life-reset-dark.svg">
    <img alt="Life Reset · 人生重启训练" src="assets/life-reset-light.svg" width="100%">
  </picture>
</p>

<p align="center">
  <strong>重新认识自己，重新选择人生。</strong><br>
  Life Reset 是一款基于 <a href="https://letters.thedankoe.com/p/how-to-fix-your-entire-life-in-1">Dan Koe 一日重启法</a> 的目标教练 Skill，适用于 Codex 和 Claude Code。
</p>

<p align="center">
  <a href="skills/life-reset/SKILL.md"><img src="assets/skill.svg" alt="Agent Skills · SKILL.md"></a>
  <a href="docs/verification.md"><img src="assets/tests.svg" alt="88 test cases"></a>
  <a href="LICENSE"><img src="assets/license.svg" alt="MIT License"></a>
</p>

<p align="center">
  中文 · <a href="README.en.md">English</a> &nbsp; | &nbsp; <a href="examples/session.md">对话案例</a> · <a href="examples/plan.md">示例清单</a> · <a href="#隐私与安全">隐私</a>
</p>

## 快速开始

解压仓库后，在根目录运行这条命令，选择 Codex 或 Claude Code。

```bash
npx skills add ./skills/life-reset -g
```

打开新对话，试试下面这句。使用 Claude Code 时，把开头换成 `/life-reset`。

```text
$life-reset 简历改了六版，我还没投。
```

[手动安装](docs/install.md) · [纸笔练习](docs/worksheet.md) · 纯对话无需 Python

## 它会怎么问

> **你**　简历改了六版，我还没投。
>
> **教练**　最后一次点完保存，你接着做了什么？
>
> **你**　查地铁。单程 95 分钟。换了这份工作，我可能还是赶不上跟我妈吃晚饭。
>
> **教练**　假如明天就收到录用通知，你最想先问清哪件事？
>
> **你**　每周要去办公室几天。我一直没敢问，怕人家觉得我事儿多。

中午他问了。招聘页上的「弹性办公」，原来是每天都得来，可以晚半小时到。那天晚上，他给自己的求职表加了第一列，**预计几点到家**。

<sub>改编自模拟对话。<a href="examples/session.md">看完整案例，从这一问到第三周复盘 →</a></sub>

## 从第一天到第一次复盘

| 什么时候 | 你做什么 | 教练怎么配合 |
| --- | --- | --- |
| 早晨 | 留 15–30 分钟，写两个周二。五年后一切照旧，三年后如你所愿。 | 从你反复做的一件事问起。你想成为怎样的人，由你亲手写。 |
| 白天 | 六次停下来观察自己在做什么。另有三个问题，留给散步和等车时想。 | 按你的作息找空档，夜班也可以。漏了一次，等下一次机会。 |
| 睡前 | 用今天发生的事检验早上的猜测。 | 把反愿景、愿景、年目标、月项目、明天两三件事和底线放到[同一页](examples/session.md#一页计划)上。 |
| 下周 | 看哪些行动真正改变了生活，哪些压根没机会做。 | [复盘](skills/life-reset/playbook/return.md)时一次改一个条件。漏记保留为未知，随时可以暂停。 |

第一次默认走完[一日练习](docs/worksheet.md)。想精简可以直说，没想清楚的地方可以留到下一次。已经有计划，直接说「我断了三天，帮我看看哪里出了问题」。

## 带走什么

- **[日历提醒](skills/life-reset/playbook/calendar.md)**　为全天练习或一次停顿生成 ICS 文件。导入日历后，请在设备上确认通知。
- **[行动清单](examples/plan.md)**　导出 Markdown，或用 [CSV / XLSX](skills/life-reset/playbook/table.md) 更新状态。将改动写回前先核对预览。
- **[下次接着聊](skills/life-reset/playbook/bridge.md)**　用一句话记下停在哪一步，或授权本地存档。换个对话也能继续。

## 隐私与安全

**最难写的那句话，可以留在纸上。** 告诉教练「早晨的练习我做完了，内容不分享」就能继续。默认不另建档案，聊天记录的留存取决于你所用的平台。

本地 SQLite 档案为明文，更正会保留历史。请放在私有目录，别提交到仓库。情绪明显下坠时先停下负面想象。涉及危机、医疗或财务风险时，优先寻求现实中的专业支持。[安全边界](skills/life-reset/playbook/care.md)

## 开发与贡献

[技能入口](skills/life-reset/SKILL.md) · [本地命令](skills/life-reset/playbook/local.md) · [验证记录](docs/verification.md) · [贡献指南](CONTRIBUTING.md)

```bash
python3 -B -m unittest discover -s skills/life-reset/tests -v
```

本地脚本需要 Python 3.9+、SQLite 和 IANA 时区数据。可选依赖及跳过项见[测试说明](docs/verification.md)。

---

Life Reset 是独立项目，灵感来自 Dan Koe 的 [How to fix your entire life in 1 day](https://x.com/thedankoe/status/2010751592346030461)。采用 [MIT 许可](LICENSE)。
