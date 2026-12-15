# 参与 Life Reset

[首页](README.md) · [技能入口](skills/life-reset/SKILL.md) · [验证记录](docs/verification.md)

最有用的反馈通常很短。用虚构场景说明当时说了什么、教练做了什么，以及它漏听了哪一个事实。

> 「我连续三天没练琴，那三天我都在照护家人。」教练建议把练习缩到五分钟。希望它先确认那几天有没有可用的时间。

请勿附上真实聊天记录、日记、个人档案、日历、表格或凭证。报告脚本问题时，提供操作系统、Python 版本、最小合成输入和错误码。若问题可能暴露私人内容，请通过可用的私密渠道联系维护者，公开讨论里省去敏感细节。

## 提交改动前

- 改教练行为，给出一段改前与改后的简短对话，再试一次用户拒绝回答、只想暂停或暂时没有机会的情形。
- 修脚本缺陷，在 [tests](skills/life-reset/tests/) 加最小复现，确认它能捕捉问题，再运行[回归测试](docs/verification.md#重跑测试)。说明跳过了哪些可选项。
- 改安装或用户可见行为，同时检查[中文首页](README.md)和[英文首页](README.en.md)。改导出格式时，请用[合成输入](examples/input.json)重新生成示例。

## English

A fictional exchange that shows what the coach missed makes a useful bug report. For code changes, include a small regression test and [local results](docs/verification.md). Keep personal conversations, journals, databases, calendars and credentials out of issues and patches. Update both READMEs when a change affects installation or user-facing behavior.

## 分发文件

技能源文件在 `skills/life-reset/`。修改后运行 `python3 tools/package_skill.py` 同步生成两个 ZIP、单文件和对话页，提交前用 `python3 tools/package_skill.py --check` 验证。新附件要加入脚本的文件清单。新增平台时，在[安装表](docs/install.md#manual-install)写明实际目录，按[验证记录](docs/verification.md#安装范围)复测。客户端能否发现技能，需要另外核实。
