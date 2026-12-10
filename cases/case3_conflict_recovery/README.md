# Case 3: 冲突注入与 2 次熔断恢复测试

## 1. 输入说明

<!-- TODO: 待作者提供异常/冲突测试工程文件与注入的故障条件说明 -->

## 2. 运行命令

```bash
python tools/epru_reader.py --input cases/case3_conflict_recovery/input/<工程文件> --output cases/case3_conflict_recovery/expected/board.json
python tools/route_score.py --board cases/case3_conflict_recovery/expected/board.json --rules rules/lceda-rules.yaml --output cases/case3_conflict_recovery/expected/audit.json
python tools/drc_triage.py --project cases/case3_conflict_recovery/input/<工程.eprj3> --audit cases/case3_conflict_recovery/expected/audit.json
```

<!-- TODO: 待作者提供实际文件名与完整复现命令 -->

## 3. 验收指标

- 验证连续 2 次修复后 DRC 未下降时触发熔断、回滚工程并输出诊断报告
- <!-- TODO: 待作者提供本案例其余验收指标 -->

## 4. 预期输出文件名

- `expected/board.json`
- `expected/audit.json`
- `expected/diff.json`
- <!-- TODO: 待作者提供熔断报告等预期输出文件名 -->
