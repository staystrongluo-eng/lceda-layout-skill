# 目标验收表（ACCEPTANCE）

> 说明：本表用于逐项对照立项目标与仓库内可复现证据。状态仅允许填写：`待验` / `通过` / `未达`。

| 编号 | 目标 | 证据路径 | 判定方法 | 状态 |
|---|---|---|---|---|
| A1 | 原生工程（`.eprj3` / `.epru`）无失真解析为板级图模型，且正确处理 `mil` 与 `RULE` 单位陷阱 | `tools/epru_reader.py`、`cases/case1_dual_foc_6layer/expected/board.json` | 解析记录失败率 = 0（27,029 条 0 错误）；板框、线宽、过孔与 `RULE` 阈值换算一致 | 通过 |
| A2 | 工程规范编译为机器可读判据，完成逐图元违规定位与 §5.1 七项走线代价评分 | `rules/lceda-rules.yaml`、`tools/route_score.py` | 对 `board.json` 输出 `audit.json` 与分项代价报告，无漏报与假阳性 | 待验 |
| A3 | 通过嘉立创EDA CLI 实质接入 `.eprj3` 工程并执行事务化局部几何修复 | `tools/cli_bridge.py`、`tools/drc_triage.py` | 独立后台会话重开验证可编辑且零 DRC；连续 2 次修复 DRC 未下降时触发熔断并回滚 | 待验 |
| A4 | 器件官方 PDF 手册 Layout Guidelines 提取与可测判据映射 | `tools/extract_layout.py` | 输出带文档编号、版本与页码的结构化提取表 | 待验 |
| A5 | 交付物闸门：Gerber 与原生工程一致性校验 | `tools/gerber_gate.py`、`cases/case1_dual_foc_6layer/expected/gerber_gate_report.json` | 板框 62.0×42.0 mm、364 个 0.3048 mm 过孔与 133 元件全部一致通过 | 通过 |
| A6 | 3 个可运行测试案例端到端验收（含真实 6 层 `FOC_LL` 与异常熔断用例） | `cases/case1_dual_foc_6layer/`、`cases/case2_buck_mcu_4layer/`、`cases/case3_conflict_recovery/` | 按各案例 README 命令可独立复现，产出 `diff.json` 且修复后 DRC = 0、分数未劣化 | 待验 |
| A7 | 至少 1 家以上大模型厂商可复现运行记录（多厂商同案例验证加分） | `benchmarks/model_matrix.md`、`benchmarks/logs/` | 记录模型名称与版本、测试样例、运行命令与实际输出日志 | 待验 |
| A8 | 仓库规范与演示视频交付 | `README.md`、`docs/demo_video_script.md` | 含连续真实 Commit、中文 README、完整复现说明及 `#嘉立创EDA AI生态热身赛` 话题 | 待验 |
