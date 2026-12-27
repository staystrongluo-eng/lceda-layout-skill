# 原生质检流水线与嘉立创EDA CLI 调用约束（按需加载）

> 适用时机：执行 Phase 4 验收、调用 Python 原生解析/评分/熔断/Gerber 校验工具，或调用官方 `lceda-pro` CLI、切换版本和清理工程窗口时读取。

## 1. 原生质检与局部修复闭环（P1–P4）

| 阶段 | 输入 | 动作 | 产出 | 中止条件 |
|---|---|---|---|---|
| **P1 读图** | `.eprj3` / `.epru` | `tools/epru_reader.py` 按 `(type, id)` 与递增 `ticket` 折叠 `.epcb2` 追加式日志、剔除 `null` 墓碑与非铜层图形线，校准 `mil` 与 `RULE` 单位陷阱 | `board.json` | 解析失败率 > 0 |
| **P2 评分** | `board.json` + `rules/lceda-rules.yaml` | `tools/route_score.py` 逐图元跑判据 + §5.1 走线代价函数（含 `RT-11B`、`RT-33`、`DFM-01/02/03`） | `audit.json` + 评审报告 | 命中致命项 |
| **P3 修复** | `audit.json` + DRC 报告 | `tools/drc_triage.py` + `tools/cli_bridge.py` 聚类批修可确定几何问题 | 修改后的 `.eprj3` 工程 | **连续 2 次修复后 DRC 未下降 → 熔断，回滚并出报告** |
| **P4 验收** | 修改后工程 + Gerber | `tools/cli_bridge.py --drc` 无头重铺铜、严格 DRC 与未连飞线 0 校验；重跑 P2 对比分数；`tools/gerber_gate.py --strict-dfm` 核验 Gerber 一致性与 CAM DFM（含圆弧 `G02/G03`、`RoundRect`、通孔 0 钢网、EP 分窗、过孔落入阻焊窗与丝印压阻焊） | `diff.json` + `gerber_gate_report.json` | 分数变差或不一致 → 回滚 |

Gerber 检查不一致时仍会写入 JSON 报告，控制台显示 `[FAIL]`，退出码为 `1`；一致时退出码为 `0`。缺少可选飞针文件不必然导致失败，此时不能声称已验证器件位号（`checks.components.identity_verified: false`）。

### 1.1 结果口径与物理受阻偏差

- 官方原生结果（原生 DRC、官方无头重铺铜/DRC）、冷重开回读与实时回读、保存文件解析、自写 `route_score.py` 分数分别记录其方法与值；自写脚本标为辅助观察，不称为官方签核或官方合格。计数或残余项冲突时并列保留，不挑有利口径。
- 硬门禁（官方 DRC/覆铜状态、Gerber 一致性门禁、规则要求全部清零的机检项）与评分观察项分开列；因锁定件、禁布区或实测几何间距确实无法消除的残余项写入 `deviations`：网络/对象、精确坐标、阻断物与间隙实测、为何不可改、复测条件。存在非零残余时，回执分列“已通过的硬门禁”和“残余项/偏差”，不得概括为“全套清零”。
- 编辑后保存并冷重开再读回；过孔/线段/铺铜的实时读数、保存解析与工作副本统计差异按实际来源分列，不强行归一。自写评分出现与官方 DRC 矛盾的计数（如悬空/盘中孔数超过对象总数）时先核查解析与统计范围，未证实的值不作为验收依据。

## 2. 嘉立创EDA CLI 调用约束与实测陷阱

- **已验证 CLI**：`lceda-pro` 4.1.128～4.1.140（参考路径 `C:\Program Files\lceda-pro\lceda-pro.EXE` / `D:\app\lceda-pro\lceda-pro.exe`）。
- **可用子命令**：`doctor` / `open` / `stop` / `session` / `mode` / `invoke` / `functions` / `doc api` / `format validate` / `--mcp`。
- **标准调用入口**：优先直接调用：
  - `python tools/cli_bridge.py --doctor`
  - `python tools/cli_bridge.py --drc <工程.eprj3> --output cli_drc.json`
  - `python tools/cli_bridge.py --open-gui <工程.eprj3>`（在桌面可见窗口打开工程并展开原理图/PCB/2D/3D 标签页）
  - `python tools/cli_bridge.py --doc-search <关键词>`
