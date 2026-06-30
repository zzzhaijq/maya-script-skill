# Rigging Recipes

Use this for controllers, constraints, IK/FK, spline IK, skinning, blendShape, rivets, follicles, attributes, and rig cleanup requests.

## Common Pattern

1. Validate selection order. Rigging tools often depend on ordered input.
2. Check existing custom attributes, constraints, joints, shapes, and names.
3. Prefix generated nodes.
4. Use one undo chunk.
5. Return created nodes and changed attributes.

## Controller Tools

Generated controller scripts should:
- Create curve shapes with clear names.
- Group controllers predictably, for example offset/zero groups.
- Provide color/shape options only when requested.
- Snap to selected targets with `cmds.xform` matrix/pivot queries.

Avoid:
- Replacing existing controller shapes without confirmation.
- Locking/hiding channels unless requested.

## Constraints and Space Switching

Use:
- `parentConstraint`, `pointConstraint`, `orientConstraint`, `scaleConstraint`
- Named enum or float attributes for switching.
- Explicit source/target validation.

Guardrails:
- Do not assume left/right naming conventions without asking.
- Keep created constraints trackable.
- If baking switch results, include time-range assumptions.

## IK / Spline IK

For IK, spline IK, ribbon, tail, rope, and vehicle helpers:
- State required joint chain order.
- Validate start/end joints.
- Create curves and controls under a generated group.
- Avoid persistent scriptJobs unless an interactive switch requires one.

## Skinning and Weights

For copy/mirror/cleanup tools:
- Check that meshes have `skinCluster`.
- Check influence existence.
- Preview source and destination meshes.
- Avoid deleting history unless requested.
- Use `cmds.copySkinWeights` for common cases; consider OpenMaya only for custom high-volume weight editing.

## BlendShape and Face Tools

- Validate target/base topology when required.
- Preserve target order.
- Do not overwrite existing blendShape aliases silently.
- Return affected blendShape node and target names.
