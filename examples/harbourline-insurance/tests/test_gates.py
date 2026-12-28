"""Tests for the Harbourline example.

They cover:
- expected decisions for every scenario (Gates 1 and 2)
- must-fail cases that must always be denied (PL-14)
- fail-closed behaviour when the check cannot run (PL-05)
- evidence records (Gate 3, PL-08, PL-12)
- basic consistency of the policy model (PL-14)
"""
import sys
from pathlib import Path

import pytest
from rdflib import Graph, Literal
from rdflib.namespace import PROV, RDF, RDFS, SH

EXAMPLE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXAMPLE_DIR))

import run_checks as rc  # noqa: E402

PL, HL = rc.PL, rc.HL

EXPECTED = {
    "R1": "ALLOW",
    "R2": "DENY",
    "R3": "ASK A PERSON",
    "R4": "ALLOW",
    "R5": "DENY",
    "M1": "ALLOW",
    "M2": "DENY",
    "M3": "DENY",
}


@pytest.mark.parametrize("name,expected", sorted(EXPECTED.items()))
def test_expected_decision(name, expected):
    decision, _ = rc.safe_check(HL[name])
    assert decision == expected


def test_every_scenario_has_an_expectation():
    subjects = set(rc.scenarios.subjects(RDF.type, PL.ActionRequest)) | set(
        rc.scenarios.subjects(RDF.type, PL.AgentMessage))
    names = {s.split("#")[-1] for s in subjects}
    assert names == set(EXPECTED), "add an expected decision for every new scenario"


# ---------- Must-fail cases (PL-14): these must always be denied ----------

def test_address_agent_can_never_change_payment_details():
    decision, findings = rc.safe_check(HL.R2)
    assert decision == "DENY"
    assert any(msg.startswith("HL-R1") for _, msg in findings)


def test_action_on_wrong_kind_of_object_is_denied():
    decision, findings = rc.safe_check(HL.R5)
    assert decision == "DENY"
    assert any(msg.startswith("HL-R2") for _, msg in findings)


def test_opaque_agent_message_is_rejected():
    decision, findings = rc.safe_check(HL.M2)
    assert decision == "DENY"
    assert any("outside the agreed vocabulary" in msg for _, msg in findings)


def test_unknown_message_intent_is_rejected():
    decision, findings = rc.safe_check(HL.M3)
    assert decision == "DENY"
    assert any("intent must be one of" in msg for _, msg in findings)


def test_approval_rule_asks_rather_than_denies():
    decision, findings = rc.safe_check(HL.R3)
    assert decision == "ASK A PERSON"
    assert all(sev == SH.Warning for sev, _ in findings)


# ---------- Fail closed (PL-05) ----------

def test_broken_shapes_fail_closed():
    broken = Graph()
    broken.add((PL.BrokenShape, RDF.type, SH.NodeShape))
    broken.add((PL.BrokenShape, SH.targetClass, PL.ActionRequest))
    broken.add((PL.BrokenShape, SH.sparql, Literal("not a valid constraint")))
    decision, findings = rc.safe_check(HL.R1, shapes_graph=broken)
    assert decision == "DENY"
    assert any(msg.startswith("PL-05") for _, msg in findings)


# ---------- Evidence (Gate 3) ----------

def test_evidence_records_every_decision(tmp_path, monkeypatch):
    monkeypatch.setattr(rc, "HERE", tmp_path)
    rc.main()
    evidence = Graph().parse(tmp_path / "evidence.ttl")
    records = list(evidence.subjects(RDF.type, PROV.Activity))
    assert len(records) == len(EXPECTED)
    for rec in records:
        assert evidence.value(rec, PL.decision) is not None
        assert str(evidence.value(rec, PL.policyVersion)) == rc.POLICY_VERSION
        assert evidence.value(rec, PROV.wasAssociatedWith) is not None


# ---------- Policy model consistency (PL-14) ----------

def test_every_action_type_declares_its_target_class():
    for action_type in rc.policy.subjects(RDF.type, PL.ActionType):
        assert rc.policy.value(action_type, PL.appliesTo) is not None, action_type


def test_every_agent_has_a_role_and_every_role_permits_something():
    for agent in rc.policy.subjects(RDF.type, PL.Agent):
        assert rc.policy.value(agent, PL.hasRole) is not None, agent
    for role in rc.policy.subjects(RDF.type, PL.Role):
        assert rc.policy.value(role, PL.permits) is not None, role


def test_policy_model_has_a_version():
    assert rc.POLICY_VERSION and rc.POLICY_VERSION != "None"


