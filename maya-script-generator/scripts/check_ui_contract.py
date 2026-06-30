#!/usr/bin/env python3
"""Review a generated Maya UI script for button/layout contract issues."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


BUTTON_RE = re.compile(
    r"(?:cmds\.button\([^)]*?label\s*=\s*|button\s+[^;\n]*?-l\s+)([\"'])(.*?)\1",
    re.S,
)
WINDOW_RE = re.compile(
    r"(?:cmds\.window\([^)]*?title\s*=\s*|window\s+[^;\n]*?-t(?:itle)?\s+)([\"'])(.*?)\1",
    re.S,
)
VAGUE_LABELS = {"OK", "Ok", "ok", "Run", "Execute", "执行", "确定", "Go", "Do It"}
PRIMARY_HINTS = ("Apply", "Create", "Bake", "Generate", "Export", "Import", "应用", "创建", "生成", "烘焙", "导出", "导入")
PREVIEW_HINTS = ("Preview", "Dry", "Analyze", "Check", "预览", "分析", "检查")
DESTRUCTIVE_HINTS = ("Delete", "Remove", "Clean", "Clear", "删除", "移除", "清理", "清空")


def read_text(path: Path) -> str:
    data = path.read_bytes()
    for encoding in ("utf-8", "gb18030", "utf-16", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            pass
    return data.decode("latin-1", errors="ignore")


def labels(pattern: re.Pattern[str], text: str) -> list[str]:
    return [re.sub(r"\s+", " ", m.group(2)).strip() for m in pattern.finditer(text)]


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    args = parser.parse_args()

    path = args.path
    if not path.is_file():
        raise SystemExit("File not found: {0}".format(path))

    text = read_text(path)
    button_labels = labels(BUTTON_RE, text)
    window_titles = labels(WINDOW_RE, text)
    has_qt_title = "setWindowTitle(" in text
    issues = []

    if not window_titles and not has_qt_title and ("window" in text or "QWidget" in text or "QDialog" in text):
        issues.append("UI appears to exist but no explicit window title was detected.")

    if button_labels:
        vague = [label for label in button_labels if label in VAGUE_LABELS]
        if vague:
            issues.append("Vague button labels: {0}".format(", ".join(vague)))

        primary = [label for label in button_labels if any(hint in label for hint in PRIMARY_HINTS)]
        if len(primary) > 2:
            issues.append("Too many primary-looking action buttons: {0}".format(", ".join(primary)))

        destructive = [label for label in button_labels if any(hint in label for hint in DESTRUCTIVE_HINTS)]
        if destructive and not re.search(r"confirmDialog|QMessageBox|confirm", text, re.I):
            issues.append("Destructive-looking buttons without detected confirmation: {0}".format(", ".join(destructive)))

        has_preview = any(any(hint in label for hint in PREVIEW_HINTS) for label in button_labels)
        risky = any(token in text for token in ("cmds.file", "file -", "os.remove", "shutil.rmtree", "cmds.delete", "delete "))
        if risky and not has_preview:
            issues.append("Risky scene/file operations detected without a preview/analyze button.")

    if "undoInfo(openChunk=True)" not in text and "undoInfo -openChunk" not in text:
        if any(token in text for token in ("cmds.setAttr", "cmds.createNode", "cmds.delete", "setAttr ", "createNode ", "delete ")):
            issues.append("Scene edits detected without an explicit undo chunk.")

    print("UI contract review: {0}".format(path))
    if window_titles:
        print("Window titles:")
        for title in window_titles[:8]:
            print("- {0}".format(title))
    elif has_qt_title:
        print("Window title: set through Qt setWindowTitle(...)")
    if button_labels:
        print("Button labels:")
        for label in button_labels[:20]:
            print("- {0}".format(label))
    if issues:
        print("Issues:")
        for issue in issues:
            print("- {0}".format(issue))
        return 1
    print("No obvious UI contract issues detected.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
