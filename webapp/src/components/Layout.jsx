import React, { useState, useEffect } from "react";
import { Link, NavLink, Outlet, useLocation } from "react-router-dom";
import DocTree from "./DocTree.jsx";
import { docCount } from "../lib/docs.js";

const SECTIONS = [
  { id: "portal", label: "Portal", to: "/", ic: "◆" },
  { id: "demo", label: "Demo", to: "/demo/journey", ic: "◉" },
  { id: "results", label: "Results", to: "/results", ic: "▤" },
  { id: "docs", label: "Docs", to: "/docs", ic: "❏" },
  { id: "execution", label: "Execution", to: "/execution", ic: "▶" },
];

const DEMO_NAV = [
  { to: "/demo/journey", label: "Mode A · Guided journey" },
  { to: "/demo/journey-v2", label: "Mode A · Guided journey (v2)" },
  { to: "/demo/console", label: "Mode B · Live console" },
];

const RESULTS_NAV = [
  { to: "/results", label: "Overview", end: true },
  { to: "/results/evaluation", label: "Evaluation (E1–E5)" },
  { to: "/results/fidelity", label: "Data Fidelity" },
  { to: "/results/models", label: "Model Comparison" },
  { to: "/results/claims", label: "Claims Audit" },
];

const EXEC_NAV = [
  { to: "/execution#setup", label: "Environment" },
  { to: "/execution#data", label: "Data pipeline" },
  { to: "/execution#eval", label: "Evaluation" },
  { to: "/execution#portal", label: "This portal" },
];

function sectionOf(p) {
  if (p.startsWith("/results")) return "results";
  if (p.startsWith("/docs")) return "docs";
  if (p.startsWith("/execution")) return "execution";
  if (p.startsWith("/demo")) return "demo";
  return "portal";
}

function ThemeToggle() {
  const [theme, setTheme] = useState(document.documentElement.getAttribute("data-theme") || "light");
  const toggle = () => {
    const next = theme === "dark" ? "light" : "dark";
    setTheme(next);
    if (next === "dark") document.documentElement.setAttribute("data-theme", "dark");
    else document.documentElement.removeAttribute("data-theme");
    localStorage.setItem("rc-theme", next);
  };
  return <button className="btn icon" onClick={toggle} title="Toggle theme" aria-label="Toggle theme">{theme === "dark" ? "☀" : "☾"}</button>;
}

function SimpleNav({ items }) {
  return (
    <div className="side-scroll">
      {items.map((r) => (
        <NavLink key={r.to} to={r.to} end={r.end} className={({ isActive }) => "nav-item" + (isActive ? " active" : "")}>
          <span className="dot" />{r.label}
        </NavLink>
      ))}
    </div>
  );
}

export default function Layout() {
  const [open, setOpen] = useState(false);
  const loc = useLocation();
  const sec = sectionOf(loc.pathname);
  const full = sec === "portal"; // hub = full-width, no sidebar

  useEffect(() => { setOpen(false); }, [loc.pathname]);

  const sideHead = { results: "Results", docs: "Repository docs", execution: "Execution", demo: "Demo" }[sec];

  return (
    <div className={"app" + (full ? " full" : "") + (sec === "docs" ? " wide" : "")}>
      <div className={"scrim" + (open ? " show" : "")} onClick={() => setOpen(false)} />

      <header className="topbar">
        <Link to="/" className="brand">
          <span className="logo" />
          <span><span className="name">RegContest</span> <span className="sub">v0.1</span></span>
        </Link>
        <nav className="pnav">
          {SECTIONS.map((s) => (
            <Link key={s.id} to={s.to} className={s.id === sec ? "active" : ""}>
              <span className="ic">{s.ic}</span>{s.label}
            </Link>
          ))}
        </nav>
        <div style={{ marginLeft: "auto", display: "flex", alignItems: "center", gap: 10 }}>
          <span className="badge acc">personal_loan_in_v1</span>
          <ThemeToggle />
          {!full && <button className="btn icon menu-btn" onClick={() => setOpen((v) => !v)} aria-label="Menu">≡</button>}
        </div>
      </header>

      {!full && (
        <aside className={"side" + (open ? " open" : "")}>
          <div className="side-head">
            <span className="t">{sideHead}</span>
            {sec === "docs" && <span className="n">{docCount} files</span>}
          </div>
          {sec === "docs" ? <DocTree />
            : sec === "results" ? <SimpleNav items={RESULTS_NAV} />
            : sec === "demo" ? <SimpleNav items={DEMO_NAV} />
            : <SimpleNav items={EXEC_NAV} />}
        </aside>
      )}

      <main className="main">
        <div className="content"><Outlet /></div>
      </main>
    </div>
  );
}
