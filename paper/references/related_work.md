# Related Work

The literature most relevant to RegContest falls into four tiers. Tier 1 must be cited and engaged with directly. Tier 2 must be cited. Tier 3 is supporting context. Tier 4 informs future-work framing.

This file is the source of truth for the related-work section of the paper.

## Tier 1 — Direct competitors and foundations

### Sudjianto et al. 2026 — *Scalable Runtime Governance for Agentic AI in Financial Services*

- **Affiliation:** Wells Fargo, Alan Turing Institute.
- **Source:** SSRN 6567199.
- **What it does:** Proposes a runtime governance framework for agentic AI in financial services, with components for telemetry, authorisation, conformance, drift, and containment. The strongest published bank-side framework to date.
- **What it does not do:** No customer-facing artifact. Everything is bank-internal. The framework presumes that explanations to customers happen via existing grievance workflows.
- **Why this matters most:** This is the closest competitor work. The RegContest paper must position carefully against it. The framing is: Sudjianto provides the bank-side runtime governance; RegContest snaps the missing customer-side artifact onto frameworks like his.

### Wang et al. 2025 — *MI9 — Agentic Model Risk Management*

- **Affiliation:** Barclays MRM.
- **Source:** arXiv:2508.03858.
- **What it does:** Six-component runtime safety framework for agentic AI: agency-risk index, FSM conformance, graded containment, telemetry, authorisation, drift detection.
- **What it does not do:** No contestability component. Audit trail only. The framework is for the MRM officer, not the customer.
- **Why this matters:** Second-closest competitor work. Combined citation with Sudjianto establishes the "bank-side runtime governance landscape" against which RegContest is positioned.

### Mavračić 2025 — *Policy Cards*

- **Source:** arXiv:2510.24383.
- **What it does:** Machine-readable policy specifications with NIST / ISO / EU AI Act crosswalks. A clean format for declaring what an AI system's policies are.
- **What it does not do:** Static specifications. Not bound to specific runtime decisions; says nothing about contestation.
- **Why this matters:** RegContest's policy bundles are conceptually downstream of Policy Cards — a Policy Card declares the policy, a RegContest bound policy clause is what fired in a specific decision derived from it.

### Sudjianto et al. 2022 — *Explaining Adverse Actions in Credit Decisions*

- **Source:** arXiv:2204.12365.
- **What it does:** Discusses how to explain adverse credit decisions to customers in a regulatorily-compliant way. The intellectual ancestor of contestability work.
- **Why this matters:** This is the lineage. The 2022 paper asks "how do we explain adverse actions?" The 2026 paper asks "how do we govern agentic AI at runtime?" RegContest asks "how do we structure the artifact that connects them?"

## Tier 2 — Contestability literature

### *Explainable AI Systems Must Be Contestable* (CAS)

- **Source:** arXiv:2506.01662.
- **What it does:** Proposes the Contestability Assessment Score, a composite measure across 8 properties of a system's contestability.
- **What it does not do:** Measures contestability externally; does not enact contestability inside the decision. CAS is a post-hoc rating, not a runtime mechanism.
- **Why this matters:** The closest formalism competitor on the contestability side. RegContest must distinguish "post-hoc CAS scoring" from "by-construction artifact generation".

### Toni et al. 2024 — *Contestable AI Needs Computational Argumentation*

- **Source:** arXiv:2405.10729.
- **What it does:** Argues contestability requires explicit computational argumentation frameworks (assumptions-based, ABA-style).
- **Why this matters:** A theoretical underpinning we can engage with. The causal derivation tree in RegContest is a constrained form of computational argumentation tailored to regulated banking.

### Toni et al. 2025 — *Time Can Invalidate Algorithmic Recourse*

- **Source:** ACM FAccT, DOI 10.1145/3715275.3732008.
- **What it does:** Shows that counterfactual recourse can become invalid as model and data drift over time.
- **Why this matters:** Directly motivates the `temporal_validity` field on each counterfactual in the artifact, and the policy-relevance drift detector in v2.

### Schmude et al. 2025

- **Source:** arXiv:2504.18236.
- **What it does:** User study on how customers actually use explanations of AI decisions, finding that actionable counterfactuals are valued over feature attributions.
- **Why this matters:** Empirical support for prioritising counterfactuals in the artifact design.

### Nguyen et al. 2026 — *Multi-Agent Algorithmic Care Systems Demand Contestability*

