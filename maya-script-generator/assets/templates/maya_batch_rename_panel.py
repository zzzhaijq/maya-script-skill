# -*- coding: utf-8 -*-
"""Broad-compatible Maya batch rename panel template."""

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


TOOL_NAME = "Batch Rename Preview"
TOOL_OBJECT_NAME = "BatchRenamePreviewWindow"
WINDOW = None


def maya_main_window():
    ptr = omui.MQtUtil.mainWindow()
    if ptr is None:
        return None
    return wrapInstance(long(ptr), QtWidgets.QWidget)


def selected_transforms():
    return cmds.ls(selection=True, long=True, transforms=True) or []


def build_rename_pairs(prefix, start_index, padding):
    targets = selected_transforms()
    if not targets:
        raise RuntimeError("Select transforms before previewing rename.")

    pairs = []
    seen = set()
    for offset, full_name in enumerate(targets):
        short_name = full_name.rsplit("|", 1)[-1]
        new_name = "{0}_{1:0{2}d}".format(prefix, start_index + offset, padding)
        if new_name in seen or cmds.objExists(new_name):
            pairs.append((short_name, new_name, "duplicate"))
        else:
            pairs.append((short_name, new_name, "ok"))
            seen.add(new_name)
    return pairs


def apply_pairs(pairs):
    if any(state != "ok" for _old, _new, state in pairs):
        raise RuntimeError("Resolve duplicate names before applying.")

    renamed = []
    cmds.undoInfo(openChunk=True)
    try:
        for old_name, new_name, _state in pairs:
            if cmds.objExists(old_name):
                renamed.append((old_name, cmds.rename(old_name, new_name)))
        return renamed
    finally:
        cmds.undoInfo(closeChunk=True)


class BatchRenameWindow(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super(BatchRenameWindow, self).__init__(parent)
        self.setObjectName(TOOL_OBJECT_NAME)
        self.setWindowTitle(TOOL_NAME)
        self.setMinimumWidth(520)
        self._pairs = []
        self._build_ui()
        self.refresh_selection()

    def _build_ui(self):
        self.setLayout(QtWidgets.QVBoxLayout())
        self.layout().setContentsMargins(10, 10, 10, 10)
        self.layout().setSpacing(8)

        self.selection_label = QtWidgets.QLabel()
        self.layout().addWidget(self.selection_label)

        form = QtWidgets.QFormLayout()
        self.prefix_field = QtWidgets.QLineEdit("asset")
        self.start_spin = QtWidgets.QSpinBox()
        self.start_spin.setRange(0, 999999)
        self.start_spin.setValue(1)
        self.padding_spin = QtWidgets.QSpinBox()
        self.padding_spin.setRange(1, 6)
        self.padding_spin.setValue(3)
        form.addRow("Prefix", self.prefix_field)
        form.addRow("Start", self.start_spin)
        form.addRow("Padding", self.padding_spin)
        self.layout().addLayout(form)

        self.table = QtWidgets.QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Current", "New", "Status"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.layout().addWidget(self.table)

        action_row = QtWidgets.QHBoxLayout()
        self.refresh_button = QtWidgets.QPushButton("Refresh Selection")
        self.preview_button = QtWidgets.QPushButton("Preview Rename")
        self.apply_button = QtWidgets.QPushButton("Apply Rename")
        self.refresh_button.clicked.connect(self.refresh_selection)
        self.preview_button.clicked.connect(self.preview_rename)
        self.apply_button.clicked.connect(self.apply_rename)
        action_row.addWidget(self.refresh_button)
        action_row.addWidget(self.preview_button)
        action_row.addStretch()
        action_row.addWidget(self.apply_button)
        self.layout().addLayout(action_row)

        self.log = QtWidgets.QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setMinimumHeight(80)
        self.layout().addWidget(self.log)

    def refresh_selection(self):
        count = len(selected_transforms())
        self.selection_label.setText("Selected transforms: {0}".format(count))
        self.apply_button.setEnabled(False)

    def preview_rename(self):
        try:
            self._pairs = build_rename_pairs(
                self.prefix_field.text(),
                self.start_spin.value(),
                self.padding_spin.value(),
            )
        except Exception as exc:
            cmds.warning(str(exc))
            self.log.appendPlainText("Error: {0}".format(exc))
            return

        self.table.setRowCount(len(self._pairs))
        has_error = False
        for row, pair in enumerate(self._pairs):
            for col, value in enumerate(pair):
                self.table.setItem(row, col, QtWidgets.QTableWidgetItem(value))
            if pair[2] != "ok":
                has_error = True
        self.apply_button.setEnabled(not has_error and bool(self._pairs))
        self.log.appendPlainText("Previewed {0} rename(s).".format(len(self._pairs)))

    def apply_rename(self):
        if not self._pairs:
            self.preview_rename()
        reply = QtWidgets.QMessageBox.question(
            self,
            "Confirm Rename",
            "Rename {0} selected transform(s)?".format(len(self._pairs)),
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
        )
        if reply != QtWidgets.QMessageBox.Yes:
            return
        try:
            renamed = apply_pairs(self._pairs)
        except Exception as exc:
            cmds.warning(str(exc))
            self.log.appendPlainText("Error: {0}".format(exc))
            return
        self.log.appendPlainText("Renamed {0} transform(s).".format(len(renamed)))
        self.refresh_selection()


def show():
    global WINDOW
    if WINDOW is not None:
        try:
            WINDOW.close()
            WINDOW.deleteLater()
        except RuntimeError:
            pass
    WINDOW = BatchRenameWindow(parent=maya_main_window())
    WINDOW.show()
    return WINDOW


if __name__ == "__main__":
    show()
