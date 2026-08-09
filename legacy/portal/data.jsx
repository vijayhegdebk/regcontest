// data.jsx — Synthetic Indian retail credit decisions and artifacts.
// All identifiers are fictional. Inputs realistic for RBI Digital Lending §6 mapping.
//
// NAME / OUTCOME DISTRIBUTION NOTE.
// Decisions in this synthetic set are driven purely by financial features (FOIR,
// CIBIL, tenure). Names are assigned afterwards and deliberately balanced across
// communities so that rejections / approvals / reviews never correlate with the
// apparent religion or caste of a surname. Per the artifact schema (v0.1), the
// real artifact carries only a hashed `subject_ref` — names here exist only to
// give the cockpit a humane feel for panel demos.

const APPLICANTS = [
  // [name, city, age, employer-type, monthly-income, existing-emi, FOIR, cibil, tenure-yrs, requested-amt, requested-tenor-mo]
  // [0] APPROVED
  ["Ananya Iyer",       "Bengaluru",   29, "Salaried · IT",         82000, 12500, 0.42, 762, 5.2, 350000, 36],
  // [1] APPROVED
  ["Rohit Mehta",       "Mumbai",      34, "Salaried · BFSI",       95000, 28500, 0.52, 718, 8.1, 500000, 48],
  // [2] MANUAL REVIEW (soft CIBIL)
  ["Priya Sharma",      "Pune",        27, "Salaried · IT",         54800, 18500, 0.54, 689, 3.4, 350000, 36],
  // [3] APPROVED
  ["Vikram Sharma",     "Delhi NCR",   41, "Self-employed",         72000, 15000, 0.48, 705, 11.0, 450000, 48],
  // [4] APPROVED
  ["Meera Krishnan",    "Chennai",     32, "Salaried · IT",         68500,  8200, 0.40, 741, 6.5, 300000, 36],
  // [5] REJECTED (hard FOIR)
  ["Karan Malhotra",    "Hyderabad",   38, "Salaried · Healthcare", 88000, 32000, 0.58, 692, 9.3, 600000, 60],
  // [6] REJECTED (CIBIL + tenure)
  ["Imran Khan",        "Kochi",       26, "Salaried · IT",         46000, 12000, 0.49, 671, 2.8, 250000, 36],
  // [7] REJECTED (hard FOIR)
  ["Karthik Reddy",     "Bengaluru",   45, "Self-employed",         62000, 24500, 0.62, 644, 14.0, 400000, 48],
  // [8] APPROVED
  ["Daniel Joseph",     "Bengaluru",   31, "Salaried · Consulting", 78500, 10500, 0.39, 748, 7.0, 350000, 36],
  // [9] APPROVED
  ["Manish Gupta",      "Gurugram",    36, "Salaried · BFSI",      110000, 38000, 0.51, 712, 10.2, 700000, 60],
  // [10] MANUAL REVIEW
  ["Mary Thomas",       "Bengaluru",   28, "Salaried · IT",         58000, 14500, 0.46, 698, 4.2, 300000, 36],
  // [11] REJECTED (hard FOIR + soft CIBIL)
  ["Joseph Mathew",     "Pune",        43, "Self-employed",         95000, 42000, 0.61, 655, 13.5, 550000, 60],
  // [12] MANUAL REVIEW (soft CIBIL)
  ["Saira Hussain",     "Mumbai",      30, "Salaried · Media",      52000, 14000, 0.50, 681, 5.0, 280000, 36],
  // [13] APPROVED
  ["Ravi Iyengar",      "Bengaluru",   39, "Salaried · IT",        125000, 22000, 0.41, 776, 12.0, 800000, 60],
  // [14] APPROVED
  ["Pooja Desai",       "Ahmedabad",   33, "Salaried · BFSI",       71000, 19500, 0.49, 703, 6.8, 400000, 48],
  // [15] REJECTED (CIBIL + tenure)
  ["Harpreet Singh",    "Bengaluru",   25, "Salaried · IT",         42000, 16500, 0.55, 662, 2.1, 250000, 36],
  // [16] APPROVED
  ["Tabassum Sheikh",   "Mumbai",      37, "Salaried · Healthcare", 86000, 24000, 0.47, 728, 9.5, 500000, 48],
  // [17] APPROVED
  ["Gautam Menon",      "Bengaluru",   42, "Salaried · IT",        105000, 31000, 0.45, 738, 11.8, 650000, 60],
  // [18] MANUAL REVIEW (soft CIBIL)
  ["Cyrus Daruwala",    "Chennai",     29, "Salaried · IT",         64000, 22500, 0.51, 686, 4.6, 320000, 36],
  // [19] REJECTED (hard FOIR + soft CIBIL)
  ["Aarav Bhalla",      "Delhi NCR",   35, "Self-employed",         82000, 36000, 0.59, 668, 9.0, 450000, 48],
];

