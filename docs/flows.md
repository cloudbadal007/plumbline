# Flows and sequence diagrams

These diagrams show how the three PLUMBLINE gates behave at runtime. GitHub renders them directly.

- [Gate 1 decision logic](#gate-1-decision-logic)
- [Gate 1: allowed action](#gate-1-allowed-action)
- [Gate 1: denied action](#gate-1-denied-action)
- [Gate 1: ask a person](#gate-1-ask-a-person)
- [Gate 1: fail closed](#gate-1-fail-closed)
- [Gate 2: agent-to-agent message](#gate-2-agent-to-agent-message)
- [Gate 3: audit query](#gate-3-audit-query)

---

## Gate 1 decision logic

```mermaid
flowchart TD
    A[Agent proposes a tool call] --> M[Map to business terms<br/>action type, target, agent, principal]
    M --> C{Check against<br/>policy model}
    C -- check could not run --> D1[DENY<br/>fail closed, PL-05]
    C -- violation --> D2[DENY<br/>rule and reason returned, PL-07]
    C -- approval required --> Q{Named approver<br/>recorded?}
    Q -- no --> ASK[ASK A PERSON<br/>PL-06]
    Q -- yes --> OK
    C -- no findings --> OK[ALLOW]
    OK --> T{Safer-input<br/>transform defined?}
    T -- yes --> SAFE[ALLOW with safer input]
    T -- no --> RUN[Tool runs]
    SAFE --> RUN
    D1 --> E[(Gate 3: evidence store)]
    D2 --> E
    ASK --> E
    RUN --> E
```

## Gate 1: allowed action

```mermaid
sequenceDiagram
    autonumber
    participant Ag as AI agent
    participant G1 as Gate 1
    participant PM as Policy model
    participant Sys as System of record
    participant Ev as Evidence store

    Ag->>G1: Tool call: update address for customer 1042
    G1->>G1: Map to UpdateAddress on PostalAddress, actor, principal
    G1->>PM: Validate request (policy version 2026.12.0)
    PM-->>G1: No findings
    G1->>Sys: Execute update
    Sys-->>G1: Success
    G1->>Ev: Record ALLOW, rule set, policy version, principal
    G1-->>Ag: Result
```

## Gate 1: denied action

The article's scenario: an address-change agent tries to change bank details.

```mermaid
sequenceDiagram
    autonumber
    participant Ag as Address agent
    participant G1 as Gate 1
    participant PM as Policy model
    participant Ev as Evidence store

    Ag->>G1: Tool call: update payment details for customer 1042
    G1->>G1: Map to UpdatePaymentDetails on PaymentDetails
    G1->>PM: Validate request
    PM-->>G1: Violation HL-R1: role does not permit this action
    G1->>Ev: Record DENY with HL-R1 and policy version
    G1-->>Ag: Denied: HL-R1, reason, permitted alternatives
    Note over Ag,G1: The system of record is never called
```

## Gate 1: ask a person

```mermaid
sequenceDiagram
    autonumber
    participant Ag as Payments agent
    participant G1 as Gate 1
    participant PM as Policy model
    participant P as Named approver
    participant Sys as System of record
    participant Ev as Evidence store

    Ag->>G1: Tool call: update payment details
    G1->>PM: Validate request
    PM-->>G1: Warning HL-R3: approval required
    G1->>Ev: Record ASK, awaiting approval
    G1->>P: Approval request with action, target and reason
    alt Approved
        P-->>G1: Approve
        G1->>Sys: Execute update
        G1->>Ev: Record ALLOW with approver and time
        G1-->>Ag: Result
    else Rejected
        P-->>G1: Reject
        G1->>Ev: Record DENY with approver and time
        G1-->>Ag: Denied by approver
    end
```

## Gate 1: fail closed

```mermaid
sequenceDiagram
    autonumber
    participant Ag as AI agent
    participant G1 as Gate 1
    participant PM as Policy model
    participant Ev as Evidence store

    Ag->>G1: Tool call
    G1->>PM: Validate request
    PM--xG1: Error or timeout
    G1->>Ev: Record DENY: check could not run
    G1-->>Ag: Denied (fail closed)
```

## Gate 2: agent-to-agent message

```mermaid
sequenceDiagram
    autonumber
    participant A as Claims agent
    participant G2 as Gate 2 (governed channel)
    participant MS as Message shapes
    participant B as Payments agent
    participant Ev as Evidence store

    A->>G2: Message (JSON-LD)
    G2->>G2: Convert to RDF
    G2->>MS: Validate sender, recipient, intent, subject, content
    alt Conforms
        MS-->>G2: No findings
        G2->>B: Deliver message
        G2->>Ev: Record ALLOW
    else Opaque payload or unknown intent
        MS-->>G2: Violation PL-10
        G2->>Ev: Record DENY with findings
        G2-->>A: Rejected: not in the agreed vocabulary
    end
```

## Gate 3: audit query

```mermaid
sequenceDiagram
    autonumber
    participant Au as Auditor
    participant Ev as Evidence store
    participant PM as Policy model (versioned)

    Au->>Ev: SPARQL: all decisions on payment-details-1042
    Ev-->>Au: Records: agent, principal, decision, rule, policy version
    Au->>PM: Fetch policy at version 2026.12.0
    PM-->>Au: Rules in force at the time
    Au->>Au: Replay decision and compare (PL-13)
```
