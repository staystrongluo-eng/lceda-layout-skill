# 目标验收表（ACCEPTANCE）

> 说明：本表用于逐项对照立项目标与仓库内可复现证据。状态仅允许填写：`待验` / `通过` / `未达`。

| 编号 | 目标 | 证据路径 | 判定方法 | 状态 |
|---|---|---|---|---|
| A1 | 原生工程（`.eprj3` / `.epru`）无失真解析为板级图模型，且正确处理 `mil` 与 `RULE` 单位陷阱 | `tools/epru_reader.py`、`cases/case1_dual_foc_6layer/expected/board.json` | 解析记录失败率 = 0（Case 1 27,029 条 0 错；Case 2 16,512 条 0 错）；板框、线宽、过孔与 `RULE` 阈值换算一致 | 通过 |
| A2 | 工程规范编译为机器可读判据，完成逐图元违规定位与 §5.1 七项走线代价评分 | `rules/lceda-rules.yaml`、`tools/route_score.py`、`cases/case1_dual_foc_6layer/expected/audit.json`、`cases/case2_buck_mcu_4layer/expected/audit.json` | 在 6 层 FOC（DRC=0）与 4 层平衡小车控制板上分别定位碎线段、非 45° 斜线、90° 拐角与锐角回折 | 通过 |
| A3 | 通过嘉立创EDA CLI 实质接入 `.eprj3` 工程并执行严格 DRC 核验与 2 次熔断保护 | `tools/cli_bridge.py`、`tools/drc_triage.py`、`benchmarks/logs/cli_case1_drc.json`、`cases/case3_conflict_recovery/expected/triage_breaker_report.json` | 本机 `lceda-pro 4.1.128` 无界面打开 `FOC_LL.eprj3` 并跑通 `eda.pcb_Drc.check(true,false,false)`（`passed: true`, 6194 ms）；Case 3 触发 2 次熔断并快照回滚 | 通过 |
| A4 | 器件官方 PDF 手册 Layout Guidelines 提取与可测判据映射 | `tools/extract_layout.py` | 输出带文档编号、版本与页码的结构化提取表（待补官方 PDF 实测样例） | 待验 |
| A5 | 交付物闸门：Gerber 与原生工程一致性校验 | `tools/gerber_gate.py`、`cases/case1_dual_foc_6layer/expected/gerber_gate_report.json` | 板框 62.0×42.0 mm、364 个 0.3048 mm 过孔与 133 元件全部一致通过 | 通过 |
| A6 | 3 个可运行测试案例端到端验收（6 层 FOC + 4 层平衡小车 + 异常熔断用例） | `cases/case1_dual_foc_6layer/`、`cases/case2_buck_mcu_4layer/`、`cases/case3_conflict_recovery/` | 全部 3 个案例均已实测产出报告并归档，且通过 `tests/test_tools.py` 自动化测试 | 通过 |
| A7 | 至少 1 家以上大模型厂商可复现运行记录（多厂商同案例验证加分） | `benchmarks/model_matrix.md`、`benchmarks/logs/cli_case1_drc.json` | 已完成 Google（Gemini 4 Neon 超高 / Google Antigravity）实测记录与 CLI 日志（后续继续扩充多厂商加分） | 通过 |
| A8 | 仓库规范与演示视频交付 | `README.md`、`docs/demo_video_script.md`、`tests/test_tools.py` | 含连续真实 Commit/PR、中文 README、9/9 单元测试与 `#嘉立创EDA AI生态热身赛` 话题（待补录演示视频链接） | 待验 |
