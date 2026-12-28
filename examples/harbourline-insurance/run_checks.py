"""PLUMBLINE example: run Gate 1 and Gate 2 checks for the fictional Harbourline Insurance.

Each action request and agent message is checked on its own against the policy
model and shapes. The decision is:
  DENY   - any violation
  ASK    - only warnings (approval required, PL-06)
  ALLOW  - no findings
Anything that is not recognisably one request or one message is denied (PL-05).
Every decision is written to evidence.ttl as a W3C PROV-O record (Gate 3).
"""

import warnings
from datetime import datetime, timezone
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, PROV, RDF, RDFS, SH, XSD

HERE = Path(__file__).parent
PL = Namespace("https://example.org/plumbline#")
HL = Namespace("https://example.org/harbourline#")
EV = Namespace("https://example.org/plumbline/evidence#")


def load(path):
    """Parse a Turtle file; refuse invalid booleans, which rdflib would otherwise read as false."""
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        graph = Graph().parse(path)
    for warning in caught:
        if "boolean" in str(warning.message):
            raise ValueError(f"{Path(path).name}: {warning.message}")
    return graph


policy = load(HERE / "policy.ttl")
shapes = load(HERE / "shapes.ttl")
scenarios = load(HERE / "scenarios.ttl")

POLICY_VERSION = str(policy.value(URIRef("https://example.org/harbourline"), OWL.versionInfo))


RECOGNISED_TYPES = (PL.ActionRequest, PL.AgentMessage)


def recognised_types(subject):
    return [t for t in RECOGNISED_TYPES if (subject, RDF.type, t) in scenarios]


def is_business_object(subject):
    """Not a request or message, nor something that looks like one but has no type."""
    return not (recognised_types(subject) or (subject, PL.actor, None) in scenarios
                or (subject, PL.sender, None) in scenarios)


def is_business_fact(s, p, o):
    """A business object's type or owner. Agents, roles and people can only come from the policy model."""
    if not is_business_object(s):
        return False
    return p == PL.belongsTo or (p == RDF.type and (o, RDFS.subClassOf, PL.BusinessObject) in policy)


def subject_graph(subject):
    """Policy model + business objects (type and owner) + just this one request or message."""
    g = Graph()
    g += policy
    for s, p, o in scenarios:
        if s == subject or is_business_fact(s, p, o):
            g.add((s, p, o))
    return g


def rules_in_force(item_type, shapes_graph):
    """True only if every shape the policy model requires for this type is present and active."""
    required = set(policy.objects(item_type, PL.requiresShape))
    return bool(required) and all(
        (shape, RDF.type, SH.NodeShape) in shapes_graph
        and (shape, SH.targetClass, item_type) in shapes_graph
        and (shape, SH.deactivated, None) not in shapes_graph
        for shape in required)


def check(subject, shapes_graph=None):
    shapes_graph = shapes_graph if shapes_graph is not None else shapes
    # SHACL only validates nodes that a shape targets, so "no findings" means nothing for anything else.
    types = recognised_types(subject)
    if len(types) != 1:
        return "DENY", [(SH.Violation, "PL-05: not recognised as exactly one action request or agent message; "
                                       "failing closed.")]
    if not rules_in_force(types[0], shapes_graph):
        return "DENY", [(SH.Violation, "PL-05: a rule required by the policy model is missing or switched off; "
                                       "failing closed.")]
    data = subject_graph(subject)
    _, report, _ = validate(data, shacl_graph=shapes_graph, inference="none", allow_warnings=True)
    findings = []
    for r in report.subjects(RDF.type, SH.ValidationResult):
        if report.value(r, SH.focusNode) != subject:
            continue
        severity = report.value(r, SH.resultSeverity)
        message = str(report.value(r, SH.resultMessage) or "")
        if not message:
            path = report.value(r, SH.resultPath)
            message = f"Not in the agreed vocabulary: {path.n3(policy.namespace_manager) if path else 'unknown'}"
        findings.append((severity, message))
    if any(sev == SH.Violation for sev, _ in findings):
        decision = "DENY"
    elif findings:
        decision = "ASK A PERSON"
    else:
        decision = "ALLOW"
    return decision, findings


def safe_check(subject, shapes_graph=None):
    """Gate 1/2 entry point: any error in the check denies the action (PL-05, fail closed)."""
    try:
        return check(subject, shapes_graph)
    except Exception as exc:  # noqa: BLE001 - failing closed is the point
        return "DENY", [(SH.Violation, f"PL-05: check could not run ({type(exc).__name__}); failing closed.")]


def items_to_check():
    """Every request and message, plus anything with an actor or sender but no recognised type."""
    requests = set(scenarios.subjects(RDF.type, PL.ActionRequest))
    messages = set(scenarios.subjects(RDF.type, PL.AgentMessage)) - requests
    typed = requests | messages
    requests |= set(scenarios.subjects(PL.actor, None)) - typed
    messages |= set(scenarios.subjects(PL.sender, None)) - typed - requests
    return [("Gate 1", s) for s in sorted(requests)] + [("Gate 2", s) for s in sorted(messages)]


def main():
    evidence = Graph()
    evidence.bind("prov", PROV)
    evidence.bind("pl", PL)
    evidence.bind("hl", HL)
    now = datetime.now(timezone.utc).isoformat()

    print(f"Policy version {POLICY_VERSION}\n")
    for gate, subject in items_to_check():
        decision, findings = safe_check(subject)
        name = subject.split("#")[-1]
        print(f"[{gate}] {name}: {decision}")
        for _, msg in findings:
            print(f"    - {msg}")

        rec = EV[f"decision-{name}"]
        evidence.add((rec, RDF.type, PROV.Activity))
        evidence.add((rec, PROV.used, subject))
        evidence.add((rec, PL.gate, Literal(gate)))
        evidence.add((rec, PL.decision, Literal(decision)))
        evidence.add((rec, PL.policyVersion, Literal(POLICY_VERSION)))
        evidence.add((rec, PROV.endedAtTime, Literal(now, datatype=XSD.dateTime)))
        actor = scenarios.value(subject, PL.actor) or scenarios.value(subject, PL.sender)
        if actor:
            evidence.add((rec, PROV.wasAssociatedWith, actor))
        principal = scenarios.value(subject, PL.onBehalfOf)
        if principal:
            evidence.add((rec, PROV.actedOnBehalfOf, principal))
        for _, msg in findings:
            evidence.add((rec, RDFS.comment, Literal(msg)))

    out = HERE / "evidence.ttl"
    evidence.serialize(out, format="turtle")
    print(f"\nEvidence written to {out.name}")


if __name__ == "__main__":
    main()
