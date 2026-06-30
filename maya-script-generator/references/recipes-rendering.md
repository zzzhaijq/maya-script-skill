# Rendering Recipes

Use this for material, texture path, light, AOV, bake, render-layer, Arnold, Redshift, and renderer utility requests.

## Common Pattern

1. Confirm renderer when renderer-specific commands are needed.
2. Check plugin availability before loading or creating renderer nodes.
3. Preview affected materials, lights, textures, AOVs, or files.
4. Avoid global scene relinking without confirmation.

## Materials and Shading

Prefer:
- `cmds.shadingNode`
- `cmds.sets`
- `cmds.connectAttr`
- `cmds.listConnections`
- `cmds.getAttr` / `cmds.setAttr`

Guardrails:
- Preserve existing shading group assignments.
- For material conversion, create new materials first and preview mapping.
- Do not delete old materials unless the user asks.

## Texture Paths

Texture/file tools must:
- List file nodes and current paths.
- Preview missing paths or proposed replacements.
- Use dry-run by default.
- Confirm before copying, renaming, deleting, or relinking files.

## Lights

Generated light tools should:
- Create a named group.
- Use selected objects for placement only if specified.
- Avoid changing render globals unless requested.
- Return created light transforms and shapes.

## AOV and Renderer Tools

For Arnold/Redshift AOV helpers:
- Check renderer/plugin first.
- Use renderer-specific node names only after confirmation.
- Keep AOV creation idempotent: check whether an AOV already exists.
- Report created/updated AOVs.

## Baking

Normal/map baking tools should:
- Require explicit high/low selection order.
- Validate output path.
- Avoid overwriting maps without confirmation.
- State renderer dependency.
