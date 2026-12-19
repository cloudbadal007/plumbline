# Reference architecture

The agent stays a black box. What changes is that it can only reach systems and other agents through gates, every gate checks the same policy model, and every decision lands in one evidence store.

```mermaid
flowchart TB
    PM["Policy model<br/>(OWL + SHACL, versioned)"]
    A["AI agent<br/>(reasoning not readable)"]
    subgraph G["PLUMBLINE gates"]
        G1["Gate 1: before action<br/>allow · deny · ask a person · make safer"]
        G2["Gate 2: between agents<br/>shared vocabulary only"]
    end
    S["Systems and data"]
    O["Other agents"]
    E["Gate 3: evidence store<br/>who · what · on whose behalf · which rule · which version"]

    PM -. every check uses it .-> G
    A --> G1 --> S
    A --> G2 --> O
    G --> E
```

## Components

### Policy model

The single formal reference. It holds:

- **Business concepts:** customers, accounts, claims, payment details, and how they relate.
- **Roles and agents:** which agent acts in which role, on whose behalf.
- **Actions:** the operations agents can request, typed by what they touch.
- **Rules:** which roles may perform which actions on which concepts, under which conditions, and which actions need a person.

Write it with the GROUND Ontology Method or any method that produces OWL and SHACL. Keep it in version control.

### Gate 1: before action

1. **Map** the tool call to business terms: action type, target object, acting agent and role, principal.
2. **Check** it against the policy model.
3. **Decide:** allow; deny with the rule and a reason; ask a person; or allow with a safer input (for example, a field removed).
4. **Fail closed:** if the check can't run, the action doesn't run.

### Gate 2: between agents

1. All agent-to-agent traffic goes through one governed channel.
2. Each message is converted to RDF and validated against message shapes: known sender and recipient, an intent from a closed list, a subject of a known type, typed content.
3. Non-conforming messages, including opaque encodings, are rejected and recorded.

### Gate 3: evidence store

An append-only store of decision records in an open provenance format (W3C PROV-O). Each record links the action, the agent, the principal, the rule, the decision and the policy version. Store hashes of payloads by default; capture raw content only where policy allows it.

## Where the gates live

Agent platforms already expose interception points:

- **Pre- and post-tool hooks** in agent harnesses
- **MCP gateways** in front of tool servers
- **SDK guardrails** and middleware in agent frameworks
- **API gateways** in front of systems of record

PLUMBLINE doesn't depend on any one of them. Use the same policy model behind every interception point, so one set of rules governs every agent and vendor.

## Deployment notes

- Cache compiled shapes; keep per-check graphs small.
- Start in record-only mode to measure what would be blocked.
- Lock gate configuration and record changes to it (control PL-09).