- **关键实测陷阱（必读）**：
  1. **无头模式激活 PCB 画布与 `p.uuid` 屏障**：`lceda-pro open --headless true` 不会自动打开 PCB 标签页，直接调用覆铜或 DRC 会报错「指定的主题消息在对应的画布内没有相关订阅」；必须先轮询 `p = await eda.dmt_Project.getCurrentProjectInfo()` 直至 `p && p.uuid && p.data && p.data.length > 0`，调用 `waitForReady(p.uuid)` 后再用 `eda.dmt_EditorControl.openDocument(pcbUuid)` 激活画布（注意 `boardItem.schematic.page` 条目在无头模式下可能省略 `title` 字段，取 `s.title || s.uuid`）。
  2. **可见 GUI 窗口必须显式传 `--no-headless`**：`lceda-pro open` 默认开启无头模式（`headless: true`），省略参数或传 `--headless false` 仍会静默打开隐藏无头实例；为用户交付打开桌面可见窗口必须传 `--no-headless`（或调用 `cli_bridge.py --open-gui`），断言返回 `value.headless === false`，且**绝对不可对交付用户保留的可见窗口执行 `session close --destroy`**（临时质检窗口回收见 §3）。
  3. **Windows PowerShell UTF-8 与 stdout 陷阱**：PowerShell 直接调用捕获不到 stdout，且 `open` 与 `invoke` 存在 GBK/UTF-8 编码差异，必须先设置 `[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)` 并通过 `| Out-String` 捕获、按 `bytes` 安全解码（已封装于 `tools/cli_bridge.py`）。
  4. **BETA 覆铜接口容错**：`eda.pcb_PrimitivePour.rebuildAllCopperRegions()` 目前为官方 BETA 接口，脚本内应包裹 `try/catch` 避免个别覆铜状态异常阻断后续严格 DRC。
  5. **格式、墓碑与 PDF 魔数陷阱**：`open --path` 仅支持 `.eprj` / `.eprj2` / `.eprj3` / `.elib`（**不含 `.epro2`**）；`.epcb2`/`.esch2` 为追加式事务日志，删除对象写入 `HEADER||null|`，解析必须按 `(type, id)` 取最大 `ticket` 并过滤非铜层 `LINE`；调用 `extract_layout.py` 前须校验本地手册首字节为 `%PDF-`（防官网 WAF 拦截页伪装成 `.pdf`）；内部坐标与 `RULE` 数值实存 **mil**（`1 mil = 0.0254 mm`）。
  6. **会话清理**：无头 `invoke` 完成后务必执行 `session close --session <id> --destroy` 释放后台进程（不关闭用户手动打开或交付保留的可见窗口）；可见的临时质检窗口也要显式销毁，详见 §3。
  7. **4.1.140 无头强制 ECO、DRC 规则嵌套结构与多页原理图 PNG 导出**：
     - 无头会话下 `eda.pcb_Document.importChanges()` 不传参常静默无动作，必须传 `importChanges(undefined, true)`（`force = true`）。
     - `eda.pcb_Drc.getCurrentRuleConfiguration()` 返回 `{ name, config }` 包装对象；修改贴片直连（HotRod/功率盘）与通孔粗四辐热焊盘须定位至 `config.Plane["Copper Zone"].copperRegion.form.singleLayerPadModel.data["1"].connectMode`（`1`=直连，`0`=发散）与 `multiLayerPadModel.data["1"].lineWidth`，铺铜对 SMD 焊盘安全间距位于 `config.Spacing["Safe Spacing"].copperThickness1oz.tables["1"].content[7][1]`。
     - 直接修补 `.epcb2`/`.esch2` 内嵌封装、符号或 3D 模型前，必须先关闭对应会话防内存缓存回写覆盖，且严格按当前 `DOCHEAD` `(docType, uuid)` 作用域精确修改目标记录，严禁对坐标/半径数字做全文件字符串替换。
     - `eda.sch_ManufactureData.getPngFile("sheets.png")` 单次返回包含全工程所有原理图页 PNG 的 **ZIP 压缩流**，按文件名解包即可，避免在综合审计脚本内逐页重复导出超出单次 `invoke` 8 MB 返回上限。

### 2.1 改板写后读回、ECO 网名对齐与布线清理

