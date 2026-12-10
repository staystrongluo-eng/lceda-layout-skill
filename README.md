# LCEDA 规则驱动 AI 画板全流程 Agent Skill

> #嘉立创EDA AI生态热身赛

## 一句话定位

本仓库是一个面向嘉立创EDA专业版的 **AI 硬件设计规范 Skill**：把资深工程师的布板 SOP（器件手册前置提取、四阶段布局布线闭环、反例拦截、电源地铺铜范式与 DRC 2 次熔断）编译为 AI 可执行的工程约束与原生工程质检工具，解决 AI 画板“只求消飞线、无法直接量产”的问题。

## 安装

1. 安装最新版嘉立创EDA专业版（已验证环境：`lceda-pro` 4.1.128，`bridgeVersion: 4.1.128.eafc08c8`）。
2. 准备 Python 3 环境（PDF 手册提取需安装 `pypdf`；其余核心解析、评分与 Gerber 校验脚本仅依赖 Python 标准库）。
3. 将本仓库作为 Agent Skill 加载至你的 Agent 宿主（如 Google Antigravity、Claude Code、Codex、Trae 等），并确认 `lceda-pro doctor` 返回 `ok: true`（Windows PowerShell 下需配合 `| Out-String` 捕获输出）。

## 运行命令

> 说明：`lceda-pro open --path` 支持 `.eprj` / `.eprj2` / `.eprj3` / `.elib`（**不含 `.epro2`**）。只读解析可直接读取 `.epro2` / `.epru`，写回与 DRC 核验须使用 `.eprj3`。

```bash
# 器件手册前置提取：从官方 PDF 抽取 Layout Guidelines 与毫米级判据
python tools/extract_layout.py --pdf <官方手册.pdf> --output layout_guide.json

# P1 读图：解析原生工程为板级图模型 board.json（自动校准 RULE mil/mm 单位陷阱）
python tools/epru_reader.py --input <工程文件路径> --output board.json

# P2 评分：逐图元跑判据与 §5.1 走线代价函数
python tools/route_score.py --board board.json --rules rules/lceda-rules.yaml --output audit.json

# P3 熔断与聚类：DRC 去重聚类 + 连续 2 次未下降熔断回滚
python tools/drc_triage.py --violations <drc.json> --history 4,4,4 --output triage_report.json

# P4 交付物一致性闸门：Gerber 与原生工程一致性校验
python tools/gerber_gate.py --board board.json --gerber <gerber.zip> --output gerber_gate_report.json

# 运行全部自动化单元测试
python -m unittest discover -s tests -v
```

## 3 个测试案例与预期结果（全部已实测跑通）

| 案例目录 | 定位 | 实测预期结果 |
|---|---|---|
| `cases/case1_dual_foc_6layer/` | 真实已打样 6 层双路 FOC 板（`FOC_LL`，62.00 × 42.00 mm，STM32G474 + 2×DRV8313，由 Gemini 4 Neon 超高 + Google Antigravity 完成设计） | 原生解析 27,029 条记录 0 错误；本机 `lceda-pro` 严格 DRC `passed: true`（6194 ms）；`route_score` 检出 725 段 `<0.5 mm` 碎线段、48 处 90° 拐角与 12 处锐角回折；Gerber 闸门 100% 通过 |
| `cases/case2_buck_mcu_4layer/` | 真实 4 层平衡小车 AI 控制板（64.00 × 39.20 mm，ESP32-S3 + SY8089AAAC Buck + TP4056 + ES8311） | 原生解析 16,512 条记录 0 错误；双内电层 0 信号线；`route_score` 定位 22 段非 45° 斜线、326 段 `<0.5 mm` 碎线段、25 处 90° 拐角与 8 处锐角回折（代价总分 357,542.19） |
| `cases/case3_conflict_recovery/` | DRC 拥堵聚类与 2 次熔断恢复用例 | 5 条违规去重为 4 条、识别拥堵区并标记 `rip_up_and_reroute`，迭代 `4→4→4` 触发熔断回滚（已实测产出 `triage_breaker_report.json`） |

## 验收与实测

- 目标验收表见 [`ACCEPTANCE.md`](ACCEPTANCE.md)（当前 6/8 通过）
- 完整工程规范原文见 [`rules/LCEDA-RULES.md`](rules/LCEDA-RULES.md)
- 多模型兼容性实测矩阵见 [`benchmarks/model_matrix.md`](benchmarks/model_matrix.md)
- 演示视频提纲见 [`docs/demo_video_script.md`](docs/demo_video_script.md)

#嘉立创EDA AI生态热身赛
