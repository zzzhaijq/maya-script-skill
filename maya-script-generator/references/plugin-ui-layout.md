# Plugin UI Layout

Use this when generating artist-facing Maya windows, dockable panels, option dialogs, AI assistant panels, or tools with more than one button.

## Design Goals

Maya artists usually work selection-first and repeat actions many times. Good tools feel like part of Maya:
- Compact, dense, and predictable.
- Clear target summary before action.
- Preview before destructive or batch operations.
- One obvious primary action.
- Results and errors visible without opening the Script Editor.
- Undo or cleanup behavior stated.

Avoid marketing-style layouts, oversized hero sections, decorative cards, and verbose instruction panels. Maya tools should look like work surfaces.

## Window Types

Use a shelf command when:
- The operation has no options.
- It acts on current selection and can be undone.

Use a small dialog when:
- The user needs 1-5 options.
- The result is immediate.
- Recommended width: 320-460 px.

Use a dockable or resizable panel when:
- The tool has logs, lists, previews, history, or repeated operation.
- Recommended width: 420-720 px.

Use a multi-pane AI assistant panel when:
- Natural language, generated code, tool library, and run history must coexist.
- Recommended layout: left navigation, top context bar, main conversation/result area, bottom input/action row, optional right inspector.

## Standard Tool Layout

Use this order for most tools:

1. Header: tool name, short status, optional version.
2. Target section: selected objects count, required selection order, `Load Selection` / `Refresh` buttons.
3. Options section: grouped controls with defaults.
4. Preview section: affected nodes/files/materials/keys, dry-run output.
5. Action row: secondary actions on left, primary action on right.
6. Result log: success, warnings, created nodes, rollback notes.

Keep business logic outside UI classes. UI should collect inputs, call `preview()` or `apply()`, and display results.

## Button Hierarchy

Primary button:
- One per view.
- Verb-object label: `Apply Rename`, `Create Controllers`, `Bake Keys`, `Relink Textures`.
- Place bottom-right in dialogs, or top toolbar for expert repeated tools.

Secondary buttons:
- `Preview`, `Load Selection`, `Refresh`, `Reset`, `Select Results`.
- Keep near the section they affect.

Destructive buttons:
- Use explicit labels: `Delete Generated Nodes`, `Remove Unknown Nodes`, not `Clean`.
- Separate from primary action.
- Require confirmation and show count/scope.

Avoid:
- Vague labels: `OK`, `Run`, `Do It`, `Execute` unless the context is unmistakable.
- Multiple purple/primary-looking buttons.
- Buttons that resize based on long text.
- Hidden destructive actions in right-click menus.

## Field And Control Choices

- Object targets: read-only line edit plus `Load Selection`.
- Boolean options: checkbox.
- Mode choices: combo box or radio buttons.
- Numeric values: spin box or slider plus numeric field.
- Color: swatch button.
- File path: line edit plus browse button.
- Lists: table/list with count and selectable rows.
- Repeated operations: preview list before apply.

## AI Assistant Layout

For a Maya AI assistant plugin, prefer:
- Left nav: `Chat`, `Generate Tool`, `Tool Library`, `History`, `Settings`.
- Top context bar: model/provider, Maya version, scene selection count, safety status.
- Main area: conversation or generated tool result.
- Inspector: assumptions, risk, affected nodes, generated files.
- Bottom input row: prompt field, attach context buttons, primary `Generate` or `Apply Fix`.
- Generated code hidden behind an expandable `Code` tab for artists; visible by default only in TD mode.

AI assistant actions should flow:
1. Understand request.
2. Show assumptions and target scope.
3. Generate plan/code.
4. Preview scene/file impact.
5. Run in undo chunk or dry-run.
6. Save to tool library only after successful test.

## Visual Style In Maya

- Match Maya dark UI: restrained contrast, compact spacing, clear section labels.
- Use icons for common commands when available, but always provide tooltips.
- Use 6-8 px spacing in dense panels; 10-12 px for section spacing.
- Keep text labels short and left-aligned.
- Avoid long explanatory paragraphs; use status and tooltips.
- Keep minimum sizes stable so labels and dynamic counts do not shift the layout.
