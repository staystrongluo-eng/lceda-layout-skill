# 立创 EDA 工程级绘板 Skill（LCEDA Layout Skill）

> #嘉立创EDA AI生态热身赛

## 一句话定位

本仓库是一个面向嘉立创EDA专业版的 **AI 硬件设计规范 Skill**：把资深工程师的布板 SOP（器件手册前置提取、四阶段布局布线闭环、反例拦截、电源地铺铜范式与 DRC 2 次熔断）编译为 AI 可执行的工程约束与原生工程质检工具，解决 AI 画板“只求消飞线、无法直接量产”的问题。

## 安装

1. 安装最新版嘉立创EDA专业版（已验证环境：`lceda-pro` 4.1.128，默认参考路径 `D:\app\lceda-pro\lceda-pro.exe`）。
2. 准备 Python 3 环境（PDF 手册提取需安装 `pypdf`；其余核心解析、评分与 Gerber 校验脚本仅依赖 Python 标准库）。
3. 将本仓库作为 Agent Skill 加载至你的 Agent 宿主（如 Google Antigravity、Claude Code、Codex、Trae 等），并确认 `lceda-pro doctor` 可正常返回（PowerShell 下需配合 `| Out-String` 捕获标准输出）。

## 使用方法：发给 AI 的实战绘板提示词

加载本 Skill 后，在开始让 AI 自动布局布线前（或在对话中纠偏走线风格时），建议直接复制发送以下约束提示词，防止 AI 为追求“最短路径”而拉出大段斜线、穿电容焊盘或留下 T 型分叉：

### 标准完整版（开局必发）

```text
请严格按照本 Skill（SKILL.md 与 rules/LCEDA-RULES.md）执行 PCB 布局与布线，并强制遵守以下布线几何与美观铁律：

1. 横平竖直，45° 仅作转角过渡：所有信号与电源走线必须以水平（0°）和垂直（90°）为主干，45° 短斜线仅允许用于两个正交方向之间的拐角过渡；严禁为了追求“最短路径”而直接从起点向终点拉长距离斜线（正交优先，拒绝斜跨）。
2. 禁止从电容/阻容器件内部穿线：尽量避免从贴片电容、电阻、电感的两个焊盘内侧（器件本体下方/引脚之间）穿线走过，优先从器件外侧绕行；退耦电容就近接电源引脚后从外侧引出。
3. 禁止 T 型走线（T-Junction）与碎线段：严禁在主干线中间直接分叉形成 T 型节点，多点连接须从焊盘或过孔端引出（规范菊花链/星型拓扑）；禁止留下 <0.5 mm 锯齿碎线、90° 直角与锐角折返。
4. 布局联动与视觉美观：整板走线须整齐成束、间距均匀、平行度一致，追求量产级工程美感；若当前器件摆放导致无法横平竖直走线或被迫穿器件内部，请先微调或旋转非结构件后再布线，不要硬绕丑线。
5. 量化自检门槛：布线与铺铜完成后，必须跑通 epru_reader.py + route_score.py + lceda-pro 严格 DRC，确保非 45° 走线 = 0、T 型节点 = 0、90° 拐角 = 0 且 DRC 归零。
```

### 简短纠偏版（对话中途提醒 AI 用）

```text
严格按 Skill 规范重新整理走线：保持横平竖直、整齐美观，45° 仅用于拐角过渡，严禁为了追求最短路径而拉长斜线；尽量避免从电容/电阻内部穿线，严禁 T 型分叉和碎线段，如有阻碍优先微调器件朝向。
```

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
```

## 3 个测试案例与预期结果

| 案例目录 | 定位 | 预期结果 |
|---|---|---|
| `cases/case1_dual_foc_6layer/` | 真实已打样 6 层双路 FOC 板（`FOC_LL`，62.00 × 42.00 mm，由 Gemini 4 Neon 超高 + Google Antigravity 完成设计） | 原生解析 27,029 条记录 0 错误；检出 725 段 `<0.5 mm` 碎线段、48 处 90° 拐角与 12 处锐角回折；Gerber 闸门 100% 一致通过；本机 `lceda-pro 4.1.128` 严格 DRC 通过（`cli_case1_drc.json`） |
| `cases/case2_buck_mcu_4layer/` | 4 层 ESP32-S3 + SY8089AAAC 平衡小车 AI 控制板（`64.00 × 39.20 mm`） | 原生解析 16,512 条记录 0 错误，Inner1/Inner2 信号线为 0（符合 `RT-04`）；检出 22 段非 45° 走线、326 段 `<0.5 mm` 碎线、25 处 90° 拐角与 13 个 T 型节点，综合代价分 `357,542.19` |
| `cases/case3_conflict_recovery/` | DRC 拥堵聚类与 2 次熔断恢复用例 | 5 条违规去重为 4 条、识别拥堵区并标记 `rip_up_and_reroute`，迭代 `4→4→4` 触发熔断回滚（已实测产出 `triage_breaker_report.json`） |

## 验收与实测

- 目标验收表见 [`ACCEPTANCE.md`](ACCEPTANCE.md)（当前 **7/8 通过，87.5%**）
- 完整工程规范原文见 [`rules/LCEDA-RULES.md`](rules/LCEDA-RULES.md)
- 多模型兼容性实测矩阵见 [`benchmarks/model_matrix.md`](benchmarks/model_matrix.md)
- 演示视频提纲见 [`docs/demo_video_script.md`](docs/demo_video_script.md)

#嘉立创EDA AI生态热身赛
