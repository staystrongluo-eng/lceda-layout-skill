# 多模型兼容性实测矩阵

> 说明：使用同一作品版本和同一组测试样例，在不同厂商模型上实测并记录可复现证据。

| 厂商 | 模型名+版本 | 宿主平台 | 案例 | 预期结果 | 运行命令 | 运行日志 | 是否通过 |
|---|---|---|---|---|---|---|---|
| Google | Gemini 4 Neon（超高） | Google Antigravity | `case1_dual_foc_6layer` | 完成 6 层 `FOC_LL` 设计；原生解析 0 错误、Gerber 一致性 100% 通过、本机 `lceda-pro 4.1.128` 严格 DRC `passed: true`（耗时 6194 ms） | `lceda-pro open --path FOC_LL.eprj3 --headless true` → `invoke eda.pcb_Drc.check(true,false,false)`；`python tools/epru_reader.py ... && python tools/route_score.py ...` | [`benchmarks/logs/cli_case1_drc.json`](logs/cli_case1_drc.json) | 通过 |
