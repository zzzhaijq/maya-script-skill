#!/usr/bin/env python3
"""Summarize a Maya script collection into categories and command hints."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


CATEGORIES = ("动画", "建模", "绑定", "渲染", "特效", "杂项", "资产", "模型")
SCRIPT_EXTS = {".py", ".mel"}
COMMAND_PATTERNS = (
    r"\bcmds\.([A-Za-z_][A-Za-z0-9_]*)",
    r"\b(poly[A-Z][A-Za-z0-9_]*)\b",
    r"\b(skinCluster|blendShape|joint|xform|setAttr|getAttr|addAttr|connectAttr)\b",
    r"\b(listRelatives|listConnections|scriptJob|expression|file|AbcExport)\b",
    r"\b(window|columnLayout|formLayout|button|textField|intSliderGrp)\b",
)
RISK_PATTERNS = (
    "delete",
    "deleteUI",
    "sysFile",
    "os.remove",
    "shutil.rmtree",
    "eval",
    "scriptJob",
    "scriptNode",
    "loadPlugin",
    "unloadPlugin",
    "cmds.file",
)


def detect_category(path: Path) -> str:
    parts = set(path.parts)
    for category in CATEGORIES:
        if category in parts:
            return category
    return "uncategorized"


def safe_read(path: Path, max_bytes: int) -> str:
    try:
        data = path.read_bytes()[:max_bytes]
    except OSError:
        return ""
    for encoding in ("utf-8", "gb18030", "utf-16", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("latin-1", errors="ignore")


def summarize(root: Path, sample_bytes: int) -> dict:
    scripts = [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in SCRIPT_EXTS]
    by_ext = Counter(p.suffix.lower() for p in scripts)
    by_category = Counter(detect_category(p) for p in scripts)
    commands = Counter()
    risks = defaultdict(list)
    examples = defaultdict(list)

    compiled = [re.compile(pattern) for pattern in COMMAND_PATTERNS]

    for path in scripts:
        category = detect_category(path)
        if len(examples[category]) < 20:
            examples[category].append(str(path.relative_to(root)))

        text = safe_read(path, sample_bytes)
        for regex in compiled:
            for match in regex.findall(text):
                if isinstance(match, tuple):
                    match = next((item for item in match if item), "")
                if match:
                    commands[match] += 1

        for pattern in RISK_PATTERNS:
            if pattern in text and len(risks[pattern]) < 20:
                risks[pattern].append(str(path.relative_to(root)))

    return {
        "root": str(root),
        "script_count": len(scripts),
        "by_extension": dict(sorted(by_ext.items())),
        "by_category": dict(by_category.most_common()),
        "top_commands": commands.most_common(50),
        "risk_hits": dict(sorted(risks.items())),
        "examples": dict(sorted(examples.items())),
    }


def to_markdown(summary: dict) -> str:
    lines = [
        f"# Maya Script Collection Summary",
        "",
        f"Root: `{summary['root']}`",
        f"Scripts: {summary['script_count']}",
        "",
        "## Extensions",
    ]
    for key, value in summary["by_extension"].items():
        lines.append(f"- `{key}`: {value}")

    lines.extend(["", "## Categories"])
    for key, value in summary["by_category"].items():
        lines.append(f"- {key}: {value}")

    lines.extend(["", "## Top Commands"])
    for command, count in summary["top_commands"]:
        lines.append(f"- `{command}`: {count}")

    lines.extend(["", "## Risk Pattern Samples"])
    for pattern, paths in summary["risk_hits"].items():
        lines.append(f"- `{pattern}`: {len(paths)} sample(s)")
        for path in paths[:5]:
            lines.append(f"  - `{path}`")

    lines.extend(["", "## Example Files By Category"])
    for category, paths in summary["examples"].items():
        lines.append(f"### {category}")
        for path in paths[:10]:
            lines.append(f"- `{path}`")

    return "\n".join(lines) + "\n"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Maya resource/tools root to scan")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--sample-bytes", type=int, default=200_000)
    args = parser.parse_args()

    root = args.root.resolve()
    if not root.exists():
        raise SystemExit(f"Root does not exist: {root}")
    if not root.is_dir():
        raise SystemExit(f"Root is not a directory: {root}")

    summary = summarize(root, args.sample_bytes)
    if args.format == "json":
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(to_markdown(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
