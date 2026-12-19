# PLUMBLINE self-assessment

Twenty yes/no questions. Answer them for **one agent or one business process** at a time. It takes about ten minutes.

**Scoring:** your level is the highest level where you can answer *yes* to every question at that level **and** every level below it. Answer *no* if you're unsure or can't show evidence.

---

## Level 1 – Recorded

1. Do you have a list of every agent in production and every tool, API and channel each one can use?
2. Is every action an agent takes logged, including failed and blocked ones?
3. Does each log entry say which business object was touched (for example, which customer or claim), not only which function was called?
4. Does each log entry say on whose behalf the agent acted?
5. Can you produce all actions by one agent for a given week within one working day?

## Level 2 – Checked

6. Are your agent rules written in one formal, machine-checkable model rather than in prompts or documents?
7. Is every consequential action checked against that model **before** it runs?
8. If the check can't run (error, timeout), is the action blocked?
9. Do high-risk actions require approval by a named person, and is the approval recorded?
10. When an action is denied, does the agent receive the reason and the rule that denied it?
11. Is the policy model in version control, with every change reviewed?
12. Is the configuration that switches checks on or off centrally managed, with changes recorded?

## Level 3 – Legible

13. Does all agent-to-agent communication go through a governed channel?
14. Are messages between agents validated against a shared schema before delivery?
15. Are non-conforming or opaque messages rejected and recorded?
16. Have you confirmed there are no ungoverned channels agents could use to pass information (shared files, storage, queues)?

## Level 4 – Verified

17. Is the policy model tested automatically for contradictions between rules?
18. Do you have test cases that must fail (actions that must always be denied), run on every policy change?
19. Can you replay a past decision against the policy version that was in force at the time?
20. For each write action, is there a defined compensating action if it must be reversed?

---

## Your result

| Answers | Level |
|---|---|
| Any *no* in 1–5 | 0 – Unmanaged |
| All *yes* in 1–5 | 1 – Recorded |
| All *yes* in 1–12 | 2 – Checked |
| All *yes* in 1–16 | 3 – Legible |
| All *yes* in 1–20 | 4 – Verified |

**Next step:** each *no* maps to a control in the [catalogue](controls/catalogue.md). Start with the lowest-numbered *no*.

*This assessment is a planning aid, not a compliance certification or legal advice.*
