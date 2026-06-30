---
name: maya-script-generator
description: Generate production-oriented Autodesk Maya scripts and tools from natural-language artist or TD requests, and define a Maya-internal AI assistant runtime kernel for model-driven tool generation. Use when creating or reviewing Maya Python, maya.cmds, MEL, OpenMaya API 2.0, PySide2/PySide6 UI tools, shelf/menu launchers, rigging/modeling/animation/render utilities, tool-library entries, or provider-neutral runtime prompts/contracts for a Maya AI plugin.
---

# Maya Script Generator

## Core Rule

Produce Maya tools as small, reviewable scripts with explicit assumptions, scene impact, validation steps, and rollback notes. Default to broad Maya 2020-2026 compatibility unless the user asks for a narrower target. Prefer `maya.cmds` for ordinary scene tools, PySide for artist-facing UI, and OpenMaya API 2.0 only when performance or low-level data access justifies it.

## Use Modes

Use agent development mode when Codex, Claude Code, or another coding agent is generating, reviewing, or packaging Maya scripts and plugins from a repository.

Use runtime kernel mode when a Maya AI assistant plugin calls language models inside Maya. In this mode, load `references/runtime-kernel-contract.md` and use `assets/templates/runtime_system_prompt.md` as the compact provider-neutral system prompt. The plugin must validate, preview, confirm, and execute generated code outside the language model.

## Workflow

1. Clarify the target Maya version, Python version, UI requirement, and selected scene objects. If the user did not specify them, assume Maya 2020-2026 compatibility and state that assumption.
2. Classify the request using `references/tool-categories.md`.
3. Load only the relevant references:
   - Request intake and quality gates: `references/request-intake-and-quality-gates.md`
   - Version compatibility: `references/version-compatibility.md`
   - General command/API choices: `references/maya-api-patterns.md`
   - Artist-facing UI: `references/maya-ui-patterns.md`
   - Plugin layout and button behavior: `references/plugin-ui-layout.md`
   - Artist workflow habits: `references/artist-workflow-habits.md`
   - AI assistant product flow and tool library behavior: `references/assistant-plugin-workflow.md`
   - Maya-internal runtime kernel behavior: `references/runtime-kernel-contract.md`
   - Risk review: `references/safety-checklist.md`
   - Required output shape: `references/generation-contract.md`
   - Corpus findings: `references/corpus-summary.md`
   - Category recipes: `references/recipes-animation.md`, `references/recipes-modeling.md`, `references/recipes-rigging.md`, `references/recipes-rendering.md`, or `references/recipes-pipeline.md`
   - Legacy MEL conversion: `references/legacy-mel-patterns.md`
4. Generate the smallest script that satisfies the request. Do not add persistence, installers, menus, shelves, network calls, or broad configuration unless requested.
5. Include usage and validation steps that can be performed inside Maya.
6. If the tool mutates scenes, files, plugins, preferences, shelves, or jobs, mark the risk and require explicit user confirmation before destructive execution.

## Defaults

- Target Maya 2020-2026 compatibility unless the user asks for a specific version.
- Write in Python 2.7/3 compatible style for broad compatibility: no f-strings, no type annotations, no dataclasses, no `pathlib` in generated in-Maya scripts, and use `.format()` for string interpolation.
- Use `from maya import cmds` for common operations.
- Use `maya.api.OpenMaya` for high-volume mesh, curve, or dependency graph operations.
- Use PySide2-first imports with a PySide6 fallback for broad UI tools.
- Keep generated MEL minimal. Use MEL mainly for legacy snippets, shelf commands, or existing MEL-only workflows.
- Use unique names for windows, scriptJobs, scriptNodes, expressions, constraints, and temporary nodes.
- Never silently operate on the whole scene when the request implies selected objects.
- For artist-facing tools, prioritize selection summary, preview, apply, result log, undo/rollback, and clear button hierarchy over code visibility.

## Output Contract

For script generation, return:

1. Assumptions
2. Risk level and affected scene/file scope
3. Code
4. How to run in Maya
5. Verification steps
6. Rollback or undo notes

For larger tools, also include file layout and entry point.

## Script Corpus Notes

The reference corpus that shaped this skill used category launcher scripts that call shared `MST_DATA/scripts` and `MST_DATA/icons` resources. Learn the taxonomy and launcher idea, but do not copy that packaging style by default. Modern generated tools should use explicit metadata, stable entry points, and clear ownership of generated files.

Run `scripts/summarize_maya_scripts.py <resource-or-tools-root>` when a new Maya script collection needs to be summarized before generation.
Run `scripts/extract_maya_recipes.py <resource-or-tools-root>` when you need representative entry points, UI labels, command usage, and risk patterns by category.
Run `scripts/build_maya_script_index.py <resource-or-tools-root> --format jsonl --output <index.jsonl>` when the user wants every script in a collection analyzed individually.
Use `assets/templates/maya_pyside_panel.py` as a starting point when a generated broad-compatible PySide panel is requested.
Use `references/generated-tool-templates.md` to choose a command, panel, batch rename, or manifest template.
Use `assets/templates/runtime_system_prompt.md` when embedding the generation rules into the Maya AI assistant runtime.
Run `scripts/check_ui_contract.py <python-or-mel-file>` to review generated UI text, button hierarchy, and dangerous actions.
Run `scripts/validate_generated_tool.py <generated-files...>` to check generated code entry points, compatibility hazards, manifest shape, risk gates, and UI basics.
Run `scripts/check_skill_coverage.py <skill-root>` before publishing or uploading the skill.