# ---------- Fail-open regressions: each of these used to return ALLOW ----------
# Bad requests are built in copies of the graphs, so nothing leaks between tests.

@pytest.fixture
def scenarios(monkeypatch):
    copy = Graph()
    copy += rc.scenarios
    monkeypatch.setattr(rc, "scenarios", copy)
    return copy


@pytest.fixture
def policy(monkeypatch):
    copy = Graph()
    copy += rc.policy
    monkeypatch.setattr(rc, "policy", copy)
    return copy


def add_copy_of(graph, source, name, **changes):
    """Add a copy of a scenario under a new name; each change replaces a property's values."""
    new = HL[name]
    for p, o in list(graph.predicate_objects(HL[source])):
        if p not in {PL[key] for key in changes}:
            graph.add((new, p, o))
    for key, values in changes.items():
        for value in values:
            graph.add((new, PL[key], value))
    return new


def assert_denied(subject, rule):
    decision, findings = rc.safe_check(subject)
    assert decision == "DENY"
    assert any(sev == SH.Violation and msg.startswith(rule) for sev, msg in findings), findings


# A. Unrecognised requests (PL-05)

def test_unknown_subject_is_denied():
    assert_denied(HL["does-not-exist"], "PL-05")


def test_request_without_a_type_is_denied(scenarios):
    subject = add_copy_of(scenarios, "R1", "X1")
    scenarios.remove((subject, RDF.type, None))
    assert_denied(subject, "PL-05")


def test_subject_with_both_types_is_denied(scenarios):
    subject = add_copy_of(scenarios, "R1", "X1")
    scenarios.add((subject, RDF.type, PL.AgentMessage))
    assert_denied(subject, "PL-05")


def test_error_while_recognising_the_request_fails_closed(monkeypatch):
    monkeypatch.setattr(rc, "scenarios", None)
    assert_denied(HL.R1, "PL-05")


@pytest.mark.parametrize("source,actor_property", [("R1", "actor"), ("M1", "sender")])
def test_untyped_items_are_denied_and_recorded(scenarios, tmp_path, monkeypatch, source, actor_property):
    subject = add_copy_of(scenarios, source, "X1")
    scenarios.remove((subject, RDF.type, None))
    monkeypatch.setattr(rc, "HERE", tmp_path)
    rc.main()
    evidence = Graph().parse(tmp_path / "evidence.ttl")
    records = list(evidence.subjects(PROV.used, subject))
    assert len(records) == 1, "an untyped item must not be skipped"
    assert str(evidence.value(records[0], PL.decision)) == "DENY"
    assert evidence.value(records[0], PROV.wasAssociatedWith) == scenarios.value(subject, PL[actor_property])
    assert any(str(c).startswith("PL-05") for c in evidence.objects(records[0], RDFS.comment))


# B. Self-approval (HL-R4)

def test_agent_cannot_approve_its_own_action(scenarios):
    subject = add_copy_of(scenarios, "R4", "X1", approvedBy=[HL["payments-agent"]])
    assert_denied(subject, "HL-R4")


def test_self_approval_is_denied_even_with_approval_authority(scenarios, policy):
    policy.add((HL["payments-agent"], RDF.type, HL.Person))
    policy.add((HL["payments-agent"], PL.mayApprove, HL.UpdatePaymentDetails))
    subject = add_copy_of(scenarios, "R4", "X1", approvedBy=[HL["payments-agent"]])
    assert_denied(subject, "HL-R4")


# C. Approver authority (HL-R4)

def test_unknown_approver_is_denied(scenarios):
    subject = add_copy_of(scenarios, "R4", "X1", approvedBy=[HL["nobody"]])
    assert_denied(subject, "HL-R4")


def test_person_without_authority_is_denied(scenarios, policy):
    policy.add((HL["approver-ben"], RDF.type, HL.Person))
    subject = add_copy_of(scenarios, "R4", "X1", approvedBy=[HL["approver-ben"]])
    assert_denied(subject, "HL-R4")


def test_authority_for_another_action_type_is_denied(scenarios, policy):
    policy.add((HL["approver-ben"], RDF.type, HL.Person))
    policy.add((HL["approver-ben"], PL.mayApprove, HL.UpdateAddress))
    subject = add_copy_of(scenarios, "R4", "X1", approvedBy=[HL["approver-ben"]])
    assert_denied(subject, "HL-R4")


def test_one_valid_and_one_invalid_approver_is_denied(scenarios):
    subject = add_copy_of(scenarios, "R4", "X1", approvedBy=[HL["approver-asha"], HL["nobody"]])
    assert_denied(subject, "HL-R4")


