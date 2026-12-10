"""原生工程包（.epro2 / .epru / .eprj3）解析器骨架。

格式依据：
- .epro2 为 zip 包，内含逐行 JSON 数据库（*.epru）、project2.json 与 3D 预览 webp。
- .epru 每行格式为 ``HEADER||BODY|\n``，由 ``HEADER.type`` 标识记录类型
  （DOCHEAD / LAYER / COMPONENT / LINE / VIA / PAD / PAD_NET / NET /
  POURED / POUR / FILL / TEARDROP / POLY / REGION / RULE / LAYER_PHYS 等）。
- 工程内部坐标与线宽单位均为 mil（1 mil = 0.0254 mm）。
- 陷阱：RULE 记录键写着 ``"unit":"mm"``，但数值实际为 mil，解析时须按 mil 换算。
"""

from pathlib import Path
from typing import Any, Dict


def parse_epru(input_path: Path) -> Dict[str, Any]:
    """解析 .epro2 / .epru / .eprj3 工程文件为标准化板级图模型（board.json）。

    Args:
        input_path: 工程文件路径。

    Returns:
        包含 layers、components、nets、lines、vias、pads、pours、rules 等字段的字典，
        所有几何坐标与规则阈值统一换算为 mm。
    """
    # TODO: 待作者实现逐行 HEADER||BODY| 解析、mil->mm 单位换算与 RULE 单位陷阱修正
    raise NotImplementedError("epru_reader.parse_epru 尚未实现")


def export_board_json(board: Dict[str, Any], output_path: Path) -> None:
    """将板级图模型序列化写入 board.json。

    Args:
        board: parse_epru 返回的板级图模型字典。
        output_path: 输出 JSON 文件路径。
    """
    # TODO: 待作者实现 JSON 导出与 schema 校验
    raise NotImplementedError("epru_reader.export_board_json 尚未实现")