function makeDecision(i, a) {
  const [name, city, age, occ, income, emi, foir, cibil, tenure, loanAmt, tenor] = a;
  // FOIR convention: (existing_emi + proposed_loan_emi) / income.
  // Derive proposed_loan_emi so the seed FOIR is internally consistent.
  const totalObligation = Math.round(foir * income);
  const proposedEmi = Math.max(0, totalObligation - emi);

  // Decision rule mirrors the policy: hard FOIR cap 0.55, soft CIBIL 700, soft tenure 3y.
  const foirCap = 0.55;
  const hardFoirViolation = foir > foirCap;
  const cibilBelowTier2 = cibil < 700;
  const thinTenure = tenure < 3.0;

  let decision = "approved";
  if (hardFoirViolation) decision = "rejected";
  else if (cibilBelowTier2 && thinTenure) decision = "rejected";
  else if (cibilBelowTier2 || thinTenure) decision = Math.random() < 0.4 ? "manual_review" : "approved";

  // Stable per-index pseudo-time
  const baseTs = new Date("2026-05-11T08:00:00Z").getTime();
  const ts = new Date(baseTs + i * 1247000 + Math.floor(Math.random() * 60000)).toISOString();
  const decisionMs = 180 + Math.floor((i * 13) % 70);
  const artifactMs = 42 + Math.floor((i * 7) % 35);

  // ID
  const idStr = (i * 1543 + 99021).toString(36);
  const decisionId = "dec_" + idStr.padStart(10, "0");

  // Counterfactuals if rejected
  const cfs = [];
  if (decision === "rejected") {
    if (hardFoirViolation) {
      // (1) Reduce existing EMI — only emit if there is actually room to reduce.
      const rawReduce = Math.ceil((foir - foirCap) * income / 100) * 100;
      if (rawReduce > 0 && rawReduce <= emi) {
        const targetEmi = emi - rawReduce;
        cfs.push({
          cf_id: "cf_001",
          description: "Reduce existing monthly EMI burden by ₹" + rawReduce.toLocaleString("en-IN"),
          changes: [{ feature: "existing_emi_monthly", from: emi, to: targetEmi }],
          predicted_outcome: "approved",
          actionability: rawReduce < 6000 ? "high" : "medium",
          temporal_validity: "60d",
          confidence: 0.93,
        });
      }
      // (2) Document a higher income.
      const reqInc = Math.ceil((foir * income) / foirCap / 100) * 100;
      cfs.push({
        cf_id: "cf_" + (cfs.length + 1).toString().padStart(3, "0"),
        description: "Document monthly income above ₹" + reqInc.toLocaleString("en-IN"),
        changes: [{ feature: "monthly_income", from: income, to: reqInc }],
        predicted_outcome: "approved",
        actionability: "high",
        temporal_validity: "30d",
        confidence: 0.91,
      });
      // (3) Extend tenor — proposed EMI scales approximately as 1/tenor.
      const longTenor = Math.min(72, tenor + 12);
      const newProposed = Math.round(proposedEmi * tenor / longTenor);
      const newFoir = (emi + newProposed) / income;
      if (longTenor > tenor && newFoir <= foirCap) {
        cfs.push({
          cf_id: "cf_" + (cfs.length + 1).toString().padStart(3, "0"),
          description: "Extend requested tenor to " + longTenor + " months (reduces required EMI)",
          changes: [{ feature: "requested_tenor_months", from: tenor, to: longTenor }],
          predicted_outcome: "approved",
          actionability: "high",
          temporal_validity: "perpetual",
          confidence: 0.88,
        });
      }
    } else {
      cfs.push({
        cf_id: "cf_001",
        description: "Improve CIBIL score to ≥ 700 (currently " + cibil + ")",
        changes: [{ feature: "cibil_score", from: cibil, to: 700 }],
        predicted_outcome: "approved",
        actionability: "medium",
        temporal_validity: "90d",
        confidence: 0.86,
      });
      cfs.push({
        cf_id: "cf_002",
        description: "Provide proof of employment tenure ≥ 36 months",
        changes: [{ feature: "employment_tenure_months", from: Math.round(tenure * 12), to: 36 }],
        predicted_outcome: "approved",
        actionability: "high",
        temporal_validity: "perpetual",
        confidence: 0.84,
      });
    }
  }

  // Bound policy clauses
  const clauses = [
    {
      clause_id: "internal.credit.4.2.1",
      title: "Maximum FOIR for unsecured retail lending",
      regulation_ref: "rbi.md.lending.unsecured.foir_cap",
      regulation_human: "RBI Master Direction on Lending — FOIR Cap",
      predicate: "applicant.foir <= 0.55",
      outcome: hardFoirViolation ? "violated" : "satisfied",
      actual_value: foir,
      threshold: 0.55,
      weight: "hard_constraint",
    },
    {
      clause_id: "internal.credit.4.2.2",
      title: "Minimum CIBIL score for tier-2 unsecured lending",
      regulation_ref: "internal.credit.cibil_tier",
      regulation_human: "Internal Credit Policy — CIBIL Tiering",
      predicate: "applicant.cibil_score >= 700",
      outcome: cibilBelowTier2 ? "violated" : "satisfied",
      actual_value: cibil,
      threshold: 700,
      weight: "soft_constraint",
    },
    {
      clause_id: "internal.credit.4.3.1",
      title: "Minimum employment tenure",
      regulation_ref: "internal.credit.tenure_floor",
      regulation_human: "Internal Credit Policy — Tenure Floor",
      predicate: "applicant.employment_tenure_years >= 3.0",
      outcome: thinTenure ? "violated" : "satisfied",
      actual_value: Math.round(tenure * 10) / 10,
      threshold: 3.0,
      weight: "soft_constraint",
    },
  ];

  return {
    decision_id: decisionId,
    artifact_version: "0.1",
    use_case_id: "personal_loan_in_v1",
    issued_at: ts,
    decision,
    manifest_version: "uc-personal-loan-v3",
    policy_bundle_version: "pol-rbi-dl-v2",
    model_version: "credit-xgb-2026-04",
    subject_ref: "cust_hash_" + idStr.slice(0, 8),
    applicant_name: name,
    applicant_city: city,
    applicant_age: age,
    applicant_occupation: occ,
    inputs: {
      monthly_income: income,
      existing_emi_monthly: emi,
      proposed_loan_emi: proposedEmi,
      foir: foir,
      cibil_score: cibil,
      employment_tenure_years: tenure,
      requested_amount_inr: loanAmt,
      requested_tenor_months: tenor,
    },
    bound_policy_clauses: clauses,
    minimal_counterfactuals: cfs,
    appeal_path: cfs.length ? {
      options: cfs.map((cf, k) => ({
        option_id: "ap_" + (k + 1).toString().padStart(3, "0"),
        evidence_type: cf.changes[0].feature === "existing_emi_monthly" ? "loan_closure_certificate" :
                       cf.changes[0].feature === "monthly_income" ? "salary_slip" :
                       cf.changes[0].feature === "requested_tenor_months" ? "amended_application" :
                       cf.changes[0].feature === "cibil_score" ? "cibil_report" :
                       "employment_letter",
        description: cf.description,
        would_satisfy: [cf.cf_id],
        expected_redecision_latency_ms: 600 + (k * 200),
      })),
      escalation: "manual_review_after_2_failures",
      escalation_sla_hours: 48,
    } : null,
    causal_derivation: {
      kind: "decision",
      label: decision === "approved" ? "APPROVED · loan disbursable" : decision === "rejected" ? "REJECTED · adverse action" : "MANUAL_REVIEW · escalated",
      children: [
        {
          kind: "policy_check",
          label: "FOIR cap check",
          outcome: hardFoirViolation ? "violated" : "satisfied",
          children: [
            { kind: "feature", label: "existing_emi_monthly", value: "₹" + emi.toLocaleString("en-IN") },
            { kind: "feature", label: "monthly_income", value: "₹" + income.toLocaleString("en-IN") },
            { kind: "threshold", label: "foir ≤ 0.55", value: foir.toFixed(2) },
          ],
        },
        {
          kind: "model_score",
          label: "credit-xgb-2026-04 → " + (decision === "approved" ? "0.72 (approve)" : decision === "rejected" ? "0.38 (reject)" : "0.51 (margin)"),
          children: [
            { kind: "feature", label: "cibil_score", value: cibil, contrib: cibil >= 720 ? "+0.18" : cibil >= 700 ? "+0.06" : "−0.14" },
            { kind: "feature", label: "employment_tenure_years", value: tenure.toFixed(1), contrib: tenure >= 5 ? "+0.09" : "−0.05" },
            { kind: "feature", label: "foir", value: foir.toFixed(2), contrib: foir < 0.45 ? "+0.07" : "−0.12" },
          ],
        },
      ],
    },
    regulation_mapping: {
      "rbi.dl.6.1": { artifact_field: "bound_policy_clauses[].title", satisfied: true },
      "rbi.dl.6.2": { artifact_field: "appeal_path.escalation", satisfied: !!cfs.length },
      "rbi.dl.6.3": { artifact_field: "appeal_path.options[].expected_redecision_latency_ms", satisfied: !!cfs.length },
      "rbi.dl.6.4": { artifact_field: "(artifact store WORM, 10y retention)", satisfied: true },
      "rbi.dl.6.5": { artifact_field: "minimal_counterfactuals[]", satisfied: !!cfs.length },
    },
    signature: "ed25519:" + idStr + "f3a91c4e7b2d80",
    _meta: {
      decision_ms: decisionMs,
      artifact_ms: artifactMs,
    },
  };
}

