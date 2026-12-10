"""器件官方 PDF 手册 Layout Guidelines 提取器。

职责：
- 定位官方 PDF 中的 Layout Guidelines / PCB Layout / 布局建议 章节。
- 抽取器件位置、走线形状、层与面三类原文与页码，映射到 §12.8 可测判据表。
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Dict, List

SECTION_KEYWORDS = (
    "layout guidelines",
    "pcb layout",
    "board layout",
    "layout example",
    "布局建议",
    "布线建议",
    "版图",
)

RULE_PATTERNS = [
    ("位置", re.compile(r"(as close as possible|close to|adjacent to|靠近|紧靠)", re.I),
     "器件焊盘中心到目标引脚 ≤2.0 mm；中间不夹过孔或其它器件（§12.8.3 换算）"),
    ("形状", re.compile(r"(short and wide|low resistance|minimize.*loop|switch node|短而宽|回路最小)", re.I),
     "线宽 ≥ 载流计算值×1.5 或整段铺铜；SW 铜面积 ≤100 mm²、路径 ≤8 mm（§3/§7）"),
    ("层", re.compile(r"(back side|bottom layer|separate layer|ground plane|底层|参考平面|内电层)", re.I),
     "指定层布线，换层两端过孔成对且补回流地孔 ≤1.0 mm，正下方参考面完整（§5/§10）"),
]


def _read_pdf_pages(pdf_path: Path) -> List[str]:
    """优先使用 pypdf 读取逐页文本；未安装时给出明确安装提示。"""
    try:
        from pypdf import PdfReader  # type: ignore
    except ImportError as exc:
        raise RuntimeError("请先安装 pypdf：pip install pypdf") from exc
    reader = PdfReader(str(pdf_path))
    return [(page.extract_text() or "") for page in reader.pages]


def extract_layout_guidelines(pdf_path: Path) -> List[Dict[str, Any]]:
    """从器件官方 PDF 数据手册中提取布局建议原文及页码。"""
    pages = _read_pdf_pages(Path(pdf_path))
    entries: List[Dict[str, Any]] = []
    for page_idx, text in enumerate(pages, start=1):
        lower = text.lower()
        if not any(kw in lower for kw in SECTION_KEYWORDS):
            continue
        for raw_line in text.splitlines():
            line = " ".join(raw_line.split())
            if len(line) < 12:
                continue
            for kind, pat, criterion in RULE_PATTERNS:
                if pat.search(line):
                    entries.append({
                        "page": page_idx,
                        "type": kind,
                        "verbatim": line[:240],
                        "mapped_criterion": criterion,
                    })
                    break
    return entries


def map_to_measurable_criteria(entries: List[Dict[str, Any]], doc_name: str = "") -> Dict[str, Any]:
    """将提取的定性布局原文映射为带来源标注的可测判据表；无布局章时显式标 blocked。"""
    if not entries:
        return {
            "document": doc_name,
            "status": "blocked",
            "reason": "厂商未提供布局建议（或未匹配到 Layout 章节），禁止自行补编",
            "entries": [],
        }
    return {
        "document": doc_name,
        "status": "extracted",
        "entry_count": len(entries),
        "entries": entries,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="从器件官方 PDF 手册提取 Layout Guidelines")
    parser.add_argument("--pdf", required=True, type=Path, help="官方 PDF 手册路径")
    parser.add_argument("--output", required=True, type=Path, help="输出提取 JSON 路径")
    args = parser.parse_args()

    entries = extract_layout_guidelines(args.pdf)
    result = map_to_measurable_criteria(entries, doc_name=args.pdf.name)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] 手册提取完成: doc={args.pdf.name} status={result['status']} entries={len(entries)}")


if __name__ == "__main__":
    main()
