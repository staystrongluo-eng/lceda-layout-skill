---
name: lceda-layout-skill
description: 嘉立创EDA专业版工程级绘板 Skill：器件手册前置提取、4/6 层板叠层与分地铺铜规范、5 条布线几何与美观铁律、官方 lceda-pro CLI 无头覆铜与严格 DRC 闭环、原生工程质检与 DRC 2 次熔断。
---

# SKILL: LCEDA 规则驱动 AI 画板全流程规范

## 1. 定位与边界

- **定位**：面向嘉立创EDA专业版的 **AI 硬件设计规范 Skill**。事前用资深工程师 SOP、4/6 层板叠层铺铜范式与器件官方手册约束 AI 布局布线，事后直接解析原生工程（`.eprj3` / `.epru`）逐图元量化评分、触发 DRC 熔断并校验 Gerber 一致性，把 AI 画板从“勉强连通”拉升到“可直接量产”。
- **适用输入**：原理图/器件官方 PDF 手册、嘉立创EDA专业版原生工程（`.eprj3` / `.epru` / `.epro2`）及导出 Gerber 包。
- **规范来源**：人工规范原文见 `rules/LCEDA-RULES.md`，机器可读判据见 `rules/lceda-rules.yaml`。

## 2. 触发条件

满足以下任一条件时触发本 Skill：
1. 用户需要让 AI 从零或基于已有原理图，在嘉立创EDA专业版中按量产级规范完成 4 层 / 6 层 PCB 布局、走线、铺铜与 DRC 收敛。
2. 用户需要提取开关电源、LDO、电机驱动、MCU 等关键器件官方 PDF 的 Layout Guidelines 并换算为毫米级约束。
3. 用户需要对 AI 或人工产出的嘉立创EDA工程执行原生无失真解析、走线代价打分、DRC 2 次熔断或 Gerber 交付闸门校验。

## 3. 设计执行协议（事前约束：连上 ≠ 完成）

严格遵循 `rules/LCEDA-RULES.md` §0 与 §12，并强制执行以下四阶段流程、叠层铺铜策略与 5 条几何铁律：

1. **手册前置**：关键器件必须先通过 `tools/extract_layout.py` 提取官方手册 Layout 原文与页码并转写为毫米级判据，未核对禁止布线。
2. **Phase 1 布局与朝向优化（禁止画线）**：按结构件 → 特殊件 → 主控 → 其余顺序摆放，四向旋转枚举消交叉，公共网面对面、丝印框禁重叠。
3. **Phase 2 关键回路与回流规划**：先定器件地孔、换层回流孔（≤1 mm）、功率热回路（SW 铜面积 ≤100 mm²）与 AGND / PGND / GND 分离。
4. **Phase 3 通道化布线 + 布局联动**：按 §3.1 叠层分工与 §3.2 五条布线铁律分通道走线，拦截 10 类 AI 烂线反例；受阻时优先微调/旋转非结构件，禁止锁死布局硬绕线。
5. **Phase 4 分模块 Rip-up & Reroute 与铺铜**：按 §3.1 叠层与大电流铺铜策略铺铜，通过 `Shift+B` 或 `eda.pcb_PrimitivePour.rebuildAllCopperRegions()` 重建并清零 DRC。

### 3.1 四层板与六层板叠层及铺铜规范

| 板层类型 | 信号层分配 | 内电层（地 / 电源）分配 | 大电流与表层铺铜策略 |
|---|---|---|---|
| **4 层板** | **顶层（Top）与底层（Bottom）**走信号，内层不走普通信号线 | 两个内层分别铺铜走 **地（GND / PGND / AGND 分区）** 与 **电源（PWR）** | 若某路电源所需过流能力较大，可在**顶层和底层铺铜走电源并在阻焊层开窗**（便于上锡加厚载流）；顶层和底层空余区域同样可铺铜走地（阵列地孔互联内层地平面） |
| **6 层板（含 AGND / PGND / GND 三地分离）** | **顶层（Top）+ 底层（Bottom）+ 1 个内层**走信号（共 3 层信号） | **1 个内层单独铺铜走 AGND**；**1 个内层铺铜走 PGND 与 GND（两地采用单点接地汇接）**；**另 1 个内层铺铜走电源** | 若所需过流能力较大，可在**顶层和底层对大电流电源铺铜并在阻焊层开窗**；顶层和底层空余区域同样可铺铜走地 |
| **6 层板（常规双内信号层）** | **顶层（Top）+ 底层（Bottom）+ 2 个内层**走信号（共 4 层信号） | **1 个内层整层铺铜走地（GND）**；**另 1 个内层铺铜走电源（主电源铺满 + 次电源切岛）** | 若所需过流能力较大，可在**顶层和底层对大电流电源铺铜并在阻焊层开窗**；顶层和底层空余区域同样可铺铜走地 |

> 关键约束：涉及 `AGND` / `PGND` / `GND` 共存时，严禁随意跨区直连，PGND 与 GND 须在电源地汇流点采用**单点接地**（星型汇接、0Ω 电阻或磁珠桥接）；大电流电源开窗区域须在顶/底阻焊层（Top/Bottom Solder Mask）精确放置开窗区域并与对应电源铜皮对齐。

### 3.2 布线几何与量产级美观铁律（5 条强制条款）

