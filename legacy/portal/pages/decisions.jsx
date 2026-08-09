// pages/decisions.jsx — Stream of decisions with filters/search.

function DecisionsPage({ decisions, onNav }) {
  const [filter, setFilter] = React.useState("all");
  const [q, setQ] = React.useState("");
  const [sort, setSort] = React.useState("recent");

  const filtered = React.useMemo(() => {
    let list = decisions.slice();
    if (filter !== "all") list = list.filter((d) => d.decision === filter);
    if (q.trim()) {
      const Q = q.toLowerCase();
      list = list.filter((d) =>
        d.applicant_name.toLowerCase().includes(Q) ||
        d.applicant_city.toLowerCase().includes(Q) ||
        d.decision_id.toLowerCase().includes(Q)
      );
    }
    if (sort === "recent") list.sort((a, b) => b.issued_at.localeCompare(a.issued_at));
    if (sort === "amount") list.sort((a, b) => b.inputs.requested_amount_inr - a.inputs.requested_amount_inr);
    if (sort === "foir")   list.sort((a, b) => b.inputs.foir - a.inputs.foir);
    return list;
  }, [decisions, filter, q, sort]);

  const counts = {
    all: decisions.length,
    approved: decisions.filter((d) => d.decision === "approved").length,
    rejected: decisions.filter((d) => d.decision === "rejected").length,
    manual_review: decisions.filter((d) => d.decision === "manual_review").length,
  };

  return (
    <div className="page">
      <div className="page-h">
        <div className="page-h-l">
          <span className="eyebrow ochre">§ Decisions · stream</span>
          <h1>Every decision the system has <em>made</em>.</h1>
          <div style={{ fontFamily: "var(--mono)", fontSize: 12, color: "var(--ink-3)", marginTop: 6 }}>
            personal_loan_in_v1 · {decisions.length} loaded · click any row to open its artifact
          </div>
        </div>
        <div className="page-h-r">
          <span className="pill"><span className="d"></span>artifact runtime · 84ms p95</span>
        </div>
      </div>

      <div className="card" style={{ marginBottom: 18 }}>
        <div style={{ display: "flex", padding: "12px 14px", gap: 12, alignItems: "center", flexWrap: "wrap", borderBottom: "1px solid var(--rule)" }}>
          <div style={{ display: "flex", gap: 0, border: "1px solid var(--rule)", background: "var(--paper)", borderRadius: 2 }}>
            {[
              ["all", "All", counts.all],
              ["approved", "Approved", counts.approved],
              ["rejected", "Rejected", counts.rejected],
              ["manual_review", "Review", counts.manual_review],
            ].map(([id, label, ct]) => (
              <button
                key={id}
                className={"btn " + (filter === id ? "" : "btn-soft")}
                style={{ borderRadius: 0, borderLeft: 0, borderTop: 0, borderBottom: 0, borderRight: "1px solid var(--rule)" }}
                onClick={() => setFilter(id)}
              >
                {label} <span style={{ marginLeft: 6, opacity: 0.6 }}>{ct}</span>
              </button>
            ))}
          </div>
          <div style={{ flex: 1, position: "relative", minWidth: 180 }}>
            <input
              placeholder="Search by name, city, decision_id…"
              value={q}
              onChange={(e) => setQ(e.target.value)}
              style={{
                width: "100%", padding: "8px 10px", fontFamily: "var(--sans)", fontSize: 13,
                border: "1px solid var(--rule)", background: "var(--paper)", color: "var(--ink)",
                borderRadius: 2, outline: 0,
              }}
            />
          </div>
          <select
            value={sort}
            onChange={(e) => setSort(e.target.value)}
            style={{ padding: "7px 10px", fontFamily: "var(--mono)", fontSize: 11, letterSpacing: ".08em",
              textTransform: "uppercase", border: "1px solid var(--rule)", background: "var(--paper)",
              color: "var(--ink-2)", borderRadius: 2 }}
          >
            <option value="recent">Sort · most recent</option>
            <option value="amount">Sort · loan amount</option>
            <option value="foir">Sort · FOIR (desc)</option>
          </select>
        </div>

        <table className="tbl">
          <thead>
            <tr>
              <th style={{ width: 130 }}>ID</th>
              <th>Applicant</th>
              <th style={{ width: 110 }} className="num">Loan · Tenor</th>
              <th style={{ width: 100 }} className="num">Income</th>
              <th style={{ width: 80 }} className="num">EMI</th>
              <th style={{ width: 70 }} className="num">FOIR</th>
              <th style={{ width: 70 }} className="num">CIBIL</th>
              <th style={{ width: 80 }} className="num">Tenure</th>
              <th style={{ width: 130 }}>Decision</th>
              <th style={{ width: 90 }} className="num">Latency</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((d) => (
              <tr key={d.decision_id} onClick={() => onNav("artifact", d.decision_id)}>
                <td className="id">{d.decision_id.slice(0, 14)}</td>
                <td>
                  <div>{d.applicant_name}</div>
                  <div style={{ color: "var(--ink-4)", fontSize: 11 }}>{d.applicant_city} · {d.applicant_occupation}</div>
                </td>
                <td className="num">
                  {fmtINR(d.inputs.requested_amount_inr)}
                  <div style={{ fontSize: 11, color: "var(--ink-4)" }}>{d.inputs.requested_tenor_months}mo</div>
                </td>
                <td className="num">{fmtINR(d.inputs.monthly_income)}</td>
                <td className="num">{fmtINR(d.inputs.existing_emi_monthly)}</td>
                <td className="num" style={{ color: d.inputs.foir > 0.55 ? "var(--red)" : "var(--ink-2)", fontWeight: d.inputs.foir > 0.55 ? 600 : 400 }}>
                  {d.inputs.foir.toFixed(2)}
                </td>
                <td className="num" style={{ color: d.inputs.cibil_score < 700 ? "var(--amber)" : "var(--ink-2)" }}>{d.inputs.cibil_score}</td>
                <td className="num">{d.inputs.employment_tenure_years.toFixed(1)}y</td>
                <td><DecisionBadge d={d.decision} /></td>
                <td className="num" style={{ color: "var(--ink-3)", fontSize: 11.5 }}>{d._meta.decision_ms + d._meta.artifact_ms}ms</td>
              </tr>
            ))}
          </tbody>
        </table>

        {filtered.length === 0 ? (
          <div className="empty">
            <div className="glyph">—</div>
            <div className="t">No decisions match.</div>
            <div className="s">Adjust the filter or clear the search to see all decisions.</div>
          </div>
        ) : (
          <div style={{ padding: "10px 14px", display: "flex", justifyContent: "space-between", fontFamily: "var(--mono)", fontSize: 10.5, color: "var(--ink-4)", letterSpacing: ".06em" }}>
            <span>showing {filtered.length} of {decisions.length}</span>
            <span>synthetic · outcomes driven only by financial features · names balanced across communities · production stores `subject_ref` hash only</span>
          </div>
        )}
      </div>

      <div style={{ display: "flex", gap: 14, fontSize: 12, color: "var(--ink-3)", flexWrap: "wrap" }}>
        <span><span className="b b-app">approved</span> &nbsp;passes all hard constraints; soft contributions positive</span>
        <span><span className="b b-rej">rejected</span> &nbsp;at least one hard constraint violated (typically FOIR &gt; 0.55)</span>
        <span><span className="b b-rev">manual review</span> &nbsp;soft constraints triggered; routed to grievance officer</span>
      </div>
    </div>
  );
}

window.DecisionsPage = DecisionsPage;