const DECISIONS = APPLICANTS.map((a, i) => makeDecision(i, a));

// Volumes for the dashboard
const VOLUME_24H = [42, 51, 38, 47, 55, 49, 61, 58, 44, 52, 60, 67, 71, 69, 64, 58, 53, 49, 51, 47, 44, 41, 39, 46];
const LATENCY_24H = [82, 79, 88, 91, 84, 87, 92, 95, 98, 91, 88, 84, 87, 89, 94, 96, 92, 88, 85, 83, 80, 81, 85, 89];

const MANIFESTS = [
  {
    id: "personal_loan_in_v1",
    title: "Personal Loan · India · v3",
    status: "live",
    owner: "Lakshmi N · Loans LOB",
    regulation: "RBI Digital Lending §6",
    decisions_30d: 12847,
    contest_rate: 0.078,
    median_latency_ms: 84,
    model_binding: "credit-xgb-2026-04",
    policy_bundle: "pol-rbi-dl-v2",
    inputs: [
      "monthly_income", "existing_emi_monthly", "foir", "cibil_score",
      "employment_tenure_years", "requested_amount_inr", "requested_tenor_months",
    ],
  },
  {
    id: "card_limit_change_in_v1",
    title: "Card Limit Change · India · v1",
    status: "mock · platform demo",
    owner: "Anish R · Cards LOB",
    regulation: "RBI Master Direction on Credit Cards",
    decisions_30d: 0,
    contest_rate: null,
    median_latency_ms: null,
    model_binding: "(unbound)",
    policy_bundle: "pol-card-mc-v0",
    inputs: ["cardholder_id", "current_limit", "utilisation_3m", "delinquency_12m", "requested_new_limit"],
  },
];

