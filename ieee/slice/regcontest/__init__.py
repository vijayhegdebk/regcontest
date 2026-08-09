"""RegContest — Phase-1 vertical slice.

A runnable demonstration of contestability-by-construction for an Indian
retail personal-loan decision:

    decision  ->  signed contestability artifact  ->  sound, model-free re-decision

The re-decisioning runtime (`redecision.py`) never invokes the scoring model.
It proves an APPROVE only over a region where monotonicity guarantees the
outcome (a contestation that *dominates* a pre-computed counterfactual witness),
checks the hard policy analytically, and escalates everywhere else.
"""

__version__ = "0.1.0"
