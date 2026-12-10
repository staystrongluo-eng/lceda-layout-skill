# SKILL: LCEDA 规则驱动 AI 画板全流程规范

## 1. 定位与边界

- **定位**：面向嘉立创EDA专业版的 **AI 硬件设计规范 Skill**。事前用资深工程师 SOP 与器件官方手册约束 AI 布局布线，事后直接解析原生工程（`.eprj3` / `.epru`）逐图元量化评分、触发 DRC 熔断并校验 Gerber 一致性，把 AI 画板从“勉强连通”拉升到“可直接量产”。
- **适用输入**：原理图/器件官方 PDF 手册、嘉立创EDA专业版原生工程（`.eprj3` / `.epru` / `.epro2`）及导出 Gerber 包。
- **规范来源**：人工规范原文见 `rules/LCEDA-RULES.md`，机器可读判据见 `rules/lceda-rules.yaml`。

## 2. 触发条件

满足以下任一条件时触发本 Skill：
1. 用户需要让 AI 从零或基于已有原理图，在嘉立创EDA专业版中按量产级规范完成多层 PCB 布局、走线、铺铜与 DRC 收敛。
2. 用户需要提取开关电源、LDO、电机驱动、MCU 等关键器件官方 PDF 的 Layout Guidelines 并换算为毫米级约束。
3. 用户需要对 AI 或人工产出的嘉立创EDA工程执行原生无失真解析、走线代价打分、DRC 2 次熔断或 Gerber 交付闸门校验。

## 3. 设计执行协议（事前约束：连上 ≠ 完成）

严格遵循 `rules/LCEDA-RULES.md` §0 与 §12：
1. **手册前置**：关键器件必须先通过 `tools/extract_layout.py` 提取官方手册 Layout 原文与页码并转写为毫米级判据，未核对禁止布线。
2. **Phase 1 布局与朝向优化（禁止画线）**：按结构件 → 特殊件 → 主控 → 其余顺序摆放，四向旋转枚举消交叉，公共网面对面、丝印框禁重叠。
3. **Phase 2 关键回路与回流规划**：先定器件地孔、换层回流孔（≤1 mm）、功率热回路（SW 铜面积 ≤100 mm²）与 AGND/PGND 分离。
4. **Phase 3 通道化布线 + 布局联动 + 几何美观铁律**：
   - 按 §5/§5.1 分通道走线，拦截 10 类 AI 烂线反例；受阻时优先微调/旋转非结构件，禁止锁死布局硬绕线。
   - **正交优先与美观约束**：走线必须横平竖直、整齐成束，**45° 仅用于正交转角过渡**，严禁为追求“最短路径”而拉长距离斜线；尽量避免从贴片电容/电阻焊盘内侧穿线，严禁 T 型走线（T-Junction）与 `<0.5 mm` 碎线段。
5. **Phase 4 分模块 Rip-up & Reroute 与铺铜**：按“主电源铺满 + 次电源切岛 + 阵列孔直扎”铺铜，`Shift+B` 重建并清零 DRC。

## 4. 原生质检与局部修复闭环（事后验证）

| 阶段 | 输入 | 动作 | 产出 | 中止条件 |
|---|---|---|---|---|
| **P1 读图** | `.eprj3` / `.epru` | `tools/epru_reader.py` 解析为板级图模型，校准内部 `mil` 单位与 `RULE` 单位陷阱 | `board.json` | 解析失败率 > 0 |
| **P2 评分** | `board.json` + `rules/lceda-rules.yaml` | `tools/route_score.py` 逐图元跑判据 + §5.1 走线代价函数 | `audit.json` + 评审报告 | 命中致命项 |
| **P3 修复** | `audit.json` + DRC 报告 | `tools/drc_triage.py` + `tools/cli_bridge.py` 聚类批修可确定几何问题 | 修改后的 `.eprj3` 工程 | **连续 2 次修复后 DRC 未下降 → 熔断，回滚并出报告** |
| **P4 验收** | 修改后工程 + Gerber | 重铺铜、重开验证 0 DRC；重跑 P2 对比分数；`tools/gerber_gate.py` 核验 Gerber 一致性 | `diff.json` + `gerber_gate_report.json` | 分数变差或不一致 → 回滚 |

## 5. 嘉立创EDA CLI 调用约束

- **已验证 CLI**：`lceda-pro` 4.1.128（参考路径 `D:\app\lceda-pro\lceda-pro.exe`）。
- **可用子命令**：`doctor` / `open` / `stop` / `session` / `mode` / `invoke` / `functions` / `doc api` / `format validate` / `--mcp`。
- **关键陷阱**：
  1. PowerShell 直接调用捕获不到 stdout，必须通过 `| Out-String` 转发（已封装于 `tools/cli_bridge.py`）。
  2. `open --path` 仅支持 `.eprj` / `.eprj2` / `.eprj3` / `.elib`，**不含 `.epro2`**。
  3. 工程内部坐标与线宽单位均为 **mil**（1 mil = 0.0254 mm）；`RULE` 记录键写 `"unit":"mm"` 实存 `mil`，解析时须强制换算。
  4. 无头脚本调用必须通过 `invoke --session <id> --code-file <js>` 传入文件，如 `eda.pcb_PrimitivePour.rebuildAllCopperRegions()`、`eda.pcb_Drc.check(true, false, false)`，并在完成后执行 `session close --destroy`。
