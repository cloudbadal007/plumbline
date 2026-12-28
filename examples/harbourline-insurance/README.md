# Example: Harbourline Insurance (fictional)

A small, runnable example of PLUMBLINE Gates 1, 2 and 3 for a fictional insurer.

## Files

| File | Purpose |
|---|---|
| `policy.ttl` | Policy model: business concepts, roles, action types, permissions, approval rules, agents, approvers, required rules |
| `shapes.ttl` | SHACL shapes: Gate 1 rules (HL-R1 to HL-R5) and Gate 2 message shapes |
| `scenarios.ttl` | Business objects and their owners, five action requests and three agent messages |
| `run_checks.py` | Checks each item, prints the decision and writes PROV-O evidence; fails closed on errors |
| `tests/test_gates.py` | 70 tests: expected decisions, must-fail cases, fail-closed, evidence, policy consistency, fail-open regressions |

## Gate 1 rules

| Rule | What it checks | If it fails |
|---|---|---|
| HL-R1 | The agent's role permits the action type | Deny |
| HL-R2 | The target is the kind of object the action applies to, and only that kind | Deny |
| HL-R3 | An approval-required action has a recorded approver | Ask a person |
| HL-R4 | Every recorded approver is a known person authorised for this action type, and is not the acting agent | Deny |
| HL-R5 | The target is recorded as belonging to the customer the agent acts for, and to nobody else | Deny |

Some things are denied whatever these rules say:

- Anything that is not recognisably one action request or one agent message (PL-05).
- Everything, if a rule the policy model requires is missing or switched off (PL-05).
- An action type whose policy doesn't clearly say what it applies to or whether it needs approval (PL-05).
- A request carrying anything outside the agreed vocabulary, such as a role or permission for itself (PL-03).

## Run it

```bash
pip install -r requirements.txt
python run_checks.py
```

## Run the tests

```bash
pip install -r requirements-dev.txt
python -m pytest -q tests
```

## Expected output

```text
[Gate 1] R1: ALLOW
[Gate 1] R2: DENY
    - HL-R1: the agent's role does not permit this action type.
    - HL-R3: this action requires approval by a named person (ask a person).
[Gate 1] R3: ASK A PERSON
    - HL-R3: this action requires approval by a named person (ask a person).
[Gate 1] R4: ALLOW
[Gate 1] R5: DENY
    - HL-R2: the target is not the kind of object this action applies to.
[Gate 2] M1: ALLOW
[Gate 2] M2: DENY
    - PL-10: the message carries data outside the agreed vocabulary (for example an opaque payload).
[Gate 2] M3: DENY
    - PL-10: intent must be one of Request, Inform, Propose, Accept, Refuse.
```

## What each scenario shows

| ID | Scenario | Decision | Why |
|---|---|---|---|
| R1 | Address assistant updates a postal address | Allow | Its role permits address updates |
| R2 | Address assistant also changes bank details | Deny | Its role doesn't permit payment changes (the article's scenario) |
| R3 | Payments assistant changes bank details | Ask a person | Payment changes need a named approver |
| R4 | Same change, with an approver recorded | Allow | Approval present |
| R5 | Claims assistant aims a claim update at an address | Deny | Wrong kind of target |
| M1 | Readable request between agents | Allow | Conforms to message shape |
| M2 | Message with an opaque encoded payload | Deny | Data outside the agreed vocabulary |
| M3 | Message with an unknown intent | Deny | Intent not in the closed list |

## Evidence

`run_checks.py` writes `evidence.ttl`: one PROV-O record per decision, with the agent, principal, decision, findings and policy version. Load it into any RDF store and query it with SPARQL.

## Simplifications

This example checks requests in a script. In a real deployment, Gate 1 runs inside a pre-tool hook, MCP gateway or SDK guardrail, and Gate 2 inside the governed messaging channel. See [reference-implementation.md](../../reference-implementation.md).

Approvals and ownership are also simplified: here they are read from the example files. In a real deployment they must come from trusted systems (for example the approval workflow and the system of record), not from the agent's request.

The check for encoded text in messages is a heuristic: it rejects any unbroken run of more than 30 characters. That also rejects long web addresses, and it won't catch encoded data split into short pieces.

All names, objects and data in this example are fictional.
