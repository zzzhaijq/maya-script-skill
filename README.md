# Maya Script Skill

A Codex / Claude Code skill for generating production-oriented Autodesk Maya scripts, tools, and plugin workflows.

This repository is intended for coding agents, technical artists, and TDs who want a reusable instruction pack for Maya automation. It focuses on broad Maya 2020-2026 compatibility, artist-friendly UI behavior, risk-aware script generation, and safe tool-library workflows.

The skill has two main uses:

1. Help Codex, Claude Code, and other development agents generate better Maya scripts and plugins.
2. Provide a compact runtime contract for a Maya-internal AI assistant that calls language models to generate tools inside Maya.

## What This Skill Can Generate

This skill guides an agent to create or review tools such as:

- Selection-based Maya commands for cleanup, conversion, creation, and scene inspection.
- PySide option windows with target summary, preview, apply, result log, and undo behavior.
- Batch rename tools with duplicate detection and dry-run previews.
- Rigging helpers such as controller creation, zero groups, constraints, and selected-control workflows.
- Animation helpers such as bake commands, playback-range tools, key operations, and constraint baking.
- Modeling and UV utilities such as component checks, mesh cleanup, selection conversion, and export helpers.
- Rendering and lookdev utilities such as file texture relinking, material tools, light helpers, and renderer-aware checks.
- Pipeline tools for namespaces, project paths, file operations, plugin checks, and tool-library entries.
- MEL-to-Python conversion guidance for legacy Maya scripts.
- Runtime prompts and JSON contracts for a Maya AI assistant plugin.

## What It Improves

Compared with a generic prompt, this skill gives coding agents Maya-specific guardrails:

- Defaults to Maya 2020-2026 support, including Python 2.7/3 compatible script style where needed.
- Chooses between `maya.cmds`, MEL, OpenMaya API 2.0, and PySide based on the task.
- Encourages small, reviewable scripts instead of oversized plugin frameworks.
- Makes assumptions, risk level, affected scene/file scope, verification, and rollback explicit.
- Avoids silent whole-scene operations when the user likely expects selected-object behavior.
- Uses undo chunks for multi-step scene edits.
- Separates artist mode from TD mode: artists see preview/risk/results first, TDs can inspect code and diagnostics.
- Treats destructive operations as high-risk: delete, file overwrite, plugin load/unload, scriptJob, scriptNode, eval, shelves, menus, and preferences.
- Provides reusable templates and validation scripts so generated tools are easier to test before use.

## Feature Areas

| Area | Supported behavior |
| --- | --- |
| Maya versions | Broad Maya 2020-2026 compatibility guidance |
| APIs | `maya.cmds`, MEL, OpenMaya API 2.0, PySide2/PySide6 |
| UI | Dialogs, dockable panels, shelf commands, assistant panels |
| Artist UX | Selection-first flow, preview, apply, logs, undo, clear button hierarchy |
| Rigging | Controllers, constraints, skinning helpers, joints, attributes |
| Animation | Baking, keyframes, playback range, constraints, expressions with safety notes |
| Modeling | Mesh/component tools, UV workflows, selection conversion, cleanup |
| Rendering | Materials, textures, lights, renderer/plugin checks |
| Pipeline | File paths, workspace tools, namespaces, tool manifests |
| Safety | Risk classification, dry-run, confirmations, validation scripts |
| Runtime AI | Context packet, provider-neutral prompt, JSON output envelope |

## Repository Layout

```text
maya-script-generator/
  SKILL.md
  agents/openai.yaml
  references/
  scripts/
  assets/templates/
```

The `maya-script-generator` folder is the skill. Keep it self-contained when installing or sharing with agent runtimes.

## How To Use With Codex Or Claude Code

Use the skill when asking Codex, Claude Code, or another coding agent to create or review Maya scripts and plugin tools.

Typical requests:

```text
Use the maya-script-generator skill to create a Maya 2020-compatible PySide tool that previews and batch-renames selected transforms.
```

```text
Use the maya-script-generator skill to review this Maya script for risky scene/file operations and old-version compatibility.
```

```text
Use the maya-script-generator skill to design a dockable Maya AI assistant panel with Chat, Generate Tool, Tool Library, History, and Settings views.
```

```text
Use the maya-script-generator skill to convert this legacy MEL UI tool into a Maya 2020-compatible Python/PySide dialog.
```

## Runtime Use Inside A Maya AI Assistant

For a Maya-internal AI assistant plugin, use:

- `maya-script-generator/references/runtime-kernel-contract.md`
- `maya-script-generator/assets/templates/runtime_system_prompt.md`

These define the compact runtime prompt, context packet, model output envelope, and plugin-side execution policy.

The recommended runtime flow is:

1. Collect compact Maya context: version, Python version, selection, renderer, frame range, user mode, and safety policy.
2. Send the runtime system prompt plus relevant reference snippets to the selected model provider.
3. Require the model to return a structured JSON envelope.
4. Validate generated files before display or execution.
5. Show assumptions, risk, affected nodes/files, preview plan, and rollback.
6. Execute only through the plugin's controlled runner.
7. Save successful tools with manifest metadata.

This keeps language models useful without letting them directly execute unsafe code.

## Included Templates

- `maya_selection_command.py`: small selection-first commands.
- `maya_pyside_panel.py`: general artist-facing PySide panel.
- `maya_batch_rename_panel.py`: preview-first rename workflows.
- `maya_texture_relink_panel.py`: file texture path repair tools.
- `maya_controller_creator.py`: selected-transform controller creation.
- `maya_animation_bake_command.py`: selected-control animation baking.
- `tool_manifest.json`: generated tool-library metadata.
- `runtime_system_prompt.md`: compact prompt for a Maya AI assistant runtime.

## Validation

The skill includes local checks:

```bash
python maya-script-generator/scripts/check_skill_coverage.py maya-script-generator
python maya-script-generator/scripts/validate_generated_tool.py <generated-files...>
python maya-script-generator/scripts/check_ui_contract.py <maya-ui-script.py>
```

Additional corpus-analysis helpers:

```bash
python maya-script-generator/scripts/summarize_maya_scripts.py <maya-tools-root>
python maya-script-generator/scripts/extract_maya_recipes.py <maya-tools-root>
python maya-script-generator/scripts/build_maya_script_index.py <maya-tools-root> --format jsonl --output index.jsonl
```

These help summarize large Maya script collections into categories, command usage, UI labels, entry points, and risk patterns.

## Scope

This is not a finished Maya plugin by itself. It is a skill/instruction pack that helps AI coding agents and Maya AI assistant runtimes generate better Maya tools. A production plugin should still implement its own provider settings, API key storage, model calls, validation runner, execution sandbox, history, and tool library.

## License

MIT
