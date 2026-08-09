// Third-Review deck claims vs evidence. Mirrors RegContest-Phase1/review-analysis/claims-status.md
export const CLAIMS = [
  { c: "E1 artifact overhead p95 < 100 ms", e: "79.8 ms — eval_results.json", s: "done" },
  { c: "E1 end-to-end p95 < 250 ms", e: "81.4 ms", s: "done" },
  { c: "E3 inside-region soundness = 100%", e: "453/453 vs full-pipeline oracle", s: "done" },
  { c: "E4 zero unsound auto-decisions", e: "unsound = 0; 478/654 escalated", s: "done" },
  { c: "E5 RBI §6 coverage = 100%", e: "361/361 artifacts", s: "done" },
  { c: "Re-decision without model call", e: "p95 0.95 ms, model_invoked = false", s: "done" },
  { c: "Ed25519 signing + audit store", e: "signing.py / evidence.py", s: "done" },
  { c: "Axis-A model comparison (real data)", e: "monotone 0.957 vs unconstrained 0.993 → −3.6 AUC pts", s: "done" },
  { c: "Journal paper draft", e: "journal-draft/", s: "done" },
  { c: '"Validated under Locust load (~100 users/30 min)"', e: "no locustfile; n=400 single-process", s: "over" },
  { c: '"make demo / make eval" from fresh clone', e: "no Makefile; only scripts/*.py", s: "over" },
  { c: '"calibrated to RBI/CIBIL"', e: "now testable — name the reference, report JS", s: "over" },
  { c: "E6 recourse quality vs post-hoc baseline", e: "no E6 code / no baseline yet", s: "pend" },
  { c: "Per-stage latency breakdown", e: "eval measures model-only vs full only", s: "pend" },
  { c: "30-min stability / no memory growth", e: "not measured", s: "pend" },
];

export const STATUS = {
  done: { label: "done", tone: "ok" },
  over: { label: "overclaim", tone: "bad" },
  pend: { label: "pending", tone: "warn" },
};
