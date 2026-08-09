"""Assembler gate tests (Algorithm 2 / 7): completeness gate, §6 gate, signing."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from regcontest import assembler, decision as decision_mod, derivation, regulation
from regcontest.model import load_model

MODEL = load_model()


def _approve_case():
    return {
        "monthly_income": 120000.0, "existing_emi_monthly": 5000.0,
        "requested_emi": 8000.0, "cibil_score": 800.0,
        "employment_tenure_months": 60.0, "subject_ref": "t",
    }


def test_artifact_signed_and_valid():
    ctx = decision_mod.decide(_approve_case(), MODEL)
    art = assembler.generate_artifact(ctx, MODEL)
    v = assembler.validate(art)
    assert v["valid"] is True
    assert v["signature_valid"] and v["derivation_complete"] and v["rbi6_coverage_full"]


def test_tamper_detection():
    ctx = decision_mod.decide(_approve_case(), MODEL)
    art = assembler.generate_artifact(ctx, MODEL)
    art.inputs["monthly_income"] = 1.0  # tamper after signing
    assert assembler.validate(art)["signature_valid"] is False


def test_completeness_gate_refuses_incomplete_tree(monkeypatch):
    """If the derivation tree is not input-complete, the assembler must refuse."""
    monkeypatch.setattr(derivation, "is_input_complete", lambda tree, required=None: False)
    ctx = decision_mod.decide(_approve_case(), MODEL)
    with pytest.raises(assembler.AssemblyRefused):
        assembler.generate_artifact(ctx, MODEL)


def test_rbi6_gate_refuses_on_missing_coverage(monkeypatch):
    """If a required §6 clause is unsatisfied, the assembler must refuse."""
    real = regulation.build_mapping

    def broken(*a, **k):
        m = real(*a, **k)
        m["rbi.dl.6.1"]["satisfied"] = False
        return m

    monkeypatch.setattr(regulation, "build_mapping", broken)
    ctx = decision_mod.decide(_approve_case(), MODEL)
    with pytest.raises(regulation.RegulationCoverageError):
        assembler.generate_artifact(ctx, MODEL)
