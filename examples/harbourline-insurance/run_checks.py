"""PLUMBLINE example: run Gate 1 and Gate 2 checks for the fictional Harbourline Insurance.

Each action request and agent message is checked on its own against the policy
model and shapes. The decision is:
  DENY   - any violation
  ASK    - only warnings (approval required, PL-06)
  ALLOW  - no findings
Every decision is written to evidence.ttl as a W3C PROV-O record (Gate 3).
"""

from datetime import datetime, timezone
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, PROV, RDF, RDFS, SH, XSD

HERE = Path(__file__).parent
PL = Namespace("https://example.org/plumbline#")
HL = Namespace("https://example.org/harbourline#")
EV = Namespace("https://example.org/plumbline/evidence#")

policy = Graph().parse(HERE / "policy.ttl")
shapes = Graph().parse(HERE / "shapes.ttl")
scenarios = Graph().parse(HERE / "scenarios.ttl")

POLICY_VERSION = str(policy.value(URIRef("https://example.org/harbourline"), OWL.versionInfo))


def subject_graph(subject):
    """Policy model + business objects + just this one request or message."""
    g = Graph()
    g += policy
    for s, p, o in scenarios:
        if s == subject or (p == RDF.type and s != subject and (s, RDF.type, PL.ActionRequest) not in scenarios
                            and (s, RDF.type, PL.AgentMessage) not in scenarios):
            g.add((s, p, o))
    return g


def check(subject, shapes_graph=None):
    data = subject_graph(subject)
    _, report, _ = validate(data, shacl_graph=shapes_graph if shapes_graph is not None else shapes, inference="none", allow_warnings=True)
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


def main():
    evidence = Graph()
    evidence.bind("prov", PROV)
    evidence.bind("pl", PL)
    evidence.bind("hl", HL)
    now = datetime.now(timezone.utc).isoformat()

    items = [("Gate 1", s) for s in sorted(scenarios.subjects(RDF.type, PL.ActionRequest))]
    items += [("Gate 2", s) for s in sorted(scenarios.subjects(RDF.type, PL.AgentMessage))]

    print(f"Policy version {POLICY_VERSION}\n")
    for gate, subject in items:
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
