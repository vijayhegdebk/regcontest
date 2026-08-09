# 1. Introduction

*Original prose. Citations author-year; full list in `references.md`.*

## 1.1 Background and motivation

Automated adverse credit decisions are among the highest-stakes interactions an individual has with an algorithmic system. A rejection can shape access to housing, education, and economic mobility, yet the affected person is rarely given a precise, actionable account of why the decision was reached or what would change it. In the prevailing operational pattern, a rejected applicant receives a generic notification, contacts a call centre whose agents cannot see the model's reasoning, files a grievance, and waits for a manual review whose typical horizon is on the order of two weeks. The institution incurs operational cost on each such case, and — critically — neither party learns what would actually have altered the outcome.

This pattern is intensifying as financial institutions adopt increasingly complex and, prospectively, agentic decisioning systems. As the locus of a decision diffuses across multiple models and tools, the post-hoc grievance workflow becomes both costlier to service and less informative to the customer. The regulatory response has been to assert a *right* to contest automated decisions — the Reserve Bank of India's Guidelines on Digital Lending (Section 6), Article 86 of the EU AI Act, and the adverse-action regime of the US Fair Credit Reporting Act all require that affected individuals be able to understand and challenge such decisions. What the regulations do not provide is a *mechanism*: there is no published technical pattern by which contestability can be enacted efficiently at the point of decision in a regulated banking setting.

## 1.2 The gap this work addresses

The research and industrial literature contains two strong but disjoint strands. The first provides **bank-side runtime governance** for AI systems — telemetry, authorisation, conformance, drift, and containment frameworks designed to give a model-risk-management (MRM) function a defensible audit trail (Sudjianto et al. 2026; Wang et al. 2025). These frameworks are powerful but entirely institution-facing; they presume that any explanation reaching the customer happens through the existing grievance workflow. The second strand treats **contestability** as a property to be *measured or argued for* after the fact — through composite assessment scores (the Contestability Assessment Score, 2025) or computational-argumentation frameworks (Toni et al. 2024). These approaches characterise whether a system *is* contestable; they do not *enact* contestability inside the decision.

RegContest occupies the empty intersection: a mechanism that, *by construction* at decision time, produces a customer-facing, regulation-bound artifact from which a sound re-decision can be computed. The distinguishing technical claim is not the use of counterfactual explanations or policy engines — these are established and reused — but a soundness guarantee on the re-decisioning runtime, made precise over a characterised region of contestations.

## 1.3 Contributions of Phase-1

1. A locked, machine-verifiable **contestability-artifact schema** binding decision, policy, recourse, and regulation.
2. A **re-decisioning runtime** that serves re-decisions from the artifact without re-invoking the model, with an explicit escalation boundary.
3. A **formal soundness result**: consistency of the runtime's re-decision with the full pipeline over the re-decidable region, plus completeness of escalation outside it — enabled by monotone policy predicates and a monotonicity-constrained model.
4. A clause-level **RBI Digital Lending §6 mapping enforced in code** at artifact-assembly time.
5. An **evaluation design** and reference implementation on a disclosed synthetic Indian-retail-credit dataset.

## 1.4 Scope and non-goals

Phase-1 addresses a single use case (personal-loan adjudication, Indian retail credit) and a single regulation end-to-end (RBI DL §6). It is explicitly **not** a new explainability technique, **not** a replacement for human grievance officers (it accelerates the common case and escalates the rest), **not** a claim of regulatory acceptance (only of mechanical satisfiability), and **not** an agentic system (it is the contestability infrastructure that agentic decisioning will require). Cryptographic verifiability, multi-agent flows, drift detection, and additional use cases are deferred to Phase-2 and beyond.

## 1.5 Report organisation

Section 2 surveys the literature; Section 3 formalises the research gap; Section 4 describes the proposed system; Section 5 presents the architecture; Section 6 details the algorithms and the soundness theorem; Section 7 states expected outcomes; references follow. Companion documents provide the architecture figure, the algorithm design, and the evaluation framework.
