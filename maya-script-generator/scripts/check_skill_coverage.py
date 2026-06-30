#!/usr/bin/env python3
"""Check that the Maya script generator skill covers core production areas."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


REQUIRED_FILES = [
    "SKILL.md",
    "agents/openai.yaml",
    "references/version-compatibility.md",
    "references/tool-categories.md",
    "references/corpus-summary.md",
    "references/request-intake-and-quality-gates.md",
    "references/maya-api-patterns.md",
    "references/maya-ui-patterns.md",
    "references/plugin-ui-layout.md",
    "references/artist-workflow-habits.md",
    "references/assistant-plugin-workflow.md",
    "references/runtime-kernel-contract.md",
    "references/safety-checklist.md",
    "references/generation-contract.md",
    "references/generated-tool-templates.md",
    "references/legacy-mel-patterns.md",
    "references/recipes-animation.md",
    "references/recipes-modeling.md",
    "references/recipes-rigging.md",
    "references/recipes-rendering.md",
    "references/recipes-pipeline.md",
    "scripts/summarize_maya_scripts.py",
    "scripts/extract_maya_recipes.py",
    "scripts/build_maya_script_index.py",
    "scripts/check_ui_contract.py",
    "scripts/validate_generated_tool.py",
    "scripts/check_skill_coverage.py",
    "assets/templates/maya_selection_command.py",
    "assets/templates/maya_pyside_panel.py",
    "assets/templates/maya_batch_rename_panel.py",
    "assets/templates/maya_texture_relink_panel.py",
    "assets/templates/maya_controller_creator.py",
    "assets/templates/maya_animation_bake_command.py",
    "assets/templates/runtime_system_prompt.md",
    "assets/templates/tool_manifest.json",
]

REQUIRED_SKILL_KEYWORDS = [
    "Maya 2020-2026",
    "button hierarchy",
    "artist-facing",
    "safety",
    "tool library",
    "templates",
    "quality gates",
    "validate_generated_tool.py",
    "runtime kernel",
]

REQUIRED_RUNTIME_KEYWORDS = [
    "Context Packet",
    "Model Output Envelope",
    "Provider Abstraction",
    "Execution Policy",
    "validate_generated_tool.py",
]

REQUIRED_UI_KEYWORDS = [
    "selection",
    "preview",
    "primary",
    "destructive",
    "result log",
    "AI assistant",
]

REQUIRED_GATE_KEYWORDS = [
    "Version gate",
    "Selection gate",
    "UI gate",
    "Button gate",
    "Safety gate",
    "Tool-library gate",
    "Assistant-plugin gate",
]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_root", type=Path)
    args = parser.parse_args()

    root = args.skill_root.resolve()
    issues = []

    for rel in REQUIRED_FILES:
        path = root / rel
        if not path.exists():
            issues.append("Missing required file: {0}".format(rel))
        elif path.is_file() and path.stat().st_size == 0:
            issues.append("Empty required file: {0}".format(rel))

    skill_md = root / "SKILL.md"
    if skill_md.exists():
        skill_text = read(skill_md)
        skill_text_lower = skill_text.lower()
        for keyword in REQUIRED_SKILL_KEYWORDS:
            if keyword.lower() not in skill_text_lower:
                issues.append("SKILL.md missing keyword: {0}".format(keyword))

    ui_ref = root / "references/plugin-ui-layout.md"
    if ui_ref.exists():
        ui_text = read(ui_ref)
        ui_text_lower = ui_text.lower()
        for keyword in REQUIRED_UI_KEYWORDS:
            if keyword.lower() not in ui_text_lower:
                issues.append("plugin-ui-layout.md missing keyword: {0}".format(keyword))

    gate_ref = root / "references/request-intake-and-quality-gates.md"
    if gate_ref.exists():
        gate_text = read(gate_ref)
        gate_text_lower = gate_text.lower()
        for keyword in REQUIRED_GATE_KEYWORDS:
            if keyword.lower() not in gate_text_lower:
                issues.append("request-intake-and-quality-gates.md missing keyword: {0}".format(keyword))

    runtime_ref = root / "references/runtime-kernel-contract.md"
    if runtime_ref.exists():
        runtime_text = read(runtime_ref)
        runtime_text_lower = runtime_text.lower()
        for keyword in REQUIRED_RUNTIME_KEYWORDS:
            if keyword.lower() not in runtime_text_lower:
                issues.append("runtime-kernel-contract.md missing keyword: {0}".format(keyword))

    manifest = root / "assets/templates/tool_manifest.json"
    if manifest.exists():
        try:
            data = json.loads(read(manifest))
        except ValueError as exc:
            issues.append("tool_manifest.json invalid JSON: {0}".format(exc))
        else:
            for key in ("name", "category", "version", "entry_point", "ui_type", "risk", "safety"):
                if key not in data:
                    issues.append("tool_manifest.json missing key: {0}".format(key))

    if issues:
        print("Skill coverage check failed:")
        for issue in issues:
            print("- {0}".format(issue))
        return 1

    print("Skill coverage check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
