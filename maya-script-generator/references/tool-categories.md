# Tool Categories

Use these categories to infer the user's intent and select the right Maya APIs. A request can belong to multiple categories; pick the smallest useful scope.

## Animation

Typical requests:
- Bake object, vertex, particle, camera, or constraint animation.
- Offset, mirror, reduce, filter, or retime keyframes.
- Generate expressions, motion trails, overlap, spring, camera shake, playblast HUDs, or pose tools.

Prefer:
- `cmds.keyframe`, `cmds.cutKey`, `cmds.copyKey`, `cmds.pasteKey`, `cmds.bakeResults`
- `cmds.currentTime`, `cmds.playbackOptions`, `cmds.setKeyframe`
- Careful selection and time-range handling.

Watch:
- Do not delete existing animation curves without an explicit backup plan.
- ScriptJobs for animation helpers must be named, tracked, and removable.

## Modeling and UV

Typical requests:
- Rename, select, duplicate, mirror, combine, split, transfer UVs, find triangles/ngons, detect bad normals, create curves or mesh strips.
- Batch import/export OBJ/FBX/Alembic.

Prefer:
- `cmds.ls`, `cmds.listRelatives`, `cmds.polyEvaluate`, `cmds.polyInfo`
- `cmds.polyListComponentConversion`, `cmds.polyUVSet`, `cmds.transferAttributes`
- OpenMaya API 2.0 for high-volume mesh iteration.

Watch:
- Preserve selection when possible.
- Validate component type before operating.
- Use explicit export paths and dry-run summaries for batch file operations.

## Rigging and Skinning

Typical requests:
- Create joints, controllers, constraints, IK/FK switching, ribbons, rivets, follicles, skin weight copy/mirror, blendShape helpers.

Prefer:
- `cmds.joint`, `cmds.ikHandle`, `cmds.parentConstraint`, `cmds.orientConstraint`, `cmds.pointConstraint`
- `cmds.skinCluster`, `cmds.copySkinWeights`, `cmds.blendShape`, `cmds.addAttr`, `cmds.connectAttr`

Watch:
- Never overwrite controller shapes, constraints, or custom attributes without checking existence.
- Name generated nodes with a prefix and return a list of created nodes.
- Include undo and cleanup instructions.

## Rendering and Shading

Typical requests:
- Create lights, replace material types, manage file texture paths, bake maps, refresh textures, render test frames.

Prefer:
- `cmds.shadingNode`, `cmds.sets`, `cmds.connectAttr`, `cmds.listConnections`
- Renderer-specific commands only after confirming renderer availability.

Watch:
- Do not relink file textures globally without a preview list.
- Plugin-dependent render features must check `cmds.pluginInfo`.

## FX and Dynamics

Typical requests:
- Particles, emitters, curve growth, tornado/explosion effects, nCloth helpers, dynamic chains.

Prefer:
- Create isolated test nodes with clear prefixes.
- Expose user-facing attributes through `cmds.addAttr`.

Watch:
- Expressions and scriptNodes need readable names and cleanup notes.
- Avoid scene-wide dynamics settings unless requested.

## Pipeline and Misc

Typical requests:
- Open project folders, package scenes, fix namespaces, clean unknown nodes, recover windows, set HUDs, batch file utilities.

Prefer:
- Pure Python file handling for external files, with previews.
- Maya project paths from `cmds.workspace`.

Watch:
- File deletion, rename, copy, export, import, and plugin loading are high-risk.
- Require confirmation for operations outside the current workspace.
