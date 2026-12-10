"""交付物闸门：Gerber 与原生工程一致性校验骨架。

职责：
- 核对导出 Gerber 压缩包与原生工程 board.json 在板框尺寸、钻孔数量与规格、
  关键层对象等维度的一致性，防止导图遗漏或版本错配。
"""

from pathlib import Path
from typing import Any, Dict


def verify_gerber_consistency(board_json_path: Path, gerber_zip_path: Path) -> Dict[str, Any]:
    """校验 Gerber 压缩包与原生工程图模型是否一致。

    Args:
        board_json_path: P1/P4 阶段产出的 board.json 路径。
        gerber_zip_path: 导出的 Gerber 压缩包路径。

    Returns:
        包含一致性检查各项通过状态与差异详情的报告字典。
    """
    # TODO: 待作者实现板框、过孔孔径/数量及图层清单一致性比对
    raise NotImplementedError("gerber_gate.verify_gerber_consistency 尚未实现")
