#!/usr/bin/env python3
"""Extract representative Maya tool patterns from a script collection."""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


CATEGORIES = ("动画", "建模", "绑定", "渲染", "特效", "杂项", "资产", "模型")
SCRIPT_EXTS = {".py", ".mel"}
RISK_PATTERNS = (
    "cmds.file",
    "file -",
    "delete",
    "sysFile",
    "os.remove",
    "shutil.rmtree",
    "eval",
    "scriptJob",
    "scriptNode",
    "loadPlugin",
    "unloadPlugin",
)


COMMAND_RE = re.compile(
    r"\b(?:cmds\.)?("
    r"setAttr|getAttr|addAttr|connectAttr|disconnectAttr|"
    r"ls|select|listRelatives|listConnections|objExists|nodeType|"
    r"xform|parent|group|duplicate|delete|rename|"
    r"joint|ikHandle|skinCluster|copySkinWeights|blendShape|"
    r"parentConstraint|pointConstraint|orientConstraint|scaleConstraint|"
    r"polyEvaluate|polyInfo|polySelectConstraint|polyListComponentConversion|polyEditUV|"
    r"window|columnLayout|formLayout|rowLayout|button|textField|intSliderGrp|floatSliderGrp|checkBox|"
    r"keyframe|setKeyframe|bakeResults|currentTime|playblast|expression|scriptJob|"
    r"shadingNode|sets|file|workspace|pluginInfo|loadPlugin"
    r")\b"
)
DEF_RE = re.compile(r"^\s*def\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", re.M)
PROC_RE = re.compile(r"\bglobal\s+proc\s+(?:[A-Za-z0-9_\[\]]+\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*\(", re.M)
WINDOW_TITLE_RE = re.compile(r"(?:window\s+[^;\n]*?-t(?:itle)?\s+|cmds\.window\([^)]*?title\s*=\s*)([\"'])(.*?)\1", re.S)
BUTTON_LABEL_RE = re.compile(r"(?:button\s+[^;\n]*?-l\s+|cmds\.button\([^)]*?label\s*=\s*)([\"'])(.*?)\1", re.S)


def read_text(path: Path, max_bytes: int) -> str:
    data = path.read_bytes()[:max_bytes]
    for encoding in ("utf-8", "gb18030", "utf-16", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            pass
    return data.decode("latin-1", errors="ignore")


def category_for(path: Path) -> str:
    parts = set(path.parts)
    for category in CATEGORIES:
        if category in parts:
            return category
    return "uncategorized"


def clean_label(label: str) -> str:
    label = re.sub(r"\s+", " ", label).strip()
    return label[:80]


def analyze_file(path: Path, root: Path, max_bytes: int) -> dict:
    text = read_text(path, max_bytes)
    commands = Counter(COMMAND_RE.findall(text))
    risks = [pattern for pattern in RISK_PATTERNS if pattern in text]
    defs = DEF_RE.findall(text)[:12]
    procs = PROC_RE.findall(text)[:12]
    titles = [clean_label(m.group(2)) for m in WINDOW_TITLE_RE.finditer(text)]
    buttons = [clean_label(m.group(2)) for m in BUTTON_LABEL_RE.finditer(text)]
    return {
        "path": str(path.relative_to(root)),
        "name": path.name,
        "size": path.stat().st_size,
        "category": category_for(path),
        "commands": commands,
        "risks": risks,
        "defs": defs,
        "procs": procs,
        "titles": titles[:8],
        "buttons": buttons[:12],
    }


def representative_files(root: Path, per_category: int, max_bytes: int) -> dict:
    files = [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in SCRIPT_EXTS]
    grouped = defaultdict(list)
    for path in files:
        grouped[category_for(path)].append(path)

    result = {}
    for category, paths in grouped.items():
        if category == "uncategorized":
            continue
        selected = sorted(paths, key=lambda p: p.stat().st_size, reverse=True)[:per_category]
        result[category] = [analyze_file(path, root, max_bytes) for path in selected]
    return result


def markdown_report(grouped: dict) -> str:
    lines = ["# Maya Recipe Extraction", ""]
    for category in sorted(grouped.keys()):
        files = grouped[category]
        command_totals = Counter()
        risk_totals = Counter()
        for item in files:
            command_totals.update(item["commands"])
            risk_totals.update(item["risks"])

        lines.extend([f"## {category}", ""])
        lines.append("Top commands:")
        for command, count in command_totals.most_common(18):
            lines.append(f"- `{command}`: {count}")
        if risk_totals:
            lines.append("")
            lines.append("Risk patterns:")
            for pattern, count in risk_totals.most_common():
                lines.append(f"- `{pattern}`: {count}")

        lines.append("")
        lines.append("Representative files:")
        for item in files:
            lines.append(f"- `{item['path']}` ({item['size']} bytes)")
            if item["titles"]:
                lines.append("  - UI titles: " + "; ".join(f"`{x}`" for x in item["titles"][:3]))
            entries = item["defs"] or item["procs"]
            if entries:
                lines.append("  - Entry symbols: " + ", ".join(f"`{x}`" for x in entries[:6]))
            if item["buttons"]:
                lines.append("  - Button labels: " + "; ".join(f"`{x}`" for x in item["buttons"][:6]))
            if item["risks"]:
                lines.append("  - Risks: " + ", ".join(f"`{x}`" for x in item["risks"]))
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--per-category", type=int, default=8)
    parser.add_argument("--max-bytes", type=int, default=250_000)
    args = parser.parse_args()

    root = args.root.resolve()
    if not root.is_dir():
        raise SystemExit("Root is not a directory: {0}".format(root))

    print(markdown_report(representative_files(root, args.per_category, args.max_bytes)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
