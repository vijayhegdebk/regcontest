// pages/docs.jsx — Markdown viewer that surfaces every doc in the project.

const DOC_PATHS = {
  // README group
  readme: "README.md",
  changelog: "CHANGELOG.md",
  contributing: "CONTRIBUTING.md",

  // Planning
  brief: "planning/project_brief.md",
  plan:  "planning/24_week_plan.md",
  pre:   "planning/premortem.md",
  "p-readme-planning": "planning/README.md",

  // Design
  schema: "design/schemas/contestability_artifact_v0_1.md",
  rbi:    "design/regulatory/rbi_dl_section_6_mapping.md",
  "d-readme": "design/README.md",

  // Paper
  rw:    "paper/references/related_work.md",
  "p-readme-paper": "paper/README.md",

  // Other READMEs
  "u-readme": "ui/README.md",
  "c-readme": "code/README.md",
  "docs-readme": "docs/README.md",
  "pres-readme": "presentations/README.md",
  "scr-readme": "scripts/README.md",
};

function DocsPage({ docId, onChangeDoc }) {
  const tree = window.RC_DATA.DOC_TREE;
  const [md, setMd] = React.useState("");
  const [path, setPath] = React.useState("");
  const [loading, setLoading] = React.useState(false);
  const [err, setErr] = React.useState(null);

  // Find the doc entry across the grouped tree
  const findById = (id) => {
    for (const g of tree) {
      for (const it of g.items) if (it.id === id) return it;
    }
    return null;
  };

  const current = findById(docId) || tree[1].items[0]; // default to project brief
  const realPath = current.path;

  React.useEffect(() => {
    let alive = true;
    setLoading(true);
    setErr(null);
    fetch(realPath)
      .then((r) => {
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.text();
      })
      .then((t) => { if (alive) { setMd(t); setPath(realPath); setLoading(false); } })
      .catch((e) => { if (alive) { setErr(String(e)); setLoading(false); } });
    return () => { alive = false; };
  }, [realPath]);

  const html = React.useMemo(() => {
    if (!md) return "";
    try {
      // marked v12 default options
      window.marked.setOptions({ gfm: true, breaks: false, headerIds: true });
      return window.marked.parse(md);
    } catch (e) {
      return "<pre>" + String(e) + "</pre>";
    }
  }, [md]);

  // Build a table of contents from H2 headings of the rendered HTML
  const toc = React.useMemo(() => {
    if (!md) return [];
    const lines = md.split("\n");
    const out = [];
    for (const ln of lines) {
      const m = ln.match(/^##\s+(.+)$/);
      if (m) out.push(m[1].trim());
    }
    return out;
  }, [md]);

  return (
    <div className="page" style={{ paddingBottom: 120 }}>
      <div className="page-h">
        <div className="page-h-l">
          <span className="eyebrow ochre">§ Docs · canonical project documents</span>
          <h1>{current.title}</h1>
          <div style={{ fontFamily: "var(--mono)", fontSize: 11.5, color: "var(--ink-3)", marginTop: 6, letterSpacing: ".04em" }}>
            {realPath}
          </div>
        </div>
        <div className="page-h-r">
          <span className="pill"><span className="d"></span>imported from vijayhegdebk/regcontest@main</span>
          <button className="btn btn-soft" onClick={() => window.open(realPath, "_blank")}>open raw →</button>
        </div>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "230px 1fr 200px", gap: 32, alignItems: "flex-start" }}>
        {/* Left — doc tree */}
        <aside style={{ position: "sticky", top: 16, maxHeight: "calc(100vh - 120px)", overflowY: "auto" }}>
          {tree.map((g) => (
            <div key={g.group} style={{ marginBottom: 18 }}>
              <div className="eyebrow" style={{ padding: "0 0 8px 4px", borderBottom: "1px solid var(--rule)", marginBottom: 6 }}>{g.group}</div>
              {g.items.map((it) => (
                <div
                  key={g.group + "/" + it.id}
                  onClick={() => onChangeDoc(it.id)}
                  className={"side-item" + (it.id === docId ? " on" : "")}
                  style={{ padding: "6px 8px", borderRadius: 2, marginBottom: 1 }}
                >
                  <span className="lbl" style={{ fontSize: 12.5 }}>{it.title}</span>
                </div>
              ))}
            </div>
          ))}
        </aside>

        {/* Center — rendered markdown */}
        <article style={{ minWidth: 0 }}>
          {loading ? <div className="empty"><div className="t">Loading…</div></div> :
            err ? <div className="empty"><div className="glyph">!</div><div className="t">Couldn't load {realPath}</div><div className="s mono">{err}</div></div> :
            <div className="md" dangerouslySetInnerHTML={{ __html: html }} />
          }
        </article>

        {/* Right — table of contents */}
        <aside style={{ position: "sticky", top: 16, maxHeight: "calc(100vh - 120px)", overflowY: "auto" }}>
          {toc.length ? (
            <>
              <div className="eyebrow" style={{ padding: "0 0 8px 4px", borderBottom: "1px solid var(--rule)", marginBottom: 6 }}>On this page</div>
              <div style={{ display: "flex", flexDirection: "column", gap: 6, fontSize: 12, color: "var(--ink-3)", paddingLeft: 4 }}>
                {toc.map((h, i) => <span key={i} style={{ borderLeft: "1px solid var(--rule)", paddingLeft: 8 }}>{h}</span>)}
              </div>
            </>
          ) : null}
          <div style={{ marginTop: 18, padding: 10, background: "var(--bg-deep)", border: "1px solid var(--rule)", fontSize: 11.5, color: "var(--ink-3)", lineHeight: 1.5 }}>
            <strong style={{ color: "var(--ink)" }}>One-stop workspace.</strong> Every markdown file from the repo is rendered here so the project's
            canonical documents are accessible without leaving the cockpit.
          </div>
        </aside>
      </div>
    </div>
  );
}

window.DocsPage = DocsPage;
