# 验证记录

[中文首页](../README.md) · [English](../README.en.md) · [测试源码](../skills/life-reset/tests/) · [贡献指南](../CONTRIBUTING.md)

2026-12-15 在 macOS 本地运行。首页徽章显示测试用例数。以下是这一次运行的结果。

| 环境 | 发现 | 通过 | 跳过 | 失败 |
| --- | ---: | ---: | ---: | ---: |
| Python 3.13.3，含可选依赖 | 88 | 88 | 0 | 0 |
| Python 3.9.6，仅标准库 | 88 | 80 | 8 | 0 |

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
| [执行与存档](../skills/life-reset/tests/test_system.py) | 29 | 写入、重试、修订冲突、跨版本记录 |
| [重启进度](../skills/life-reset/tests/test_protocol.py) | 24 | 分段接续、私下完成、本人要求略过 |
| [全天与单次提醒](../skills/life-reset/tests/test_fullday.py) | 14 | 夜班跨日、可用时长、夏令时 |
| [表格](../skills/life-reset/tests/test_grid.py) | 11 | 状态回收、公式、异常结构 |
| [执行日历](../skills/life-reset/tests/test_agenda.py) | 9 | 闰年、范围、时区和编码 |
| [单次提醒隔离](../skills/life-reset/tests/test_projection.py) | 1 | 生成单次提醒时不读取计划 |

## 复现示例清单

[对话](../examples/session.md)是虚构案例。[输入](../examples/input.json)是经过筛选的执行信息。[清单](../examples/plan.md)由仓库里的脚本生成。以下命令仅使用示例数据，先预览，再把文件写入临时目录，最后逐字节比较。在 macOS 或 Linux 的仓库根目录运行。

```bash
python3 -B - <<'PY'
import json, subprocess, sys, tempfile
from pathlib import Path

plan = json.loads(Path("examples/input.json").read_text(encoding="utf-8"))
with tempfile.TemporaryDirectory() as folder:
    out = Path(folder).resolve() / "plan.md"
    data = dict(op="export", format="md", start="2027-01-05", days=1,
                tz="Asia/Taipei", plan=plan, out=str(out))
    cmd = [sys.executable, "-B", "skills/life-reset/scripts/reset.py"]
    for args, mode in [([], "preview"), (["--commit"], "written")]:
        reply = subprocess.check_output(cmd + args, input=json.dumps(data).encode())
        if json.loads(reply)["mode"] != mode:
            raise RuntimeError(reply)
    if out.read_bytes() != Path("examples/plan.md").read_bytes():
        raise SystemExit("Output differs")
    print("OK: examples/plan.md")
PY
```

## 安装与验证范围

使用 Skills CLI 1.11.0，在隔离的用户目录中从本地路径发现一个名为 `life-reset` 的技能，并为 Codex 和 Claude Code 安装。Codex 目录包含完整技能，Claude Code 通过符号链接引用同一份文件。[安装说明](install.md)

自动化测试覆盖脚本和状态规则。安装检查只核对发现结果和落盘文件。模型在具体对话里的判断、真实设备上的日历通知和远端 CI 均未纳入这组测试。
