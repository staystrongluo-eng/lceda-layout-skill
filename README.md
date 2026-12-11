# 立创 EDA 工程级绘板 Skill（LCEDA Layout Skill）

[![Unit Tests](https://github.com/staystrongluo-eng/lceda-layout-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/staystrongluo-eng/lceda-layout-skill/actions/workflows/ci.yml)

> #嘉立创EDA AI生态热身赛

## 一句话定位

本仓库是一个面向嘉立创EDA专业版的 **AI 硬件设计规范 Skill**，并已接入**立创EDA官方 `lceda-pro` CLI**：把资深工程师的布板 SOP（器件手册前置提取、4/6 层板叠层与分地铺铜范式、四阶段布局布线闭环、反例拦截与 DRC 2 次熔断）编译为 AI 可执行的工程约束、官方 CLI 自动化闭环与原生工程质检工具，解决 AI 画板“只求消飞线、无法直接量产”的问题。

## 实测工程效果展示

### Case 1：6 层双路 FOC 板（`FOC_LL v1.0`）

<table>
  <tr>
    <th width="33%" align="center">3D 顶层渲染（双路驱动 + 功率区）</th>
    <th width="33%" align="center">3D 底层渲染（STM32G474 主控面）</th>
    <th width="33%" align="center">2D 顶层走线与 6 层分区铺铜</th>
  </tr>
  <tr>
    <td width="33%" align="center"><img src="docs/images/case1_foc_3d_top.png" alt="FOC_LL 3D Top" width="100%" /></td>
    <td width="33%" align="center"><img src="docs/images/case1_foc_3d_bottom.png" alt="FOC_LL 3D Bottom" width="100%" /></td>
    <td width="33%" align="center"><img src="docs/images/case1_foc_pcb_layout.png" alt="FOC_LL 2D Layout" width="100%" /></td>
  </tr>
</table>

### Case 2：4 层平衡小车 AI 控制板（`AI HEAD v1.1`）

<table>
  <tr>
    <th width="33%" align="center">3D 顶层渲染（ESP32-S3 + 音频/屏/摄像头）</th>
    <th width="33%" align="center">3D 底层渲染（磁吸 Dock + 阻容布局）</th>
    <th width="33%" align="center">2D 顶层走线与 4 层铺铜</th>
  </tr>
  <tr>
    <td width="33%" align="center"><img src="docs/images/case2_car_3d_top.png" alt="Case 2 3D Top" width="100%" /></td>
    <td width="33%" align="center"><img src="docs/images/case2_car_3d_bottom.png" alt="Case 2 3D Bottom" width="100%" /></td>
    <td width="33%" align="center"><img src="docs/images/case2_car_pcb_layout.png" alt="Case 2 2D Layout" width="100%" /></td>
  </tr>
</table>

## 官方 CLI 接入与职责分工

本 Skill 已通过 [`tools/cli_bridge.py`](tools/cli_bridge.py) 接入立创EDA专业版官方 CLI（已实测环境：`lceda-pro 4.1.128`），严格遵循官方 `cli-for-ai` 会话生命周期，并与 Python 原生几何质检形成互补：

- **官方 `lceda-pro` CLI 闭环（`tools/cli_bridge.py`）**：
  1. `lceda-pro doctor`：检查本机 CLI 桥接状态与版本（Windows PowerShell 自动强制 UTF-8 输出并通过 `| Out-String` 捕获）。
  2. `lceda-pro open --headless true --path <工程.eprj3>`：无头打开工程并获取 `sessionId`（显式拦截不受支持的 `.epro2` 与不存在的路径）。
  3. `lceda-pro invoke --session <id> --code-file <js>`：等待 `eda.dmt_Project.getCurrentProjectInfo()` 就绪后自动 `openDocument(pcbUuid)` 激活画布，执行 `eda.pcb_PrimitivePour.rebuildAllCopperRegions()` 重建全部覆铜，并调用 `eda.pcb_Drc.check(true, false, false)` / `checkDetailed()` 执行官方严格 DRC。
  4. `lceda-pro session close --session <id> --destroy`：任务结束后自动清理无头会话，不干扰用户可见窗口。
  - **本机双案例实测证据**：
    - Case 1（6 层 `FOC_LL`）：官方 CLI 严格 DRC 通过（[`benchmarks/logs/cli_case1_drc.json`](benchmarks/logs/cli_case1_drc.json)，`passed: true`，耗时 `6194 ms`）。
    - Case 2（4 层平衡小车）：官方 CLI 全部 6 块覆铜重建成功 + 严格 DRC 通过（[`benchmarks/logs/cli_case2_drc.json`](benchmarks/logs/cli_case2_drc.json)，`repourOk: 6`，`passed: true`，耗时 `14979 ms`）。
- **Python 原生工具链分工（补齐官方 DRC 盲区）**：
  - 官方 DRC 仅检查电气/间距/连通性，不检查“拉长斜线、穿电容中心、T 型分叉、碎线段、回流地孔过远”等工程工艺缺陷；因此由 `epru_reader.py` + `route_score.py` 直接解析 `.eprj3` / `.epro2` / `.epru` 进行几何与美学量化评分，并配合 `extract_layout.py`、`drc_triage.py` 与 `gerber_gate.py` 完成全流程闭环。

## 安装（1 分钟接入多宿主）

1. **安装最新版嘉立创EDA专业版**：已验证环境 `lceda-pro` 4.1.128（默认参考路径 `D:\app\lceda-pro\lceda-pro.exe`）。
2. **准备 Python 3 环境**：PDF 手册提取需 `pip install pypdf`；其余核心解析、评分、CLI 桥接与 Gerber 校验脚本均仅依赖 Python 标准库。
3. **加载为 Agent Skill**（`SKILL.md` 已包含标准 YAML Frontmatter，可被主流宿主自动识别）：
   - **Claude Code**：克隆到 `~/.claude/skills/lceda-layout-skill`（或当前项目 `.claude/skills/lceda-layout-skill`）。
   - **Codex / OpenClaw**：克隆到 `~/.codex/skills/lceda-layout-skill`（或工作区 `.agents/skills/lceda-layout-skill`）。
   - **Google Antigravity / Trae**：在对应工作区或全局 Skill 目录中导入本仓库根目录即可。
   - **环境自检**：运行 `python tools/cli_bridge.py --doctor`，确认返回 `"ok": true`。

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

> 说明：`lceda-pro open --path` 支持 `.eprj` / `.eprj2` / `.eprj3` / `.elib`（**不含 `.epro2`**）。只读解析可直接读取 `.epro2` / `.epru`，写回与官方 CLI DRC 核验须使用 `.eprj3`。

```bash
# 0. 官方 CLI 自检与无头覆铜+严格 DRC 闭环（需本机安装 lceda-pro 4.1.128+）
python tools/cli_bridge.py --doctor
python tools/cli_bridge.py --drc <工程文件路径>.eprj3 --output cli_drc.json

# 1. 器件手册前置提取：从官方 PDF 抽取 Layout Guidelines 与毫米级判据
python tools/extract_layout.py --pdf <官方手册.pdf> --output layout_guide.json

# 2. P1 读图：解析原生工程为板级图模型 board.json（自动校准 RULE mil/mm 单位陷阱）
python tools/epru_reader.py --input <工程文件路径> --output board.json

# 3. P2 评分：逐图元跑判据与 §5.1 走线代价函数（含 RT-11B 长斜线与 RT-33 穿器件中心检测）
python tools/route_score.py --board board.json --rules rules/lceda-rules.yaml --output audit.json

# 4. P3 熔断与聚类：DRC 去重聚类 + 连续 2 次未下降熔断回滚
python tools/drc_triage.py --violations <drc.json> --history 4,4,4 --output triage_report.json

# 5. P4 交付物一致性闸门：Gerber 与原生工程一致性校验
python tools/gerber_gate.py --board board.json --gerber <gerber.zip> --output gerber_gate_report.json

# 6. 运行全部自动化单元测试（14 项）
python -m unittest discover -s tests -v
```

## 3 个测试案例与预期结果

| 案例目录 | 定位 | 预期结果 |
|---|---|---|
| `cases/case1_dual_foc_6layer/` | 真实已打样 6 层双路 FOC 板（`FOC_LL`，62.00 × 42.00 mm，由 Gemini 4 Neon 超高 + Google Antigravity 完成设计） | 原生解析 27,029 条记录 0 错误；检出 725 段 `<0.5 mm` 碎线段、48 处 90° 拐角、12 处锐角回折、1 段 `>3 mm` 长斜线与 8 处穿器件中心（代价分 `656,534.5`）；Gerber 闸门 100% 一致通过；本机 `lceda-pro 4.1.128` 严格 DRC 通过（`cli_case1_drc.json`，6194 ms） |
| `cases/case2_buck_mcu_4layer/` | 4 层 ESP32-S3 + SY8089AAAC 平衡小车 AI 控制板（`64.00 × 39.20 mm`） | 原生解析 16,512 条记录 0 错误，Inner1/Inner2 信号线为 0（符合 `RT-04`）；检出 22 段非 45° 走线、30 段 `>3 mm` 长斜线、16 处穿器件中心、326 段 `<0.5 mm` 碎线、25 处 90° 拐角与 13 个 T 型节点（代价分 `366,842.19`）；本机 `lceda-pro 4.1.128` 6 块覆铜重建 + 严格 DRC 通过（`cli_case2_drc.json`，14979 ms） |
| `cases/case3_conflict_recovery/` | DRC 拥堵聚类与 2 次熔断恢复用例 | 5 条违规去重为 4 条、识别拥堵区并标记 `rip_up_and_reroute`，迭代 `4→4→4` 触发熔断回滚（已实测产出 `triage_breaker_report.json`） |

## 验收与实测

- 目标验收表见 [`ACCEPTANCE.md`](ACCEPTANCE.md)（当前 **7/8 通过，87.5%**）
- 迭代更新日志见 [`CHANGELOG.md`](CHANGELOG.md)（`v0.1.0` ~ `v0.4.0`）
- 完整工程规范原文见 [`rules/LCEDA-RULES.md`](rules/LCEDA-RULES.md)
- 多模型兼容性实测矩阵见 [`benchmarks/model_matrix.md`](benchmarks/model_matrix.md)
- 演示视频提纲见 [`docs/demo_video_script.md`](docs/demo_video_script.md)

#嘉立创EDA AI生态热身赛
