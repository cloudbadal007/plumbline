# Maturity model

Each level is defined by what you can **prove**, not by what tools you have. Levels are cumulative: Level 3 assumes Levels 1 and 2.

| Level | Name | What is in place | What you can prove | Controls |
|---|---|---|---|---|
| 0 | Unmanaged | Agents act with whatever access they were given; no consistent record | Nothing beyond system logs | — |
| 1 | Recorded | Every agent action is logged with agent, principal and business object | What happened | PL-01, PL-02, PL-03, PL-12 |
| 2 | Checked | Actions are validated against the policy model before they run; fail closed; human approval for high-risk actions | That rules were applied before each action | PL-04, PL-05, PL-06, PL-07, PL-08, PL-09 |
| 3 | Legible | Agent-to-agent messages must conform to a shared schema; every channel an agent can write to is governed | That agents communicated in terms people can read | PL-10, PL-11 |
| 4 | Verified | The policy model is tested for contradictions and gaps; every decision can be replayed against its policy version | That the rules themselves were sound | PL-13, PL-14, PL-15 |

## How to use it

- **For leadership:** report the level per agent or per business process, not one number for the whole enterprise.
- **For architects:** use the controls column as the backlog for the next level.
- **For audit and risk:** ask for the evidence listed against each control in the [catalogue](controls/catalogue.md).

## Where to aim first

Level 2 is the one auditors and regulators will look for first: it shows that a rule was applied before the action, not discovered afterwards. Most organisations should get one high-risk agent to Level 2 before widening to more agents.

Take the [self-assessment](self-assessment.md) to find your current level.
