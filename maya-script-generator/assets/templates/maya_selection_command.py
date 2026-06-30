# -*- coding: utf-8 -*-
"""Broad-compatible Maya selection command template."""

from __future__ import print_function

from maya import cmds


TOOL_NAME = "Generated Selection Command"
TOOL_PREFIX = "genTool"


def get_targets():
    targets = cmds.ls(selection=True, long=True) or []
    if not targets:
        raise RuntimeError("Select at least one target before running {0}.".format(TOOL_NAME))
    return targets


def preview():
    targets = get_targets()
    return {
        "targets": targets,
        "messages": ["Targets: {0}".format(len(targets))],
        "can_apply": True,
    }


def apply():
    targets = get_targets()
    created = []
    previous_selection = cmds.ls(selection=True, long=True) or []

    cmds.undoInfo(openChunk=True)
    try:
        for target in targets:
            # Replace with the requested operation.
            print("Would process: {0}".format(target))
        return created
    finally:
        if previous_selection:
            cmds.select(previous_selection, replace=True)
        cmds.undoInfo(closeChunk=True)


def run(dry_run=False):
    if dry_run:
        result = preview()
        for message in result["messages"]:
            print(message)
        return result
    return apply()


if __name__ == "__main__":
    run(dry_run=True)
