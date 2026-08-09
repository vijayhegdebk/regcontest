import React from "react";
import { useParams, Link } from "react-router-dom";
import Markdown from "../components/Markdown.jsx";
import { getDoc, docMeta } from "../lib/docs.js";
import { PageHead } from "../lib/ui.jsx";

const slug = (s) => s.toLowerCase().replace(/[^\w]+/g, "-").replace(/^-|-$/g, "");

export default function Doc() {
  const params = useParams();
  const id = params["*"] || "";
  const md = getDoc(id);
  const meta = docMeta(id);

  if (!md) {
    return (
      <div>
        <PageHead eyebrow="Docs" title="Document not found" lead={`No content for "${id}". Run the content sync.`} />
        <Link className="btn" to="/">← Back to overview</Link>
      </div>
    );
  }

  const toc = md.split("\n").filter((l) => /^##\s+/.test(l)).map((l) => l.replace(/^##\s+/, "").trim());

  return (
    <div>
      <div className="page-head" style={{ marginBottom: 24 }}>
        <div className="eyebrow">{meta?.group ?? "Docs"}</div>
        <div style={{ display: "flex", alignItems: "baseline", justifyContent: "space-between", gap: 16, flexWrap: "wrap" }}>
          <h1 className="page-title">{meta?.title ?? id}</h1>
          {meta?.src ? <code style={{ fontFamily: "var(--mono)", fontSize: 12, color: "var(--muted)" }}>{meta.src}</code> : null}
        </div>
      </div>

      <div className="doc-layout">
        <div><Markdown>{md}</Markdown></div>
        <aside className="toc">
          <div className="h">On this page</div>
          {toc.map((h, i) => <a key={i} href={"#" + slug(h)}>{h}</a>)}
        </aside>
      </div>
    </div>
  );
}
