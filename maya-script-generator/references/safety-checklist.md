# Safety Checklist

Use this before returning or executing any generated Maya script.

## Risk Levels

Low:
- Reads selection, creates temporary UI, lists objects, reports scene data.

Medium:
- Creates nodes, attributes, keys, constraints, materials, lights, expressions, or scriptJobs.

High:
- Deletes or renames scene nodes.
- Writes, deletes, renames, imports, exports, or overwrites files.
- Loads/unloads plugins.
- Modifies shelves, menus, user preferences, workspaces, namespaces, references, scriptNodes, or persistent scriptJobs.
- Runs `eval`, shell commands, network calls, or external executables.

## Required Checks

- State whether the script reads only, creates new data, modifies existing data, or deletes data.
- Validate selection count and node/component type.
- Use `cmds.undoInfo(openChunk=True)` for multi-step scene edits.
- Preserve selection when reasonable.
- Return or print a list of changed nodes/files.
- Provide rollback notes.

## Guardrails

Avoid:
- Bare `except: pass`
- Whole-scene edits from vague requests.
- Hardcoded absolute paths unless supplied by the user.
- Deleting by wildcard.
- Creating untracked scriptJobs.
- Persistent scriptNodes without a user-visible reason.
- `eval` for generated strings when direct API calls can do the job.
- Internet requests from Maya tools unless explicitly requested.

Require explicit confirmation before:
- `cmds.delete` on user scene nodes.
- `os.remove`, `shutil.rmtree`, `sysFile -delete`, or folder cleanup.
- Batch export/import outside the Maya project.
- Plugin load/unload.
- Shelf/menu installation.

## File Operations

For file tools, include a dry-run mode by default:

```python
def apply_changes(paths, dry_run=True):
    planned = []
    for path in paths:
        planned.append(path)
        if not dry_run:
            # perform the write after validation
            pass
    return planned
```

Never assume the current workspace is safe for writes. Query and display it:

```python
workspace_root = cmds.workspace(query=True, rootDirectory=True)
```
