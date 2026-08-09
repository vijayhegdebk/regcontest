import React, { useState } from "react";
import { Link } from "react-router-dom";
import { PageHead, Badge } from "../lib/ui.jsx";
import { CLAIMS, STATUS } from "../data/claims.js";

export default function Claims() {
  const [filter, setFilter] = useState("all");
  const counts = CLAIMS.reduce((a, x) => ((a[x.s] = (a[x.s] || 0) + 1), a), {});
  const rows = filter === "all" ? CLAIMS : CLAIMS.filter((c) => c.s === filter);

  return (
    <div>
      <PageHead eyebrow="Results" title="Third-Review Claims Audit"
        lead="Every claim in the Third-Review deck checked against actual evidence in the repo. Core research claims are backed by real measurements; overclaims are wording fixes to apply before presenting."
        right={
          <div className="seg">
            <button className={filter === "all" ? "on" : ""} onClick={() => setFilter("all")}>All {CLAIMS.length}</button>
            <button className={filter === "done" ? "on" : ""} onClick={() => setFilter("done")}>Done {counts.done || 0}</button>
            <button className={filter === "over" ? "on" : ""} onClick={() => setFilter("over")}>Overclaim {counts.over || 0}</button>
            <button className={filter === "pend" ? "on" : ""} onClick={() => setFilter("pend")}>Pending {counts.pend || 0}</button>
          </div>
        } />

      <div className="table-wrap">
        <table className="table">
          <thead><tr><th style={{ width: "42%" }}>Deck claim</th><th>Evidence</th><th style={{ textAlign: "right" }}>Status</th></tr></thead>
          <tbody>
            {rows.map((c, i) => (
              <tr key={i}>
                <td style={{ color: "var(--ink)", fontWeight: 500 }}>{c.c}</td>
                <td className="muted">{c.e}</td>
                <td style={{ textAlign: "right" }}><Badge tone={STATUS[c.s].tone}>{STATUS[c.s].label}</Badge></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="card-note" style={{ marginTop: 18, border: "1px solid var(--border)", borderRadius: "var(--r)" }}>
        Full matrix with fixes: <Link to="/docs/RegContest-Phase1/review-analysis/claims-status">Third-Review Claims Audit document →</Link>
      </div>
    </div>
  );
}
