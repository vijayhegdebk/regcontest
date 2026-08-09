import React, { useMemo, useState, useEffect } from "react";
import { NavLink, useParams } from "react-router-dom";
import { buildTree, countFiles, manifest } from "../lib/docs.js";

// Collapsible folder for the doc tree.
function Folder({ node, depth, expanded, toggle, activeId }) {
  const open = expanded.has(node.path);
  const dirs = [...node.dirs.values()].sort((a, b) => a.name.localeCompare(b.name));
  const files = [...node.files].sort((a, b) => a.title.localeCompare(b.title));
  return (
    <div>
      <div className="tree-folder" style={{ paddingLeft: 8 + depth * 12 }} onClick={() => toggle(node.path)}>
        <span className={"chev" + (open ? " open" : "")}>▸</span>
        <span className="fname">{node.name}</span>
        <span className="fcount">{countFiles(node)}</span>
      </div>
      {open && (
        <div>
          {dirs.map((d) => (
            <Folder key={d.path} node={d} depth={depth + 1} expanded={expanded} toggle={toggle} activeId={activeId} />
          ))}
          {files.map((f) => (
            <NavLink key={f.id} to={"/docs/" + f.id}
              className={({ isActive }) => "tree-file" + (isActive ? " active" : "")}
              style={{ paddingLeft: 8 + (depth + 1) * 12 + 14 }} title={f.title}>
              {f.title}
            </NavLink>
          ))}
        </div>
      )}
    </div>
  );
}

export default function DocTree() {
  const tree = useMemo(() => buildTree(), []);
  const params = useParams();
  const activeId = params["*"] || "";
  const [query, setQuery] = useState("");

  // Expanded folders: top-level open by default, plus the path to the active doc.
  const [expanded, setExpanded] = useState(() => {
    const s = new Set([...tree.dirs.keys()]);
    return s;
  });
  useEffect(() => {
    if (!activeId) return;
    const parts = activeId.split("/");
    parts.pop();
    setExpanded((prev) => {
      const s = new Set(prev);
      const acc = [];
      for (const p of parts) { acc.push(p); s.add(acc.join("/")); }
      return s;
    });
  }, [activeId]);

  const toggle = (p) => setExpanded((prev) => {
    const s = new Set(prev);
    s.has(p) ? s.delete(p) : s.add(p);
    return s;
  });

  const dirs = [...tree.dirs.values()].sort((a, b) => a.name.localeCompare(b.name));
  const rootFiles = [...tree.files].sort((a, b) => a.title.localeCompare(b.title));

  const q = query.trim().toLowerCase();
  const matches = q
    ? manifest.filter((m) => m.title.toLowerCase().includes(q) || m.path.toLowerCase().includes(q))
        .sort((a, b) => a.title.localeCompare(b.title))
    : null;

  return (
    <div className="tree">
      <input className="tree-search" placeholder={`Filter ${manifest.length} docs…`}
        value={query} onChange={(e) => setQuery(e.target.value)} />
      {matches ? (
        <div className="tree-flat">
          {matches.length === 0 ? <div className="tree-empty">No match</div> : matches.map((m) => (
            <NavLink key={m.id} to={"/docs/" + m.id}
              className={({ isActive }) => "tree-file" + (isActive ? " active" : "")} title={m.path}>
              <span>{m.title}</span>
              <span className="fpath">{m.path.includes("/") ? m.path.slice(0, m.path.lastIndexOf("/")) : "root"}</span>
            </NavLink>
          ))}
        </div>
      ) : (
        <div>
          {dirs.map((d) => (
            <Folder key={d.path} node={d} depth={0} expanded={expanded} toggle={toggle} activeId={activeId} />
          ))}
          {rootFiles.map((f) => (
            <NavLink key={f.id} to={"/docs/" + f.id}
              className={({ isActive }) => "tree-file" + (isActive ? " active" : "")}
              style={{ paddingLeft: 22 }} title={f.title}>{f.title}</NavLink>
          ))}
        </div>
      )}
    </div>
  );
}
