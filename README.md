# PLUMBLINE

[![CI](../../actions/workflows/ci.yml/badge.svg)](../../actions/workflows/ci.yml)

**An open framework for governing AI agent actions against an enterprise ontology, and proving afterwards that every action was checked.**

> Status: **v0.1 draft**. The principles and maturity model are stable enough to use. The control catalogue is a draft and open for review.

📖 **Article:** [How to prove what your AI agents did: introducing the PLUMBLINE framework](https://medium.com/@cloudpankaj/how-to-prove-what-your-ai-agents-did-introducing-the-plumbline-framework-00276d20829b?sk=d7c5bdb5c2131cb08f6456b7dc8dbd66)\
🎥 **Video:** [Watch on YouTube](https://youtu.be/PFJnl-kh8uk)\
✅ **Self-assessment (10 minutes):** [self-assessment.md](self-assessment.md)

Feedback on the controls is very welcome. There's a [pinned issue](https://github.com/cloudbadal007/plumbline/issues/1) in the repo.

---

## The problem

AI agents now act inside businesses: they update records, move data, call other systems and talk to other agents. Sooner or later a board, an auditor or a regulator will ask:

> *Can you prove what your agents did, and that they were allowed to do it?*

Most enterprises can't answer that today. Policies live in documents, guardrails are probabilistic, and logs record function calls rather than business meaning. We also cannot read an agent's internal reasoning, and agents are beginning to coordinate with each other in ways people can't follow.

## The approach

A plumb line is the builder's string and weight. It doesn't guess whether a wall is straight; it shows you, against a fixed reference, every time.

PLUMBLINE governs the agent's **actions**, not its thoughts. Every consequential thing an agent does crosses a boundary you own: a tool call, an API request, a message to another agent. PLUMBLINE puts a check and a record at each of those boundaries, and makes the check deterministic by testing it against one formal policy model.

![PLUMBLINE reference architecture](docs/images/plumbline-architecture.png)


## Five principles

1. **Govern the boundary, not the mind.** Control what crosses into the real world.
2. **One fixed reference.** Business concepts, roles, permissions and obligations are written once as an ontology (W3C OWL and SHACL). Every check uses it.
3. **Check before, record after.** Allow, deny, ask a person, or make safer before the action; record who, what, on whose behalf and under which rule after it.
4. **Agents speak a shared vocabulary.** Messages between agents must conform to an agreed schema, or they don't cross.
5. **Evidence by default.** Every decision carries the policy version that made it, so it can be replayed.

Details: [principles.md](principles.md)

## What's in this repository

| Document | What it gives you |
|---|---|
| [principles.md](principles.md) | The five principles, with what each rules out |
| [reference-architecture.md](reference-architecture.md) | The three gates, the policy model and the evidence store |
| [docs/flows.md](docs/flows.md) | Decision flow and sequence diagrams for each gate |
| [maturity-model.md](maturity-model.md) | Four levels, each defined by what you can prove |
| [self-assessment.md](self-assessment.md) | Twenty yes/no questions that place you on the levels |
| [controls/catalogue.md](controls/catalogue.md) | Draft control catalogue (PL-01 to PL-15) |
| [regulatory-mapping.md](regulatory-mapping.md) | How the controls support EU AI Act, NIST AI RMF and ISO/IEC 42001 expectations |
| [reference-implementation.md](reference-implementation.md) | How to implement the gates with existing hook points and OntoGuard |
| [examples/harbourline-insurance](examples/harbourline-insurance/) | A small, runnable example in a fictional insurer |

## Start in five minutes

```bash
cd examples/harbourline-insurance
pip install -r requirements.txt
python run_checks.py
```

You'll see agent actions and agent-to-agent messages allowed or denied against the example policy model, each with the rule that decided it.

Run the tests (expected decisions, must-fail cases, fail-closed behaviour, evidence records):

```bash
pip install -r requirements-dev.txt
python -m pytest -q tests
```

## Start in 90 days

1. **Days 1–30: pick and model.** One agent that writes to a system of record. Model its business objects, roles and five to ten rules.
2. **Days 31–60: gate and record.** Put a pre-action check and a post-action record in front of its tools. Run in record-only mode, then turn on blocking for the highest-risk actions.
3. **Days 61–90: prove it.** Run test scenarios (allowed, denied, escalated), produce the evidence report and take the [self-assessment](self-assessment.md).

## What PLUMBLINE is not

- Not a way to read model reasoning.
- Not a security perimeter: network isolation, least privilege and sandboxing still come first.
- Not legal advice, and not a compliance certification.

See the limits section in [principles.md](principles.md#limits).

## Related work

- **GROUND Ontology Method**: how to build the enterprise ontology that PLUMBLINE checks against.
- **[OntoGuard](https://github.com/cloudbadal007/ontoguard-ai)**: an open-source semantic validation layer used as the reference implementation of Gate 1.

## Contributing

Review comments on the control catalogue are the most useful contribution right now. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

Framework text: [CC BY 4.0](LICENSE). Code and example files: [MIT](LICENSE-CODE).
