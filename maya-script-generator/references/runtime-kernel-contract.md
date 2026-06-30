# Runtime Kernel Contract

Use this when embedding the skill inside a Maya AI assistant plugin that calls language models at runtime. This is separate from Codex/Claude development usage: the plugin needs a compact, provider-neutral contract that can be sent to OpenAI, Claude, Gemini, local models, or other compatible chat/completion APIs.

## Runtime Boundary

The Maya plugin should treat this skill as the source of generation rules, not as executable user code.

Runtime responsibilities:
- Collect Maya context.
- Compose the model prompt from the compact runtime system prompt plus relevant reference snippets.
- Ask the language model for a structured response.
- Validate generated code before display or execution.
- Preview or dry-run medium/high risk actions.
- Execute only through the plugin's controlled runner.
- Save successful tools with manifest metadata.

Do not let the model:
- Read API keys or provider settings.
- Execute code directly.
- Modify files, shelves, menus, preferences, plugins, scriptJobs, or scriptNodes without a plugin-side confirmation step.
- Bypass static validation because the generated explanation sounds confident.

## Context Packet

Send a compact context packet with each request:

```json
{
  "maya": {
    "version": "2020",
    "python": "2.7",
    "platform": "Windows",
    "workspace": "D:/project/current"
  },
  "user_mode": "artist",
  "request_mode": "chat|generate_tool|fix_error|review_code",
  "selection": {
    "count": 3,
    "names": ["ctrl_A", "ctrl_B", "ctrl_C"],
    "types": ["transform"],
    "ordered": true
  },
  "scene": {
    "renderer": "arnold",
    "frame_range": [1, 120],
    "units": "centimeter"
  },
  "tool_defaults": {
    "maya_min": "2020",
    "maya_max": "2026",
    "ui_preference": "dialog",
    "save_to_library": false
  },
  "safety_policy": {
    "allow_execute": false,
    "require_preview_for_medium_risk": true,
    "require_confirmation_for_high_risk": true
  },
  "last_error": "",
  "conversation_summary": ""
}
```

Keep this packet small. Include only selected names and important scene facts, not the full scene.

## Model Output Envelope

Require the model to return this shape for runtime use:

```json
{
  "reply_type": "ask_clarification|plan|generate_script|review|fix_error",
  "user_message": "Short artist-readable response.",
  "assumptions": [],
  "category": "animation|modeling|rigging|rendering|fx|pipeline|misc",
  "risk": {
    "level": "low|medium|high",
    "affected_scope": [],
    "requires_preview": true,
    "requires_confirmation": false
  },
  "tool": {
    "name": "",
    "ui_type": "none|shelf|dialog|dockable_panel|assistant_panel",
    "entry_point": "run|show",
    "maya_min": "2020",
    "maya_max": "2026"
  },
  "files": [
    {
      "path": "tool_name.py",
      "language": "python",
      "content": ""
    }
  ],
  "manifest": {},
  "preview_plan": [],
  "run_instructions": [],
  "verification_steps": [],
  "rollback": []
}
```

For artist mode, `user_message`, `risk`, `preview_plan`, `verification_steps`, and `rollback` are more important than code visibility. For TD mode, include code, API choices, and diagnostics.

## Runtime Flow

1. Classify request mode and category.
2. Build the context packet.
3. Add the compact runtime system prompt from `assets/templates/runtime_system_prompt.md`.
4. Add only relevant reference excerpts: compatibility, category recipe, safety, UI, and generation contract.
5. Call the selected model provider.
6. Parse the output envelope. If parsing fails, ask the model to repair only the envelope.
7. Run static validation using `scripts/validate_generated_tool.py` on generated files.
8. Show assumptions, risk, affected scope, preview, and code according to artist/TD mode.
9. Execute only after plugin-side validation and user confirmation.
10. Save to the tool library only after preview or execution succeeds.

## Provider Abstraction

Keep model providers behind one interface:

```text
generate(messages, options) -> response_text
stream(messages, options, on_delta) -> final_response_text
```

Provider settings should include:
- provider name
- model name
- base URL
- API key reference
- timeout
- max output tokens
- temperature

Never store provider secrets in generated tools or tool manifests.

## Execution Policy

Low risk:
- May show generated script and allow run after validation.

Medium risk:
- Require preview or dry-run before apply.
- Execute scene edits inside one undo chunk.

High risk:
- Require exact target count/list and explicit confirmation.
- Prefer dry-run.
- Do not auto-run after generation.

All risk levels:
- Preserve selection when reasonable.
- Log changed nodes/files.
- Keep generated tools self-contained unless the user requested a package.
