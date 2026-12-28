# Control catalogue (DRAFT v0.1)

> This catalogue is a draft for review. Control IDs are stable; wording and evidence will change. Please comment via an issue.

Each control has a purpose, the maturity level it belongs to, an implementation pattern and the evidence an auditor can ask for.

| ID | Control | Level | Self-assessment |
|---|---|---|---|
| PL-01 | Agent and channel inventory | 1 | Q1 |
| PL-02 | Complete action logging | 1 | Q2, Q5 |
| PL-03 | Business-object mapping | 1 | Q3, Q4 |
| PL-04 | Pre-action policy check | 2 | Q6, Q7 |
| PL-05 | Fail closed | 2 | Q8 |
| PL-06 | Human approval for high-risk actions | 2 | Q9 |
| PL-07 | Explained denials and safer inputs | 2 | Q10 |
| PL-08 | Versioned policy model | 2 | Q11 |
| PL-09 | Locked gate configuration | 2 | Q12 |
| PL-10 | Agent message schema | 3 | Q14, Q15 |
| PL-11 | Channel coverage | 3 | Q13, Q16 |
| PL-12 | Provenance records | 1 | Q2–Q4 |
| PL-13 | Decision replay | 4 | Q19 |
| PL-14 | Policy consistency testing | 4 | Q17, Q18 |
| PL-15 | Compensating actions | 4 | Q20 |

---

### PL-01 Agent and channel inventory
- **Purpose:** you can't govern what you haven't listed.
- **Pattern:** a register of every agent, its owner, its roles, and every tool, API, file location and messaging channel it can use.
- **Evidence:** the register, with an owner and a review date per entry.

### PL-02 Complete action logging
- **Purpose:** a full record of what agents did, including attempts that were blocked or failed.
- **Pattern:** log at the gate, not in the agent, so the record doesn't depend on agent behaviour.
- **Evidence:** a sample of records for one agent over one week; a count of blocked attempts.

### PL-03 Business-object mapping
- **Purpose:** records and checks speak in business terms.
- **Pattern:** a mapping from each tool call to an action type, a target object and identifier, the acting agent and role, and the principal.
- **Evidence:** the mapping file; sample records showing the mapped terms.

### PL-04 Pre-action policy check
- **Purpose:** rules are applied before an action, not discovered after it.
- **Pattern:** at Gate 1, validate the mapped action against the policy model (for example with SHACL); return allow, deny, ask or allow-with-safer-input.
- **Evidence:** the policy model; decision records showing the check ran before execution.

### PL-05 Fail closed
- **Purpose:** an error in the check never becomes permission.
- **Pattern:** gate errors and timeouts block the action and record the failure; requests the gate doesn't recognise are denied and recorded.
- **Evidence:** a test showing a forced validator failure blocks the action; a test showing an unrecognised request is denied.

### PL-06 Human approval for high-risk actions
- **Purpose:** effective human oversight where the risk warrants it.
- **Pattern:** the policy model marks action types as approval-required; Gate 1 returns *ask*; the approver's identity and decision are recorded. Approvers must be authorised for that action type and cannot be the acting agent.
- **Evidence:** the list of approval-required actions; approval records with approver and time.

### PL-07 Explained denials and safer inputs
- **Purpose:** agents and people can see why an action was stopped, and safe alternatives are possible.
- **Pattern:** denials return the rule identifier, a plain-language reason and permitted alternatives; defined transforms can remove or mask fields.
- **Evidence:** sample denial records with reasons; the list of permitted transforms.

### PL-08 Versioned policy model
- **Purpose:** every decision can be traced to the exact rules in force.
- **Pattern:** the ontology and shapes live in version control; each decision records the version identifier.
- **Evidence:** repository history; decision records carrying version identifiers.

### PL-09 Locked gate configuration
- **Purpose:** checks can't be quietly switched off.
- **Pattern:** gate configuration is centrally managed and read-only to agent owners; changes are reviewed and recorded.
- **Evidence:** configuration change log; access list for configuration.

### PL-10 Agent message schema
- **Purpose:** agents communicate in terms people can read.
- **Pattern:** at Gate 2, convert each message to RDF and validate it against message shapes (known sender and recipient, intent from a closed list, subject of a known type, typed content, capped free text).
- **Evidence:** the message shapes; counts of accepted and rejected messages; sample rejections.

### PL-11 Channel coverage
- **Purpose:** no ungoverned route for agents to act or communicate.
- **Pattern:** compare the inventory (PL-01) with gated channels; block or gate shared storage, files and queues that agents can write to.
- **Evidence:** a coverage report listing every channel and its gate.

### PL-12 Provenance records
- **Purpose:** an auditor can query who did what, under which rule.
- **Pattern:** append-only records in W3C PROV-O linking activity, agent, principal, rule, decision and policy version; hashes of payloads by default.
- **Evidence:** the store; a saved query answering "all actions on object X, with the rule that allowed each".

### PL-13 Decision replay
- **Purpose:** past decisions can be reproduced and defended.
- **Pattern:** re-run a recorded request against the policy version in its record and compare the outcome.
- **Evidence:** a replay report for a sample of past decisions.

### PL-14 Policy consistency testing
- **Purpose:** the rules themselves are sound.
- **Pattern:** automated tests on every policy change: contradiction checks between rules, and must-fail cases that must always be denied.
- **Evidence:** test suite and run history.

### PL-15 Compensating actions
- **Purpose:** a way back when an allowed action turns out to be wrong.
- **Pattern:** for each write action type, define the compensating action and who may trigger it; gates record compensation like any other action.
- **Evidence:** the action-to-compensation list; sample compensation records.
