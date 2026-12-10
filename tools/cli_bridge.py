"""嘉立创EDA专业版 CLI 封装骨架。

环境依据：
- 已验证 CLI：lceda-pro 4.1.128（参考路径 D:\app\lceda-pro\lceda-pro.exe）。
- 可用命令：doctor / open / stop / session / mode / invoke / functions /
  doc api / format validate / --mcp。
- 陷阱 1：PowerShell 捕获不到 stdout，调用时须拼接 ``| Out-String``。
- 陷阱 2：``open --path`` 仅支持 .eprj / .eprj2 / .eprj3 / .elib（不含 .epro2）。
"""

from pathlib import Path
from typing import Any, Dict, List


def check_cli_health(cli_path: Path) -> Dict[str, Any]:
    """调用 ``lceda-pro doctor`` 检查本机 CLI 版本、运行模式与可用性。

    Args:
        cli_path: lceda-pro 可执行文件路径。

    Returns:
        包含版本与健康检查结果的字典。
    """
    # TODO: 待作者实现 doctor 调用与 PowerShell Out-String 输出捕获
    raise NotImplementedError("cli_bridge.check_cli_health 尚未实现")


def open_project(cli_path: Path, project_path: Path) -> str:
    """打开 .eprj3 等受支持格式的工程并返回会话标识。

    Args:
        cli_path: lceda-pro 可执行文件路径。
        project_path: 工程文件路径（不支持 .epro2）。

    Returns:
        活动会话 ID。
    """
    # TODO: 待作者实现后缀校验与后台会话打开逻辑
    raise NotImplementedError("cli_bridge.open_project 尚未实现")


def invoke_api(cli_path: Path, session_id: str, function_name: str, args: List[Any]) -> Dict[str, Any]:
    """通过 ``lceda-pro invoke`` 执行指定 EDA API。

    Args:
        cli_path: lceda-pro 可执行文件路径。
        session_id: 活动会话 ID。
        function_name: 目标 API 名称。
        args: 传递给 API 的参数列表。

    Returns:
        API 执行结果字典。
    """
    # TODO: 待作者实现 CLI invoke 调用与错误码解析
    raise NotImplementedError("cli_bridge.invoke_api 尚未实现")


def run_drc_and_repour(cli_path: Path, project_path: Path) -> Dict[str, Any]:
    """执行铺铜重建、保存、独立会话重开并返回原生 DRC 与飞线核验结果。

    Args:
        cli_path: lceda-pro 可执行文件路径。
        project_path: 目标 .eprj3 工程路径。

    Returns:
        原生 DRC 违规列表与未连飞线统计。
    """
    # TODO: 待作者实现重铺铜、重开验证与 DRC 提取
    raise NotImplementedError("cli_bridge.run_drc_and_repour 尚未实现")
