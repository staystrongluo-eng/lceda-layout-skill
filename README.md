# 嘉立创 EDA 绘板 Skill

让 AI 按工程规则做 PCB 布局、布线和审板。可在嘉立创 EDA 专业版中重建覆铜、运行严格 DRC，也能用 Python 单独检查走线和过孔，生成可交互的审板报告。

[观看 2 分 08 秒演示](https://github.com/staystrongluo-eng/lceda-layout-skill/blob/media/FOC_LL_Demo_v11_16x9.mp4) · [工程图集与实机视频](docs/showcase.md) · [安装与命令](docs/guide.md) · [更新日志](CHANGELOG.md)

## 快速开始

```bash
npx skills add staystrongluo-eng/lceda-layout-skill
```

安装后，可以把下面这句话发给 AI，再提供待检查的工程路径。

> 用 lceda-layout-skill 检查当前板子的电源回路、走线转角、焊盘出线和回流地孔。按严重程度列出网络、位号和位置，区分已确认的问题与待复核项。先不要修改工程。

也可以直接试用公开的 Board2 工程。在仓库根目录用 Python 3 运行下方命令，再用浏览器打开 `work/board2_review.html`。再次运行时请换一个输出文件名。

```bash
python tools/visual_report.py --input cases/case4_foc_board2/input/FOC_LL_Board2.zip --output work/board2_review.html
```

这一步只做几何检查。要重建覆铜并运行严格 DRC，请安装嘉立创 EDA 专业版，按 [Board2 复核步骤](cases/case4_foc_board2/)操作。

## 工程案例

<table>
  <tr>
    <th width="30.7%">FOC_LL 双路驱动</th>
    <th width="34.65%">AI HEAD R7 扩展板</th>
    <th width="34.65%">P4E 平衡车主控板</th>
  </tr>
  <tr>
    <td align="center"><a href="cases/case1_dual_foc_6layer/"><img src="docs/images/case1_foc_hw_bench.jpg" width="100%" alt="FOC_LL Board1 上电实拍"></a></td>
    <td align="center"><a href="cases/case2_buck_mcu_4layer/"><img src="cases/case2_buck_mcu_4layer/images/r7-ortho-top-0bee5fa2.png" width="100%" alt="R7 正面正交视图"></a></td>
    <td align="center"><a href="cases/case5_bal_car_ctrl_p4e/"><img src="cases/case5_bal_car_ctrl_p4e/images/p4e-ortho-top-1d32c636.png" width="100%" alt="P4E 正面正交视图"></a></td>
  </tr>
</table>

| 想看什么 | 公开内容 | 复核状态 |
|---|---|---|
| [双电机实机联调](cases/case1_dual_foc_6layer/) | Board1 固件、上位机、[测试记录](cases/case1_dual_foc_6layer/FOC_LL/TEST_REPORT.md) | 原板已实测，未公开原始 PCB 工程 |
| [六层板重布线](cases/case4_foc_board2/) | [Board2 工程](cases/case4_foc_board2/input/FOC_LL_Board2.zip)、Gerber、前后对比 | 严格 DRC 通过，盘中孔及回流距离待复核 |
| [四层板复刻](cases/case2_buck_mcu_4layer/) | [R7 工程](cases/case2_buck_mcu_4layer/input/AI_HEAD_R7.zip)、[画板任务书](cases/case2_buck_mcu_4layer/DESIGN.md) | 27 个铜区重建成功，严格 DRC 通过，实物叠装待验证 |
| [主控板对接](cases/case5_bal_car_ctrl_p4e/) | P4E 孔位、针序、GPIO 与铜层图 | CN1 与 U4 仍有 1 项间距报错，工程未公开 |

## 深入使用

- **设计规范**　[PCB Skill](SKILL.md) · [原理图 Skill](skills/lceda-sch-rules/SKILL.md) · [场景规则](references/) · [可机检判据](rules/lceda-rules.yaml)
- **复现与验证**　[异常恢复样例](cases/case3_conflict_recovery/) · [自动测试](https://github.com/staystrongluo-eng/lceda-layout-skill/actions/workflows/ci.yml) · [验收记录](ACCEPTANCE.md) · [模型实测](benchmarks/model_matrix.md)
- **项目资料**　[版本发布](https://github.com/staystrongluo-eng/lceda-layout-skill/releases) · [实机演示与项目收录](docs/showcase.md) · [完整绘板规范](rules/LCEDA-RULES.md)
