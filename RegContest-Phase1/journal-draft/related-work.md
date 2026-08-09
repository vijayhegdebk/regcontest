# Journal Draft — 2. Related Work

*Original paraphrased analysis with an explicit positioning table. No quotations. Citations in `../phase1-report/references.md`.*

## 2.1 Bank-side runtime governance
Sudjianto et al. (2026) and the MI9 framework (Wang et al. 2025) represent the state of the art in institution-side runtime governance of (agentic) AI in finance, covering telemetry, authorisation, conformance, drift, and containment. These frameworks are designed to satisfy a model-risk function and terminate in an audit trail; the customer is not a first-class participant. Governance-as-a-service proposals (Gaurav et al. 2025) generalise governance to multi-agent settings but remain operator-side. RegContest is complementary: it produces the customer-side artifact that such frameworks presuppose but do not generate.

## 2.2 Policy specification and adverse-action explanation
Policy Cards (Mavračić 2025) declare an institution's policies in machine-readable form with regulatory crosswalks, but are static and unbound to specific decisions. RegContest's bound clauses are the runtime instantiation of such declarations. Earlier work on explaining adverse credit actions (Sudjianto et al. 2022) addresses *why* a decision occurred without providing a processable, re-decidable contest; RegContest extends explanation into an actionable contract.

## 2.3 Contestability theory and measurement
The Contestability Assessment Score (2025) scores contestability post-hoc across eight properties; it rates systems rather than enacting contestability within a decision. Toni et al. (2024) argue that contestability requires explicit computational argumentation; our causal derivation tree is a constrained, typed argumentation structure amenable to a soundness proof. Toni et al. (2025) show recourse can be invalidated by drift, motivating the artifact's temporal-validity field. User studies (Schmude et al. 2025) find actionable counterfactuals are preferred over attributions, supporting our counterfactual-first artifact.

## 2.4 Recourse and counterfactual methods
Algorithmic recourse and counterfactual explanation (Wachter et al. 2017; Ustun et al. 2019; Mothilal et al. 2020, DiCE) supply the techniques RegContest reuses for flip-condition generation. Our contribution is not a new such method but the binding of counterfactuals into a regulation-bound artifact and a sound re-decisioning runtime over them.

## 2.5 Verifiability frontier
Cryptographic-evidence primitives (Kao 2026) and zero-knowledge ML verifiability (ZKMLOps) point toward verifiable artifact claims; our schema is designed to be amenable to such a layer, deferred to future work.

## 2.6 Positioning table

| Work | Side | Artifact at decision time | Sound model-free re-decision | Regulation-bound |
|---|---|---|---|---|
| Sudjianto 2026 | Bank | No | No | Partial |
| MI9 (Wang 2025) | Bank | No | No | No |
| Policy Cards 2025 | Both (static) | No | No | Crosswalk |
| CAS 2025 | Customer | Score | No | No |
| Toni 2024/2025 | Customer | No | No | No |
| DiCE / recourse | — | technique | n/a | No |
| Kao 2026 / ZKMLOps | Both | Cryptographic | No | No |
| **RegContest** | **Both** | **Yes** | **Yes (region)+escalation** | **Yes (RBI §6 in code)** |

The bottom row's joint properties are satisfied by no prior work — the formal gap RegContest addresses.
