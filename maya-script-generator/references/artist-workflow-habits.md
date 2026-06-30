# Artist Workflow Habits

Use this when deciding how a generated Maya tool should behave for daily production users.

## Selection-First Workflow

Most artists select objects/components first, then launch a tool. Generated tools should:
- Read current selection on open.
- Show selection count and type.
- Offer `Refresh Selection`.
- Preserve selection when possible.
- Explain required selection order when order matters.

If no selection exists, show a helpful message and disable the primary apply button rather than failing late.

## Preview Before Apply

Artists need confidence before a tool changes a scene. Generate preview behavior for:
- Rename operations.
- File relinking/copy/export/import.
- Material conversion.
- Unknown node cleanup.
- Skin or animation operations affecting many nodes.
- Any operation outside current selection.

Preview output should answer:
- What will change?
- How many items?
- Which objects/files?
- What will be created?
- What can be undone?

## Undo Expectations

Scene edits should be undoable in one step where possible:
- Use `cmds.undoInfo(openChunk=True)` / `closeChunk=True`.
- For generated nodes, group or prefix them so cleanup is possible.
- For file operations, Maya undo is not enough; include backup/dry-run/rollback notes.

## Status And Feedback

Do not rely on Script Editor output alone. Show:
- Success count.
- Warnings.
- Created nodes.
- Skipped objects and reason.
- Next action, such as `Select Results`.

Use `cmds.warning()` for Maya-visible warnings and a UI log for panel tools.

## Persistence

Use persistent settings only for repeated tools. For broad Maya 2020 compatibility, `cmds.optionVar` is acceptable for simple values.

Persist:
- Last folder path.
- Last mode.
- Checkbox preferences.

Do not persist:
- Scene object names.
- Temporary generated nodes.
- API keys or secrets in plain text.

## Tool Library Behavior

When a generated tool can be saved into a library:
- Store title, category, description, version, created date, entry point, and safety level.
- Save generated code only after test or user confirmation.
- Keep an editable description for artists.
- Provide `Run`, `Edit`, `Duplicate`, `Reveal File`, and `Delete` actions.
- Treat deletion from library as separate from deletion of scene nodes.

## Language And Labels

Use the user's language for visible labels when known. For Chinese Maya users:
- Prefer concise labels: `载入选择`, `预览`, `应用`, `选择结果`, `清空日志`.
- Avoid ambiguous labels like `执行` when the button has destructive effects.
- Include English API names only in advanced/code areas.

## Failure Behavior

Good Maya tools fail early and specifically:
- `Select one mesh transform.`
- `The target mesh has no skinCluster.`
- `Output path is outside the current project; confirm before exporting.`

Avoid:
- Silent failures.
- Generic `Error`.
- Long tracebacks in artist-facing panels.
- Continuing after partial validation failure unless explicitly designed for batch skip behavior.
