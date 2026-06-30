# Generation Contract

Every generated Maya script response should be easy for an artist or TD to inspect before running.

## Required Response Shape

```text
Assumptions:
- Maya version range, Python/PySide version, selected object expectations.

Risk:
- Low/Medium/High.
- Affected scene nodes, files, plugins, or preferences.

Code:
- Complete runnable script or file layout.

Run:
- Exact Maya Script Editor, shelf, menu, or module entry instructions.

Verify:
- Concrete checks in Maya after running.

Rollback:
- Undo instructions, cleanup function, or created node list.
```

## Code Requirements

- Keep the first version narrow.
- Default to Maya 2020-2026 compatible Python unless the user asks for a specific newer version.
- Prefer one entry point: `run()` for command scripts, `show()` for UI tools.
- Put user options at the top or in UI fields.
- Use clear function names and short comments only where they prevent confusion.
- Avoid adding installers, menus, shelves, persistence, telemetry, or update systems unless requested.

## UI Requirements

For UI tools, also state:
- Window type: shelf command, dialog, dockable panel, or AI assistant panel.
- Button hierarchy: primary, secondary, destructive.
- Preview behavior.
- Result/log behavior.
- Persistence choices.

## Review Checklist

Before finalizing, check:
- Does every modified line serve the user request?
- Is there a smaller version that meets the request?
- Are assumptions explicit?
- Is destructive behavior gated?
- Are validation steps concrete?
- Does the script work if nothing is selected?
- Does it preserve or restore selection when appropriate?
- For UI tools, do button labels use clear verb-object labels?
- For UI tools, is destructive behavior separated and confirmed?

## Example Mini Output

```text
Assumptions:
- Maya 2022+ with Python 3.
- User selects mesh transforms before running.

Risk:
- Medium. Creates new locator nodes and constraints; does not delete files or scene nodes.

Code:
...

Verify:
- Select two meshes, run the script, confirm locators appear at their pivots.

Rollback:
- Undo once, or delete nodes with prefix demoLoc_.
```
