# Request Intake And Quality Gates

Use this before generating a Maya script or assistant-plugin feature. The goal is to ask only questions that change safety, compatibility, or user experience.

## Intake

Capture these facts when available:

- Maya version and Python version. Default to Maya 2020-2026 compatibility when unspecified.
- User mode: artist, rigger, animator, modeler, lookdev/render, FX, pipeline TD, or general TD.
- Input scope: current selection, selected order, current scene, project files, external folder, references, or namespaces.
- Tool shape: command, shelf button, small dialog, dockable panel, AI assistant feature, or tool-library entry.
- Operation type: read-only, create, modify, rename, delete, import/export, plugin, persistent job, or preference/workspace change.
- Expected repeat use: one-shot fix, batch operation, daily production tool, or reusable studio utility.

Ask a clarification question only when missing information can make the output unsafe or unusable. Otherwise state the assumption and continue.

## Risk Tiers

Low:
- Reads selection, displays UI, reports scene data, creates no lasting scene or file changes.

Medium:
- Creates nodes, attributes, keys, constraints, materials, lights, cameras, expressions, or temporary scriptJobs.

High:
- Deletes or renames user data.
- Writes, overwrites, imports, exports, moves, or deletes files.
- Loads/unloads plugins.
- Modifies shelves, menus, user preferences, workspaces, references, namespaces, scriptNodes, persistent scriptJobs, or external processes.

## Quality Gates

Version gate:
- For broad Maya support, avoid f-strings, type annotations, dataclasses, and `pathlib` in in-Maya scripts.
- Use PySide2-first imports with PySide6 fallback when a UI is needed.

Selection gate:
- Validate selection count and node/component type before action.
- Never silently operate on the whole scene when the prompt implies selected objects.
- Preserve or restore selection when reasonable.

UI gate:
- Artist tools need a target summary, options, preview or dry-run, one primary action, result log, and rollback note.
- Keep generated code visible by default only for TD mode; hide it behind an expandable code view for artist mode.

Button gate:
- Use one primary verb-object action such as `Apply Rename`, `Create Controllers`, `Bake Keys`, or `Relink Textures`.
- Place secondary buttons near their section: `Load Selection`, `Refresh`, `Preview`, `Reset`, `Select Results`.
- Separate destructive actions, use explicit labels, and require confirmation with a visible count/scope.

Safety gate:
- Wrap multi-step scene edits in `cmds.undoInfo(openChunk=True)` and close the chunk in `finally`.
- For file/batch/destructive tools, include preview or dry-run before apply.
- Return or log changed nodes, files, warnings, and cleanup instructions.

Tool-library gate:
- Provide a stable entry point: `run()` for commands or `show()` for UI tools.
- Add manifest metadata when saving to a library: category, UI type, compatibility, risk, safety, entry point, generated files, and tags.

Assistant-plugin gate:
- Keep chat, tool generation, tool library, history, and settings as distinct navigation targets.
- Show assumptions, risk, affected nodes/files, and generated files in an inspector before execution.
- Save to the tool library only after preview or execution has succeeded.

## Done Criteria

The generated answer is ready only when it includes:

- Explicit assumptions and affected scope.
- Complete runnable code or file layout.
- Entry point and run instructions for Maya.
- Verification steps that can be done inside Maya.
- Rollback or cleanup instructions.
- Safety note for every medium/high risk behavior.
