# Case 1: 6 层双路 FOC 电机驱动板（FOC_LL）

## 1. 输入说明

- 工程来源：真实已打样 6 层板 `FOC_LL`（原生工程放置于 `input/` 目录，写回需使用 `.eprj3`）
- 已实测板级事实：
  - 板框：**62.00 × 42.00 mm**，四角 R2 圆角
  - 叠层：**6 层**（Top / Inner1 / Inner2 / Inner3 / Inner4 / Bottom），总厚约 1.57 mm
  - 规模：**133 个元件，94 个网络**
  - 走线：**1,834 段**，总长 2,784 mm，平均 1.52 mm/段
    - 分层分布：Top 750 段 / 831 mm，Bottom 721 段 / 994 mm，Inner2 362 段 / 953 mm，Inner4 1 段
    - 碎线段：**725 段（39.5%）短于 0.5 mm**，合计仅 222 mm（占总长 8%）
    - 角度规范：走线方向 **100% 落在 0/45/90 度**，1–30° 小折 **0 处**
  - 过孔：**364 个**，全为 12 mil 钻孔 / 24 mil 外径（0.3048 / 0.61 mm）
  - 核心器件：主控 **STM32G474RBT6**；功率级 **2× DRV8313RHHR**；电流采样 **4× INA181A2IDBVR + 4× 1 mΩ 分流电阻**；通信 **TCAN3414DR（CAN）**、**USB-C（KH-TYPE-C-16P）**；电源输入 **XT30PW-M**
  - 差分与等长：差分对 4 组（DP1–DP4），其中仅 **DP2 = USB_DP / USB_DM** 为命名对；**等长组 0 个**

## 2. 运行命令

```bash
python tools/epru_reader.py --input cases/case1_dual_foc_6layer/input/<工程文件> --output cases/case1_dual_foc_6layer/expected/board.json
python tools/route_score.py --board cases/case1_dual_foc_6layer/expected/board.json --rules rules/lceda-rules.yaml --output cases/case1_dual_foc_6layer/expected/audit.json
python tools/drc_triage.py --project cases/case1_dual_foc_6layer/input/<工程.eprj3> --audit cases/case1_dual_foc_6layer/expected/audit.json
```

<!-- TODO: 待作者提供实际文件名与完整复现命令 -->

## 3. 验收指标

- P1 解析失败率为 0，`RULE` 单位陷阱校准正确
- P2 准确识别 `<0.5 mm` 碎线段与其他违规图元
- P3/P4 修复后原生 DRC 为 0，且走线代价分不劣化
- <!-- TODO: 待作者提供具体量化阈值与修复后实测结果 -->

## 4. 预期输出文件名

- `expected/board.json`
- `expected/audit.json`
- `expected/diff.json`
- <!-- TODO: 待作者提供修复后工程与报告文件名 -->