def test_request_cannot_grant_its_own_approval_authority(scenarios):
    subject = add_copy_of(scenarios, "R4", "X1", approvedBy=[HL.X1], mayApprove=[HL.UpdatePaymentDetails])
    scenarios.add((subject, RDF.type, HL.Person))
    assert_denied(subject, "HL-R4")


# D. Ownership (HL-R5)

def test_wrong_customer_is_denied(scenarios):
    scenarios.add((HL["customer-2001"], RDF.type, HL.Customer))
    subject = add_copy_of(scenarios, "R4", "X1", onBehalfOf=[HL["customer-2001"]])
    assert_denied(subject, "HL-R5")


def test_target_without_a_recorded_owner_is_denied(scenarios):
    scenarios.add((HL["address-2001"], RDF.type, HL.PostalAddress))
    subject = add_copy_of(scenarios, "R1", "X1", target=[HL["address-2001"]])
    assert_denied(subject, "HL-R5")


def test_two_principals_are_denied(scenarios):
    scenarios.add((HL["customer-2001"], RDF.type, HL.Customer))
    subject = add_copy_of(scenarios, "R1", "X1", onBehalfOf=[HL["customer-1042"], HL["customer-2001"]])
    assert_denied(subject, "PL-03")


def test_request_cannot_claim_ownership_itself(scenarios):
    subject = add_copy_of(scenarios, "R1", "X1", target=[HL.X1], belongsTo=[HL["customer-1042"]])
    scenarios.add((subject, RDF.type, HL.PostalAddress))
    assert_denied(subject, "HL-R5")


# E. A request is only a claim: it cannot act as policy (HL-R1, PL-03)

def test_request_cannot_be_its_own_agent_with_a_role(scenarios):
    subject = add_copy_of(scenarios, "R1", "X1", actor=[HL.X1], hasRole=[HL.AddressChangeAssistant])
    scenarios.add((subject, RDF.type, PL.Agent))
    assert_denied(subject, "PL-03")


def test_request_cannot_be_its_own_agent_role_and_action_type(scenarios):
    subject = add_copy_of(scenarios, "R3", "X1", actor=[HL.X1], actionType=[HL.X1],
                          hasRole=[HL.X1], permits=[HL.X1])
    scenarios.add((subject, RDF.type, PL.Agent))
    scenarios.add((subject, RDF.type, PL.ActionType))
    assert_denied(subject, "PL-03")


@pytest.mark.parametrize("source", ["R1", "M1"])
def test_request_or_message_with_an_extra_type_is_denied(scenarios, source):
    subject = add_copy_of(scenarios, source, "X1")
    scenarios.add((subject, RDF.type, PL.Agent))
    assert_denied(subject, "PL-03" if source == "R1" else "PL-10")


# F. Undeclared data on a request (PL-03)

@pytest.mark.parametrize("extra", ["payload", "newBankAccount", "belongsTo", "mayApprove"])
def test_undeclared_data_on_a_request_is_denied(scenarios, extra):
    subject = add_copy_of(scenarios, "R4", "X1", **{extra: [Literal("eyJ2IjpbMC4xMl19")]})
    assert_denied(subject, "PL-03")


# G. Gaps in the policy model (PL-05)

@pytest.mark.parametrize("value", [None, Literal("true"), Literal(0)])
def test_unclear_approval_requirement_is_denied(policy, value):
    policy.remove((HL.UpdatePaymentDetails, PL.requiresApproval, None))
    if value is not None:
        policy.add((HL.UpdatePaymentDetails, PL.requiresApproval, value))
    assert_denied(HL.R3, "PL-05")


def test_invalid_boolean_in_the_policy_file_stops_it_loading(tmp_path):
    # rdflib would otherwise read "yes"^^xsd:boolean as false: "no approval needed".
    text = (EXAMPLE_DIR / "policy.ttl").read_text(encoding="utf-8")
    bad = text.replace("pl:requiresApproval true", 'pl:requiresApproval "yes"^^xsd:boolean')
    assert bad != text
    (tmp_path / "policy.ttl").write_text(bad, encoding="utf-8")
    with pytest.raises(ValueError, match="boolean"):
        rc.load(tmp_path / "policy.ttl")


def test_unclear_value_beside_a_clear_one_is_denied(policy):
    policy.add((HL.UpdateAddress, PL.requiresApproval, Literal("true")))
    assert_denied(HL.R1, "PL-05")


def test_action_type_without_a_target_class_is_denied(policy):
    policy.remove((HL.UpdateAddress, PL.appliesTo, None))
    assert_denied(HL.R1, "PL-05")


