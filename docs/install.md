# 安装 Life Reset

[中文首页](../README.md) · [English](../README.en.md) · [Manual install](#manual-install)

想先体验一次，可以从[纸笔练习](worksheet.md)开始。聊天只需要支持 Agent Skills 的工具。导出日历、写入本地档案或读写表格时，再配置 [Python 环境](verification.md)。

## 从私有仓库安装

有访问权时，确认已登录 [GitHub CLI](https://cli.github.com/)，在一个还没有同名目录的位置执行。第二行需要 Node.js 和 npx。

```bash
gh repo clone wispig66/life-reset-skill
npx skills add ./life-reset-skill/skills/life-reset -g
```

已经克隆过就从本地根目录继续。若远程安装遇到鉴权错误，先确认浏览器能打开仓库。可以在 GitHub 上选 Code → Download ZIP，再按下文安装。请勿把访问令牌粘贴到聊天或命令行中。

## 用 Skills CLI 安装

解压仓库，进入能看到 `skills/life-reset/SKILL.md` 的目录。安装前可以先读[技能入口](../skills/life-reset/SKILL.md)，再用 [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-add) 检查它能发现哪些技能。需要 Node.js 和 npx，首次下载 CLI 通常需要联网。

```bash
npx skills add ./skills/life-reset --list
```

列表应包含 `life-reset`。用下面的命令安装到个人目录，按提示选择工具。如果目录已有同名技能，先比对自己的改动。

```bash
npx skills add ./skills/life-reset -g
```

## Manual install

没有 npx 时，将整个 `skills/life-reset/` 放到所用工具的个人技能目录。离线复制也可以，模型是否能离线运行取决于宿主。

Copy the complete `skills/life-reset/` folder into the skills directory for your agent. Keep `playbook/`, `agents/` and `scripts/` alongside `SKILL.md`. Open a fresh chat and use the invocation below.

| 工具 / Agent | 安装后入口 / Entry file | 新对话 / Invoke |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/life-reset/SKILL.md` | `$life-reset` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/life-reset/SKILL.md` | `/life-reset` |

## 第一次试用

在命令后面接一个真实片段。下面三句任选一句，替换成自己的情形。

- 想重启　「我每晚都看转行的课程，可上次动手做作品是两个月前。」
- 想私下做　「我今天只上线一次。把整天的练习留给我，答案我写在纸上。」
- 已有计划　「原定午休写十分钟，最近四次午休都在开会。帮我看一下。」

新开始时，教练会先听一件事，带你走到第一个可以动笔的地方。已有计划时，从当前的卡点开始。

若找不到技能，先核对入口文件的位置，常见情况是解压后多套了一层同名目录。再重启工具，检查个人技能是否启用。只有入口可读时仍能做练习，文件导出需要完整脚本目录。
