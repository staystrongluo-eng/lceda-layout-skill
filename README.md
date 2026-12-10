# LCEDA Layout 评审与局部修复 Agent Skill

> #嘉立创EDA AI生态热身赛

## 一句话定位

本仓库是一个面向嘉立创EDA专业版工程（`.eprj3` / `.epru`）的 **Layout 评审官 + 局部修复 Agent Skill**（不是全自动布线器）：将 PCB 工程规范编译为机器可执行判据，直接解析原生工程逐图元定位 DRC 查不出来的几何与回流违规，并在零 DRC 约束下事务化修复可确定的几何问题。

## 安装

1. 安装最新版嘉立创EDA专业版（已验证环境：`lceda-pro` 4.1.128，默认参考路径 `D:\app\lceda-pro\lceda-pro.exe`）。
2. 准备 Python 3 环境：
   <!-- TODO: 待作者提供依赖清单与 Python 版本要求 -->
3. 将本仓库作为 Agent Skill 加载至你的 Agent 宿主，并确认 `lceda-pro doctor` 可正常返回（PowerShell 下需配合 `| Out-String` 捕获标准输出）。

## 运行命令

> 说明：`lceda-pro open --path` 支持 `.eprj` / `.eprj2` / `.eprj3` / `.elib`（**不含 `.epro2`**）。只读解析可直接读取 `.epro2` / `.epru`，写回与 DRC 核验须使用 `.eprj3`。

```bash
# P1 读图：解析原生工程为板级图模型 board.json
python tools/epru_reader.py --input <工程文件路径> --output board.json

# P2 评分：逐图元跑判据与 §5.1 七项走线代价函数
python tools/route_score.py --board board.json --rules rules/lceda-rules.yaml --output audit.json

# P3 修复与 DRC 熔断（通过 CLI 操作 .eprj3）
python tools/drc_triage.py --project <工程.eprj3> --audit audit.json

# P4 交付物一致性闸门（Gerber 与工程一致性校验）
python tools/gerber_gate.py --board board.json --gerber <gerber.zip>
```

<!-- TODO: 待作者提供完整端到端运行命令与参数说明 -->

## 3 个测试案例与预期结果

| 案例目录 | 定位 | 预期结果 |
|---|---|---|
| `cases/case1_dual_foc_6layer/` | 真实已打样 6 层双路 FOC 板（`FOC_LL`，62.00 × 42.00 mm） | 完成原生零膨胀解析、逐图元违规定位与局部几何修复，修复后 DRC 为 0 且代价分下降（详见该目录 README） |
| `cases/case2_buck_mcu_4layer/` | 4 层标准板用例 | <!-- TODO: 待作者提供预期结果 --> |
| `cases/case3_conflict_recovery/` | 冲突与熔断恢复用例 | <!-- TODO: 待作者提供预期结果 --> |

## 验收与实测

- 目标验收表见 [`ACCEPTANCE.md`](ACCEPTANCE.md)
- 多模型兼容性实测矩阵见 [`benchmarks/model_matrix.md`](benchmarks/model_matrix.md)
- 演示视频提纲见 [`docs/demo_video_script.md`](docs/demo_video_script.md)

#嘉立创EDA AI生态热身赛
