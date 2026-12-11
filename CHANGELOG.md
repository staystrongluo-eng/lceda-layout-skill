# 更新日志（CHANGELOG）

本日志记录「立创 EDA 工程级绘板 Skill（`lceda-layout-skill`）」的持续工程迭代、实测归档与缺陷修复，所有里程碑均对应真实 Git Commit 与 Pull Request。

## [v0.4.3] - 2026-12-11

### 新增与补齐
- **新增电气完整性与可制造性（DFM/DFA）细则（`SKILL.md` §3.5，PR #18）**：补齐 6 项量产级工程细则：
  - 开尔文四线采样（`ISEN+` / `ISEN-` 焊盘内侧对称独立引出、紧耦合避开功率路径）。
  - 接口 ESD / TVS 防护串联顺序（接口 → TVS → 后续电路，禁止残桩分支，地脚就近打孔）。
  - 射频天线全层净空（所有层禁铺铜/走线/放件）与功率电感下方敏感线禁布区。
  - 退耦电容流向与分级摆放（Via → Cap → Pin，小容值最贴近芯片引脚、大容值居外）。
  - 1 oz 铜厚载流线宽基线（0.5 A～5 A 外层/内层及大电流铺铜）与阵列过孔量化换算（`⌈I / 0.5 A⌉`）。
  - DFM/DFA 贴片良率约束（禁止非盘中孔、常规地焊盘十字花 vs 功率大焊盘全连接、丝印禁压焊盘且统一 0°/90° 朝向）。

## [v0.4.2] - 2026-12-11

### 新增与细化
- **强化 DC-DC 必铺铜铁律（`SKILL.md` §3.3，PR #17）**：明确 DC-DC 功率回路中需要铺铜的区域（`VIN`、`SW` 短粗铜皮且 `≤100 mm²`、`VOUT`、`PGND/GND` 功率地回流与散热区）必须铺铜并配合阵列过孔，严禁用细走线替代；`FB` 反馈线远离电感与 `SW` 铜区从输出电容后端取样。
- **规范文档标题清理**：清理 `rules/LCEDA-RULES.md` 第 13 节标题中的括号备注。

## [v0.4.1] - 2026-12-11

### 新增与强化
- **新增实拍反例黑名单（`SKILL.md` §3.4，PR #16）**：基于真实 AI 布线截图中发现的 4 类典型缺陷，明确禁止「悬空死端线头（Dangling Stub）」、「同焊盘到同过孔冗余双线」、「相邻同网焊盘用 V/Y/X 型斜线硬拼」以及「未清理死端前盲目加泪滴」。
- **新增高优先级布局、同网邻接与地孔铁律（`SKILL.md` §3.3，PR #16）**：
  - DC-DC / LDO 电源芯片强制先学官方手册与布局案例再摆放，严禁随意摆放。
  - 晶振与高速差分对（USB / CAN / MIPI 等）列为最高优先级布局与布线对象。
  - 相邻同网焊盘优先采用规整铺铜直连；非地同网器件在不影响性能前提下靠近面对面摆放以减少绕线交叉。
  - PGND / AGND / GND / DGND 地网络不绕远线，直接在焊盘旁就近打地孔，大焊盘先铺铜再打阵列过孔保证导流能力。

## [v0.4.0] - 2026-12-11

### 新增与升级
- **4 层 / 6 层板叠层与分地铺铜规范（`SKILL.md` §3.1，PR #15）**：
  - 明确 4 层板「顶/底层走信号 + 双内层走地（GND/PGND/AGND）与电源 + 大电流顶底层铺铜阻焊开窗 + 表层铺地」范式。
  - 明确 6 层板两种叠层策略：含 AGND/PGND/GND 三地时采用「顶/底 + 1 内层走信号、AGND 单独占一层、PGND 与 GND 共层单点接地、另一内层走电源」；常规场景采用「顶/底 + 2 内层走信号 + 1 地层 + 1 电源层」；大电流电源支持表层铺铜并在阻焊区开窗。
- **5 条布线几何与美观铁律写入 `SKILL.md` §3.2（PR #15）**：将「横平竖直/45° 仅作转角过渡、禁止穿电容/阻容器件内部、禁止 T 型走线与碎线段、布局联动与视觉美观、量化自检归零门槛」固化为 Skill 强制协议。
- **新增更新日志文档（`CHANGELOG.md`）**，并在 `README.md` 挂载直达入口。

