# Version Compatibility

Default to Maya 2020-2026 coverage when the user does not specify a version. Many studios still use Maya 2020-era builds, so generated scripts should be conservative unless the user explicitly asks for a modern-only tool.

## Compatibility Profiles

Maya 2020 and nearby legacy versions:
- Expect Python 2.7 in many installations.
- Expect Qt5/PySide2/shiboken2.
- Avoid Python 3-only syntax.

Maya 2022-2024:
- Expect Python 3.
- PySide2 is still common.
- `maya.api.OpenMaya` is available and preferable for API 2.0 work.

Maya 2025-2026:
- Expect Python 3.
- PySide6/shiboken6 is common.
- Newer Qt behavior may differ from PySide2.

## Default Code Style for Broad Support

Use this style when supporting Maya 2020-2026:

```python
# -*- coding: utf-8 -*-
from __future__ import print_function

from maya import cmds
```

Avoid:
- f-strings
- type annotations
- dataclasses
- `pathlib` in Maya runtime scripts
- assignment expressions
- keyword-only arguments
- Python 3-only exception syntax beyond `except Exception as exc`

Prefer:
- `.format()` for string interpolation
- `os.path` for file paths
- `list(...)` when dictionary view behavior matters
- `super(ClassName, self).__init__(parent)` in Qt classes

## PySide Import Fallback

Use this for broad UI tools:

```python
try:
    from PySide2 import QtCore, QtWidgets
    from shiboken2 import wrapInstance
except ImportError:
    from PySide6 import QtCore, QtWidgets
    from shiboken6 import wrapInstance

try:
    long
except NameError:
    long = int
```

Then parent widgets to Maya:

```python
from maya import OpenMayaUI as omui


def maya_main_window():
    ptr = omui.MQtUtil.mainWindow()
    if ptr is None:
        return None
    return wrapInstance(long(ptr), QtWidgets.QWidget)
```

## When to Narrow the Target

Ask or state a narrower target when:
- The user wants PySide6-only UI.
- The tool depends on a Maya 2022+ API behavior.
- The tool uses Python 3-only libraries or typing.
- The user asks for maximum code cleanliness over legacy compatibility.

If a request conflicts with Maya 2020 compatibility, present the tradeoff before generating code.
