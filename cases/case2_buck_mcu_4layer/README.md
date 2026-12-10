# Case 2: 4 层 Buck + MCU 标准板

## 1. 输入说明

<!-- TODO: 待作者提供本案例工程文件、板框尺寸、叠层参数与关键器件清单 -->

## 2. 运行命令

```bash
python tools/epru_reader.py --input cases/case2_buck_mcu_4layer/input/<工程文件> --output cases/case2_buck_mcu_4layer/expected/board.json
python tools/route_score.py --board cases/case2_buck_mcu_4layer/expected/board.json --rules rules/lceda-rules.yaml --output cases/case2_buck_mcu_4layer/expected/audit.json
python tools/drc_triage.py --project cases/case2_buck_mcu_4layer/input/<工程.eprj3> --audit cases/case2_buck_mcu_4layer/expected/audit.json
```

<!-- TODO: 待作者提供实际文件名与完整复现命令 -->

## 3. 验收指标

<!-- TODO: 待作者提供本案例验收指标 -->

## 4. 预期输出文件名

- `expected/board.json`
- `expected/audit.json`
- `expected/diff.json`
- <!-- TODO: 待作者提供其余预期输出文件名 -->
