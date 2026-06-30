# Pipeline And Misc Recipes

Use this for batch utilities, scene cleanup, file tools, namespace cleanup, project folders, packaging, malware/suspicious-node scans, and small one-off helpers.

## Common Pattern

1. Prefer read-only report first.
2. Add an `apply` or `dry_run=False` switch only after preview.
3. Scope operations to current selection or current workspace when possible.
4. Never operate outside the workspace without explicit user-provided paths.

## Scene Cleanup

For unknown nodes, namespaces, duplicate names, or bad scene data:
- Report findings first.
- Provide counts and node names.
- Delete only after confirmation.
- Keep a created/removed list for audit.

## File Utilities

For packaging, relinking, import/export, and open-folder helpers:
- Query `cmds.workspace(query=True, rootDirectory=True)`.
- Normalize paths with `os.path`.
- Preview all source and destination paths.
- Avoid shell commands unless explicitly requested.

## External Executables

The studied corpus includes external `.exe` utilities. Do not generate wrappers around external executables unless the user provides the executable path and confirms the security implications.

## Suspicious Script Scans

For scan tools:
- Read files only by default.
- Report matched patterns, line numbers, and paths.
- Do not auto-delete files.
- Quarantine/move/delete only after confirmation.

## Small Helpers

Examples: random selection, lock objects to curves, reset attributes, open project folder.

Keep these scripts tiny:
- Validate selection.
- Perform one task.
- Print result.
- Avoid UI unless options are needed.
