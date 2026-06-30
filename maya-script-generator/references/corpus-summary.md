# Corpus Summary

This reference summarizes the studied Maya tool collection. Use it as evidence for common user needs and old-tool patterns, not as source code to copy.

## Scope

Scanned root:
`G:\教程\劲爆羊工具盒5典藏免费版_4.3.22\MST5_2023_02_22_22_49_33\resource\tools`

Script files:
- Total `.py` / `.mel`: 774
- `.py`: 516
- `.mel`: 258

Category counts from launcher paths:
- Shared libraries / uncategorized resources: 568
- Rigging: 72
- Modeling: 56
- Animation: 38
- Rendering: 17
- Misc / pipeline: 15
- FX: 6
- Model: 1
- Asset: 1

The collection uses a launcher pattern: category folders contain entry scripts, while shared scripts/icons/plugins live under `MST_DATA`. For generated tools, keep the useful idea of explicit launchers, but prefer modern metadata and clear entry points instead of implicit shared-folder coupling.

For future collections, use `scripts/build_maya_script_index.py` to create a per-file JSONL index before updating this summary. Keep the generated index outside the skill unless the user explicitly asks to version it; the skill should store distilled patterns, not hundreds of copied script records.

## High-Frequency Commands

Top command patterns:
- Attribute edits: `setAttr`, `getAttr`, `addAttr`
- Node connections: `connectAttr`, `listConnections`
- UI: `window`, `button`, `textField`, `formLayout`, `columnLayout`, `intSliderGrp`, `checkBox`
- Scene traversal: `ls`, `select`, `listRelatives`, `objExists`, `nodeType`
- Transforms/modeling: `xform`, `polyEvaluate`, `polyListComponentConversion`, `polyEditUV`
- Rigging: `joint`, `skinCluster`, `parentConstraint`
- Persistence/risk: `file`, `optionVar`, `scriptJob`, `delete`, `eval`

Implication for generation:
- Default to small `cmds` tools with strong selection checks.
- UI-heavy tools should separate UI from scene logic.
- Any file, plugin, delete, scriptJob, scriptNode, or eval behavior must be gated and documented.

## Risk Patterns Seen

Common risky patterns:
- `delete` / `deleteUI`
- `cmds.file` / MEL `file -`
- `sysFile`
- `os.remove` / `shutil.rmtree`
- `eval`
- `scriptJob` / `scriptNode`
- `loadPlugin` / `unloadPlugin`

Generated scripts should improve on these patterns:
- Use dry-run previews for files and batch changes.
- Track created nodes and jobs.
- Avoid `eval` when direct Python calls are available.
- Confirm plugin availability before loading.
- Include rollback notes.

## Representative Needs

Animation:
- Mirror/retime/bake animation, camera/playblast HUDs, spring/overlap helpers, constraints and parenting.

Modeling:
- Speed modeling helpers, UV and texture path tools, tread/mechanical generators, component selection, mesh cleanup.

Rigging:
- Controller creation, skin cleanup, skin weight copy/mirror, IK/spline IK helpers, face/vehicle/control rig utilities.

Rendering:
- AOV tools, material conversion, light creation, normal baking, texture path management.

Pipeline / misc:
- Rename shaders/textures, scan suspicious files, package/open project folders, namespace cleanup, random placement, object locking to curves.

FX:
- Lightning, curve extraction, camera cloning, curve pivots, hair/curve helpers.
