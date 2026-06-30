# -*- coding: utf-8 -*-
"""Broad-compatible Maya texture relink preview panel template."""

from __future__ import print_function

import os

try:
    from PySide2 import QtWidgets
    from shiboken2 import wrapInstance
except ImportError:
    from PySide6 import QtWidgets
    from shiboken6 import wrapInstance

try:
    long
except NameError:
    long = int

from maya import OpenMayaUI as omui
from maya import cmds


TOOL_NAME = "Texture Relink Preview"
TOOL_OBJECT_NAME = "TextureRelinkPreviewWindow"
WINDOW = None


def maya_main_window():
    ptr = omui.MQtUtil.mainWindow()
    if ptr is None:
        return None
    return wrapInstance(long(ptr), QtWidgets.QWidget)


def file_nodes():
    return cmds.ls(type="file") or []


def scan_texture_paths(search_root):
    rows = []
    for node in file_nodes():
        old_path = cmds.getAttr(node + ".fileTextureName") or ""
        file_name = os.path.basename(old_path)
        new_path = os.path.join(search_root, file_name) if file_name else ""
        state = "found" if new_path and os.path.exists(new_path) else "missing"
        rows.append((node, old_path, new_path, state))
    return rows


def apply_relinks(rows):
    changed = []
    cmds.undoInfo(openChunk=True)
    try:
        for node, _old_path, new_path, state in rows:
            if state == "found":
                cmds.setAttr(node + ".fileTextureName", new_path, type="string")
                changed.append(node)
        return changed
    finally:
        cmds.undoInfo(closeChunk=True)


class TextureRelinkWindow(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super(TextureRelinkWindow, self).__init__(parent)
        self.setObjectName(TOOL_OBJECT_NAME)
        self.setWindowTitle(TOOL_NAME)
        self.setMinimumWidth(760)
        self._rows = []
        self._build_ui()

    def _build_ui(self):
        self.setLayout(QtWidgets.QVBoxLayout())
        self.layout().setContentsMargins(10, 10, 10, 10)
        self.layout().setSpacing(8)

        path_row = QtWidgets.QHBoxLayout()
        self.root_field = QtWidgets.QLineEdit(cmds.workspace(query=True, rootDirectory=True))
        self.browse_button = QtWidgets.QPushButton("Browse")
        self.browse_button.clicked.connect(self.browse_root)
        path_row.addWidget(self.root_field)
        path_row.addWidget(self.browse_button)
        self.layout().addLayout(path_row)

        self.table = QtWidgets.QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["File Node", "Current Path", "New Path", "Status"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.layout().addWidget(self.table)

        action_row = QtWidgets.QHBoxLayout()
        self.preview_button = QtWidgets.QPushButton("Preview Relink")
        self.apply_button = QtWidgets.QPushButton("Apply Relink")
        self.preview_button.clicked.connect(self.preview_relink)
        self.apply_button.clicked.connect(self.apply_relink)
        action_row.addWidget(self.preview_button)
        action_row.addStretch()
        action_row.addWidget(self.apply_button)
        self.layout().addLayout(action_row)

        self.log = QtWidgets.QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setMinimumHeight(80)
        self.layout().addWidget(self.log)
        self.apply_button.setEnabled(False)

    def browse_root(self):
        path = QtWidgets.QFileDialog.getExistingDirectory(self, "Choose Texture Folder", self.root_field.text())
        if path:
            self.root_field.setText(path)

    def preview_relink(self):
        root = self.root_field.text()
        self._rows = scan_texture_paths(root)
        self.table.setRowCount(len(self._rows))
        relinkable = 0
        for row_index, row in enumerate(self._rows):
            for col, value in enumerate(row):
                self.table.setItem(row_index, col, QtWidgets.QTableWidgetItem(value))
            if row[3] == "found":
                relinkable += 1
        self.apply_button.setEnabled(relinkable > 0)
        self.log.appendPlainText("Found {0} relinkable texture(s).".format(relinkable))

    def apply_relink(self):
        if not self._rows:
            self.preview_relink()
        reply = QtWidgets.QMessageBox.question(
            self,
            "Confirm Relink",
            "Relink {0} file node(s)?".format(len([r for r in self._rows if r[3] == "found"])),
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
        )
        if reply != QtWidgets.QMessageBox.Yes:
            return
        changed = apply_relinks(self._rows)
        self.log.appendPlainText("Relinked {0} file node(s).".format(len(changed)))


def show():
    global WINDOW
    if WINDOW is not None:
        try:
            WINDOW.close()
            WINDOW.deleteLater()
        except RuntimeError:
            pass
    WINDOW = TextureRelinkWindow(parent=maya_main_window())
    WINDOW.show()
    return WINDOW


if __name__ == "__main__":
    show()