const POLICIES = [
  {
    id: "pol-rbi-dl-v2",
    title: "RBI Digital Lending · v2",
    bound_to: ["personal_loan_in_v1"],
    clauses: 27,
    last_updated: "2026-04-22",
    authored_by: "Compliance Eng",
    rego_size_kb: 18.4,
  },
  {
    id: "pol-card-mc-v0",
    title: "Card Master Direction · v0 (mock)",
    bound_to: ["card_limit_change_in_v1"],
    clauses: 9,
    last_updated: "2026-05-02",
    authored_by: "Compliance Eng",
    rego_size_kb: 4.2,
  },
];

const PROJECT_PROGRESS = {
  phase: 2,
  week: 8,
  totalWeeks: 24,
  effortHrs: 195,
  effortBudget: 600,
  phases: [
    { id: 1, title: "Foundation", weeks: "1–4", status: "passed",   note: "Phase 1 gate cleared. Schema v0.1 locked." },
    { id: 2, title: "Build Core", weeks: "5–12", status: "active",  note: "Counterfactual & policy primitives in flight." },
    { id: 3, title: "Evaluate & Write", weeks: "13–20", status: "pending", note: "" },
    { id: 4, title: "Viva & Consolidation", weeks: "21–24", status: "pending", note: "" },
  ],
};

