# Case 2 · AI HEAD R7 平衡小车 AI 扩展板

**2026-12-26　·　四层板　·　ESP32-S3-WROOM-1-N16R8　·　114 个元件　·　83 个网络**

[下载可编辑工程](input/AI_HEAD_R7.zip) · [画板任务书](DESIGN.md) · [器件与立创料号](parts.csv) · [引脚网络表](pinout.csv) · [U1 与 GPIO](gpio.csv) · [严格 DRC](expected/r7/drc.json) · [v1.1 历史版](V1.1.md)

R7 通过背面 4P 磁吸座与 P4C 平衡车主控板连接，提供摄像头、LCD、麦克风、扬声器和 USB-C 接口。公开包内含三页原理图和已布线的 PCB1。解压后，用嘉立创 EDA 专业版打开 `AI_HEAD_R7/AI_HEAD_R7.eprj3`。本次未发布 Gerber。

[![嘉立创 EDA 专业版内的 AI HEAD R7 板框、布线与覆铜](images/r7-pcb-view.png)](images/r7-pcb-view.png)

| 2D 正面 · 模组、按键和接口 | 2D 背面 · 阻容与 J1 位置 |
|:---:|:---:|
| [![R7 正面正交视图](images/r7-ortho-top-0bee5fa2.png)](images/r7-ortho-top-0bee5fa2.png) | [![R7 背面正交视图](images/r7-ortho-bottom-93faa3b5.png)](images/r7-ortho-bottom-93faa3b5.png) |

点击图片可放大。PCB 视图已隐藏标尺，可另查[带标尺的原始画布](images/r7-pcb.png)。正反面图取自嘉立创 EDA 专业版的 3D 预览，采用正交投影。背面按左右翻板方向显示，USB-C 仍朝上。J1 磁吸座仅显示焊盘和丝印轮廓，请按[对位表](expected/r7/p4c-fit.csv)核对触点方向。公开副本已替换本机账户标识，保留器件模型编号。模型显示还取决于本地库和网络环境。

## 复刻时先核对这三项

| 项目 | R7 基准 |
|---|---|
| 尺寸与孔位 | 主体 **62 × 42 mm**，USB-C 处板框上伸 3.30 mm，整体外接 **62 × 45.30 mm**。四个 Ø3.20 mm 非金属化孔的中心距为 **55 × 35 mm**。 |
| 主控板对接 | J1 位于底面，脚距 2.54 mm。顶视图 USB-C 朝上时，从左到右依次为 4 脚 5V、3 脚 GND、2 脚 TX、1 脚 RX，对应 P4C J3 的 1 至 4 脚。四孔及四触点的设计坐标偏差均为 0 mm。 |
| 器件与装配 | J1 用 HC-CX-PH254-1x4PZ-4050B，复位和启动键用 TS-1088-AR02016。摄像头 CAM_DOVDD 默认选 R33 接 3V3，R34 不装，二者互斥。 |

**配套主控板**　坐标基准为 P4C。对照 [Case 5 · P4E 孔位](../case5_bal_car_ctrl_p4e/expected/mechanical.json)和 [J3 逐脚网络](../case5_bal_car_ctrl_p4e/hardware/connectors.csv)，四孔、四触点和收发方向与 P4C 一致。P4E 单独使用 USB 供电时，J3 没有来自 USB 的 5 V 供电路径，联调前请查看[主控供电说明](../case5_bal_car_ctrl_p4e/hardware/)。

[画板任务书](DESIGN.md)给出板框范围、装配坐标换算、原理图分区、叠层、布线顺序和打样前检查项。实物对接仍需核验器件高度、触点压缩量及磁极。

## R6 到 R7 改了什么

保留板框、安装孔、原理图和 USB 差分走线。调整 [12 个阻容的位置或角度](expected/r7/placement.csv)，优先整理摄像头扇出，再处理音频、电源与采样。CAM_PWDN 由 29.24 mm 缩至 5.33 mm，PCLK 串阻两侧合计由 20.87 mm 缩至 11.42 mm。I²S 在 U7 附近按组转弯，数字音频线合计增加约 0.88 mm。[逐网络长度](expected/r7/net-lengths.csv)和[每轮测量](expected/r7/iterations.csv)可供比较。

