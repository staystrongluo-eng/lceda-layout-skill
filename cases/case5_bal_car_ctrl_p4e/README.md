# Case 5 · 平衡车主控板 P4E

**BAL_CAR_CTRL · 62 × 42 mm · 4 层 · 96 个器件 · 2026-12-26**

ESP32-S3 通过 SPI 读取六轴 IMU，通过 CAN 与独立的 FOC 驱动板通信。主控板还为前后防跌落传感器和磁吸语音头提供接口。仓库另有 [AI HEAD R7 扩展板](../case2_buck_mcu_4layer/) 和 [FOC_LL 驱动板 Board2](../case4_foc_board2/)，三块板的接口编号各自独立。P4E 的 J3.1 至 J3.4 依次对应 R7 底面 J1.4 至 J1.1，详见[孔位与磁吸对照](../case2_buck_mcu_4layer/DESIGN.md)。

> **工程复核版，暂未放行打样。** 30 个铺铜区重建成功。[原生严格 DRC](expected/drc.json) 仍有 1 项 CN1 与 U4 的器件间距报错。整机射频、载流和温升待实测。

[安装尺寸](images/mechanical.svg) · [接线与 GPIO](hardware/README.md) · [96 个位号](hardware/components.csv) · [绘板要求与验收](REVIEW.md) · [文件校验值](SHA256SUMS)

## 嘉立创 EDA 专业版视图

| 2D 正面 · ESP32-S3、IMU 与两路降压 | 2D 背面 · CAN、磁吸供电及保护器件 |
|:---:|:---:|
| [![P4E 正面正交视图，左侧为 ESP32-S3](images/p4e-ortho-top-1d32c636.png)](images/p4e-ortho-top-1d32c636.png) | [![P4E 背面正交视图，中央为 J3 的四个焊孔](images/p4e-ortho-bottom-8dfcf022.png)](images/p4e-ortho-bottom-8dfcf022.png) |

正反面图截自嘉立创 EDA 专业版 4.1.140 的 3D 预览，采用正交投影。背面按左右翻板方向显示，J3 的 1 脚在右侧。背面 J3 仅显示焊孔和丝印，磁吸座本体高度、配对行程与壳体干涉需另行核对。

[![P4E 的 PCB1 原生画布，顶层为当前层，可见板框、走线、铺铜和禁布区](images/pcb-view.png)](images/pcb-view.png)

PCB 画布采用顶视方向，左侧网格为天线禁布区。点击图片可放大。PCB 视图已隐藏标尺，可另查[带标尺的原始画布](images/pcb.png)。[四层铜图](images/layers.png) 可单独查看各层回流与电源分区。

## 安装与对接

[![P4E 板框和安装孔位，含 J3 顶视投影、1 脚和天线禁布区](images/mechanical.svg)](images/mechanical.svg)

尺寸以 mm 计。以板框左下角为原点，X 向右，Y 向上。图中下层 J3 按顶视方向投影，绿色方点标出接口 1 脚。器件外形作定位参考，开壳和加工请按实际物料与公差复核。

- **四角安装孔**为 Ø3.20 非金属化孔，孔心距相邻两边均为 3.50，横纵孔距 55.00 × 35.00，板角 R2。与 [Board2 的 54.80 × 34.80 孔距](../case4_foc_board2/expected/mounting-holes.json) 各差 0.20。叠装前核对立柱和公差，不能只按相同板框配孔。
- **底面 J3** 中心固定在 (31.00, 19.90)，触点间距 2.54。从顶面向下看，1 脚在左。翻到背面接线时按方焊盘认 1 脚。
- **左侧 U4** 天线端按封装外形名义内收约 0.085，板边和贴装公差可能使实物略微露边。装壳时要给天线留出空间。
- [机械数据](expected/mechanical.json) 列出四个安装孔、J3 孔中心和天线禁铜区域。[接口坐标表](hardware/connectors.csv) 给出全部 24 个外接端子针脚的板上坐标，USB 另见接线页。

## 这次改了什么

P4E 保留 P4D 的板框、器件位置、J3 对接位置和原理图。顶底层局部修整地铜边缘，在 C30 与模组下侧各补一个地孔，并调整 IMU_INT1 底面走线。两面窄地铜候选从 **52 处减至 12 处**，筛出的面积从 14.55 降至 2.45 mm²。候选包含有用的窄桥，不能按违规数处理。

[![P4D 与 P4E 局部铜形对比，分别是模组引脚、IMU 中断线和 C30 地端](images/copper-review.png)](images/copper-review.png)

[查看筛选方法、现场复核要求和工具输出](REVIEW.md) · [查看每处候选的坐标及面积](expected/copper-tips.csv)

本案例归档原生画布截图、工程图、接线资料与脱敏后的检查结果。未附可编辑工程和下单文件。