- 任何写命令（如 `pcb.line.create` 等）返回 ok 后，先 `save` → `doc reload`（必要时 `doc open` + `doc reload`）→ 重新 dump/DRC 再判断；不信任同一事务内的 DRC/layout-lint 结果。CLI 命令串行执行；对象 ID 用回读的完整 `primitiveId`，不截前缀。
- **ECO（`importChanges`）匿名网名 `$2N*` 漂移对齐**：替换连接在未命名两脚网络上的原理图器件时，ECO 会将新焊盘 `PAD_NET` 分配为新 `$2Nxxxx` 编号，而既有 PCB `LINE`/`VIA` 仍留在旧 `$2Nyyyy` 上造成假飞线与孤立铜线；对重要两脚网优先在原理图显式命名，ECO 后核对并对齐孤立 `$2N*` 铜线/过孔与目标 `PAD_NET`。
- **多轮删线清零自动切分微残桩**：调用 `pcb_PrimitiveLine.delete` 拆改局部走线时，编辑器自动分段或泪滴分裂可能残留 `<0.05 mm` 微线段或同坐标重复线段；按目标区域/网络循环执行 `getAll() -> delete` 2～3 轮直至命中数为 0，并在冷重开后复查零微残桩。
- 定位几何冲突同时检查有网与无网络焊盘（`net=""`）。布线顺序为：先信号（autoroute 可忽略 GND）→ 铺 GND → 逐一补连孤立 GND 焊盘；发现 GND 已铺铜后再拉线造成多处 Clearance 时，整网 rip-up 重排，不反复挪单个过孔。
- **2D 成品预览与 `PCB.pdf` 位号互撞目视签核**：原生 DRC 与 `gerber_gate.py`（`text_on_solder_mask`）只拦截丝印压阻焊开窗（`GTO-on-GTS`），**不检测相邻两个位号文字互相重叠**，且立创系统库新导入器件自带位号常为 `45 mil`（`1.14 mm`）偏大易压邻件；换料/ECO 后须将新增器件位号统一归一化至板级字高（如 `32 mil` / `0.813 mm`），并导出 `openPcb2DPreview` 与 `PCB.pdf` 顶/底丝印页逐区目视确认零叠字。
- **疑似 autoroute 自交与折线化简防越障**：离线或脚本后处理在合并 `<0.26 mm` 短钩段、拉直拐角或切 45° 倒角前，每一候选替换线段必须重新通过针对全板异网过孔/焊盘/走线的精确净距校验（`seg_blocked_exact`），严禁无碰撞预检直接弹掉绕障折点；疑似自交微残差（如 0.23 mil Hole-to-Hole、dist=0 Track-to-Via）如实列为未清零项，不宣称 DRC passed。

## 3. 临时工程与用户现场

- **先查后开**。用 `session list` 核对绝对路径、文档 UUID、sessionId、origin 和 headless，并核对实际桌面窗口。相同标题可能对应多个窗口，同一路径也可能载入不同时刻的板图。登记本次创建的会话和临时目录，分清原有窗口、临时检查和最终展示。能复用就别再开，批量评分和 DRC 默认无头、在独立副本执行。
- **窗口有明确归属**。交付时只保留请求的最新展示窗口。对自己新建、任务已结束且无待保留修改的临时会话，在 finally 内执行 `lceda-pro session close --session <本次ID> --destroy`，检查返回结果。桥接器 `run_drc_and_repour` 只用于临时检查，显示模式也会清理。最终展示窗口单独管理。
- **复核桌面**。在嘉立创 EDA 专业版 4.1.140 中，可见 CLI 窗口即使已标记 `closed` 仍可能存在。核对版本支持的 `session close --help`，确认旧会话归属后可对该旧 ID 补做带 `--destroy` 的关闭。对比桌面窗口数量、保留会话、活动文档和文件指纹。不得按同名标题批量关窗、误存旧图覆盖新版、强杀整个应用或销毁用户原有会话。遇到未知来源或未保存修改时先保留并报告。
- **删除与关窗分开处理**。只回收本次明确可丢弃的临时副本，或用户指定清理的旧版。先确认成品可读且不依赖临时目录，保留正式工程、模型、交付文件、报告与复算输入。同一文件的多个窗口只关旧窗口，不能删除其共用文件。逐个检查解析后的绝对路径、项目身份、活动引用及链接或重解析点。禁止全盘按名称通配删除或套用上次的路径及 ID。旧版优先移入回收站，不清空回收站。回收后核对保留文件校验值与目标清单。只读审查不清理用户已有文件。
