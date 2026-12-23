# 安装 Life Reset

[返回首页](../README.md) · [第一次使用](../README.md#第一次使用) · [安装目录](#manual-install) · [验证记录](verification.md#安装范围)

先认准你打开的产品。**Kimi Work 和 Kimi Code、Claude 和 Claude Code 用不同的安装方式。** 有「上传技能」按钮就按下表导入。用编辑器、终端或自己部署的 Agent，可以[直接放文件夹](#manual-install)或[运行安装命令](#在终端安装)。

**把链接发给助手后，它说打不开？** 先在自己的浏览器里确认能访问[技能目录](https://github.com/wispig66/life-reset-skill/tree/main/skills/life-reset)。浏览器的登录权限未必和助手相同。能看到文件的话，可以按下表导入，或[手动放入技能目录](#manual-install)。不用把账号、密码或令牌发到对话里。

## 桌面端和网页

点下表中对应的文件即可下载。单文件版若在浏览器里显示为文字，右键点击链接，选「链接另存为」，保存为 `SKILL.md`。安装前可以先[检查技能内容](../skills/life-reset/SKILL.md)。

**点了没反应？** 也可以[下载仓库 ZIP](https://github.com/wispig66/life-reset-skill/archive/refs/heads/main.zip)，解压后打开 `downloads/`，从里面取出对应文件。请勿把整个仓库上传到 AI。

| 产品和官方说明 | 选哪个文件 | 安装和启动 |
| --- | --- | --- |
| [Kimi Work 桌面端](https://www.kimi.com/features/skills) | [技能包](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset.zip) | 在技能里上传本地 ZIP。在新对话里输入 `/`，选 `life-reset`。只想导入一个文件也可选[单文件](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset.md)。 |
| [腾讯 WorkBuddy](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) | [技能包](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset.zip) | 「技能 → 添加技能 → 上传技能」。按选择窗口导入 ZIP，若要求文件夹，先解压再选 `life-reset`。在「已安装」中启用，打开新任务。 |
| [百度搭子 DuMate 个人桌面版](https://cloud.baidu.com/discover/dumate-personal-skill-manage.html) | [技能包](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset.zip) 或[单文件](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset.md) | 「技能 → 安装技能 → 安装」，上传后打开开关。 |
| [TraeWork](https://docs.trae.cn/work_skills) | [根目录 ZIP](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset-flat.zip) | 「插件市场 → 技能 → 上传技能 → 确认」。在对话里输入 `/`，选 `life-reset`，也可从「已安装」点击「运行技能」。 |
| [TRAE SOLO](https://developer.volcengine.com/articles/7598410511910502438) | [单文件](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset.md) | 把文件放入新建的 `life-reset` 文件夹，改名为 `SKILL.md`。「设置 → 规则和技能 → 技能 → 创建」导入，在对话里说出技能名。 |
| [Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude) | [技能包](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset.zip) | 启用代码执行与文件创建。侧栏 Plugins → Add → Upload plugin。若仍显示 Customize，选 Skills → + → Create skill → Upload a skill。上传后启用并在新对话中点名使用。 |
| [ChatGPT 工作区](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) | [技能包](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset.zip)，若窗口要求首层有 `SKILL.md` 则选[根目录 ZIP](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset-flat.zip) | Plugins → Skills → Add → Upload from your computer。扫描通过后，在新对话输入 `@` 选中技能。没有入口时先检查账号和工作区权限。 |
| [千问 AI 平台](https://platform.qianwenai.com/docs/agent-infra/skills/introduction) | [根目录 ZIP](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset-flat.zip) | 在业务空间内创建自定义 Skill，上传后[挂载到自己的智能体](https://platform.qianwenai.com/docs/agent-infra/managed-agents/build-agent/skills)，进入该智能体的对话。 |
| [扣子内的 TRAE 编程轻量版](https://docs.coze.cn/guides_vibe_coding_skill) | [根目录 ZIP](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset-flat.zip) | 从首页输入框的「技能」上传技能包，在预览中确认已识别 `life-reset`，再开始新任务。 |

点名使用时可以说「请用 life-reset 帮我梳理一下。我想转行，学了两个月，还是没开始做作品」。

**为什么有三种文件？** 两个 ZIP 内容相同，区别在于解压后第一层是 `life-reset/` 文件夹还是直接看到 `SKILL.md`。单文件有技能名称和触发说明，适合只接收 Markdown 的客户端，能引导你做完一天和后续复盘，不含本地脚本。三种格式只选一种。

桌面和云端步骤依据上表链接的产品文档整理，菜单和权限可能随版本变化。没有逐一登录上传或验证云端审核。若你使用工作区或共享设备，请先了解谁能看到聊天内容。反思原稿可以一直留在纸上。[隐私说明](privacy.md)

## 在终端安装

需要 Git、Node.js 22.20 以上和 npx。在空目录运行前两行。已克隆过仓库，直接进入仓库根目录即可。

```bash
git clone https://github.com/wispig66/life-reset-skill.git
cd life-reset-skill
```

**选择一个 Agent。** 例如只装给 Kimi Code CLI，在仓库根目录执行下面这一条。

```bash
npx skills@1.11.0 add ./skills/life-reset -g -a kimi-code-cli --copy
```

换成 Codex 时，把 `kimi-code-cli` 换成 `codex`。Claude Code 用 `claude-code`，TRAE 国内版用 `trae-cn`，其余名称见下表。省略 `-a kimi-code-cli` 可交互选择。`-g` 表示在当前用户下安装，`--copy` 会复制技能目录。核对目的地后再确认。若已有同名技能，先比较内容。共用一个目录的 Agent 只需放一份。

## Manual install

[下载技能包](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset.zip)，解压后把整个 `life-reset` 文件夹放到下表第三列。若已经克隆源码，可直接复制 `skills/life-reset/`。`~` 代表当前用户主目录。Windows 可以在资源管理器地址栏输入 `%USERPROFILE%` 打开主目录。按需要创建缺少的文件夹。

Download the [folder ZIP](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset.zip), extract it and put the whole `life-reset` folder inside the directory in the last column. Keep its supporting files. [Start your first session](../README.en.md#first-session).

表内是 [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) 1.11.0 的实测写入位置。自定义配置可能改变客户端读取的位置。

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

## 第一次试用

在你刚安装的客户端开一个私人会话，在输入框里使用下面对应的写法。斜杠命令发给 Agent，不在系统终端里执行。

| 产品和调用说明 | 可以直接发的一句话 |
| --- | --- |
| [Codex CLI / IDE](https://developers.openai.com/codex/skills/) | `$life-reset 我想换工作，可每次打开招聘软件都只看不投。` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `/life-reset 我想换工作，可每次打开招聘软件都只看不投。` |
| [Kimi Code CLI](https://www.kimi.com/code/docs/kimi-code-cli/customization/skills.html) | `/skill:life-reset 我想换工作，可每次打开招聘软件都只看不投。` |
| [Qwen Code](https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/) | `/life-reset 我想换工作，可每次打开招聘软件都只看不投。` |
| [OpenClaw](https://docs.openclaw.ai/tools/slash-commands) | `/skill life-reset 我想换工作，可每次打开招聘软件都只看不投。` |

**看到什么才算成功？** 技能列表或选择器里出现 `life-reset`，说明客户端发现了它。有调用记录的客户端，还可以核对本轮是否真的用了这个技能。只看回复像不像教练，无法确认技能已加载。[查看一次完整对话](../examples/restart/session.md)

## 找不到技能怎么办

1. **列表里没有。** 检查目录。以 Codex 为例，路径应为 `~/.agents/skills/life-reset/SKILL.md`，中间只有一层 `life-reset`。若在远程服务器或容器运行，把文件放在运行 Agent 的账号下。
2. **导入失败。** 客户端要求根目录有 `SKILL.md` 时用 [life-reset-flat.zip](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset-flat.zip)。要求一个技能文件夹时用 [life-reset.zip](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset.zip)。账号缺少技能权限时，请检查工作区设置。
3. **装了却没有调用。** 启用后重开会话或重启客户端。选中技能或使用上表的命令。只想在一个项目里用时，Kimi Code 和 OpenCode 可将文件夹放在项目的 `.agents/skills/`。[OpenClaw](https://docs.openclaw.ai/skills) 可用工作区的 `skills/life-reset/`。不要在共享项目里保存个人进度。
4. **只能在对话里看到计划。** 生成文件需要完整技能和运行脚本的权限。检查 `scripts/reset.py`、[Python 环境](verification.md)和指定目录的读写权限。生成日历后还要自行导入并核对通知。

## Upload a skill

Choose your app below. Use a private workspace with Skills enabled. If you see a sign-in prompt, sign in to GitHub yourself. Keep credentials out of chat.

| Agent | Install and start |
| --- | --- |
| **Claude** | Plugins → Add → Upload plugin. Upload the [folder ZIP](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset.zip) intact. Enable the skill and ask for `life-reset` by name. |
| **ChatGPT with Skills enabled** | Plugins → Skills → Add → Upload from your computer. Use the [folder ZIP](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset.zip) or the [flat ZIP](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset-flat.zip) if the uploader requires `SKILL.md` at the root. After the scan, type `@` and select `life-reset`. |
| **Kimi Work desktop** | Upload the [folder ZIP](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset.zip) in Skills. Type `/` and select `life-reset`. |
| **Tencent WorkBuddy** | Skills → Add skill → Upload skill. Choose the [folder ZIP](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset.zip). If prompted for a folder, extract it and choose `life-reset`. Enable it under Installed and ask for it by name. |
| **Baidu DuMate Personal** | Skills → Install skill → Install. Upload the [folder ZIP](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset.zip). Enable it and ask for it by name. |
| **TraeWork** | Plugin marketplace → Skills → Upload skill. Upload the [flat ZIP](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset-flat.zip) intact. Type `/` and select `life-reset`. |
| **TRAE SOLO** | Rename the [single-file skill](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset.md) to `SKILL.md`. Import it under Settings → Rules & Skills → Skills → Create. Ask for `life-reset` by name. |
| **Qianwen AI Platform** | Create a custom skill in your workspace, upload the [flat ZIP](https://github.com/wispig66/life-reset-skill/raw/refs/heads/main/downloads/life-reset-flat.zip) and attach it to your agent. Open that agent and ask for `life-reset` by name. |

Once enabled, [start your first session](../README.en.md#first-session). For editors and command-line tools you can also [copy the skill folder manually](#manual-install).

## Command line install

With Git, Node.js 22.20+ and npx, run these commands from an empty directory. Choose your agent and confirm the destination. Already cloned? Run just the last line from the repository root.

```bash
git clone https://github.com/wispig66/life-reset-skill.git
cd life-reset-skill
npx skills@1.11.0 add ./skills/life-reset -g --copy
```

For Codex, check that you have `~/.agents/skills/life-reset/SKILL.md` with no extra enclosing folder. Enable the skill and restart the client.
