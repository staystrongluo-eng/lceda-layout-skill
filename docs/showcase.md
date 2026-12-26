# 工程图集与实测记录

[返回首页](../README.md) · [安装与使用](guide.md) · [验收表](../ACCEPTANCE.md)

[工程图集](#工程图集) · [演示视频与时间轴](#全流程演示视频) · [复核结果](#测试案例与预期结果) · [项目资料](#项目资料)

## 工程图集

### Case 1 · 6 层双路 FOC 板（`FOC_LL v1.0`）

**FOC_LL Board1 的布线由 Gemini 4 Neon 完成**

<table>
  <tr>
    <th width="33%" align="center">3D 顶层渲染（双路驱动 + 功率区）</th>
    <th width="33%" align="center">3D 底层渲染（STM32G474 主控面）</th>
    <th width="33%" align="center">2D 顶层走线与 6 层分区铺铜</th>
  </tr>
  <tr>
    <td width="33%" align="center"><img src="images/case1_foc_3d_top.png" alt="FOC_LL 3D Top" width="100%" /></td>
    <td width="33%" align="center"><img src="images/case1_foc_3d_bottom.png" alt="FOC_LL 3D Bottom" width="100%" /></td>
    <td width="33%" align="center"><img src="images/case1_foc_pcb_layout.png" alt="FOC_LL 2D Layout" width="100%" /></td>
  </tr>
</table>

**`FOC_LL v1.0`（Board1）实板焊接与联调实拍**（仅供原板参考，不适用于下方 Board2 重布线副本；动图托管于 `media` 孤儿分支，点击可看完整 MP4）

<table>
  <tr>
    <th width="50%" align="center">实板上电特写（透明 3D 打印底壳 + 指示灯点亮）</th>
    <th width="50%" align="center">双轮无刷电机台架联调实拍（4:3 动图 · 点击看原视频）</th>
  </tr>
  <tr>
    <td width="50%" align="center"><a href="images/case1_foc_hw_bench.jpg"><img src="images/case1_foc_hw_bench.jpg" alt="FOC_LL v1.0 实板上电特写" width="100%" /></a></td>
    <td width="50%" align="center"><a href="https://github.com/staystrongluo-eng/lceda-layout-skill/blob/media/case1_foc_hw_dual_motor.mp4"><img src="https://raw.githubusercontent.com/staystrongluo-eng/lceda-layout-skill/d1e35bef7b13c3be81462090c520cc858809b2f8/case1_foc_hw_dual_motor.webp" alt="FOC_LL v1.0 双轮无刷电机台架联调动图" width="100%" /></a></td>
  </tr>
</table>

<details>
<summary>展开查看上位机实时监控与手持拨轮交互动图（点击可看完整 MP4）</summary>

<p align="center">
  <a href="https://github.com/staystrongluo-eng/lceda-layout-skill/blob/media/case1_foc_dual_host.mp4">
    <img src="https://raw.githubusercontent.com/staystrongluo-eng/lceda-layout-skill/df792ecd27905c780243713ecf0069aa15fa432b/case1_foc_dual_host.webp" alt="FOC_LL v1.0 双轴实拍与 FOC_LL Studio 上位机实时监控动图" width="100%" />
  </a>
  <br />
  <sub>双轴电机实拍与 <strong>FOC_LL Studio</strong> 上位机实时监控（点击观看 1080p 同步原声完整 MP4）</sub>
</p>

<table>
  <tr>
    <th width="50%" align="center">手持拨轮交互实拍 1</th>
    <th width="50%" align="center">手持拨轮交互实拍 2</th>
  </tr>
  <tr>
    <td width="50%" align="center"><a href="https://github.com/staystrongluo-eng/lceda-layout-skill/blob/media/case1_foc_hw_interact1.mp4"><img src="https://raw.githubusercontent.com/staystrongluo-eng/lceda-layout-skill/df792ecd27905c780243713ecf0069aa15fa432b/case1_foc_hw_interact1.webp" alt="FOC_LL v1.0 手持拨轮交互实拍 1" width="100%" /></a></td>
    <td width="50%" align="center"><a href="https://github.com/staystrongluo-eng/lceda-layout-skill/blob/media/case1_foc_hw_interact2.mp4"><img src="https://raw.githubusercontent.com/staystrongluo-eng/lceda-layout-skill/df792ecd27905c780243713ecf0069aa15fa432b/case1_foc_hw_interact2.webp" alt="FOC_LL v1.0 手持拨轮交互实拍 2" width="100%" /></a></td>
  </tr>
</table>

</details>

> **Board1 实板测试（FOC_LL v1.0）**：在 `30 RPM` 指令下，开启齿槽补偿后，M0 / M1 转速波动峰峰值分别由 `44.36 → 10.06 RPM`、`52.82 → 11.87 RPM`，降低约 **77% / 78%**；双轴以 `+500 / -500 RPM` 指令连续运行 `60 s`，实测平均转速为 `+499.3 / -499.6 RPM`，该次运行未报告故障。
>
> 实机固件、**FOC_LL Studio** 上位机源码与实验记录（`20 kHz` 电流环、约 `1058 RPM` 实测稳态转速、板载 `2 kHz` 主从随动且不经 USB 转发，实测 `48.6 圈`）：[源码目录](../cases/case1_dual_foc_6layer/FOC_LL/) · [实验测试报告](../cases/case1_dual_foc_6layer/FOC_LL/TEST_REPORT.md)

### Case 4 · FOC_LL Board2

Board2 的重布线由 GPT-6.3 Astra 完成。

| 顶层 · 双路驱动 | 底层 · 主控 |
|:---:|:---:|
| [![FOC 六层板顶层布线](../cases/case4_foc_board2/images/top.png)](../cases/case4_foc_board2/images/top.png) | [![FOC 六层板底层布线](../cases/case4_foc_board2/images/bottom.png)](../cases/case4_foc_board2/images/bottom.png) |

62 × 42 mm · 133 个元件 · [可编辑工程](../cases/case4_foc_board2/input/FOC_LL_Board2.zip) · [前后对比](../cases/case4_foc_board2/) · [严格 DRC](../cases/case4_foc_board2/expected/drc.json)

发布副本通过嘉立创严格 DRC 和 Gerber 一致性检查。打样前仍需复核回流孔距离和盘中孔工艺。Board2 暂无公开实板测试记录，实测数据仅适用于 Board1。

### Case 2 · 平衡小车 AI 扩展板（AI HEAD R7）

[查看案例与复现步骤](../cases/case2_buck_mcu_4layer/) · [下载嘉立创可编辑工程](../cases/case2_buck_mcu_4layer/input/AI_HEAD_R7.zip) · [画板任务书](../cases/case2_buck_mcu_4layer/DESIGN.md) · [器件清单](../cases/case2_buck_mcu_4layer/parts.csv) · [引脚表](../cases/case2_buck_mcu_4layer/pinout.csv)

四层 ESP32-S3 扩展板，带摄像头、LCD 和音频接口。主体 62 × 42 mm，四孔中心距 55 × 35 mm。底面 4P 磁吸座按 P4C 与 [P4E 主控板](../cases/case5_bal_car_ctrl_p4e/)的孔位设计，四个孔和四个触点的[设计坐标逐一吻合](../cases/case2_buck_mcu_4layer/expected/r7/p4c-fit.csv)。

<table>
  <tr>
    <th width="33%" align="center">2D 正面</th>
    <th width="33%" align="center">2D 背面</th>
    <th width="33%" align="center">PCB 布线</th>
  </tr>
  <tr>
    <td width="33%" align="center"><a href="../cases/case2_buck_mcu_4layer/images/r7-ortho-top-0bee5fa2.png"><img src="../cases/case2_buck_mcu_4layer/images/r7-ortho-top-0bee5fa2.png" width="100%" alt="R7 正面，ESP32-S3、按键与接口" /></a></td>
    <td width="33%" align="center"><a href="../cases/case2_buck_mcu_4layer/images/r7-ortho-bottom-93faa3b5.png"><img src="../cases/case2_buck_mcu_4layer/images/r7-ortho-bottom-93faa3b5.png" width="100%" alt="R7 背面，阻容与 J1 孔位" /></a></td>
    <td width="33%" align="center"><a href="../cases/case2_buck_mcu_4layer/images/r7-pcb-view.png"><img src="../cases/case2_buck_mcu_4layer/images/r7-pcb-view.png" width="100%" alt="R7 顶视图，天线缺口、布线与覆铜" /></a></td>
  </tr>
</table>

从 R6 到 R7，走线由 739 段降至 660 段，总长缩短 57.41 mm。公开包解压后重建 27 区覆铜，[严格 DRC 通过](../cases/case2_buck_mcu_4layer/expected/r7/drc.json)。背面 J1 仅显示焊盘和轮廓。118 处焊盘出线、3 处器件中心穿越及实物叠装仍需复核。[查看 v1.1 历史记录](../cases/case2_buck_mcu_4layer/V1.1.md)

### Case 5 · 平衡车主控板（BAL_CAR_CTRL P4E）

**62 × 42 mm · 4 层 · 96 个器件**　ESP32-S3 + 六轴 IMU，通过 CAN 与独立 FOC 驱动板通信。正反面图取自嘉立创 EDA 专业版的 3D 预览，采用正交投影。

<table>
  <tr>
    <th width="33%" align="center">2D 正面</th>
    <th width="33%" align="center">2D 背面</th>
    <th width="33%" align="center">PCB 布线</th>
  </tr>
  <tr>
    <td width="33%" align="center"><a href="../cases/case5_bal_car_ctrl_p4e/images/p4e-ortho-top-1d32c636.png"><img src="../cases/case5_bal_car_ctrl_p4e/images/p4e-ortho-top-1d32c636.png" width="100%" alt="P4E 正面，ESP32-S3 与电源区" /></a></td>
    <td width="33%" align="center"><a href="../cases/case5_bal_car_ctrl_p4e/images/p4e-ortho-bottom-8dfcf022.png"><img src="../cases/case5_bal_car_ctrl_p4e/images/p4e-ortho-bottom-8dfcf022.png" width="100%" alt="P4E 背面，磁吸座焊孔与 CAN 收发器" /></a></td>
    <td width="33%" align="center"><a href="../cases/case5_bal_car_ctrl_p4e/images/pcb-view.png"><img src="../cases/case5_bal_car_ctrl_p4e/images/pcb-view.png" width="100%" alt="P4E 顶视图，天线禁布区、布线与覆铜" /></a></td>
  </tr>
</table>

[案例档案](../cases/case5_bal_car_ctrl_p4e/) · [孔位和安装尺寸](../cases/case5_bal_car_ctrl_p4e/images/mechanical.svg) · [线束与 GPIO](../cases/case5_bal_car_ctrl_p4e/hardware/) · [四层铜面](../cases/case5_bal_car_ctrl_p4e/images/layers.png) · [绘板要求与检查记录](../cases/case5_bal_car_ctrl_p4e/REVIEW.md)

P4D 到 P4E 的顶底层窄地铜候选从 52 处降至 12 处。**工程复核版**，原生严格 DRC 仍有 1 项 CN1 与 U4 间距报错，未放行打样。

## 全流程演示视频

<p align="center">
  <a href="https://github.com/staystrongluo-eng/lceda-layout-skill/blob/media/FOC_LL_Demo_v11_16x9.mp4">
    <img src="images/demo_video_cover_16x9.jpg" alt="FOC_LL 六层双路 FOC 驱动板 AI 全流程演示视频封面" width="88%" />
  </a>
</p>

<p align="center">
  <strong>▶ <a href="https://v.douyin.com/pRbpCSID_9Q/">抖音在线观看</a></strong>
  &nbsp;·&nbsp;
  <strong><a href="https://github.com/staystrongluo-eng/lceda-layout-skill/blob/media/FOC_LL_Demo_v11_16x9.mp4">GitHub 在线播放</a></strong>
  &nbsp;·&nbsp;
  <a href="https://github.com/staystrongluo-eng/lceda-layout-skill/raw/media/FOC_LL_Demo_v11_16x9.mp4">直接下载 MP4</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/staystrongluo-eng/lceda-layout-skill/tree/media">高清封面</a>
</p>

> 视频涵盖：Antigravity 挂载开源 Skill → 接入本机 `lceda-pro` V4 官方 CLI → 5 页规范原理图绘制 → MATLAB/Simulink 20kHz 三环 FOC 仿真 → 133 器件磁力布局 → 交棒 Codex 下达 5 条布线铁律 → 6 层 1,352 走线满铜与官方严格 DRC 0 错误 → 3D PI/EMC 仿真与 Fusion 360 透明外壳 → Blender 光追整机联调与上位机双 2208 电机闭环调速。媒体文件独立托管于 [`media`](https://github.com/staystrongluo-eng/lceda-layout-skill/tree/media) 孤儿分支。

<details>
<summary>展开完整视频章节时间轴（00:00 – 02:08）</summary>

| 时间 | 章节内容 |
|---|---|
| `00:00` | 亮点导览（6 层板 1,352 走线官方严格 DRC 0 错误） |
| `00:06` | 打开 Antigravity 挂载开源 Skill、查立创器件库、5ms 握手 `lceda-pro` V4 CLI |
| `00:22` | 依据 `lceda-sch-rules` 自动分模块绘制 5 页双路 FOC 原理图并完成电气校验 |
| `00:35` | MATLAB / Simulink 20kHz 三环 FOC 仿真（AS5600 角度外推使 d 轴抖动收敛 13×） |
| `00:48` | 回到嘉立创 EDA 拉出 62×42 mm 六层板框与 133 器件自动布局 |
| `00:53` | 双 AI 接力交棒 Codex，下达 5 条布线铁律（横平竖直、禁穿阻容、禁分叉、过孔预检、DRC 归零） |
| `01:04` | 1,352 条走线连续生长、6 层 29 块满铜、量化对比与官方 CLI 严格 DRC 归零 |
| `01:24` | 3D 实板多层 PI 压降 / 热场 / EMC 近场仿真（屏蔽抑制 -16.78 dB）与 Fusion 360 透明外壳 |
| `01:38` | Blender 光追合盖锁螺丝、接入 XT30 12V 电源与 USB Type-C、双 2208 电机起转 |
| `01:45` | FOC-LL Studio 上位机实时闭环调速（500 → 1000 RPM → 15 mN·m 负载抗扰 → -500 RPM 反转） |
| `01:56` | 全套开源 Skill 一键安装（`npx skills add`）与下期实板上电预告 |

</details>

## 测试案例与预期结果

公开工程可从 [Case 2 · 四层 AI HEAD R7](../cases/case2_buck_mcu_4layer/) 或 [Case 4 · 六层 FOC_LL Board2](../cases/case4_foc_board2/) 开始复核。Case 1 原板和 Case 2 v1.1 仅保留历史实测，Case 3 用样例验证熔断逻辑。

| 案例目录 | 定位 | 预期结果 |
|---|---|---|
| [Case 1 · FOC_LL](../cases/case1_dual_foc_6layer/) | Board1 双路 FOC 六层原板，62 × 42 mm，已打样 | 27,029 条记录解析无错误。原板有 725 段短于 0.5 mm 的走线和 48 处直角转弯。详见[布线评分](../cases/case1_dual_foc_6layer/expected/audit.json)、[Gerber 一致性检查](../cases/case1_dual_foc_6layer/expected/gerber_gate_report.json)和[严格 DRC](../benchmarks/logs/cli_case1_drc.json) |
| [FOC_LL Board2（Case 1 重布线）](../cases/case4_foc_board2/) | 在原双路 FOC 的独立板副本上重新布线 | 1,834 → 1,352 段，短于 0.5 mm 的线段 725 → 0，T 型分叉 18 → 0。29 区覆铜重建，432 个过孔与 Gerber 一致 |
| [AI HEAD R7（Case 2）](../cases/case2_buck_mcu_4layer/) | 四层 ESP32-S3 + SY8089AAAC，含三页原理图和 PCB | 6,800 条记录解析无错误，114 个元件、83 个网络。内层信号线、短于 0.5 mm 的线段和直角转弯均为 0。167 个非地过孔在 1 mm 内均有地孔。详见[布线评分](../cases/case2_buck_mcu_4layer/expected/r7/audit.json) |
| [Case 3 · 异常恢复](../cases/case3_conflict_recovery/) | DRC 拥堵聚类与 2 次熔断恢复用例 | 5 条违规去重为 4 条、识别拥堵区并标记 `rip_up_and_reroute`，迭代 `4→4→4` 触发熔断回滚（已实测产出 `triage_breaker_report.json`） |
| [Case 5 · 平衡车主控板 P4E](../cases/case5_bal_car_ctrl_p4e/) | 四层 ESP32-S3 主控板，公开图纸与检查记录，工程未公开 | 409 段走线，119 个非地过孔均在 1 mm 内有地孔。严格 DRC 余 1 项器件间距报错 |

## 项目资料

[完整更新日志](../CHANGELOG.md) · [模型实测记录](../benchmarks/model_matrix.md) · [演示视频脚本](demo_video_script.md) · [v0.6.0 复核记录](pr34_review.md)

> #嘉立创EDA AI生态热身赛
>
> **版本 v0.6.0** · [更新日志](../CHANGELOG.md) · [正式发布](https://github.com/staystrongluo-eng/lceda-layout-skill/releases/tag/v0.6.0)
>
> **外部研究案例收录**：MIT CSAIL 计算设计与制造研究组（CDFG）的公开持续更新综述 [On the Opportunities and Risks of Frontier Models for 3D Modeling, Computational Design and Robotics](https://mit-cdfg.github.io/Survey-AI-for-3D-modeling-Robotics/#:~:text=Six-layer%20motor-driver%20board%20revised) 将本仓库 FOC_LL 六层双路电机驱动板（包括 Board2）列为工业设计与 CAD 案例 **I58**，署名 `staystrongluo-eng`，证据等级为 **Rank 1 · Code**（有公开代码/工程证据，不是竞赛排名）。该收录不代表 MIT CSAIL 对本 Skill 的认证、合作或性能背书。
>
> *Research case archive: FOC_LL / Board2 is indexed as case I58 (Rank 1 · Code) in MIT CSAIL CDFG's living survey. This is a research reference, not an endorsement.*
