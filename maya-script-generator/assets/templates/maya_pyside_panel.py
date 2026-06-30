# -*- coding: utf-8 -*-
"""Broad-compatible Maya PySide panel template.

Copy this into generated tools when the user asks for an artist-facing UI.
Replace TOOL_NAME, TOOL_OBJECT_NAME, preview(), and apply().
"""

from __future__ import print_function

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

from maya import OpenMayaUI as omui
from maya import cmds


TOOL_NAME = "Generated Maya Tool"
TOOL_OBJECT_NAME = "GeneratedMayaToolWindow"
WINDOW = None


def maya_main_window():
    ptr = omui.MQtUtil.mainWindow()
    if ptr is None:
        return None
    return wrapInstance(long(ptr), QtWidgets.QWidget)


def current_targets():
    return cmds.ls(selection=True, long=True) or []


def preview(options):
    targets = current_targets()
    return {
        "targets": targets,
        "messages": ["Targets: {0}".format(len(targets))],
        "can_apply": bool(targets),
    }


def apply(options):
    targets = current_targets()
    if not targets:
        raise RuntimeError("Select at least one target before applying.")
    created = []
    cmds.undoInfo(openChunk=True)
    try:
        # Replace with scene edits.
        pass
    finally:
        cmds.undoInfo(closeChunk=True)
    return created


class ToolWindow(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super(ToolWindow, self).__init__(parent)
        self.setObjectName(TOOL_OBJECT_NAME)
        self.setWindowTitle(TOOL_NAME)
        self.setMinimumWidth(420)
        self._build_ui()
        self.refresh_selection()

    def _build_ui(self):
        self.setLayout(QtWidgets.QVBoxLayout())
        self.layout().setContentsMargins(10, 10, 10, 10)
        self.layout().setSpacing(8)

        self.target_label = QtWidgets.QLabel()
        self.layout().addWidget(self.target_label)

        target_row = QtWidgets.QHBoxLayout()
        self.refresh_button = QtWidgets.QPushButton("Refresh Selection")
        self.refresh_button.clicked.connect(self.refresh_selection)
        target_row.addWidget(self.refresh_button)
        target_row.addStretch()
        self.layout().addLayout(target_row)

        options_group = QtWidgets.QGroupBox("Options")
        options_layout = QtWidgets.QFormLayout(options_group)
        self.example_checkbox = QtWidgets.QCheckBox("Example option")
        options_layout.addRow(self.example_checkbox)
        self.layout().addWidget(options_group)

        self.preview_box = QtWidgets.QPlainTextEdit()
        self.preview_box.setReadOnly(True)
        self.preview_box.setMinimumHeight(96)
        self.layout().addWidget(self.preview_box)

        action_row = QtWidgets.QHBoxLayout()
        self.preview_button = QtWidgets.QPushButton("Preview")
        self.preview_button.clicked.connect(self.run_preview)
        self.apply_button = QtWidgets.QPushButton("Apply")
        self.apply_button.clicked.connect(self.run_apply)
        action_row.addWidget(self.preview_button)
        action_row.addStretch()
        action_row.addWidget(self.apply_button)
        self.layout().addLayout(action_row)

        self.log_box = QtWidgets.QPlainTextEdit()
        self.log_box.setReadOnly(True)
        self.log_box.setMinimumHeight(90)
        self.layout().addWidget(self.log_box)

    def options(self):
        return {
            "example_option": self.example_checkbox.isChecked(),
        }

    def refresh_selection(self):
        targets = current_targets()
        self.target_label.setText("Selected targets: {0}".format(len(targets)))
        self.apply_button.setEnabled(bool(targets))

    def run_preview(self):
        result = preview(self.options())
        self.preview_box.setPlainText("\n".join(result.get("messages", [])))
        self.apply_button.setEnabled(bool(result.get("can_apply")))

    def run_apply(self):
        try:
            created = apply(self.options())
        except Exception as exc:
            cmds.warning(str(exc))
            self.log_box.appendPlainText("Error: {0}".format(exc))
            return
        self.log_box.appendPlainText("Created/changed nodes: {0}".format(len(created)))
        for node in created:
            self.log_box.appendPlainText("- {0}".format(node))


def show():
    global WINDOW
    if WINDOW is not None:
        try:
            WINDOW.close()
            WINDOW.deleteLater()
        except RuntimeError:
            pass
    WINDOW = ToolWindow(parent=maya_main_window())
    WINDOW.show()
    return WINDOW


if __name__ == "__main__":
    show()
