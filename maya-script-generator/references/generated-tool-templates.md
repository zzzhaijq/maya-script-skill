# Generated Tool Templates

Use bundled templates as starting points. Copy and adapt them; do not import them as runtime dependencies unless building a real package.

## Templates

`assets/templates/maya_selection_command.py`
- Use for small selection-first commands with no custom UI.
- Good for cleanup, selection conversion, simple creation, one-shot animation or rigging helpers.

`assets/templates/maya_pyside_panel.py`
- Use for general artist-facing option panels.
- Includes target summary, options, preview, apply, result log, and undo chunk.

`assets/templates/maya_batch_rename_panel.py`
- Use for rename tools and other list-preview batch operations.
- Includes preview table, duplicate detection, apply confirmation, and selection refresh.

`assets/templates/maya_texture_relink_panel.py`
- Use for file texture path repair and renderer asset path tools.
- Includes folder browsing, file node scan, dry-run table, confirmation, and result log.

`assets/templates/maya_controller_creator.py`
- Use for simple rig controller creation from selected transforms.
- Includes zero group creation, target snapping, prefix naming, and undo chunk.

`assets/templates/maya_animation_bake_command.py`
- Use for selected-control animation baking.
- Includes playback range detection, preview message, and `cmds.bakeResults`.

`assets/templates/tool_manifest.json`
- Use when saving generated tools into a tool library.
- Keep metadata next to generated code so the assistant can show category, risk, compatibility, and entry point.

## Template Rules

- Replace placeholder names before returning code.
- Preserve Python 2.7/3 compatibility unless targeting Maya 2022+ only.
- Keep templates small; remove unused controls.
- Run `scripts/check_ui_contract.py` on generated UI scripts.
- Run `scripts/validate_generated_tool.py <generated-files...>` before handing off a generated tool.
- Include the generated file layout when using more than one file.
- Run `scripts/check_skill_coverage.py <skill-root>` before publishing the skill.
