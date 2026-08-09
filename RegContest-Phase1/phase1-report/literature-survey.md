# 2. Literature Survey

*Original paraphrased analysis. Each work is summarised and critiqued; none is quoted. Full citations in `references.md`. Source-of-truth: `paper/references/related_work.md`.*

The literature relevant to RegContest organises into four themes: bank-side runtime governance, policy specification, contestability theory and measurement, and verifiability primitives. Each is reviewed for what it contributes and what it leaves open.

## 2.1 Bank-side runtime governance of AI

Sudjianto et al. (2026) present the most developed published framework for runtime governance of agentic AI in financial services, with components spanning telemetry, authorisation, conformance, drift, and containment. The framework is institution-facing: it equips a model-risk function with a defensible operational record. It does not, however, produce any customer-facing artifact, and it presumes that explanations reach affected individuals through pre-existing grievance channels. Wang et al. (2025), in the MI9 framework from a banking MRM context, propose a six-component runtime safety architecture (agency-risk indexing, finite-state-machine conformance, graded containment, telemetry, authorisation, and drift detection). MI9 is similarly oriented toward the risk officer; it contains no contestability component and treats the audit trail as its terminal output. Governance-as-a-service proposals (Gaurav et al. 2025) extend governance to multi-agent settings but remain operator-side. Collectively, this strand establishes a mature *institutional* substrate while leaving the *customer* side of contestability unaddressed.

## 2.2 Policy specification

Mavračić (2025) introduces Policy Cards, a machine-readable format for declaring an AI system's policies with crosswalks to NIST, ISO, and EU AI Act provisions. Policy Cards provide a clean, static declaration of *what an institution's policies are*. They are not bound to specific runtime decisions and say nothing about contestation. RegContest's bound policy clauses can be understood as the runtime instantiation of what a Policy Card declares: a Policy Card states a policy; a RegContest bound clause records which policy fired, with what value, in one concrete decision.

## 2.3 Adverse-action explanation

Sudjianto et al. (2022) examine how to explain adverse credit actions in a regulatorily compliant manner. This work is the intellectual antecedent of contestability-by-explanation: it asks how to communicate *why* a decision occurred. It stops short of contestation, however — an explanation is not a processable challenge with a service-level commitment and a guaranteed re-decision. RegContest extends explanation into an actionable, re-decidable contract.

## 2.4 Contestability theory and measurement

The Contestability Assessment Score (2025) proposes a composite measure across eight properties of a system's contestability. It is, by design, a *post-hoc external rating*: it characterises whether a deployed system is contestable, not a mechanism that makes a decision contestable as it is made. Toni et al. (2024) argue that genuine contestability requires explicit computational-argumentation frameworks, providing a theoretical underpinning; RegContest's causal derivation tree can be read as a constrained, typed argumentation structure specialised to regulated credit, narrow enough to admit a soundness proof. Toni et al. (2025) show that counterfactual recourse can be invalidated over time as models and data drift — a finding that directly motivates the temporal-validity field carried on each counterfactual in the artifact and the policy-relevance drift detector planned for Phase-2. Empirical work on how individuals actually use explanations (Schmude et al. 2025) finds that actionable counterfactuals are valued over feature attributions, supporting the counterfactual-first design of the artifact.

## 2.5 Adjacent governance and verifiability

Contemporary work confirms the breadth of the agentic-governance wave: agentic governance for smart cities (Butt et al. 2026), agentic safety frameworks (IBM AGENTSAFE), and surveys of financial-services AI governance (Murugesan 2025; Kurshan et al.). On the verifiability frontier, cryptographic-evidence primitives (Kao 2026) and operational frameworks for zero-knowledge ML verifiability (ZKMLOps) point toward a future in which an artifact's claims can be verified in zero knowledge; RegContest's schema is designed to be amenable to such a layer, which is deferred to Phase-2.

## 2.6 Synthesis

Two mature bodies of work flank the problem: institution-side governance that audits decisions for the bank, and contestability scholarship that measures or theorises contestability after the fact. Neither enacts, at decision time, a customer-facing, regulation-bound artifact from which a *sound* re-decision can be served. This is the gap formalised in Section 3.
