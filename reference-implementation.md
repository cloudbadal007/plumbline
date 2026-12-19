# Reference implementation

PLUMBLINE is a framework, not a product. Any implementation that meets the controls qualifies. This page describes one open-source path.

## Gate 1 with OntoGuard and agent hooks

[OntoGuard](https://github.com/cloudbadal007/ontoguard-ai) is an open-source semantic validation layer. Its `validate(action, entity, entity_id, context)` call returns whether an action is allowed, the reason and suggested alternatives.

To use it as Gate 1:

1. **Intercept** each tool call with a pre-tool hook, MCP gateway or SDK guardrail.
2. **Map** the call to an action, entity type and entity id using a mapping file (control PL-03).
3. **Validate** with OntoGuard against the policy model.
4. **Return** the decision to the agent platform:

| OntoGuard result | Gate decision |
|---|---|
| allowed | allow |
| not allowed | deny, with reason and suggested actions |
| allowed, but approval required by policy | ask a person |
| allowed after a defined transform | allow with safer input |
| error or timeout | deny (fail closed) |

5. **Record** the decision as a PROV-O record (Gate 3).

## Gate 2

Route agent-to-agent messages through one governed tool or queue. Validate each message against the message shapes before delivery. The [Harbourline example](examples/harbourline-insurance/) shows the shapes and a working check.

## Gate 3

Write one PROV-O record per decision to an append-only store. Start with a local file; move to a triple store when you need queries across agents.

## Platform notes

- Hook field names and decision formats differ between agent platforms and change over time. Check your platform's current documentation when you build an adapter.
- Keep the policy model and the adapters separate, so one model governs every platform.
