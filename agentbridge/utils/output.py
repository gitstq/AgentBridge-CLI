"""
Output Utility - Text formatting and output helpers
输出工具 - 文本格式化与输出辅助
"""

import json
from typing import Any, Dict, List, Optional


def format_table(
    data: List[Dict[str, str]],
    columns: Optional[List[str]] = None,
    max_col_width: int = 50,
) -> str:
    """Format a list of dicts as a text table."""
    if not data:
        return "(no data)"

    if columns is None:
        columns = list(data[0].keys())

    # Calculate column widths
    widths = {col: len(col) for col in columns}
    for row in data:
        for col in columns:
            val = str(row.get(col, ""))
            widths[col] = max(widths[col], min(len(val), max_col_width))

    # Build header
    header = " | ".join(col.ljust(widths[col]) for col in columns)
    separator = "-+-".join("-" * widths[col] for col in columns)

    # Build rows
    rows = []
    for row in data:
        cells = []
        for col in columns:
            val = str(row.get(col, ""))
            if len(val) > max_col_width:
                val = val[: max_col_width - 3] + "..."
            cells.append(val.ljust(widths[col]))
        rows.append(" | ".join(cells))

    return f"{header}\n{separator}\n" + "\n".join(rows)


def format_json(data: Any, indent: int = 2) -> str:
    """Format data as pretty-printed JSON."""
    return json.dumps(data, indent=indent, ensure_ascii=False, default=str)


def format_markdown_items(items: List[Dict[str, Any]], max_desc: int = 200) -> str:
    """Format a list of items as markdown."""
    lines = []
    for i, item in enumerate(items, 1):
        title = item.get("title", "Untitled")
        url = item.get("url", "")
        desc = item.get("description", "")

        line = f"{i}. **{title}**"
        if url:
            line += f" - {url}"
        lines.append(line)

        if desc:
            desc_text = desc[:max_desc]
            if len(desc) > max_desc:
                desc_text += "..."
            lines.append(f"   > {desc_text}")

    return "\n".join(lines)


def truncate_text(text: str, max_length: int = 500, suffix: str = "...") -> str:
    """Truncate text to max length with suffix."""
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def count_tokens_approx(text: str) -> int:
    """Approximate token count (rough: 1 token ~ 4 chars for English, ~2 chars for CJK)."""
    cjk_count = sum(1 for c in text if "\u4e00" <= c <= "\u9fff")
    other_count = len(text) - cjk_count
    return int(cjk_count / 1.5 + other_count / 4)


def format_bytes(size_bytes: int) -> str:
    """Format bytes as human-readable string."""
    for unit in ["B", "KB", "MB", "GB"]:
        if abs(size_bytes) < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"
