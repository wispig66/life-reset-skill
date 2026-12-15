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

## 安装范围

Skills CLI 1.11.0 在隔离的个人目录内安装本地副本，检查 Codex 与 Claude Code 的入口和文件。直接按远端仓库名安装曾在私有权限下认证失败，首页采用先克隆再安装的方式。[安装说明](install.md)

安装核验不覆盖两个宿主的全部对话行为。日历测试检查文件内容，未在个人设备上导入或测试通知。