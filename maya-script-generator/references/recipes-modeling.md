# Modeling Recipes

Use this for mesh, UV, selection, rename, import/export, texture path, retopo helper, and procedural modeling requests.

## Common Pattern

1. Validate mesh transforms or components.
2. Convert selection explicitly when needed.
3. Run read-only analysis first for batch tools.
4. Mutate only the selected scope.
5. Preserve selection unless selection is the intended output.

## Mesh Selection and Cleanup

Prefer:
- `cmds.polyEvaluate`
- `cmds.polyInfo`
- `cmds.polyListComponentConversion`
- `cmds.filterExpand`
- `cmds.polySelectConstraint` only with careful reset after use.

Guardrails:
- Reset selection constraints after using them.
- Do not auto-delete bad faces; select/report them first.
- For large meshes, consider `maya.api.OpenMaya`.

## UV and Transfer Tools

For UV transfer, layout, or ratio tools:
- Confirm source and target count.
- Check UV sets exist.
- Report target meshes before changes.
- Use dry-run for batch target lists.

## Batch Rename

Generated rename tools should:
- Preview old/new names.
- Detect duplicates before applying.
- Avoid global wildcard renames.
- Return a rename map for rollback.

## File Texture and Import/Export

File and texture managers are high-risk.

Require:
- Workspace root display.
- Dry-run preview of files to relink, copy, rename, import, or export.
- Explicit overwrite policy.
- No hardcoded absolute paths unless supplied by the user.

Use `os.path`, not `pathlib`, when broad Maya 2020 compatibility matters.

## Procedural Generators

For tread, screws, rocks, cables, and mechanical generators:
- Put user options at the top or in UI fields.
- Prefix all generated nodes.
- Group generated nodes.
- Include a cleanup function that only deletes the generated group.