const DOC_TREE = [
  { group: "Project", items: [
    { id: "readme", title: "README", path: "README.md" },
    { id: "changelog", title: "Changelog", path: "CHANGELOG.md" },
    { id: "contributing", title: "Contributing", path: "CONTRIBUTING.md" },
  ]},
  { group: "Planning", items: [
    { id: "brief", title: "Project Brief", path: "planning/project_brief.md" },
    { id: "plan",  title: "24-Week Build Plan", path: "planning/24_week_plan.md" },
    { id: "pre",   title: "Premortem", path: "planning/premortem.md" },
    { id: "p-readme-planning", title: "Planning · README", path: "planning/README.md" },
  ]},
  { group: "Design", items: [
    { id: "schema", title: "Contestability Artifact · v0.1", path: "design/schemas/contestability_artifact_v0_1.md" },
    { id: "rbi",    title: "RBI §6 Mapping", path: "design/regulatory/rbi_dl_section_6_mapping.md" },
    { id: "d-readme", title: "Design · README", path: "design/README.md" },
  ]},
  { group: "Paper", items: [
    { id: "rw", title: "Related Work", path: "paper/references/related_work.md" },
    { id: "p-readme-paper", title: "Paper · README", path: "paper/README.md" },
  ]},
  { group: "Other READMEs", items: [
    { id: "u-readme", title: "UI workspace", path: "ui/README.md" },
    { id: "c-readme", title: "Code (impl)", path: "code/README.md" },
    { id: "docs-readme", title: "Docs root", path: "docs/README.md" },
    { id: "pres-readme", title: "Presentations", path: "presentations/README.md" },
    { id: "scr-readme", title: "Scripts", path: "scripts/README.md" },
  ]},
];

const DRIFT_SERIES = {
  // 14 days
  cf_validity: [0.97, 0.97, 0.96, 0.96, 0.96, 0.95, 0.95, 0.95, 0.94, 0.94, 0.93, 0.93, 0.92, 0.91],
  policy_relevance: [0.99, 0.99, 0.99, 0.99, 0.98, 0.98, 0.98, 0.98, 0.97, 0.97, 0.97, 0.97, 0.96, 0.96],
  model_psi: [0.04, 0.05, 0.05, 0.06, 0.06, 0.07, 0.08, 0.08, 0.09, 0.10, 0.10, 0.11, 0.12, 0.13],
};

window.RC_DATA = {
  DECISIONS,
  MANIFESTS,
  POLICIES,
  PROJECT_PROGRESS,
  DOC_TREE,
  VOLUME_24H,
  LATENCY_24H,
  DRIFT_SERIES,
};
