# Case 5 · LLC Rev D 双层半桥谐振变换器

2026-12-12　·　48 V 输入　·　160 × 90 mm　·　2 层　·　147 个元件

按项目维护者署名，**本案例的四页原理图绘制、PCB 布局布线、覆铜及复核由 GPT-6.3 完成**。这是课程实验设计，保留两只 1000 µF 储能电容。四角安装孔直径 3.3 mm，中心距 150 × 80 mm。

[下载可编辑工程](input/LLC_RevD.zip) · [Gerber 核对包](input/gerber.zip) · [严格 DRC](expected/drc.json) · [Gerber 一致性报告](expected/gerber_gate_report.json)

[![LLC Rev D 三维装配预览](images/assembly.png)](images/assembly.png)

| 顶层 · 整流与输出 | 底层 · 橙色为加锡开窗 |
|:---:|:---:|
| [![顶层](images/top.png)](images/top.png) | [![底层](images/bottom.png)](images/bottom.png) |

## 次级整流与回流

三排整流器以 C31、C41、C61 为中心排列。RECT_P、RECT_N、RECT5 分别以顶层同网铜区沿水平方向连接。下图按网络分色，浅金色为焊盘。

<img src="images/rectifiers.png" width="560" alt="次级整流器与电容对齐及三排输出铜区" />

- [走线评分](expected/audit.json)记录了 367 段走线，总长 1,231.91 mm。长于 3 mm 的斜段、穿器件中心、直角、锐角折返、T 型分叉及短于 0.5 mm 的线段均为 0。
- [铜层连通性复核](expected/copper.txt)按两层 Gerber、过孔和通孔焊盘重建连接。[72 个有名网络](expected/networks.csv)各自形成一个连通组。单独保留的 7 个空网络焊盘未计入。
- 评分器按内置地网名称统计为 19/111，分母含 SGND 与 GND5 上的 47 个地孔及 40 个电源阵列孔。单独核对 [24 个独立换层点](expected/return-vias.csv)，各点 1 mm 内都有对应区域的地孔。这项几何检查无法验证高频回流阻抗。
- [开窗与几何核查](expected/geometry.txt)记录底层 +12V、RECT_P、CT12、+5V 四处加锡开窗。原副边之间留出 6.4 mm 无铜带，未做绝缘认证。

## 打样前复核

- U8 采用 LM2940-5。输入和输出近端电容热端距对应引脚均约 1.97 mm。R94、R95 分别用于储能和高频去耦支路。需核实 CD31、CD32 的实物尺寸、低温 ESR、负载阶跃、外接电容和温升。
- 三维图中 T1、L4、U1 采用参考模型，磁件脚序和装配尺寸需核实。EG6599 单独手册未提供布局章节，本版补充参考同型号应用方案。尚未验证实际工况的载流、纹波、热设计与 EMI。

## 复现实测

LLC 独立工程沿用默认板名 Board1，PCB 文件名为 PCB1。 工程包已替换本机账户标识，保留可编辑的 4 页原理图和 PCB。解压后用嘉立创 EDA 专业版打开 `LLC_RevD/LLC_RevD.eprj3`。Gerber 包供核查，未作为量产文件放行。

在仓库根目录执行下列命令。最后一条需安装嘉立创 EDA 专业版。如工具找不到可执行文件，可在 `--drc` 前通过 `--cli` 指定 lceda-pro 的完整路径。

```sh
python -m zipfile -e cases/case5_llc_revd/input/LLC_RevD.zip work/case5_llc_revd
python tools/epru_reader.py --input work/case5_llc_revd/LLC_RevD/pcb/PCB1.epcb2 --output work/case5_llc_revd/board.json
python tools/route_score.py --board work/case5_llc_revd/board.json --rules rules/lceda-rules.yaml --output work/case5_llc_revd/audit.json
python tools/gerber_gate.py --board work/case5_llc_revd/board.json --gerber cases/case5_llc_revd/input/gerber.zip --output work/case5_llc_revd/gate.json
python -c "from pathlib import Path; import subprocess, sys; subprocess.run([sys.executable, 'tools/cli_bridge.py', '--drc', str(Path('work/case5_llc_revd/LLC_RevD/LLC_RevD.eprj3').resolve()), '--wait-ms', '12000', '--output', 'work/case5_llc_revd/drc.json'], check=True)"
```

本次使用 Skill v0.5.4 与嘉立创 EDA 专业版 4.1.128。发布副本重新打开后返回 `repourOk=44`、`repourErr=null`、`passed=true`、`detail=null`，耗时 20,762 ms。公开摘要省略会话与项目标识。[校验值](SHA256SUMS)覆盖工程包、Gerber 与验收文件。