AI 执行任何布局、布线或局部修线任务时，必须无条件遵守以下 5 条约束：

1. **横平竖直，45° 仅作转角过渡**：所有信号与电源走线必须以水平（0°）和垂直（90°）为主干，45° 短斜线仅允许用于两个正交方向之间的拐角过渡；严禁为了追求“最短路径”而直接从起点向终点拉长距离斜线（正交优先，拒绝斜跨；对应自动质检 `RT-11B`，`>3.0 mm` 45° 长斜线直接判违例）。
2. **禁止从电容/阻容器件内部穿线**：尽量避免从贴片电容、电阻、电感的两个焊盘内侧（器件本体下方/引脚之间）穿线走过，优先从器件外侧绕行；退耦电容就近接电源引脚后从外侧引出（对应自动质检 `RT-33`，同层穿器件中心 `≤0.35 mm` 直接判违例）。
3. **禁止 T 型走线（T-Junction）与碎线段**：严禁在主干线中间直接分叉形成 T 型节点，多点连接须从焊盘或过孔端引出（规范菊花链/星型拓扑）；禁止留下 `<0.5 mm` 锯齿碎线（`RT-26`）、90° 直角与锐角折返（`RT-31`）。
4. **布局联动与视觉美观**：整板走线须整齐成束、间距均匀、平行度一致，追求量产级工程美感；若当前器件摆放导致无法横平竖直走线或被迫穿器件内部，必须先微调或旋转非结构件后再布线，不要硬绕丑线。
5. **量化自检门槛**：布线与铺铜完成后，必须跑通 `epru_reader.py` + `route_score.py` + `lceda-pro` 严格 DRC，确保**非 45° 走线 = 0、T 型节点 = 0、90° 拐角 = 0 且 DRC 归零**。

## 4. 原生质检与局部修复闭环（事后验证）

| 阶段 | 输入 | 动作 | 产出 | 中止条件 |
|---|---|---|---|---|
| **P1 读图** | `.eprj3` / `.epru` | `tools/epru_reader.py` 解析为板级图模型，校准内部 `mil` 单位与 `RULE` 单位陷阱 | `board.json` | 解析失败率 > 0 |
| **P2 评分** | `board.json` + `rules/lceda-rules.yaml` | `tools/route_score.py` 逐图元跑判据 + §5.1 走线代价函数（含 `RT-11B` 与 `RT-33`） | `audit.json` + 评审报告 | 命中致命项 |
| **P3 修复** | `audit.json` + DRC 报告 | `tools/drc_triage.py` + `tools/cli_bridge.py` 聚类批修可确定几何问题 | 修改后的 `.eprj3` 工程 | **连续 2 次修复后 DRC 未下降 → 熔断，回滚并出报告** |
| **P4 验收** | 修改后工程 + Gerber | `tools/cli_bridge.py --drc` 无头重铺铜与严格 DRC；重跑 P2 对比分数；`tools/gerber_gate.py` 核验 Gerber 一致性 | `diff.json` + `gerber_gate_report.json` | 分数变差或不一致 → 回滚 |

## 5. 嘉立创EDA CLI 调用约束

- **已验证 CLI**：`lceda-pro` 4.1.128（参考路径 `D:\app\lceda-pro\lceda-pro.exe`）。
- **可用子命令**：`doctor` / `open` / `stop` / `session` / `mode` / `invoke` / `functions` / `doc api` / `format validate` / `--mcp`。
- **标准调用入口**：优先直接调用 `python tools/cli_bridge.py --doctor`、`python tools/cli_bridge.py --drc <工程.eprj3> --output cli_drc.json` 或 `--doc-search <关键词>`。
- **关键实测陷阱（必读）**：
  1. **无头模式激活 PCB 画布**：`lceda-pro open --headless true` 不会自动打开 PCB 标签页，直接调用覆铜或 DRC 会报错「指定的主题消息在对应的画布内没有相关订阅」；必须先轮询 `eda.dmt_Project.getCurrentProjectInfo()` 就绪，再调用 `eda.dmt_EditorControl.openDocument(pcbUuid)` 并等待画布加载完成（`cli_bridge.py` 已内置自动解析与等待）。
  2. **Windows PowerShell UTF-8 与 stdout 陷阱**：PowerShell 直接调用捕获不到 stdout，且 `open` 与 `invoke` 存在 GBK/UTF-8 编码差异，必须先设置 `[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)` 并通过 `| Out-String` 捕获、按 `bytes` 安全解码（已封装于 `tools/cli_bridge.py`）。
  3. **BETA 覆铜接口容错**：`eda.pcb_PrimitivePour.rebuildAllCopperRegions()` 目前为官方 BETA 接口，脚本内应包裹 `try/catch` 避免个别覆铜状态异常阻断后续严格 DRC。
  4. **格式与单位陷阱**：`open --path` 仅支持 `.eprj` / `.eprj2` / `.eprj3` / `.elib`，**不含 `.epro2`**；工程内部坐标与线宽单位均为 **mil**（`1 mil = 0.0254 mm`），`RULE` 记录键写 `"unit":"mm"` 实存 `mil`，解析时须强制换算。
  5. **会话清理**：无头 `invoke` 完成后务必执行 `session close --session <id> --destroy` 释放后台进程（不关闭用户手动打开的可见窗口）。
