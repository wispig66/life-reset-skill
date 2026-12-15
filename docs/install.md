# 把 Life Reset 用在你的 Agent 里

[中文首页](../README.md) · [English](../README.en.md) · [Manual install](#manual-install) · [测试范围](verification.md#安装范围)

**只想马上试一次？** 打开[对话版](chat.md)，复制整段到一个私人新对话。只聊天不用装 Python，也不用给日历、通讯录或硬盘权限。想把它留在技能列表里，再按下面的产品名安装。

## 桌面端和网页

在 GitHub 点开下面的文件，点右上角的下载按钮 **Download raw file**。只选一份。私有仓库需要登录并拥有读取权限，请勿把访问令牌交给 Agent。

| 你用的产品 | 下载什么 | 在哪里用 |
| --- | --- | --- |
| [Kimi Work 桌面端](https://www.kimi.com/features/skills) | [单文件](../downloads/life-reset.md) | 在技能里上传本地 Markdown。也可以尝试上传 [ZIP](../downloads/life-reset.zip) 来保留附件。 |
| [腾讯 WorkBuddy](https://main.qcloudimg.com/raw/document/product/pdf/862_129183_cn.pdf#page=5) | [文件夹包](../downloads/life-reset.zip) | 解压后，在「技能 → 添加技能 → 上传技能」选择整个 `life-reset` 文件夹。只收 Markdown 时用[单文件](../downloads/life-reset.md)。 |
| [百度搭子 DuMate 个人桌面版](https://cloud.baidu.com/discover/dumate-personal-skill-manage.html) | [单文件](../downloads/life-reset.md) | 「技能 → 安装技能 → 安装」，上传本地 Markdown。 |
| [TraeWork](https://docs.trae.cn/work_skills) | [根目录包](../downloads/life-reset-flat.zip) | 在技能中直接上传 ZIP，打开压缩包第一层就能看到 `SKILL.md`。 |
| [TRAE SOLO](https://developer.volcengine.com/articles/7598410511910502438) | [单文件](../downloads/life-reset.md) | 把下载的文件放入一个新的 `life-reset` 文件夹，命名为 `SKILL.md`。在「设置 → 规则和技能 → 技能 → 创建」导入。 |
| [Claude](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills) | [文件夹包](../downloads/life-reset.zip) | 在允许使用自定义技能和代码执行的账户中上传 ZIP，保留最外层的 `life-reset/`。 |
| [ChatGPT 工作区](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) | [文件夹包](../downloads/life-reset.zip) 或 [根目录包](../downloads/life-reset-flat.zip) | 有权限时在 Skills → Add → Upload from your computer 按窗口要求选择格式，确认扫描通过、名称正确后再启用。若没有该入口，直接用[对话版](chat.md)。 |
| [千问 AI 平台](https://platform.qianwenai.com/docs/agent-infra/skills/introduction) | [根目录包](../downloads/life-reset-flat.zip) | 在业务空间新建自定义 Skill，通过审核后[挂载到自己的智能体](https://platform.qianwenai.com/docs/agent-infra/managed-agents/build-agent/skills)。千问普通聊天可用对话版。 |
| [扣子内的 TRAE 编程轻量版](https://docs.coze.cn/guides_vibe_coding_skill) | [根目录包](../downloads/life-reset-flat.zip) | 从首页输入框的「技能」上传技能包，检查平台重新打包后的预览。 |

单文件保留完整的一天和后续复盘，只做对话。两种 ZIP 内的教练规则和脚本相同，区别只在最外层有没有文件夹。上表依据各产品的官方导入说明整理，云端审核与运行权限以你的客户端为准。若预览里找不到 `life-reset`，先看它要求哪一层放 `SKILL.md`。不要上传整个源码仓库。

工作区、群聊和共享设备可能让别人接触到对话或文件。用私人会话，反思原稿可以一直留在纸上。上传技能只需要上面的技能文件，无需自己的记录。[隐私说明](privacy.md)

## 在终端安装

在空目录里执行第一行，需要有仓库访问权并已登录 [GitHub CLI](https://cli.github.com/)。已克隆的用户直接进入仓库再执行最后一行。需要 Node.js 和 npx。

```bash
gh repo clone wispig66/life-reset-skill
cd life-reset-skill
npx skills@1.11.0 add ./skills/life-reset -g -a kimi-code-cli --copy
```

将 `kimi-code-cli` 换成下表的安装名。`-g` 安装给当前用户，`--copy` 复制文件。如果已有同名技能，先比较差异。已有相同个人目录的工具只装一次即可。安装名来自 [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)。表内是 1.11.0 实际写入的位置，包括几个工具共用的 `~/.agents/skills/`。使用自定义路径时，以客户端配置为准。

## Manual install

没有终端也可以。[下载文件夹包](../downloads/life-reset.zip)，解压后将整个 `life-reset` 文件夹放到下表第三列的目录里。`~` 代表个人主目录。以 Kimi Code 为例，最终应能直接打开 `~/.agents/skills/life-reset/SKILL.md`。

Download the [folder ZIP](../downloads/life-reset.zip) and extract it. Place the entire `life-reset` folder inside the directory in the last column. Keep the supporting files together. If you use the CLI command above, replace `kimi-code-cli` with the ID from the middle column. Start a private chat and ask the agent to use `life-reset`. For upload forms that expect `SKILL.md` at the archive root, use the [flat ZIP](../downloads/life-reset-flat.zip).

| 工具 / Agent | 安装名 / CLI ID | 个人技能目录 / Parent directory |
| --- | --- | --- |
| Kimi Code CLI | `kimi-code-cli` | `~/.agents/skills/` |
| Qwen Code | `qwen-code` | `~/.qwen/skills/` |
| 腾讯 CodeBuddy | `codebuddy` | `~/.codebuddy/skills/` |
| TRAE 国内版 | `trae-cn` | `~/.trae-cn/skills/` |
| TRAE 国际版 | `trae` | `~/.trae/skills/` |
| Qoder 国内版 | `qoder-cn` | `~/.qoder-cn/skills/` |
| Qoder 国际版 | `qoder` | `~/.qoder/skills/` |
| 通义灵码 Lingma | `lingma` | `~/.lingma/skills/` |
| MiniMax Code | `minimax-code` | `~/.minimax/skills/` |
| 华为 CodeArts Agent | `codearts-agent` | `~/.codeartsdoer/skills/` |
| iFlow CLI | `iflow-cli` | `~/.iflow/skills/` |
| AstrBot | `astrbot` | `~/.astrbot/data/skills/` |
| OpenClaw | `openclaw` | `~/.openclaw/skills/` |
| Hermes Agent | `hermes-agent` | `~/.hermes/skills/` |
| [Codex](https://developers.openai.com/codex/skills/) | `codex` | `~/.agents/skills/` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `claude-code` | `~/.claude/skills/` |
| Cursor | `cursor` | `~/.agents/skills/` |
| Gemini CLI | `gemini-cli` | `~/.agents/skills/` |
| GitHub Copilot | `github-copilot` | `~/.agents/skills/` |
| OpenCode | `opencode` | `~/.agents/skills/` |
| Windsurf | `windsurf` | `~/.codeium/windsurf/skills/` |
| Antigravity | `antigravity` | `~/.gemini/config/skills/` |
| Cline | `cline` | `~/.agents/skills/` |
| Zed | `zed` | `~/.agents/skills/` |
| Pi | `pi` | `~/.agents/skills/` |
| Kiro CLI | `kiro-cli` | `~/.kiro/skills/` |

如果 Agent 在服务器或容器里运行，把文件放在运行它的账户能读到的目录。比如 [OpenClaw](https://docs.openclaw.ai/skills) 的个人技能可能被多个 Agent 读取，只想给一个工作区用时，放到该工作区的 `skills/life-reset/`。只在一个项目用 Kimi Code 或 OpenCode，也可以放到项目的 `.agents/skills/life-reset/`。不要把私人记录放进共享项目。

## 第一次试用

打开新对话，先在技能列表里找 `life-reset`。可以点选后发下面这句话。Codex 也可用 `$life-reset`，Claude Code 可用 `/life-reset`。

> 我每晚都看转行的课程，可上次动手做作品是两个月前。请用 life-reset 陪我做一次完整练习。

教练会从一件具体的事开始。要私下做，可以说「我今天只上线一次，把整天的练习留给我」。已有计划，可以说「原定午休写十分钟，最近四次午休都在开会，帮我看一下」。

如果列表没有更新，检查个人技能是否启用、目录是否多套了一层，再重启客户端。没有工具权限仍能用纸笔完成。需要导出日历、表格或本地接续时，使用完整文件夹，核对 [Python 环境](verification.md) 和读写权限。只有你选择导入并确认通知后，设备才可能提醒你。
