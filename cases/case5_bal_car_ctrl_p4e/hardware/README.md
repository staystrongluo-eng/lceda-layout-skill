# P4E 接线与固件引脚

[回到主控板](../README.md) · [顶视定位图](../images/mechanical.svg) · [端子坐标 CSV](connectors.csv) · [GPIO CSV](gpio.csv) · [器件位号 CSV](components.csv)

## 插座针序

以下按主控板封装针号排列，TX、RX 方向均以 **P4E 主控**为准。图中以 CN1 在上、USB 在下为正向。J4、J5 的 1 脚在右，J1、J2 的 1 脚在左。外壳固定脚省略。线束插头的观察方向会影响左右顺序，请按针号核对。

| 位号与用途 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| CN1 · XT30PW-M 输入 | GND | VBAT_IN | — | — | — |
| J1 · CAN，1.25 mm | NC | GND | CANH | CANL | — |
| J2 · FOC 调试串口，1.25 mm | NC | FOC_RX | FOC_TX | GND | — |
| J3 · 底面磁吸座，2.54 mm | POGO_5V_SW | GND | HEAD_RX | HEAD_TX | — |
| J4 · 前防跌落，1.25 mm | 3V3 | GND | SDA | SCL | 前 XSHUT |
| J5 · 后防跌落，1.25 mm | 3V3 | GND | SDA | SCL | 后 XSHUT |

NC 表示该脚在 P4E 上未接网络。J3 从顶视图左到右为 1、2、3、4，翻到底面请按方焊盘重新确认。先核对对接端的极性和收发方向，再接入语音头。J3 供电与 USB 供电路径见下图。

## 与 FOC_LL Board2 的线束

下表按 [Case 4 公开副本](../../case4_foc_board2/) 的 PCB2 焊盘网络核对。两板的接口编号错开一位。**P4E 的 J3 是磁吸座**，不能按位号接到 Board2 的 J3。

| 信号 | P4E 主控端 | FOC_LL Board2 端 |
|---|---|---|
| CAN 参考地 | J1.2 | J2.2 |
| CANH | J1.3 | J2.3 |
| CANL | J1.4 | J2.4 |
| 主控接收 ← 驱动发送 | J2.2 · RX | J3.2 · TX |
| 主控发送 → 驱动接收 | J2.3 · TX | J3.3 · RX |
| 串口参考地 | J2.4 | J3.4 |

两组均按 **2、3、4 脚同号连接**，串口的 TX、RX 已在两板定义里相对。Board2 的 J2.1 经 F1 接 5 V，J3.1 经 F2 接 3.3 V。P4E 两个对应脚均为 NC，建议线束省去 1 脚，两板分别核对供电。这里没有用连接器给另一板供电的设计。其他版本需另核针序。

- **CAN** 由 U7 **TCAN3414DR** 收发。5 脚 SHDN 和 8 脚 STB 均接地。TCAN3413 的 5 脚是 VIO 电源，不能按这块板的接法直接替换。详见 [TI TCAN341x 手册表 4-1](https://www.ti.com/lit/ds/symlink/tcan3414.pdf#page=3)。SW4 控制 R22 的 120 Ω 跨线终端，按实际总线端点配置。首次联调前核实两端终端和通信速率。
- **FOC 串口** 的两根信号线分别串 330 Ω。**磁吸串口** 的两根线各串 1 kΩ，D9、D10 接在连接器侧。信号按 3.3 V 逻辑设计，不要把 J3 的 5 V 电源脚当成信号电平。
- **前后防跌落** 共用 I²C，板上 R27、R28 各 4.7 kΩ 上拉至 3V3。两路 XSHUT 分开控制。若两个传感器的上电地址相同，先确认传感器支持改址，再编写逐路使能和地址分配流程。

## 电源路径

```mermaid
flowchart LR
    BAT["CN1 · 12 V 标称"] --> Q["Q1 · AO4407A"] --> BUS["BUS_IN"]
    BUS --> BUCK["U1 · AP64501 + L1"] --> V5["5V_BUCK"]
    V5 --> D5["D5 · SS34"] --> SYS["5V_SYS"]
    USB["USB1 · VBUS"] --> D3["D3 · SS34"] --> SYS
    SYS --> U2["U2 · SY8089 + L2"] --> V3["3V3"]
    V3 --> FB["FB1 · A3V3"] --> IMU["U5 · IMU"]
    V3 --> ESP["U4 · ESP32-S3"]
    V5 --> U3["U3 · SY6280"] --> J3["J3.1 · POGO_5V_SW"]
    ESP -. GPIO21 .-> U3
    BUS --> DIV["R11 / R12 分压"] --> ADC["GPIO1 · BAT_ADC"]
```

**只插 USB 时，主控有供电路径，J3 没有来自 USB 的 5 V 供电路径。** U3 的输入取自 D5 之前的 `5V_BUCK`，受 `HEAD_PWR_EN` 控制，R10 下拉。排查磁吸座无电时，依次测 U3 输入、使能和输出。D3、D5 存在正向压降，`5V_SYS` 需带载测量。

原理图按 12 V 标称输入设计，U1 的 5 V / 5 A、U2 的 3.3 V / 2 A 是各自电源级的设计目标。整板连续电流、磁吸座可用电流和输入电压范围均待验证。R11 为 100 kΩ、R12 为 20 kΩ，理想情况下 `BUS_IN ≈ 6 × BAT_ADC`。测量点在 Q1 后，固件需校准 ADC 和分压误差。

## ESP32-S3 分配

U4 选用 ESP32-S3-WROOM-1-N16R8。表中两列依次列出**模组焊盘号**与**固件 GPIO 号**，各行按信号顺序对应。依据 PCB 焊盘网络和[乐鑫模组手册表 3-1](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf#page=11)核对。

| 功能与顺序 | U4 焊盘 | GPIO |
|---|---|---|
| CAN TX / RX | 4、5 | 4、5 |
| FOC TX / RX | 6、7 | 6、7 |
| 防跌落 SDA / SCL | 8、9 | 15、16 |
| 前 / 后 XSHUT | 10、11 | 17、18 |
| 语音头 TX / RX / 供电使能 | 12、17、23 | 8、9、21 |
| USB D− / D+ | 13、14 | 19、20 |
| IMU CS / MOSI / SCLK / MISO / INT1 | 18、19、20、21、22 | 10、11、12、13、14 |
| BOOT / 用户键 / 状态 LED | 27、32、31 | 0、39、38 |
| BUS_IN 分压采样 | 39 | 1 |
| UART0 RX / TX，仅模组网络 | 36、37 | 44、43 |

- USB1 直连原生 USB 数据通道，经过 U6 和 R16、R17 两个 22 Ω 串阻。J2 对应独立的 FOC 串口。
- U5 为 LSM6DSOTR，使用 SPI 和 INT1。装车后先核对坐标轴、姿态正负方向及中断，再联调控制环。
- SW1 拉低 U4 的 EN 复位，SW2 为 BOOT，SW3 为用户键。LED1 指示 3V3，LED2 由 GPIO38 驱动。
- [器件表](components.csv) 按原工程位号、名称或标称值、装配面列出 96 项，仅供设计核对。采购前还需确认完整料号、封装、耐压、容差及装配选项。
