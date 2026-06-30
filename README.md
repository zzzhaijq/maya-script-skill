# Maya Script Skill

A Codex/Claude Code skill for generating production-oriented Autodesk Maya scripts, tools, and plugin workflows.

This repository is intended for coding agents and technical artists who want a reusable instruction pack for Maya automation. It focuses on broad Maya 2020-2026 compatibility, artist-friendly UI behavior, risk-aware script generation, and safe tool-library workflows.

## What It Covers

- Maya Python, `maya.cmds`, MEL, OpenMaya API 2.0, PySide2/PySide6
- Modeling, rigging, animation, rendering, FX, and pipeline utility tools
- Selection-first artist workflows
- Preview/apply/result-log/undo UI patterns
- High-risk operation checks for deletes, files, plugins, scriptJobs, scriptNodes, and eval
- Runtime contracts for a Maya-internal AI assistant that calls language models
- Validators for generated tool structure, compatibility, manifest shape, and UI contracts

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

## Usage

Use the skill when asking Codex, Claude Code, or another coding agent to create or review Maya scripts and plugin tools.

Typical requests:

```text
Use the maya-script-generator skill to create a Maya 2020-compatible PySide tool that previews and batch-renames selected transforms.
```

```text
Use the maya-script-generator skill to review this Maya script for risky scene/file operations and old-version compatibility.
```

For a Maya-internal AI assistant plugin, use:

- `maya-script-generator/references/runtime-kernel-contract.md`
- `maya-script-generator/assets/templates/runtime_system_prompt.md`

These define the compact runtime prompt, context packet, model output envelope, and plugin-side execution policy.

## Validation

The skill includes local checks:

```bash
python maya-script-generator/scripts/check_skill_coverage.py maya-script-generator
python maya-script-generator/scripts/validate_generated_tool.py <generated-files...>
python maya-script-generator/scripts/check_ui_contract.py <maya-ui-script.py>
```

## License

MIT