- **Source:** arXiv:2603.20595.
- **What it does:** Extends contestability arguments to multi-agent algorithmic systems in care contexts.
- **Why this matters:** Adjacent domain; supports the multi-agent extension in v2.

## Tier 3 — Sector and adjacent context

### Butt et al. 2026 — *AgentGov-SC*

- **Source:** arXiv:2605.01091.
- **What it does:** Agentic governance for smart cities.
- **Why this matters:** Confirms the broader research wave; cited as evidence of timeliness.

### AGENTSAFE (IBM)

- **Source:** arXiv:2512.03180.
- **What it does:** Safety framework for agentic AI.
- **Why this matters:** Adjacent safety framework; mentioned in motivation.

### Agentic AI for Financial Crime Compliance

- **Source:** arXiv:2509.13137.
- **Why this matters:** Use-case adjacent to RegContest's potential AML use case (v2).

### Kubam 2025 — *Agentic Credit*

- **Source:** arXiv:2601.00818.
- **Why this matters:** Sector context for the agentic credit decisioning use case.

### Lyons et al. 2021

- **Source:** ACM DOI 10.1145/3449180.
- **Why this matters:** Foundational work on trust and contestability of automated systems.

### Murugesan 2025

- **Source:** IEEE DOI 10.1109/MIS.2025.3544940.
- **Why this matters:** Recent IEEE Intelligent Systems coverage of agentic AI governance.

### Kurshan, Balch, Byrd

- **Source:** arXiv:2512.11933.
- **Why this matters:** Financial services AI governance landscape.

## Tier 4 — Future-work hooks

### Kao 2026 — Cryptographic Evidence

- **Source:** arXiv:2511.17118.
- **What it does:** Cryptographic primitives for verifiable AI decision evidence.
- **Why this matters:** RegContest v2 future direction. The artifact schema is being designed to be ZKP-amenable so a future cryptographic verifiability layer can be added without breaking changes.

### ZKMLOps

- **Source:** arXiv:2510.26576.
- **Why this matters:** Operational framework for ZKP-based ML verifiability. Same v2 future direction.

## Regulatory anchors (not literature but cited)

- **Reserve Bank of India.** *Guidelines on Digital Lending*, September 2022, updated through 2024–25. **Section 6** is the anchor for this work.
- **European Parliament and Council.** *Regulation (EU) 2024/1689 — the AI Act*, June 2024. **Articles 14 (Human Oversight)** and **86 (Right to Explanation of Individual Decision-Making)**.
- **Federal Reserve / OCC / FDIC.** **SR 26-2** *Interagency Guidance on Model Risk Management*, April 17 2026. Explicitly excludes agentic AI from scope but requires REs to govern it. Motivational, not normative, for this work.
- **15 U.S.C. §1681 et seq.** *Fair Credit Reporting Act (FCRA)*. Adverse action notice requirements; parallel regime to RBI §6.

## The comparison table for the paper

This is the table that appears in the paper's related-work section. It is also the table that appears on slide 6 of the zeroth-review deck.

| Work | Domain | Bank-side or Customer-side | Artifact at Decision Time? | What's Missing |
|------|--------|----------------------------|----------------------------|----------------|
| **Sudjianto et al. 2026** (Wells Fargo + Alan Turing) | Financial Services | Bank-side only | No | No customer-facing artifact |
| **MI9 / Wang et al. 2025** (Barclays MRM) | Agentic AI | Bank-side | No | No contestability component |
| **Policy Cards** (Mavračić 2025) | AI Governance | Both (static) | No | Not bound to runtime decisions |
| **CAS** | Trustworthy AI | Customer-side | Score only | Post-hoc, not by-construction |
| **GaaS** (Gaurav et al. 2025) | Multi-agent | Bank-side | No | No artifact generation |
| **Toni et al. 2025** (FAccT) | Trustworthy AI | Customer-side | No | No policy binding |
| **AgentGov-SC** (Butt et al. 2026) | Smart Cities | Both | Partial | Procedural / post-hoc; not finance |
| **Kao 2026** (Cryptographic) | Regulated AI workflows | Both | Cryptographic | Complementary primitive, not contestability |
| **RegContest** (this work) | **Regulated Banking** | **Both** | **Yes** | **Synthesises bank-side runtime governance with customer-side contestability** |

## Citations that have been independently verified

Each Tier 1 and Tier 2 citation above has been verified by visiting the source (SSRN / arXiv / ACM DL) and confirming the paper exists with the claimed authors, title, and content summary. Do not add citations to this file without verifying first.
