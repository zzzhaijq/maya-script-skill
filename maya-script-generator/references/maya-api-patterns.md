# Maya API Patterns

Official references:
- Maya Python Commands: https://help.autodesk.com/cloudhelp/2024/ENU/Maya-Tech-Docs/CommandsPython/index.html
- Maya MEL Commands: https://help.autodesk.com/cloudhelp/2024/ENU/Maya-Tech-Docs/Commands/index.html
- Maya Python API 2.0: https://help.autodesk.com/cloudhelp/2026/ENU/MAYA-API-REF/py_ref/index.html

## API Choice

Use `maya.cmds` when:
- The tool is short, selection-driven, and easy to read.
- The task creates nodes, edits attributes, manages animation keys, or builds basic UI.
- The user is likely to paste code into Maya Script Editor.

Use MEL when:
- The user explicitly asks for MEL.
- The code must call a MEL-only command or integrate with legacy MEL launchers.
- The output is a shelf command wrapper around Python.

Use `maya.api.OpenMaya` when:
- Mesh, UV, or dependency graph iteration would be slow through `cmds`.
- The tool processes many vertices, faces, transforms, or connections.
- You can keep the API code isolated and document expected selection types.

Do not mix old `maya.OpenMaya` and new `maya.api.OpenMaya` objects unless forced by a specific Maya API requirement. API 2.0 objects are not interchangeable with old API objects.

## Python Structure

Prefer this Python 2.7/3 compatible shape for generated tools when broad Maya 2020-2026 support matters:

```python
# -*- coding: utf-8 -*-
from __future__ import print_function

from maya import cmds


TOOL_PREFIX = "myTool"


def get_selection():
    selection = cmds.ls(selection=True, long=True) or []
    if not selection:
        raise RuntimeError("Select at least one object.")
    return selection


def run():
    created = []
    selection = get_selection()
    # implementation
    return created


if __name__ == "__main__":
    run()
```

Avoid f-strings, type annotations, dataclasses, and Python 3-only standard-library choices in in-Maya scripts unless the target version is Maya 2022+.

## Scene Safety

- Query first, mutate second.
- Validate selection type with `cmds.nodeType`, `cmds.objectType`, or component checks.
- Preserve selection when it matters:

```python
previous_selection = cmds.ls(selection=True, long=True) or []
try:
    # work
    pass
finally:
    if previous_selection:
        cmds.select(previous_selection, replace=True)
```

- Wrap multi-step mutations in one undo chunk:

```python
cmds.undoInfo(openChunk=True)
try:
    run()
finally:
    cmds.undoInfo(closeChunk=True)
```

## Naming

- Use a stable prefix supplied by the tool name.
- Check for existing nodes before creating or renaming.
- Return created node names from the main function.
- For temporary nodes, delete only the nodes created by the current function.

## Error Messages

Use short artist-readable errors. Prefer:

```python
raise RuntimeError("Select one mesh transform before running this tool.")
```

Avoid broad silent `except` blocks. Catch only expected errors and report what the user can fix.
