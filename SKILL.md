# SKILL: LCEDA Layout 评审官与局部修复

## 1. 定位与边界

- **定位**：规则驱动的 PCB Layout 评审官与局部几何修复 Skill，不是全自动布线器。
- **适用输入**：嘉立创EDA专业版原生工程（`.eprj3` / `.epru` / `.epro2`）及对应器件官方 PDF 手册。
- **规范来源**：人工规范原文见 `rules/LCEDA-RULES.md`，机器可读判据见 `rules/lceda-rules.yaml`。

## 2. 触发条件

满足以下任一条件时触发本 Skill：
1. 用户需要对嘉立创EDA专业版 PCB 工程执行规则审查、走线代价评分或可制造性核验。
2. 用户需要在不破坏现有布局拓扑、保持 DRC 零违例的前提下，对可确定的几何缺陷（45° 倒角、碎片短段合并、冗余段清理、回流地孔补齐）进行局部自动修复。
3. 用户需要核验导出 Gerber 与原生工程的一致性，或提取关键器件官方 PDF 的 Layout Guidelines。

## 3. 四阶段闭环执行协议

| 阶段 | 输入 | 动作 | 产出 | 中止条件 |
|---|---|---|---|---|
| **P1 读图** | `.eprj3` / `.epru` | 解析为板级图模型（`line` / `via` / `pad` / `pour` / `net`），严格处理内部 `mil` 单位与 `RULE` 记录 `unit:"mm"` 实为 `mil` 的单位陷阱 | `board.json` | 解析失败率 > 0 |
| **P2 评分** | `board.json` + `rules/lceda-rules.yaml` | 逐图元跑判据 + §5.1 七项走线代价函数 | `audit.json` + 评审报告 | 命中致命项 |
| **P3 修复** | `audit.json` | 只改可确定的几何（45° 倒角、碎片合并、删冗余段、回流孔），事务化写入 | 修改后的 `.eprj3` 工程 | **连续 2 次修复后 DRC 未下降 → 熔断，回滚并出报告** |
| **P4 验收** | 修改后工程 | 通过 CLI 重铺铜、重开工程核查 DRC 必须为 0；重跑 P2 对比前后分数 | `diff.json` + 前后对比报告 | 分数变差 → 回滚 |

## 4. 嘉立创EDA CLI 调用流程与环境约束

- **已验证 CLI 版本与路径**：`lceda-pro` 4.1.128（参考路径 `D:\app\lceda-pro\lceda-pro.exe`）。
- **可用子命令**：`doctor` / `open` / `stop` / `session` / `mode` / `invoke` / `functions` / `doc api` / `format validate` / `--mcp`。
- **关键约束**：
  1. PowerShell 直接调用捕获不到 `lceda-pro` 的标准输出，必须追加 `| Out-String`。
  2. `open --path` 仅支持 `.eprj` / `.eprj2` / `.eprj3` / `.elib`，**不支持 `.epro2`**；需先从 `.epro2` 导出或直接使用 `.eprj3` 进入 P3/P4 写回流程。
  3. 工程内部坐标、线宽与过孔单位均为 **mil**（1 mil = 0.0254 mm）；解析 `RULE` 记录时禁止直接采信 `"unit":"mm"` 声明，须按实测 `mil` 换算。

<!-- TODO: 待作者补充具体 CLI invoke 调用序列与会话管理细节 -->
