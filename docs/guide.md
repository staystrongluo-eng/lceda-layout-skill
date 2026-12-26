# 安装与使用

[返回首页](../README.md) · [工程图集与案例](showcase.md) · [绘板提示词](#绘板提示词) · [工具命令](#工具命令) · [设计规则](#设计规则与工具索引)

安装后可以先审查现有工程。运行 Python 工具时，请在仓库根目录执行命令。命令中的尖括号表示需要替换的路径。

## 安装方式

**方式 A：`npx skills` 跨宿主一键安装（推荐，支持 Claude Code / Codex / Cursor / Windsurf / Trae）**

```bash
npx skills add staystrongluo-eng/lceda-layout-skill
# 如仅需单独安装原理图画图规范 Skill：
npx skills add staystrongluo-eng/lceda-layout-skill --skill lceda-sch-rules
```

**方式 B：Windows PowerShell 一键安装脚本（免 Node，默认装入 Claude Code，已安装则自动 `git pull` 更新）**

```powershell
irm https://raw.githubusercontent.com/staystrongluo-eng/lceda-layout-skill/main/scripts/install.ps1 | iex
```

> 如需安装到 Codex（`~/.codex/skills`）或当前项目（`.agents/skills`），可先设置 `$env:LCEDA_SKILL_TARGET="codex"` 或 `"local"` 再执行上面命令。

**方式 C：macOS / Linux 一键安装脚本**

```bash
curl -fsSL https://raw.githubusercontent.com/staystrongluo-eng/lceda-layout-skill/main/scripts/install.sh | bash
```

如需安装到 Codex 或当前项目，将目标变量传给执行脚本的 `bash`：

```bash
# Codex 全局安装
curl -fsSL https://raw.githubusercontent.com/staystrongluo-eng/lceda-layout-skill/main/scripts/install.sh | LCEDA_SKILL_TARGET=codex bash
# 当前项目安装
curl -fsSL https://raw.githubusercontent.com/staystrongluo-eng/lceda-layout-skill/main/scripts/install.sh | LCEDA_SKILL_TARGET=local bash
```

## 手动安装与环境依赖

1. **安装最新版嘉立创EDA专业版**：已验证环境 `lceda-pro` 4.1.128（默认参考路径 `D:\app\lceda-pro\lceda-pro.exe`）。
2. **准备 Python 3 环境**：PDF 手册提取需 `pip install pypdf`；其余核心解析、评分、CLI 桥接与 Gerber 校验脚本均仅依赖 Python 标准库。
3. **手动指定宿主目录**（如不使用上方一键安装）：
   - **Claude Code**：克隆到 `~/.claude/skills/lceda-layout-skill`（或当前项目 `.claude/skills/lceda-layout-skill`）。
   - **Codex / OpenClaw**：克隆到 `~/.codex/skills/lceda-layout-skill`（或工作区 `.agents/skills/lceda-layout-skill`）。
   - **Google Antigravity / Trae**：在对应工作区或全局 Skill 目录中导入本仓库根目录即可。
   - **环境自检**：运行 `python tools/cli_bridge.py --doctor`，确认返回 `"ok": true`。

## 绘板提示词

加载本 Skill 后，在开始让 AI 自动布局布线前（或在对话中纠偏走线风格时），建议直接复制发送以下约束提示词，防止 AI 为追求“最短路径”而拉出大段斜线、穿电容焊盘或留下 T 型分叉：

### 分阶段设计

```text
请严格加载并执行本 Skill（SKILL.md 及 references/ 按需模块），按 Phase 0 → 1 → 2 → 3 → 4 推进，每完成一个 Phase 必须暂停并按 §0 模板输出回执表，等我回复“继续”再进下一阶段。同时强制遵守以下铁律：

1. 横平竖直，45° 仅作转角过渡：所有信号与电源走线必须以水平（0°）和垂直（90°）为主干，45° 短斜线仅允许用于两个正交方向之间的拐角过渡；严禁为了追求“最短路径”而拉出长距离斜线。
2. 禁止从电容/阻容器件内部穿线：尽量避免从贴片电容、电阻、电感的两个焊盘内侧穿线走过，优先从器件外侧绕行；退耦电容遵循 Via → Cap → Pin。
3. 禁止 T 型走线（T-Junction）、悬空死端与冗余双线：多点连接须从焊盘或过孔端引出；地铺铜已连通的相邻节点禁止重复拉线；禁止导线割断已有铺铜。
4. 换层过孔事前净距预检与布局联动：换层必须按过孔实际外径+安全间距预先校核，空间不足先错位或另选换层点；若器件摆放导致无法横平竖直走线，先微调或旋转非结构件后再布线。
5. 量化自检门槛：Phase 3/4 未贴出 route_score.py 与 cli_bridge.py --drc 真实输出前禁止宣称完成，确保非 45° 走线 = 0、T 型节点 = 0、90° 拐角 = 0 且 DRC 归零。
```

### 调整已有布线

```text
严格按 Skill 规范重新整理走线：保持横平竖直、整齐美观，45° 仅用于拐角过渡，严禁为了追求最短路径而拉长斜线；禁止穿电容/电阻内部、禁止 T 型分叉、悬空死端与割断铺铜，地铺铜已连通禁止重复拉线，换层前先校核过孔净距。
```

## 工具命令

在 Windows PowerShell 中运行测试时，如遇中文输出解码错误，可先执行 `$env:PYTHONUTF8 = "1"`，让 Python 主进程和子进程统一使用 UTF-8。

运行第 3 步后，查看 `audit.json` 中的 `fanout_review`。例如，支线端点落在一条完整主线的中部时，共端点计数 `t_junction_node_count` 可能为 0，此时应检查 `unsplit_t` 的位置和线段 ID。焊盘侧出、斜出、偏心和过早转角列在 `pad_exits`。这些候选供[逐处看图复核](../references/layout_review.md)，不改变原代价分。若 `pads_examined` 为 0，说明没有符合条件的焊盘可供检查。

批量质检请用临时工程副本。`run_drc_and_repour` 会关闭自己创建的临时窗口，包括可见的调试窗口。需要用户继续操作的展示窗口请单独管理，见 [CLI 工作流](../references/cli_workflow.md)。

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

# 6. 原理图画图规范自动体检（检查 .esch2 图幅、分区框、标题、栅格、线色、端口与属性）
python skills/lceda-sch-rules/scripts/check_sch_rules.py <工程目录或单张.esch2路径>

# 7. 生成可交互审板报告（输出使用新的独立文件）
python tools/visual_report.py --input cases/case4_foc_board2/input/FOC_LL_Board2.zip --output work/board2_review.html --save-audit work/board2_audit.json

# 8. 清线候选审查（默认只读，不生成输出工程）
python tools/auto_cleaner.py --input cases/case4_foc_board2/input/FOC_LL_Board2.zip --output work/candidate.zip --report work/candidates.json

# 9. 运行全部自动化单元测试
python -m unittest discover -s tests -v
```

> 自动清线不是电气连通性证明。默认模式不改工程；具体实验副本流程见 [维护者审查说明](pr34_review.md)。历史案例分数来自当时工具版本，不能与 v0.6.0 的评分模型直接比较。严格 DRC 和 Gerber 一致性检查也不等于打样或量产认证。

## 官方 CLI 接入与职责分工

本 Skill 已通过 [`tools/cli_bridge.py`](../tools/cli_bridge.py) 接入立创EDA专业版官方 CLI（已实测环境：`lceda-pro 4.1.128`），严格遵循官方 `cli-for-ai` 会话生命周期，并与 Python 原生几何质检形成互补：

- **官方 `lceda-pro` CLI 闭环（`tools/cli_bridge.py`）**：
  1. `lceda-pro doctor`：检查本机 CLI 桥接状态与版本（Windows PowerShell 自动强制 UTF-8 输出并通过 `| Out-String` 捕获）。
  2. `lceda-pro open --headless true --path <工程.eprj3>`：无头打开工程并获取 `sessionId`（显式拦截不受支持的 `.epro2` 与不存在的路径）。
  3. `lceda-pro invoke --session <id> --code-file <js>`：等待 `eda.dmt_Project.getCurrentProjectInfo()` 就绪后自动 `openDocument(pcbUuid)` 激活画布，执行 `eda.pcb_PrimitivePour.rebuildAllCopperRegions()` 重建全部覆铜，并调用 `eda.pcb_Drc.check(true, false, false)` / `checkDetailed()` 执行官方严格 DRC。
  4. `lceda-pro session close --session <id> --destroy`：任务结束后自动清理无头会话，不干扰用户可见窗口。
  - **本机实测记录**：
    - Case 1（6 层 `FOC_LL`）：官方 CLI 严格 DRC 通过（[`benchmarks/logs/cli_case1_drc.json`](../benchmarks/logs/cli_case1_drc.json)，`passed: true`，耗时 `6194 ms`）。
    - Case 2（历史版 AI HEAD v1.1）：官方 CLI 全部 6 块覆铜重建成功 + 严格 DRC 通过（[`benchmarks/logs/cli_case2_drc.json`](../benchmarks/logs/cli_case2_drc.json)，`repourOk: 6`，`passed: true`，耗时 `14979 ms`）。
    - [Case 2 · AI HEAD R7](../cases/case2_buck_mcu_4layer/expected/r7/drc.json) 在嘉立创 EDA 专业版 4.1.140 下从公开工程重建 27 个铜区，严格 DRC 通过。
- **Python 原生工具链分工（补齐官方 DRC 盲区）**：
  - 官方 DRC 仅检查电气/间距/连通性，不检查“拉长斜线、穿电容中心、T 型分叉、碎线段、回流地孔过远”等工程工艺缺陷；因此由 `epru_reader.py` + `route_score.py` 直接解析 `.eprj3` / `.epro2` / `.epru` 进行几何与美学量化评分，并配合 `extract_layout.py`、`drc_triage.py` 与 `gerber_gate.py` 完成全流程闭环。

## 设计规则与工具索引

按所需场景查找对应文件。

| 文件 / 目录 | 角色 | 涵盖内容与触发时机 |
|---|---|---|
| **[`SKILL.md`](../SKILL.md)** | **Skill 主入口（常驻加载）** | 含 YAML Frontmatter、§0 分阶段暂停纪律与回执模板、Phase 0–4 强门禁（含网表封装防呆）、7 条全局布线红线、独立审板模式（Review Mode）及按需路由表 |
| **[`references/stackup_power.md`](../references/stackup_power.md)** | **按需模块：叠层与基础电源** | 2/4/6 层叠层分配、AGND/PGND/GND 单点接地、DC-DC 必铺铜、1 oz 线宽与阵列过孔量化基线 |
| **[`references/power_topologies.md`](../references/power_topologies.md)** | **按需模块：电源板多拓扑规范** | 反激（RCD/Y 电容/辅助绕组）、LLC（谐振腔/SR 开尔文检测）、PFC/SiC/GaN 并联对称、AC-DC 安规隔离与 EMI 单向流 |
| **[`references/motor_bms.md`](../references/motor_bms.md)** | **按需模块：电机驱动与 BMS** | 三相半桥对称、高频母线吸收、驱动与相线隔离、开尔文相电流采样、BMS 电芯均衡热隔离与背靠背 MOS 均流 |
| **[`references/high_speed_digital.md`](../references/high_speed_digital.md)** | **按需模块：高速数字与显控板** | DDR/MIPI/HDMI/千兆网/USB3 阻抗匹配、禁跨参考层分割、3W 蛇形等长绕线、AC 耦合电容挖空与低 Stub |
| **[`references/rf_wireless.md`](../references/rf_wireless.md)** | **按需模块：射频与无线通信板** | Wi-Fi/BLE/LoRa/4G/5G/GPS 50 Ω 共面波导与地孔围栏、π 型匹配与天线全层净空、屏蔽罩接地、PA 突发大电流储能 |
| **[`references/analog_sensor_audio.md`](../references/analog_sensor_audio.md)** | **按需模块：高精度模拟与音频** | 24-bit ADC/传感器模数分区与单点汇地、保护环、防热电动势对称、独立 VREF、I2S 时钟包地与 D 类功放滤波 |
| **[`references/industrial_auto.md`](../references/industrial_auto.md)** | **按需模块：工业总线与车载抗扰** | RS485/CAN-FD/PoE/车载抛负载 GDT→退耦→TVS 三级防护、隔离器全层净空、PE 机壳地单点泄放与 120 Ω 差分 |
| **[`references/ei_dfm_mech.md`](../references/ei_dfm_mech.md)** | **按需模块：常规电气/DFM/结构** | 开尔文采样、TVS/ESD 串联顺序、天线与电感净空、Via→Cap→Pin、DFM/DFA、嘉立创经济工艺防加价、板边/热隔离/DFT 与 4 类高频模块速查 |
| **[`references/layout_review.md`](../references/layout_review.md)** | **局部检查与交付复核** | 重复通道、端子排、丝印与 3D、焊盘引出、未拆段分支和双面地铜 |
| **[`references/cli_workflow.md`](../references/cli_workflow.md)** | **按需模块：质检与 CLI 闭环** | P1–P4 原生质检流水线、`lceda-pro` 官方 CLI 调用、临时会话回收与展示窗口保留 |
| **[`skills/lceda-sch-rules/SKILL.md`](../skills/lceda-sch-rules/SKILL.md)** | **独立 Skill：原理图画图规范** | 嘉立创EDA专业版 A4 分页分区框、编号标题、栅格节距、电源红粗线与正交走线、0 贴脚符号化端口与分域地、属性精简与 `.esch2` 自动体检脚本（`SCH-*` 独立编号，与 PCB 规则零冲突） |
| **[`rules/LCEDA-RULES.md`](../rules/LCEDA-RULES.md)** | **完整人工规范原文** | 资深硬件工程师全量布板规范与案例细节 |
| **[`rules/lceda-rules.yaml`](../rules/lceda-rules.yaml)** | **机器可读判据** | 供 `route_score.py` 读取的自动化评分阈值与规则清单 |
| **[`tools/`](../tools/)** | **原生工具链与 CLI 桥接** | `epru_reader.py` / `route_score.py` / `cli_bridge.py` / `drc_triage.py` / `gerber_gate.py` / `extract_layout.py` / `visual_report.py` / `auto_cleaner.py` |
