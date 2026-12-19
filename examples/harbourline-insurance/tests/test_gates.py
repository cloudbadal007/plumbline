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
from rdflib.namespace import PROV, RDF, SH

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
