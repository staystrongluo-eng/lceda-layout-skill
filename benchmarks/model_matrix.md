# 多模型兼容性实测矩阵

> 说明：使用同一作品版本和同一组测试样例，在不同厂商模型上实测并记录可复现证据。

| 厂商 | 模型名+版本 | 宿主平台 | 案例 | 预期结果 | 运行命令 | 是否通过 |
|---|---|---|---|---|---|---|
| Google | Gemini 4 Neon（超高） | Google Antigravity | `case1_dual_foc_6layer` | 完成 6 层 `FOC_LL` 设计并通过原生解析与 Gerber 一致性闸门（待补 `.eprj3` CLI 写回日志） | `python tools/epru_reader.py ... && python tools/route_score.py ...` | 部分验证（待补 CLI 日志） |
