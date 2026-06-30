# Maya UI Patterns

Official references:
- Autodesk: Working with PySide in Maya: https://help.autodesk.com/cloudhelp/2026/ENU/Maya-DEVHELP/files/Maya-Python-API/Maya_DEVHELP_Maya_Python_API_Working_with_PySide_in_Maya_html.html
- Qt for Python: https://doc.qt.io/qtforpython-6/

## UI Choice

Use no custom UI when:
- A single command or selected-object operation is enough.
- The user can run from Script Editor or shelf.

Use `cmds` UI when:
- The tool is tiny and must be MEL/Python-script-editor friendly.
- Compatibility matters more than polished UI.

Use PySide when:
- The user asks for a real tool window, options, previews, logs, history, or persistent interaction.
- The tool will be used repeatedly by artists.

## PySide Compatibility

Default to broad Maya 2020-2026 compatibility:
- Maya 2020-era builds commonly use Python 2.7 with PySide2/shiboken2.
- Maya 2022-2024 commonly use Python 3 with PySide2/shiboken2.
- Maya 2025+ commonly use Python 3 with PySide6/shiboken6.

For broad support, import PySide2 first and fall back to PySide6:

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

## Parent to Maya

PySide widgets must be parented under a Maya widget so Python garbage collection does not destroy them. Give each window a unique `objectName`.

```python
from maya import OpenMayaUI as omui


def maya_main_window():
    ptr = omui.MQtUtil.mainWindow()
    if ptr is None:
        return None
    return wrapInstance(long(ptr), QtWidgets.QWidget)
```

## Window Lifecycle

- Use a unique object name, for example `MayaAIGeneratedBatchRenamer`.
- Close an existing instance before showing a new one.
- Keep a module-level reference when running from Script Editor.
- Put business logic outside the widget class so it can be tested without UI.
- Use `super(ClassName, self).__init__(parent)` instead of zero-argument `super()` for Maya 2020 compatibility.

```python
WINDOW = None


def show():
    global WINDOW
    if WINDOW is not None:
        WINDOW.close()
        WINDOW.deleteLater()
    WINDOW = ToolWindow(parent=maya_main_window())
    WINDOW.show()
    return WINDOW
```

## UI Content

For artist-facing tools, include:
- Object count or selected target summary.
- Preview/dry-run button for batch or destructive operations.
- Apply button.
- Clear result log.
- Reset or close button only when useful.

Do not make generated tools look like code editors unless the user asks for a code editor.