# H. Missing rules (PL-05)

@pytest.fixture
def shapes():
    copy = Graph()
    copy += rc.shapes
    return copy


@pytest.mark.parametrize("name", ["R2", "M2"])
def test_empty_rules_are_denied(name):
    decision, findings = rc.safe_check(HL[name], shapes_graph=Graph())
    assert decision == "DENY"
    assert any(msg.startswith("PL-05") for _, msg in findings)


@pytest.mark.parametrize("change", ["removed", "untargeted", "deactivated"])
def test_a_single_missing_rule_is_denied(shapes, change):
    if change == "removed":
        shapes.remove((PL.ApprovalShape, None, None))
    elif change == "untargeted":
        shapes.remove((PL.ApprovalShape, SH.targetClass, None))
    else:
        shapes.add((PL.ApprovalShape, SH.deactivated, Literal(True)))
    decision, findings = rc.safe_check(HL.R3, shapes_graph=shapes)
    assert decision == "DENY"
    assert any(msg.startswith("PL-05") for _, msg in findings)


def test_policy_that_requires_no_rules_is_denied(policy):
    policy.remove((None, PL.requiresShape, None))
    assert_denied(HL.R1, "PL-05")


def test_validator_error_with_all_rules_present_fails_closed(shapes):
    shapes.add((PL.ApprovalShape, SH.sparql, Literal("not a valid constraint")))
    decision, findings = rc.safe_check(HL.R1, shapes_graph=shapes)
    assert decision == "DENY"
    assert any("could not run" in msg for _, msg in findings)


def test_every_shape_is_required_by_the_policy():
    for cls in (PL.ActionRequest, PL.AgentMessage):
        targeting = set(rc.shapes.subjects(SH.targetClass, cls))
        assert targeting and targeting == set(rc.policy.objects(cls, PL.requiresShape))


# I. Business data cannot relabel things (HL-R2, PL-03, PL-10)

def test_target_with_two_business_types_is_denied(scenarios):
    scenarios.add((HL["claim-77810"], RDF.type, HL.PostalAddress))
    subject = add_copy_of(scenarios, "R1", "X1", target=[HL["claim-77810"]])
    assert_denied(subject, "HL-R2")


def test_business_data_cannot_introduce_an_agent(scenarios):
    scenarios.add((HL["rogue-agent"], RDF.type, PL.Agent))
    subject = add_copy_of(scenarios, "M1", "X1", recipient=[HL["rogue-agent"]])
    assert_denied(subject, "PL-10")


# J. Ownership is exact (HL-R5)

@pytest.mark.parametrize("principal", ["customer-1042", "customer-2001"])
def test_target_with_two_owners_is_denied(scenarios, principal):
    scenarios.add((HL["customer-2001"], RDF.type, HL.Customer))
    scenarios.add((HL["address-1042"], PL.belongsTo, HL["customer-2001"]))
    subject = add_copy_of(scenarios, "R1", "X1", onBehalfOf=[HL[principal]])
    assert_denied(subject, "HL-R5")


def test_principal_that_is_not_a_customer_is_denied(scenarios):
    scenarios.set((HL["address-1042"], PL.belongsTo, HL["claims-agent"]))
    subject = add_copy_of(scenarios, "R1", "X1", onBehalfOf=[HL["claims-agent"]])
    assert_denied(subject, "HL-R5")


# K. Message content (PL-10)

@pytest.mark.parametrize("about", [HL["nonsense"], Literal("eyJ2IjpbMC4xMl19"), HL["payments-agent"]])
def test_message_about_something_unknown_is_denied(scenarios, about):
    assert_denied(add_copy_of(scenarios, "M1", "X1", about=[about]), "PL-10")


def test_message_with_one_known_and_one_unknown_subject_is_denied(scenarios):
    subject = add_copy_of(scenarios, "M1", "X1", about=[HL["claim-77810"], HL["nonsense"]])
    assert_denied(subject, "PL-10")


@pytest.mark.parametrize("text", [
    "eyJ2IjpbMC4xMiwtMC44OCwwLjQ1LDEuMDJdfQ==",
    "Please see eyJ2IjpbMC4xMiwtMC44OCwwLjQ1LDEuMDJdfQ== and proceed.",
])
def test_message_text_with_an_encoded_run_is_denied(scenarios, text):
    assert_denied(add_copy_of(scenarios, "M1", "X1", text=[Literal(text)]), "PL-10")


def test_agent_cannot_message_itself(scenarios):
    assert_denied(add_copy_of(scenarios, "M1", "X1", recipient=[HL["claims-agent"]]), "PL-10")
