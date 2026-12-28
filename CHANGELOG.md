# Changelog

## v0.1.1 (draft) – 28 December 2026

The Harbourline Insurance example previously returned ALLOW in cases it should have denied. These are now denied:

- **Unrecognised requests:** a subject that didn't exist, or a request with no type, was allowed. Untyped requests were also skipped by `run_checks.py` and left out of the evidence. (PL-05)
- **Self-approval:** an agent could approve its own action. (new rule HL-R4)
- **Unauthorised approvers:** any value counted as an approver. Approvers must now be known people with authority for the action type. (new rule HL-R4)
- **Another customer's data:** an agent could act on an object belonging to a different customer, or name more than one customer. (new rule HL-R5; one principal per request)
- **Self-granted permissions:** a request could name itself as the agent, role and action type, and so allow itself anything. (PL-03)
- **Undeclared data:** extra data on an action request was ignored. (PL-03)
- **Policy gaps:** an action type with a missing or invalid approval setting, or no target class, was allowed. (PL-05)
- **Missing rules:** with the rules file empty, or one rule missing or switched off, items were allowed. (PL-05)
- **Relabelled objects:** a target recorded as two kinds of object, or with two owners, was allowed; the principal didn't have to be a customer; and business data could introduce new agents. (HL-R2, HL-R5, PL-10)
- **Message content:** a message could be about something unknown, carry encoded text, or be sent to its own sender. (PL-10; the encoded-text check is a heuristic)

Also changed:

- Policy model 2026.12.1: new properties `pl:mayApprove`, `pl:belongsTo` and `pl:requiresShape`, and new class `pl:BusinessObject`
- Control catalogue: PL-05 and PL-06 clarified to match
- Test suite extended from 19 to 70 tests

## v0.1 (draft) – December 2026

- Five principles and stated limits
- Reference architecture: policy model, Gate 1 (before action), Gate 2 (between agents), Gate 3 (evidence)
- Four-level maturity model and 20-question self-assessment
- Draft control catalogue PL-01 to PL-15
- Regulatory mapping (EU AI Act Art. 12 and 14, NIST AI RMF, ISO/IEC 42001)
- Runnable example: Harbourline Insurance (fictional), with fail-closed checks
- Decision flow and sequence diagrams for all three gates (docs/flows.md)
- Test suite (19 tests) and GitHub Actions CI
