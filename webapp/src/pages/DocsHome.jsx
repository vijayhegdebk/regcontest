import React from "react";
import { Link } from "react-router-dom";
import { PageHead } from "../lib/ui.jsx";
import { buildTree, countFiles, docCount } from "../lib/docs.js";

const FEATURED = [
  { id: "data/INDEX", t: "Dataset & Validation — Record" },
  { id: "data/model_comparison_report", t: "Model Comparison (Axis A)" },
  { id: "data/fidelity_report", t: "Fidelity Report" },
  { id: "RegContest-Phase1/review-analysis/claims-status", t: "Third-Review Claims Audit" },
  { id: "planning/project_brief", t: "Project Brief" },
  { id: "design/schemas/contestability_artifact_v0_1", t: "Contestability Artifact v0.1" },
];

export default function DocsHome() {
  const tree = buildTree();
  const dirs = [...tree.dirs.values()].sort((a, b) => countFiles(b) - countFiles(a));

  return (
    <div>
      <PageHead eyebrow="Docs" title="Repository documents"
        lead={`All ${docCount} markdown files in the repo, live. Pick from the folder tree on the left, or jump in below. Add a .md anywhere in the repo and it appears here automatically.`} />

      <div className="section-title">Top folders</div>
      <div className="grid cols-3">
        {dirs.map((d) => {
          const first = firstFile(d);
          return (
            <Link key={d.path} to={first ? "/docs/" + first.id : "/docs"} className="card" style={{ textDecoration: "none" }}>
              <div className="card-pad" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 10 }}>
                <div>
                  <div style={{ fontWeight: 700, color: "var(--ink)" }}>{d.name}</div>
                  <div className="muted" style={{ fontSize: 13 }}>{countFiles(d)} documents</div>
                </div>
                <span className="badge mut">{countFiles(d)}</span>
              </div>
            </Link>
          );
        })}
      </div>

      <div className="section-title">Featured</div>
      <div className="grid cols-2">
        {FEATURED.map((f) => (
          <Link key={f.id} to={"/docs/" + f.id} className="card" style={{ textDecoration: "none" }}>
            <div className="card-pad" style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <span style={{ fontWeight: 600, color: "var(--ink)" }}>{f.t}</span>
              <span style={{ color: "var(--accent)", fontWeight: 600 }}>→</span>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}

function firstFile(node) {
  if (node.files.length) return [...node.files].sort((a, b) => a.title.localeCompare(b.title))[0];
  for (const d of [...node.dirs.values()].sort((a, b) => a.name.localeCompare(b.name))) {
    const f = firstFile(d);
    if (f) return f;
  }
  return null;
}
