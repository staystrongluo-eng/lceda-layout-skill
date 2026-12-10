"""嘉立创EDA专业版 CLI 封装实现。

环境依据：
- 已验证 CLI：lceda-pro 4.1.128（参考路径 D:\app\lceda-pro\lceda-pro.exe）。
- 可用命令：doctor / open / stop / session / mode / invoke / functions /
  doc api / format validate / --mcp。
- 陷阱 1：PowerShell 捕获不到 stdout，调用时须通过 ``| Out-String`` 转发。
- 陷阱 2：``open --path`` 仅支持 .eprj / .eprj2 / .eprj3 / .elib（不含 .epro2）。
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any, Dict, List

SUPPORTED_OPEN_EXTS = {".eprj", ".eprj2", ".eprj3", ".elib"}


def _run_lceda_cmd(cli_path: Path, cli_args: List[str], timeout_sec: int = 60) -> Dict[str, Any]:
    """跨平台调用 lceda-pro CLI；Windows 下自动通过 PowerShell + Out-String 捕获标准输出。"""
    cli_str = str(cli_path)
    if os.name == "nt":
        quoted_args = " ".join(f'"{a}"' if " " in a else a for a in cli_args)
        ps_cmd = f'& "{cli_str}" {quoted_args} | Out-String'
        cmd = ["powershell", "-NoProfile", "-Command", ps_cmd]
    else:
        cmd = [cli_str, *cli_args]

    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_sec)
    stdout = proc.stdout.strip()
    parsed: Any = None
    if stdout:
        try:
            parsed = json.loads(stdout)
        except json.JSONDecodeError:
            parsed = None
    return {
        "returncode": proc.returncode,
        "stdout": stdout,
        "stderr": proc.stderr.strip(),
        "json": parsed,
    }


def check_cli_health(cli_path: Path) -> Dict[str, Any]:
    """调用 ``lceda-pro doctor`` 检查本机 CLI 版本、运行模式与可用性。"""
    return _run_lceda_cmd(Path(cli_path), ["doctor"])


def open_project(cli_path: Path, project_path: Path) -> Dict[str, Any]:
    """打开 .eprj3 等受支持格式的工程；显式拦截不受支持的 .epro2 扩展名。"""
    p = Path(project_path)
    ext = p.suffix.lower()
    if ext not in SUPPORTED_OPEN_EXTS:
        raise ValueError(
            f"lceda-pro open --path 不支持 {ext}（仅支持 {sorted(SUPPORTED_OPEN_EXTS)}）。"
            f"请先在立创EDA专业版导出 .eprj3 工程。"
        )
    return _run_lceda_cmd(Path(cli_path), ["open", "--path", str(p)])


def invoke_api(cli_path: Path, session_id: str, function_name: str, args: List[Any]) -> Dict[str, Any]:
    """通过 ``lceda-pro invoke`` 执行指定 EDA API。"""
    cli_args = ["invoke", "--session", session_id, "--function", function_name]
    if args:
        cli_args.extend(["--args", json.dumps(args, ensure_ascii=False)])
    return _run_lceda_cmd(Path(cli_path), cli_args)


def stop_session(cli_path: Path, session_id: str) -> Dict[str, Any]:
    """关闭指定后台 CLI 会话。"""
    return _run_lceda_cmd(Path(cli_path), ["stop", "--session", session_id])


def run_drc_and_repour(
    cli_path: Path,
    project_path: Path,
    repour_fn: str = "pcb_copper_rebuild",
    drc_fn: str = "pcb_drc_check",
) -> Dict[str, Any]:
    """打开 .eprj3、调用重铺铜与 DRC 核验 API 并关闭会话（API 名称可按本机 functions 输出覆盖）。"""
    opened = open_project(cli_path, project_path)
    if opened["returncode"] != 0:
        return {"ok": False, "stage": "open", "detail": opened}
    session_id = ""
    if isinstance(opened.get("json"), dict):
        session_id = str(opened["json"].get("session", ""))
    repour_res = invoke_api(cli_path, session_id, repour_fn, []) if session_id else {"skipped": True}
    drc_res = invoke_api(cli_path, session_id, drc_fn, []) if session_id else {"skipped": True}
    if session_id:
        stop_session(cli_path, session_id)
    return {
        "ok": True,
        "session_id": session_id,
        "repour": repour_res,
        "drc": drc_res,
    }
