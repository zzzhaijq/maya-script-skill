# -*- coding: utf-8 -*-
"""Broad-compatible Maya animation bake command template."""

from __future__ import print_function

from maya import cmds


TOOL_NAME = "Animation Bake Command"


def selected_targets():
    targets = cmds.ls(selection=True, long=True, transforms=True) or []
    if not targets:
        raise RuntimeError("Select transforms or controls to bake.")
    return targets


def playback_range():
    start = cmds.playbackOptions(query=True, minTime=True)
    end = cmds.playbackOptions(query=True, maxTime=True)
    return start, end


def preview(start=None, end=None):
    targets = selected_targets()
    if start is None or end is None:
        start, end = playback_range()
    return {
        "targets": targets,
        "start": start,
        "end": end,
        "message": "Will bake {0} target(s) from {1} to {2}.".format(len(targets), start, end),
    }


def run(start=None, end=None, sample_by=1):
    data = preview(start=start, end=end)
    cmds.undoInfo(openChunk=True)
    try:
        cmds.bakeResults(
            data["targets"],
            time=(data["start"], data["end"]),
            sampleBy=sample_by,
            simulation=True,
            preserveOutsideKeys=True,
            sparseAnimCurveBake=False,
            disableImplicitControl=True,
        )
        return data["targets"]
    finally:
        cmds.undoInfo(closeChunk=True)


if __name__ == "__main__":
    print(preview()["message"])
