"""嘉立创EDA专业版 CLI（lceda-pro 4.1.128+）官方接口封装。

官方依据（https://prodocs.lceda.cn/cn/api/guide/cli.html & cli-for-ai.md）：
- 会话生命周期：``open --path <file> --headless true`` 返回 ``value.sessionId``；
  操作完毕后使用 ``session close --session <id> --destroy`` 清理（不关闭用户可见窗口）。
- 代码执行：``invoke --session <id> --code "<async JS>"`` 或 ``--code-file <path>``
  （避免 Windows 32 KB 命令行长度限制），参数通过 ``--args <json>`` 传入 ``__CLI__.args``。
- 离线查文档：``doc api --search <keyword>`` / ``doc api --class-name <ClassName>``。
- 铺铜重建：``await eda.pcb_PrimitivePour.rebuildAllCopperRegions()``。
- PCB DRC：``await eda.pcb_Drc.check(true, false, false)`` 与 ``await eda.pcb_Drc.checkDetailed()``。
- Windows PowerShell 陷阱：必须通过 ``| Out-String`` 捕获 stdout；
  ``open --path`` 仅支持 ``.eprj / .eprj2 / .eprj3 / .elib``（不含 ``.epro2``）。
"""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

SUPPORTED_OPEN_EXTS = {".eprj", ".eprj2", ".eprj3", ".elib"}

JS_REPOUR_AND_DRC = """
const repourOk = await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
const passed = await eda.pcb_Drc.check(true, false, false);
const detail = passed ? null : await eda.pcb_Drc.checkDetailed();
return { repourOk, passed, detail };
""".strip()


def _run_lceda_cmd(cli_path: Path, cli_args: List[str], timeout_sec: int = 90) -> Dict[str, Any]:
    """跨平台调用 lceda-pro CLI；Windows 下自动通过 PowerShell + Out-String 捕获标准输出。"""
    cli_str = str(cli_path)
    if os.name == "nt":
        quoted_args = " ".join(f'"{a}"' if (" " in a or "{" in a or ";" in a) else a for a in cli_args)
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
    ok_flag = bool(isinstance(parsed, dict) and parsed.get("ok") is True)
    return {
        "returncode": proc.returncode,
        "ok": ok_flag,
        "stdout": stdout,
        "stderr": proc.stderr.strip(),
        "json": parsed,
    }


def check_cli_health(cli_path: Path) -> Dict[str, Any]:
    """调用 ``lceda-pro doctor`` 检查本机 CLI 桥接连接、版本与结果通道。"""
    return _run_lceda_cmd(Path(cli_path), ["doctor"])


def list_sessions(cli_path: Path) -> Dict[str, Any]:
    """调用 ``lceda-pro session list`` 列出当前存活会话。"""
    return _run_lceda_cmd(Path(cli_path), ["session", "list"])


def search_doc_api(cli_path: Path, keyword: str) -> Dict[str, Any]:
    """离线查询官方 API（``lceda-pro doc api --search <keyword>``），无需启动编辑器。"""
    return _run_lceda_cmd(Path(cli_path), ["doc", "api", "--search", keyword])


def open_project(cli_path: Path, project_path: Path, headless: bool = True) -> Dict[str, Any]:
    """打开 .eprj3 等受支持格式的工程；显式拦截不受支持的 .epro2 扩展名。"""
    p = Path(project_path)
    ext = p.suffix.lower()
    if ext not in SUPPORTED_OPEN_EXTS:
        raise ValueError(
            f"lceda-pro open --path 不支持 {ext}（仅支持 {sorted(SUPPORTED_OPEN_EXTS)}）。"
            f"请先切换半离线/全离线模式导入本地工程，使用其 .eprj3 入口文件。"
        )
    args = ["open", "--path", p.as_posix()]
    if headless:
        args.extend(["--headless", "true"])
    return _run_lceda_cmd(Path(cli_path), args)


def invoke_js(
    cli_path: Path,
    session_id: str,
    js_code: str,
    args_obj: Optional[Dict[str, Any]] = None,
    timeout_ms: int = 60000,
) -> Dict[str, Any]:
    """通过 ``lceda-pro invoke --session <id> --code-file <tmp.js>`` 执行异步 JS。

    使用临时脚本文件传入，避免 Windows 32 KB 命令行长度限制与引号转义问题。
    """
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
        tf.write(js_code)
        code_file = Path(tf.name)
    try:
        cli_args = [
            "invoke",
            "--session", session_id,
            "--code-file", code_file.as_posix(),
            "--timeout", str(timeout_ms),
        ]
        if args_obj is not None:
            cli_args.extend(["--args", json.dumps(args_obj, ensure_ascii=False)])
        return _run_lceda_cmd(Path(cli_path), cli_args, timeout_sec=max(90, timeout_ms // 1000 + 15))
    finally:
        if code_file.exists():
            code_file.unlink()


def close_session(cli_path: Path, session_id: str, destroy: bool = True) -> Dict[str, Any]:
    """关闭由 CLI 启动的会话；headless/批量任务默认附加 ``--destroy`` 防止进程泄漏。"""
    args = ["session", "close", "--session", session_id]
    if destroy:
        args.append("--destroy")
    return _run_lceda_cmd(Path(cli_path), args)


def run_drc_and_repour(cli_path: Path, project_path: Path, headless: bool = True) -> Dict[str, Any]:
    """官方标准闭环：打开 .eprj3 -> 重建全部覆铜 -> 执行严格 PCB DRC 与详情提取 -> 清理会话。"""
    opened = open_project(cli_path, project_path, headless=headless)
    if not opened["ok"]:
        return {"ok": False, "stage": "open", "detail": opened}

    session_id = str((opened.get("json") or {}).get("value", {}).get("sessionId", ""))
    if not session_id:
        return {"ok": False, "stage": "open", "detail": "未返回有效的 value.sessionId"}

    try:
        result = invoke_js(cli_path, session_id, JS_REPOUR_AND_DRC)
        return {"ok": result["ok"], "session_id": session_id, "result": result}
    finally:
        close_session(cli_path, session_id, destroy=headless)