## [v0.3.2] - 2026-12-10

### 新增与优化
- **Skill 元数据与多宿主 1 分钟安装指南（PR #14）**：为 `SKILL.md` 增加标准 YAML Frontmatter，补充 Claude Code / Codex / OpenClaw / Google Antigravity / Trae 加载路径，并将本机实测踩出的无头画布激活与 PowerShell UTF-8 陷阱沉淀进 §5。
- **双案例 PCB 3D / 2D 工程效果图展示（PR #10 ~ #13）**：在 `README.md` 顶部以等宽三列展示 Case 1（6 层 `FOC_LL v1.0`）与 Case 2（4 层 `AI HEAD v1.1`）的 3D 顶层、3D 底层与 2D 铺铜视图，并新增 `.gitignore`。

## [v0.3.1] - 2026-12-10

### 新增与修复
- **Case 2 官方 `lceda-pro 4.1.128` CLI 闭环实测通过（PR #9）**：归档 `benchmarks/logs/cli_case2_drc.json`（4 层平衡小车控制板完成全部 6 块覆铜重建 `repourOk: 6` + 严格 DRC `passed: true`，耗时 `14979 ms`）。
- **修复并升级 `tools/cli_bridge.py`（PR #9）**：
  - 修复 Windows PowerShell 5.1 下中文路径（GBK）与 Node 内核输出（UTF-8）编码冲突，强制 `[Console]::OutputEncoding` 为 UTF-8 并改用 `bytes` 安全解码。
  - 修复无头模式打开工程后未激活 PCB 画布导致的「指定的主题消息在对应的画布内没有相关订阅」，自动轮询 `getCurrentProjectInfo()` 并调用 `openDocument(pcbUuid)`。
  - 增加 `.eprj3` 文件存在性校验与 `argparse` 命令行入口（`--doctor` / `--drc` / `--doc-search` / `--output`）。
  - 自动化单元测试扩充至 **14 项全部通过**，并在 `README.md` 挂载 GitHub Actions 绿色 CI 徽章。
- **明确官方 CLI 接入说明与分工（PR #8）**：在 `README.md` 清晰区分官方 CLI 电气/覆铜闭环与 Python 原生几何美学质检的互补职责。

## [v0.3.0] - 2026-12-10

### 新增与升级
- **几何与美观规则升级（PR #6 ~ #7）**：
  - `rules/lceda-rules.yaml` 升级至 `v0.3.0`，激活 `RT-11B`（`>3.0 mm` 长距离 45° 斜拉线）与 `RT-33`（同层穿贴片器件中心 `≤0.35 mm`）两项自动检出判据。
  - 升级 `tools/route_score.py` 并重跑 Case 1（`656,534.5`）与 Case 2（`366,842.19`）全量评分。
  - 在 `README.md` 增加可直接复制的「发给 AI 的实战绘板提示词」（标准完整版 + 简短纠偏版）。
  - 接入 `.github/workflows/ci.yml` 自动化单元测试流水线。

## [v0.2.0] - 2026-12-10

### 新增与验证
- **三款真实 IC 官方 PDF 手册提取实测（PR #5）**：升级 `tools/extract_layout.py` 支持中英文 `LAYOUT GUIDE` / `布局指南` 及多行标注提取，归档 `MSY8089AAAC`（6 条，P.8）、`TI TPS54302`（10 条，P.21-22）与 `TI DRV8313`（无独立布局章正确触发 `blocked` 防编造），`ACCEPTANCE.md` 推进至 **7/8（87.5%，已达 ≥80% 验收门槛）**。

## [v0.1.0] - 2026-12-10

### 初始基础能力（PR #1 ~ #4）
- 建立原生工程解析器 `tools/epru_reader.py`（校准 `RULE` 键名 `mm` 实存 `mil` 单位陷阱）、走线代价评分器 `tools/route_score.py`、DRC 去重聚类与连续 2 次未降熔断回滚 `tools/drc_triage.py`、Gerber 交付一致性闸门 `tools/gerber_gate.py` 与官方 CLI 桥接 `tools/cli_bridge.py`。
- 归档 Case 1（6 层 `FOC_LL` 27,029 条记录 0 错误 + Gerber 100% 一致 + 本机 `lceda-pro 4.1.128` 严格 DRC `passed: true` 6194 ms）、Case 2（4 层平衡小车 16,512 条记录 0 错误）与 Case 3（DRC 熔断回滚实测）。
