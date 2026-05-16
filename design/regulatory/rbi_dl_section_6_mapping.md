# RBI Digital Lending Guidelines — Section 6 Mapping

This document is the canonical mapping between the Reserve Bank of India's Guidelines on Digital Lending (Section 6 — Grievance Redressal Mechanism) and the fields of the Contestability Artifact.

The point of this mapping is to make the regulatory claim *defensible*. The paper does not say "we generally support RBI compliance" — it says "for each clause of §6, this exact artifact field provides mechanical satisfaction at decision time."

## The regulation

The Reserve Bank of India's **Guidelines on Digital Lending** (issued September 2022, updated through 2024–25) governs digital lending by Regulated Entities (REs) — banks, NBFCs, and lending service providers operating in the digital channel.

Section 6 of the guidelines covers the grievance redressal mechanism that an RE must provide to digitally-acquired customers.

For the full text of the regulation, see the RBI's official PDF: <https://rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx>. The canonical clause references below use the RBI's numbering.

## Why this regulation specifically

Three reasons.

1. **Specificity over aspiration.** Section 6 lists concrete obligations — what must be communicated, by when, with what escalation. Many AI-governance regulations are aspirational ("be transparent", "respect dignity"). §6 has SLAs and named responsibilities.

2. **Indian context.** Plays to your domain depth at Finacle. Your tacit knowledge of Indian retail banking — what FOIR means in practice, how grievance officers actually behave, what customers actually ask for — is a defensive moat against generic CS researchers proposing the same framework without the domain anchoring.

3. **Cross-border generalisation.** Section 6 obligations parallel:
   - **EU AI Act Article 86** (Right to Explanation of Individual Decision-Making)
   - **EU AI Act Article 14** (Human Oversight)
   - **US FCRA** adverse action notice requirements
   - **US ECOA** notice of action provisions

   One regulation deeply done generalises naturally to many.

## The mapping table

| RBI DL clause | Obligation in plain language | Artifact field that satisfies it | Failure mode if absent |
|---|---|---|---|
| **§6.1** | The RE must inform the customer of the reasons for any adverse action. | `bound_policy_clauses[].title` and `.regulation_human` for the violated clause(s) | Customer rejected without knowing why. |
| **§6.2** | A grievance redressal officer must be designated and accessible. | `appeal_path.escalation` names the escalation route. | No human in the loop for edge cases. |
| **§6.3** | A defined SLA for resolution of grievances must be maintained. | `appeal_path.options[].expected_redecision_latency_ms` and `appeal_path.escalation_sla_hours` | Customer waits indefinitely. |
| **§6.4** | Records of grievances and resolutions must be retained for at least 5 years. | The artifact store itself (WORM, 10-year retention per implementation default). | No audit trail. |
| **§6.5** | The reasons for rejection must be clear, specific, and (where possible) actionable. | `minimal_counterfactuals[]` provides the actionable next steps. | Rejection feels arbitrary. |

## What the paper claims

> "We demonstrate that the contestability artifact, when bound to RBI Digital Lending Guidelines §6, mechanically satisfies each clause's obligation at decision time. This eliminates the post-hoc grievance response loop currently required by §6.3 in the common case, while preserving the escalation path required by §6.2 for edge cases."

This is a defensible, narrow, important claim.

## What the paper does NOT claim

- That RegContest fully replaces grievance redressal officers, manual review, or any human in the loop. The artifact *accelerates the common case*; humans handle escalations.
- That regulatory acceptance is achieved by satisfying the clauses programmatically. Acceptance is a separate process involving the RE's compliance team and the regulator. The thesis demonstrates mechanical satisfiability, not regulatory blessing.
- That this mapping suffices for the EU AI Act or US FCRA. Those are mentioned as parallel regimes for which an analogous mapping could be built; doing them is v2.

## Implementation requirements

The mapping is enforced in code at three points.

1. **Artifact assembly time.** The assembler refuses to emit an artifact unless every required clause of §6 has a corresponding satisfied field. This is a hard runtime check, not a documentation contract.

2. **Manifest validation time.** Every use-case manifest must declare which regulation it binds to. The manifest validator checks the bound regulation has full coverage in the schema.

3. **Audit time.** A weekly compliance report runs over the artifact store and surfaces any artifacts where the mapping was technically present but the field values were empty or default. This catches "checkbox compliance" patterns.

## Open issues

- **Joint applications.** §6 was written assuming a single applicant. The mapping does not yet handle the multi-applicant case cleanly. Deferred to v0.2.
- **Cross-border applicants.** When an applicant is a foreign national or NRI, additional regulations (FEMA, FATCA) may layer on. Deferred to v2.
- **Loan top-ups and re-applications.** §6 implicitly assumes a single decision; serial decisions on the same customer raise questions about whether each gets its own artifact. The current design says yes. Confirm with guide.

## Anchor citations

- Reserve Bank of India. *Guidelines on Digital Lending.* September 2022; updated 2024-25.
- European Parliament and Council. *Regulation (EU) 2024/1689 — the AI Act.* June 2024. Articles 14 and 86.
- Federal Reserve, OCC, FDIC. *SR 26-2: Interagency Guidance on Model Risk Management.* April 2026. (Note: explicitly excludes agentic AI from scope but requires REs to govern it; this is part of the *motivation* for the work, not the regulation mapping.)
- 15 U.S.C. §1681 et seq. *Fair Credit Reporting Act (FCRA).* Adverse action notice requirements.
