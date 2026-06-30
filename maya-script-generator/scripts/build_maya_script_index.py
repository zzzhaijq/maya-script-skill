#!/usr/bin/env python3
"""Build a per-file index for a Maya Python/MEL script collection."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


SCRIPT_EXTS = {".py", ".mel"}
CATEGORY_NAMES = {
    "\u52a8\u753b": "animation",
    "\u5efa\u6a21": "modeling",
    "\u7ed1\u5b9a": "rigging",
    "\u6e32\u67d3": "rendering",
    "\u7279\u6548": "fx",
    "\u6742\u9879": "pipeline_misc",
    "\u8d44\u4ea7": "asset",
    "\u6a21\u578b": "model",
}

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
DEF_RE = re.compile(r"^[ \t]*def[ \t]+([A-Za-z_][A-Za-z0-9_]*)[ \t]*\(", re.M)
PROC_RE = re.compile(r"\bglobal[ \t]+proc[ \t]+(?:[A-Za-z0-9_\[\]]+[ \t]+)?([A-Za-z_][A-Za-z0-9_]*)[ \t]*\(", re.M)
WINDOW_TITLE_RE = re.compile(r"(?:window\s+[^;\n]*?-t(?:itle)?\s+|cmds\.window\([^)]*?title\s*=\s*)([\"'])(.*?)\1", re.S)
BUTTON_LABEL_RE = re.compile(r"(?:button\s+[^;\n]*?-l\s+|cmds\.button\([^)]*?label\s*=\s*)([\"'])(.*?)\1", re.S)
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


def read_text(path: Path, max_bytes: int) -> str:
    try:
        data = path.read_bytes()[:max_bytes]
    except OSError:
        return ""
    for encoding in ("utf-8", "gb18030", "utf-16", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            pass
    return data.decode("latin-1", errors="ignore")


def clean(value: str, limit: int = 80) -> str:
    value = re.sub(r"\s+", " ", value).strip()
    return value[:limit]


def category_for(path: Path) -> str:
    parts = set(path.parts)
    for folder_name, category in CATEGORY_NAMES.items():
        if folder_name in parts:
            return category
    return "uncategorized"


def analyze_file(path: Path, root: Path, max_bytes: int) -> dict:
    text = read_text(path, max_bytes)
    commands = Counter(COMMAND_RE.findall(text))
    return {
        "path": str(path.relative_to(root)),
        "category": category_for(path),
        "extension": path.suffix.lower(),
        "size": path.stat().st_size,
        "commands": [name for name, _count in commands.most_common(20)],
        "risk_patterns": [pattern for pattern in RISK_PATTERNS if pattern in text],
        "functions": DEF_RE.findall(text)[:12],
        "mel_procs": PROC_RE.findall(text)[:12],
        "window_titles": [clean(match.group(2)) for match in WINDOW_TITLE_RE.finditer(text)][:8],
        "button_labels": [clean(match.group(2)) for match in BUTTON_LABEL_RE.finditer(text)][:16],
    }


def iter_scripts(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in SCRIPT_EXTS)


def to_markdown(records: list[dict], root: Path) -> str:
    by_category = Counter(record["category"] for record in records)
    by_ext = Counter(record["extension"] for record in records)
    risk_count = sum(1 for record in records if record["risk_patterns"])
    lines = [
        "# Maya Script Per-File Index",
        "",
        "Root: `{0}`".format(root),
        "Scripts: {0}".format(len(records)),
        "Risk-marked scripts: {0}".format(risk_count),
        "",
        "## Extensions",
    ]
    for key, count in sorted(by_ext.items()):
        lines.append("- `{0}`: {1}".format(key, count))

    lines.extend(["", "## Categories"])
    for key, count in by_category.most_common():
        lines.append("- `{0}`: {1}".format(key, count))

    lines.extend(["", "## Records"])
    for record in records:
        lines.append("- `{0}` [{1}, {2} bytes]".format(record["path"], record["category"], record["size"]))
        if record["commands"]:
            lines.append("  - commands: {0}".format(", ".join("`{0}`".format(x) for x in record["commands"][:10])))
        entries = record["functions"] or record["mel_procs"]
        if entries:
            lines.append("  - entries: {0}".format(", ".join("`{0}`".format(x) for x in entries[:8])))
        if record["window_titles"]:
            lines.append("  - titles: {0}".format("; ".join("`{0}`".format(x) for x in record["window_titles"][:4])))
        if record["button_labels"]:
            lines.append("  - buttons: {0}".format("; ".join("`{0}`".format(x) for x in record["button_labels"][:6])))
        if record["risk_patterns"]:
            lines.append("  - risks: {0}".format(", ".join("`{0}`".format(x) for x in record["risk_patterns"])))
    return "\n".join(lines) + "\n"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Maya resource/tools root to scan")
    parser.add_argument("--format", choices=("jsonl", "markdown"), default="jsonl")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--max-bytes", type=int, default=250_000)
    args = parser.parse_args()

    root = args.root.resolve()
    if not root.is_dir():
        raise SystemExit("Root is not a directory: {0}".format(root))

    records = [analyze_file(path, root, args.max_bytes) for path in iter_scripts(root)]
    if args.format == "jsonl":
        output = "".join(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n" for record in records)
    else:
        output = to_markdown(records, root)

    if args.output:
        args.output.write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
