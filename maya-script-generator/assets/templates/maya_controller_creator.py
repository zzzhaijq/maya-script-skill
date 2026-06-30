# -*- coding: utf-8 -*-
"""Broad-compatible Maya controller creation command template."""

from __future__ import print_function

from maya import cmds


TOOL_NAME = "Controller Creator"
TOOL_PREFIX = "ctrlTool"


def selected_targets():
    targets = cmds.ls(selection=True, long=True, transforms=True) or []
    if not targets:
        raise RuntimeError("Select one or more transform targets.")
    return targets


def create_circle_controller(target, radius=1.0):
    short_name = target.rsplit("|", 1)[-1]
    ctrl = cmds.circle(name="{0}_{1}_CTRL".format(TOOL_PREFIX, short_name), normal=(0, 1, 0), radius=radius)[0]
    zero = cmds.group(ctrl, name="{0}_{1}_ZERO".format(TOOL_PREFIX, short_name))
    matrix = cmds.xform(target, query=True, worldSpace=True, matrix=True)
    cmds.xform(zero, worldSpace=True, matrix=matrix)
    return zero, ctrl


def preview():
    targets = selected_targets()
    return ["Will create one zero group and circle controller for each selected transform: {0}".format(len(targets))]


def run(radius=1.0):
    targets = selected_targets()
    created = []
    cmds.undoInfo(openChunk=True)
    try:
        for target in targets:
            zero, ctrl = create_circle_controller(target, radius=radius)
            created.extend([zero, ctrl])
        cmds.select([item for item in created if item.endswith("_CTRL")], replace=True)
        return created
    finally:
        cmds.undoInfo(closeChunk=True)


if __name__ == "__main__":
    print("\n".join(preview()))
