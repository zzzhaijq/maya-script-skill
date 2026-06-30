#!/usr/bin/env python3
"""Validate generated Maya tool files for compatibility and safety gates."""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path


RISK_TOKENS = {
    "cmds.delete": "delete scene data",
    "cmds.rename": "rename scene data",
    "os.remove": "delete files",
    "os.unlink": "delete files",
    "shutil.rmtree": "delete folders",
    "cmds.file": "file import/export/open/save",
    "loadPlugin": "load plugins",
    "unloadPlugin": "unload plugins",
    "scriptJob": "script jobs",
    "scriptNode": "persistent scene code",
    "subprocess": "external process",
    "eval(": "dynamic evaluation",
}

PREVIEW_TOKENS = ("preview", "dry_run", "dry-run", "analyze", "check")
CONFIRM_TOKENS = ("confirmDialog", "QMessageBox", "confirm", "confirmation")
UNDO_TOKENS = ("undoInfo(openChunk=True)", "undoInfo -openChunk")
UI_TOKENS = ("QWidget", "QDialog", "QMainWindow", "cmds.window", "window -")
PRIMARY_HINTS = ("Apply", "Create", "Bake", "Generate", "Export", "Import", "Relink")
VAGUE_LABELS = set([
    "OK",
    "Ok",
    "ok",
    "Run",
    "Execute",
    "Go",
    "Do It",
    "\u6267\u884c",
    "\u786e\u5b9a",
])

BUTTON_RE = re.compile(
    r"(?:QPushButton\(\s*|cmds\.button\([^)]*?label\s*=\s*|button\s+[^;\n]*?-l\s+)([\"'])(.*?)\1",
    re.S,
)


def read_text(path: Path) -> str:
    data = path.read_bytes()
    for encoding in ("utf-8", "gb18030", "utf-16", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            pass
    return data.decode("latin-1", errors="ignore")


def detect_python_compat_issues(text: str) -> list[str]:
    issues = []
    try:
        tree = ast.parse(text)
    except SyntaxError as exc:
        return ["Python syntax error: {0}".format(exc)]

    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            issues.append("Uses f-strings; avoid for broad Maya 2020 Python 2.7/3 compatibility.")
            break

    if re.search(r"^[ \t]*def[ \t]+\w+\([^)]*:[ \t]*[^)=]+", text, re.M):
        issues.append("Uses function argument annotations; avoid for broad Maya compatibility.")
    if re.search(r"^[ \t]*def[ \t]+\w+\([^)]*\)[ \t]*->", text, re.M):
        issues.append("Uses return annotations; avoid for broad Maya compatibility.")
    if re.search(r"^[ \t]*\w+[ \t]*:[ \t]*[^=\n]+=", text, re.M):
        issues.append("Uses variable annotations; avoid for broad Maya compatibility.")
    if re.search(r"^[ \t]*from[ \t]+pathlib[ \t]+import\b|^[ \t]*import[ \t]+pathlib\b", text, re.M):
        issues.append("Uses pathlib; avoid in broad in-Maya scripts.")
    if "dataclass" in text:
        issues.append("Uses dataclasses; avoid in broad in-Maya scripts.")
    return issues


def detect_entry_issues(text: str) -> list[str]:
    if re.search(r"^\s*def\s+(run|show)\s*\(", text, re.M):
        return []
    return ["Missing stable entry point: define run() for commands or show() for UI tools."]


def detect_risk_issues(text: str) -> list[str]:
    issues = []
    lowered = text.lower()
    detected = [name for token, name in RISK_TOKENS.items() if token.lower() in lowered]
    if not detected:
        return issues

    has_preview = any(token.lower() in lowered for token in PREVIEW_TOKENS)
    has_confirm = any(token.lower() in lowered for token in CONFIRM_TOKENS)
    has_undo = any(token in text for token in UNDO_TOKENS)

    if not has_preview:
        issues.append("Risky operations need preview/dry-run/analyze behavior: {0}".format(", ".join(sorted(set(detected)))))
    if any(name in detected for name in ("delete scene data", "delete files", "delete folders", "rename scene data", "file import/export/open/save")) and not has_confirm:
        issues.append("High-impact operations need explicit confirmation.")
    if any(token in lowered for token in ("cmds.delete", "cmds.rename", "cmds.setattr", "cmds.createnode", "cmds.parent", "cmds.connectattr")) and not has_undo:
        issues.append("Scene edits need an explicit undo chunk.")
    return issues


def detect_ui_issues(text: str) -> list[str]:
    issues = []
    if not any(token in text for token in UI_TOKENS):
        return issues

    if "setWindowTitle(" not in text and "cmds.window" in text and "title=" not in text:
        issues.append("UI needs an explicit window title.")

    labels = [re.sub(r"\s+", " ", match.group(2)).strip() for match in BUTTON_RE.finditer(text)]
    if not labels:
        issues.append("UI detected but no button labels were found.")
        return issues

    vague = [label for label in labels if label in VAGUE_LABELS]
    if vague:
        issues.append("Vague button labels: {0}".format(", ".join(vague)))

    primary = [label for label in labels if any(hint in label for hint in PRIMARY_HINTS)]
    if len(primary) > 2:
        issues.append("Too many primary-looking action buttons: {0}".format(", ".join(primary)))
    if not any("Preview" in label or "Dry" in label or "\u9884\u89c8" in label for label in labels):
        if any(token.lower() in text.lower() for token in RISK_TOKENS):
            issues.append("Risky UI needs a visible Preview/Dry Run button.")
    return issues


def validate_python(path: Path) -> list[str]:
    text = read_text(path)
    issues = []
    issues.extend(detect_python_compat_issues(text))
    issues.extend(detect_entry_issues(text))
    issues.extend(detect_risk_issues(text))
    issues.extend(detect_ui_issues(text))
    return issues


def validate_json(path: Path) -> list[str]:
    try:
        data = json.loads(read_text(path))
    except ValueError as exc:
        return ["Invalid JSON: {0}".format(exc)]

    issues = []
    for key in ("name", "category", "entry_point", "ui_type", "risk", "safety"):
        if key not in data:
            issues.append("Manifest missing key: {0}".format(key))
    return issues


def validate_path(path: Path) -> list[str]:
    if not path.is_file():
        return ["File not found."]
    suffix = path.suffix.lower()
    if suffix == ".py":
        return validate_python(path)
    if suffix == ".json":
        return validate_json(path)
    return []


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()

    all_issues = []
    for path in args.paths:
        issues = validate_path(path)
        if issues:
            all_issues.append((path, issues))

    if all_issues:
        print("Generated tool validation failed:")
        for path, issues in all_issues:
            print("- {0}".format(path))
            for issue in issues:
                print("  - {0}".format(issue))
        return 1

    print("Generated tool validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
