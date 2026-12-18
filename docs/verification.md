# 验证记录

[中文首页](../README.md) · [English](../README.en.md) · [测试源码](../skills/life-reset/tests/) · [贡献指南](../CONTRIBUTING.md)

2026-12-15 在 macOS 本地运行。下表只记录本地运行。[查看 GitHub Actions 中的最新结果](https://github.com/wispig66/life-reset-skill/actions/workflows/test.yml)。

| 环境 | 发现 | 通过 | 跳过 | 失败 |
| --- | ---: | ---: | ---: | ---: |
| Python 3.13.3，含可选依赖 | 90 | 90 | 0 | 0 |
| Python 3.9.6，仅标准库 | 90 | 82 | 8 | 0 |

仅标准库时跳过 6 项 XLSX 测试和 2 项使用第三方解析器读取 ICS 的测试。生成 ICS 和读写 CSV 仍有覆盖。

## 重跑测试

在仓库根目录执行。需要 SQLite、IANA 时区数据和支持硬链接的本地文件系统。

```bash
python3 -B -m unittest discover -s skills/life-reset/tests -v
```

在独立的 Python 3.13 虚拟环境中安装此次使用的可选依赖，然后重新执行测试。只做对话或纸笔练习可以省去这一整步。

```bash
python3 -m pip install openpyxl==3.1.5 defusedxml==0.7.1 icalendar==7.3.3
```

| 范围 | 用例 | 检查举例 |
| --- | ---: | --- |
| [执行与存档](../skills/life-reset/tests/test_system.py) | 31 | 写入、重试、修订冲突、跨版本记录 |
| [重启进度](../skills/life-reset/tests/test_protocol.py) | 24 | 分段接续、私下完成、本人要求略过 |
| [全天与单次提醒](../skills/life-reset/tests/test_fullday.py) | 14 | 夜班跨日、可用时长、夏令时 |
| [表格](../skills/life-reset/tests/test_grid.py) | 11 | 状态回收、公式、异常结构 |
| [执行日历](../skills/life-reset/tests/test_agenda.py) | 9 | 闰年、范围、时区和编码 |
| [单次提醒隔离](../skills/life-reset/tests/test_projection.py) | 1 | 生成单次提醒时不读取计划 |

## 复现示例清单

[对话](../examples/session.md)是虚构案例。[输入](../examples/input.json)是经过筛选的执行信息。[清单](../examples/plan.md)由仓库里的脚本生成。从仓库根目录运行下列命令。第一条逐字节比较 Markdown、检查文档路径和 SVG 格式。第二条需要上面的可选依赖，输出到一个尚不存在的目录。

```bash
python3 -B examples/verify.py
python3 -B examples/field/replay.py ../life-reset-replay
```

## 夜班和午休两组演练

1. 按[夜班请求](../examples/field/night.json)生成提醒，以独立解析器核对跨午夜的 8 个台北本地时刻、内容、显示提醒和事件标识。
2. 用临时虚构档案导出一周表格，编辑 XLSX 的状态，核对预览及文件指纹后写回。CSV 与 XLSX 的 5 行记录一致。重复导入均不新增记录。
3. 将午间行动移到 08:10，读回第 2 版，确认第 1 版仍可回看。[公开结果](../examples/field/results.json)与运行结果按内容比对。时间戳、日历标识和计划码每次独立生成。

## 对话怎样跑

两组 GPT-6.2 Sol 会话按顺序收到[相同四轮输入](../examples/dialogue.md)。通用助手不读技能，教练读取本仓库相同版本的技能入口与相关指引。另开会话演练[三次值班挤掉练琴](../examples/return.md)。这些是人工设计的模拟用户和模型实际输出。自评时看有没有捏造动机、代写身份或在用户只要一步时继续追问。回复会随上下文和模型变化。没有对真实用户做疗效或成功率测试。

2026 年 12 月 18 日另跑了[被裁后要不要转行](../examples/restart/compare.md)。普通组与教练组的前三条用户消息按顺序逐字相同，随后只在教练组继续到[第 14 轮](../examples/restart/session.md#第-14-轮)。另开一个会话单独验证对话版第一问。三个会话均使用 GPT-6.2 Sol，时间进展与求职结果均由测试者模拟。第 13 轮给出了当事人做不到的数量要求，第 14 轮在当事人纠正后调整。

同一案例的[文件样本](../examples/restart/session.md#如果还想把计划带出聊天窗口)单独用模拟数据运行。上海时间 2026 年 12 月 8 日，核对过清单内容、日历三个开始时刻和 CSV 与 XLSX 的逐格一致性。表格中两项完成、一项部分完成。没有导入设备或验证系统通知。

## 安装范围

下面三种结果分开记录。个人目录中的文件正确，只能证明安装成功。客户端列出技能后，是否自动选中它还取决于具体模型、上下文和权限。

| 检查 | 本地结果 |
| --- | --- |
| [安装表](install.md#manual-install)中的 26 个目标 | 用 Skills CLI 1.11.0 逐个安装本地源码。每次换空的个人目录，核对路径、文件名和每个文件的内容。26 项全部通过，每项 26 个文件，含 6 个测试文件。国内版和国际版分别计数。 |
| 原生客户端发现 | Kimi Code CLI 2.0.2 和 OpenCode 1.17.18 分别从项目的 `.agents/skills/` 和各自的 `.kimi-code/skills/`、`.opencode/skills/` 读到名称、说明和正确路径。每次只放一份。 |
| [两种 ZIP](install.md#桌面端和网页) 与[单文件](../downloads/life-reset.md) | 在独立项目解压或将单文件另存为 `life-reset/SKILL.md`。Codex CLI 0.177.3 与 OpenCode 1.17.18 均从项目的 `.agents/skills/` 识别这三种安装结果。两个 ZIP 各 20 个文件，均能从技能目录外启动 `scripts/reset.py --help`。 |
| [免安装对话](chat.md) | GPT-6.2 Sol 按「简历改了四遍 → 又收藏教程 → 想自己写 → 今天只上线一次」模拟四轮。检查了不代写动机、六次观察和离屏指引。初测第三轮缺少具体落笔点，复测时能从上次收藏教程的动作落笔，给出后续观察点，且没有在用户授权后假称能保管原稿或主动催促。 |

客户端发现测试禁用外网，使用隔离的个人目录。Kimi 读取本地工作区的技能列表，OpenCode 用 `opencode --pure debug skill`，Codex 用本地 app-server 的 `skills/list`。没有向这些客户端发送私人对话或调用收费模型。

桌面端和云端的导入方式依据[各产品官方文档](install.md#桌面端和网页)整理，未逐一登录上传、过审或测试模型自动触发。普通聊天只使用提示词。日历验证覆盖文件内容，未导入个人设备或实测通知。

### 重跑分发检查

在干净的仓库根目录执行。第一条只用 Python 标准库。后两条需要 Node.js 22.20 以上和 npm，首次安装 CLI 需要联网。用新的临时目录，测试不会安装到你常用的 Agent。

```bash
python3 -B tools/package_skill.py --check
cli_dir="$(mktemp -d)" && npm install --prefix "$cli_dir" --ignore-scripts --no-audit --no-fund skills@1.11.0
python3 -B tools/check_agents.py "$cli_dir/node_modules/skills/dist/cli.mjs"
```

[生成与一致性检查](../tools/package_skill.py)会比对下载文件与源码，并检查包内附件和离屏练习。[安装检查](../tools/check_agents.py)直接读取安装表中的目标和路径。两项均已加入 [GitHub Actions](../.github/workflows/test.yml)。客户端发现和对话演练为单独的本地验证。
