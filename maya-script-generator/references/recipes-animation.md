# Animation Recipes

Use this for keyframe, bake, constraint, camera, playblast, HUD, parenting, spring, overlap, and particle animation requests.

## Common Pattern

1. Validate selected transforms or controls.
2. Read time range from playback options unless the user supplies one.
3. Preview affected channels, constraints, keys, or generated nodes.
4. Open one undo chunk for scene edits.
5. Create new helper nodes with a prefix, or modify existing animation only after confirmation.
6. Return affected nodes and time range.

## Keyframe and Bake Tools

Prefer:
- `cmds.playbackOptions(query=True, minTime=True/maxTime=True)`
- `cmds.keyframe`, `cmds.setKeyframe`, `cmds.cutKey`, `cmds.copyKey`, `cmds.pasteKey`
- `cmds.bakeResults` for final baking.

Guardrails:
- Do not delete animation curves unless the user explicitly asks.
- Preserve existing driven keys and constraints unless the task is a bake/freeze operation.
- If offsetting keys, state whether the tool affects selected controls, selected channels, or all keyable channels.

## Parent / Constraint Animation

Useful for tools like re-parenting, space switching, foot pinning, and camera clone helpers.

Generate:
- Source and target validation.
- Constraint creation with unique names.
- Optional bake step.
- Cleanup of only created constraints.

Avoid:
- Hidden permanent constraints without a created-node list.
- Whole-rig traversal from vague input.

## Playblast and HUD

Generated playblast tools should:
- Query current camera and timeline.
- Use a user-chosen output path or Maya workspace path.
- Provide a dry-run path preview.
- Avoid overwriting without confirmation.

HUD or shot-mask tools should:
- Use unique node/script names.
- Provide a cleanup function.
- Avoid persistent scriptNodes unless explicitly requested.

## Spring / Overlap / Expression Tools

Use generated expressions only when a node-network or key bake is not simpler.

When generating expressions:
- Use readable names and a prefix.
- Store created expression node names.
- Provide a delete/cleanup function.
- State evaluated attributes and frame dependencies.