| 几何指标 | R6 | R7 |
|---|---:|---:|
| 走线段数 | 739 | 660 |
| 线长合计（mm） | 1,463.88 | 1,406.47 |
| 45° 转角 | 451 | 378 |
| 过孔 | 420 | 415 |
| 相邻线段有一段短于 2 mm 的转角 | 405 | 333 |
| 焊盘出线复核提示 | 129 | 118 |
| 1 mm 内有回流地孔的非地过孔 | 169 / 169 | 167 / 167 |
| 布线代价分（越低越好） | 146,713.88 | 121,106.47 |

R6 仅作[历史测量基线](expected/r7/measurements.json)。R7 可从下方命令独立复核。更早的 [v1.1](V1.1.md) 使用另一套板框，历史文件仍保留在 `expected/` 根目录。

## 实测结果和待复核项

- **嘉立创原生检查**　专业版 4.1.140 重新打开发布包，27 个铜区全部重建成功，严格 DRC 通过，用时 33,196 ms。[原生检查摘要](expected/r7/drc.json)含工程包 SHA-256，省略本机会话标识。
- **走线几何**　[评分记录](expected/r7/audit.json)中顶层 356 段、底层 304 段，两内层均无走线。短于 0.5 mm 的碎线、非标准角度线、超过 3 mm 的斜段、直角转弯、锐角折返、T 形分叉和盘中孔检出数均为 0。评分工具本身不调用嘉立创，`official_drc_checked=false` 只描述该工具的检查范围。
- **连通与回流**　83 个网络中 82 个使用线段，另一个是 U3 的 LX 网络 `$1N686`，依靠局部铜区连接。原工程独立铜几何核查未发现开路或短路。167 个非地过孔的[最近地孔距离](expected/r7/return-vias.csv)均不超过 1 mm。
- **需要人工判断**　[118 处贴片出线提示](expected/r7/pad-exits.csv)包括 54 处侧出、44 处斜出、11 处偏心、9 处过早转弯。另有 3 处走线经过器件中心附近，分别为 Q1 的 VBAT、USB1 的 USB_5V 和 SW2 的 ESP_EN。这些几何提示与严格 DRC 分开记录。
- **电气与机械验证**　[测量摘要](expected/r7/measurements.json)的 `usb.ref_gaps` 列出底层 USB 主干投影未落在 L3 地铜内的边界框，主要位于换层孔附近，单位 mm。仍需复查回流与阻抗。本档案未提供 R7 实物叠装、上电温升、信号完整性、射频或 EMC 实测。

## 从公开包复跑

在仓库根目录用 Python 3 执行。先解压工程，再从副本解析、评分并核对归档。使用新的工作目录，避免覆盖本地改板。

```sh
python -m zipfile -e cases/case2_buck_mcu_4layer/input/AI_HEAD_R7.zip work/case2-r7
python tools/epru_reader.py --input work/case2-r7/AI_HEAD_R7/pcb/PCB1.epcb2 --output work/case2-r7/board.json
python tools/route_score.py --board work/case2-r7/board.json --rules rules/lceda-rules.yaml --output work/case2-r7/audit.json
python -m unittest discover -s tests -p "test_case2_r7.py" -v
```

预期读出 6,800 条记录，解析错误 0，660 段走线，415 个过孔，478 个泪滴。离线测试会核对[文件校验值](SHA256SUMS)、公开工程的几何评分和对位坐标，并检查归档的 DRC 摘要与 ZIP 是否对应。

**重新执行严格 DRC** 需要安装嘉立创 EDA 专业版。此步骤会更新解压副本中的覆铜缓存，请单独执行。若自动检测不到程序，在 `'--drc'` 前增加 `'--cli', '本机 lceda-pro 可执行文件的完整路径',`。

```sh
python -c "from pathlib import Path; import subprocess,sys; subprocess.run([sys.executable,'tools/cli_bridge.py','--drc',str(Path('work/case2-r7/AI_HEAD_R7/AI_HEAD_R7.eprj3').resolve()),'--wait-ms','12500','--output','work/case2-r7/drc.json'],check=True)"
```

核对 `verified=true`、`repourOk=27`、`repourErr=null`、`passed=true` 和 `detail=null`。耗时随环境变化。完整 PCB 规则见[仓库规范](../../rules/LCEDA-RULES.md)。
