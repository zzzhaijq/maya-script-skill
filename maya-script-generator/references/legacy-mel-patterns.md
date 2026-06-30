# Legacy MEL Patterns

Use this when converting or learning from old MEL tools.

## What The Corpus Shows

Common legacy patterns:
- `global proc` entry functions.
- `window -t`, `columnLayout`, `formLayout`, `button -c` UI.
- Buttons calling command strings directly.
- `deleteUI` at window startup.
- `eval` for dynamically assembled commands.
- `scriptJob` and `scriptNode` for persistence.
- `sysFile` and `file -` for file operations.

These patterns explain how old tools work. Do not copy them blindly.

## Modernization Rules

Convert to Python when:
- The tool does more than a tiny MEL shelf launcher.
- The tool needs file paths, lists, dictionaries, dry-run previews, or validation.
- The UI needs state or logs.

Keep MEL when:
- The user explicitly requests MEL.
- The output is a tiny launcher for legacy scripts.
- A MEL-only command is required.

## MEL To Python Mapping

- `ls -sl` -> `cmds.ls(selection=True, long=True) or []`
- `window -ex name` / `deleteUI` -> close existing PySide window or `cmds.deleteUI`
- `button -l "Run" -c "procName"` -> Qt button signal or Python function callback
- `file -q -ex path` -> `os.path.exists(path)` or `cmds.file(path, query=True, exists=True)` depending on context
- `sysFile -copy/-ren/-md` -> Python `shutil` / `os` with dry-run and confirmation
- `eval $cmd` -> direct function calls or explicit command branches

## Legacy UI Conversion

Old MEL UI often combines layout, state, and execution in one global proc. New generated tools should split:
- `collect_inputs()`
- `preview()`
- `apply()`
- `cleanup()` when needed
- `show()` for UI tools

## When Keeping MEL

Generated MEL should still include:
- Unique global proc names.
- Selection checks.
- Clear warnings.
- No broad deletion by wildcard.
- No persistent scriptJobs without cleanup.
