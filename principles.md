# Principles

PLUMBLINE rests on five principles. Each one rules something out, which is how you can tell whether an implementation follows it.

## 1. Govern the boundary, not the mind

Control what an agent does when it reaches into the world, not what it thinks.

- **In practice:** every tool call, API request, file write and message to another agent passes through a gate you control.
- **Rules out:** relying on prompt instructions, model self-reports or reasoning traces as the means of control.

## 2. One fixed reference

Business concepts, roles, permissions and obligations are written once, as a formal model (an ontology using W3C OWL and SHACL), and every check is made against it.

- **In practice:** a policy says "a claims handler may update claim status" in terms of classes and properties, not in a prompt.
- **Rules out:** each agent, vendor or team carrying its own copy of the rules; a second model judging the first.

## 3. Check before, record after

Every consequential action is validated before it runs and recorded after it runs.

- **Before:** the outcome is one of *allow*, *deny with reason*, *ask a person*, or *allow with a safer input*.
- **After:** the record states who acted, what was touched, on whose behalf, under which rule and policy version.
- **Rules out:** after-the-fact monitoring as the only control; logs that record calls without business meaning.

## 4. Agents speak a shared vocabulary

Messages between agents must conform to an agreed schema drawn from the same ontology.

- **In practice:** agent-to-agent traffic goes through a governed channel and is validated against message shapes.
- **Rules out:** opaque, machine-only encodings crossing the boundary; free channels such as shared storage used for messaging.

## 5. Evidence by default

Every decision carries the version of the policy model that made it, so it can be replayed and defended later.

- **In practice:** the policy model lives in version control; each decision record references a version.
- **Rules out:** policies changed in place with no history; decisions that can't be reproduced.

## Limits

A framework earns trust by stating what it doesn't do.

- **It doesn't read model reasoning.** Nothing here makes an agent's internal state interpretable.
- **It isn't a security perimeter.** Network isolation, least-privilege credentials and sandboxing still do the hard blocking. PLUMBLINE sits on top of them.
- **It only sees governed channels.** Every channel an agent can write to must pass through a gate, or it is a gap.
- **It can't undo actions.** It blocks before and records after. Reversal needs compensating actions designed per system.
- **It is only as good as the policy model.** A wrong rule gives a confident wrong answer, which is why Level 4 tests the rules themselves.
- **Its gates must be locked.** Whoever controls an agent platform's configuration can switch checks off, so configuration must be centrally managed and its changes recorded.
