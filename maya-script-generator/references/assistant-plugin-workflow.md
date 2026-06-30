# AI Assistant Plugin Workflow

Use this when generating or reviewing the larger Maya AI assistant plugin, not just one generated script.

## Product Modes

Artist mode:
- Hide code by default.
- Show request, assumptions, safety, preview, result, and save actions.
- Use plain language and short button labels.
- Offer `Explain` and `Undo` rather than raw stack traces.

TD mode:
- Show generated code, diffs, API choices, prompt context, and logs.
- Allow editing before run.
- Offer export as `.py`, shelf command, module, or tool-library entry.

The plugin should let users switch modes without changing the generated tool itself.

## Main Navigation

Recommended left navigation:
- `对话`: general Maya help and iteration.
- `生成工具`: structured tool creation flow.
- `工具库`: saved generated tools.
- `历史`: prompts, generated versions, run results.
- `设置`: provider/model, API key storage, default Maya version, safety policy.

Do not overload one chat screen with every control. The user should know whether they are asking, generating, testing, saving, or configuring.

## Generate Tool Flow

1. Prompt: user describes a tool.
2. Clarify: assistant states assumptions and asks only for missing high-risk information.
3. Plan: show category, target selection, UI type, risk level.
4. Generate: produce code and metadata.
5. Preview: static risk scan plus optional dry-run in Maya.
6. Test Run: run in one undo chunk or dry-run.
7. Save: add to tool library only after user confirmation.
8. Iterate: keep version history and allow rollback.

Visible buttons by stage:
- Prompt: `生成方案`
- Plan: `生成代码`, `修改需求`
- Code: `预览影响`, `查看代码`
- Preview: `测试运行`, `返回修改`
- Test: `保存到工具库`, `撤销本次运行`

## Generated Result Panel

For each generated tool, show:
- Title and category.
- Short purpose.
- Required selection.
- Risk badge: low / medium / high.
- Affected scope: selected nodes, scene-wide, files, plugins, shelves.
- Buttons: `预览影响`, `测试运行`, `保存到工具库`.
- Advanced foldout: code, imports, API references, safety findings.

## Tool Library

Tool cards should show:
- Name, category, last run, version, risk level.
- Tags: animation, modeling, rigging, rendering, pipeline.
- Entry point and Maya version compatibility.
- Primary action: `运行`.
- Secondary actions: `编辑`, `复制`, `显示文件`, `查看历史`.
- Destructive action: `删除工具`, separated and confirmed.

Tool metadata should include:

```json
{
  "name": "Batch Renamer",
  "category": "modeling",
  "version": "1.0.0",
  "maya_min": "2020",
  "maya_max": "2026",
  "entry_point": "show",
  "ui_type": "dialog",
  "risk": "medium",
  "description": "Preview and apply batch object renames.",
  "created_nodes_prefix": "",
  "requires_selection": true
}
```

## Settings UX

Settings should separate:
- Model/provider settings.
- Maya generation defaults.
- Safety policy.
- Tool library location.
- API keys/secrets.

Never store API keys in generated tool code. Keep secrets in the assistant plugin settings layer, not in saved generated scripts.

## Safety UX

Show safety as concrete scope, not generic fear:
- `Will rename 24 selected transforms.`
- `Will export 8 files to D:/project/cache.`
- `Will load plugin: mtoa.`
- `Will delete 3 generated helper nodes.`

For high-risk actions:
- Require explicit confirmation.
- Show the exact target list or count.
- Offer dry-run where possible.
