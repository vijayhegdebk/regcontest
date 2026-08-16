// Client for the vertical-slice FastAPI service (regcontest/service.py).
//
// In dev, Vite proxies /v1 -> http://127.0.0.1:8000 (see vite.config.js), so
// the browser stays same-origin. Start the backend with, from
// regcontest-vertical-slice/:  make serve
//
// Every call here hits the real pipeline. Nothing in the demo UI is mocked;
// when the service is down the UI says so rather than falling back to fixtures.

const BASE = "";

export class ApiDown extends Error {
  constructor(cause) {
    super("RegContest service is not reachable on http://127.0.0.1:8000");
    this.name = "ApiDown";
    this.cause = cause;
  }
}

async function req(path, { method = "GET", body } = {}) {
  let res;
  try {
    res = await fetch(BASE + path, {
      method,
      headers: body !== undefined ? { "Content-Type": "application/json" } : undefined,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch (e) {
    throw new ApiDown(e); // network-level failure = service not running
  }
  if (!res.ok) {
    let detail = `${res.status} ${res.statusText}`;
    try {
      const j = await res.json();
      if (j && j.detail) detail = typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail);
    } catch {
      /* response body was not JSON; keep the status line */
    }
    throw new Error(detail);
  }
  return res.json();
}

export const api = {
  health: () => req("/"),

  // demo surface
  bank: () => req("/v1/demo/bank"),
  personas: () => req("/v1/demo/personas"),
  journey: () => req("/v1/demo/journey"),
  decidePersona: (id) => req(`/v1/demo/personas/${id}/decide`, { method: "POST" }),

  // the real pipeline
  decide: (application) => req("/v1/decide", { method: "POST", body: application }),
  artifact: (id) => req(`/v1/artifacts/${id}`),
  verify: (id) => req(`/v1/artifacts/${id}/verify`, { method: "POST" }),
  contest: (decision_id, proposed_changes) =>
    req("/v1/contest", { method: "POST", body: { decision_id, proposed_changes } }),
  disclose: (id, field) => req(`/v1/artifacts/${id}/disclose/${field}`),

  // v2 surface (regcontest/service_v2.py) — backs the v2 journey. Purely
  // additive: the v1 calls above are unchanged and still back the v1 pages.
  v2: {
    journey: () => req("/v2/demo/journey"),
    model: () => req("/v2/demo/model"),
    region: () => req("/v2/demo/region"),
    gaps: () => req("/v2/demo/gaps"),
    secondUseCase: () => req("/v2/demo/second-use-case"),
    decideFlow: (id) => req(`/v2/demo/personas/${id}/decide`, { method: "POST" }),
    drift: (decision_id, proposed_changes, scenario = "policy_bundle") =>
      req("/v2/demo/drift", { method: "POST", body: { decision_id, proposed_changes, scenario } }),
    zkProve: (decision_id, proposed_changes) =>
      req("/v2/zk/prove", { method: "POST", body: { decision_id, proposed_changes } }),
    zkVerify: (proof) => req("/v2/zk/verify", { method: "POST", body: { proof } }),
  },
};

// ---------------------------------------------------------------- helpers ---

export const inr = (n) =>
  typeof n === "number"
    ? "₹" + n.toLocaleString("en-IN", { maximumFractionDigits: 0 })
    : String(n ?? "—");

export const FEATURE_LABELS = {
  monthly_income: "Monthly income",
  existing_emi_monthly: "Existing EMI",
  requested_emi: "Requested EMI",
  cibil_score: "CIBIL score",
  employment_tenure_months: "Employment tenure",
  foir: "FOIR",
  // card-limit manifest (second use case)
  requested_limit: "Requested limit",
  utilization_pct: "Card utilization",
  account_age_months: "Account age",
  limit_multiple: "Limit / income",
};

export const featureLabel = (f) => FEATURE_LABELS[f] || f;

// Money-valued features render as currency; these do not.
const NON_CURRENCY = new Set([
  "cibil_score", "employment_tenure_months", "foir",
  "utilization_pct", "account_age_months", "limit_multiple",
]);

export function featureValue(f, v) {
  if (v === null || v === undefined) return "—";
  if (f === "foir" || f === "limit_multiple") return Number(v).toFixed(3);
  if (f === "utilization_pct") return `${(Number(v) * 100).toFixed(1)}%`;
  if (f === "employment_tenure_months" || f === "account_age_months") return `${Math.round(v)} mo`;
  if (NON_CURRENCY.has(f)) return String(Math.round(v));
  return inr(v);
}

export const bandTone = (d) =>
  d === "approved" ? "ok" : d === "rejected" ? "bad" : d === "manual_review" ? "warn" : "info";

export const bandLabel = (d) =>
  ({ approved: "Approved", rejected: "Rejected", manual_review: "Manual review", escalated: "Escalated" }[d] || d);
