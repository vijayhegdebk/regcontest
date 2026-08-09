// app.jsx — Workspace shell: top bar, sidebar nav, page routing, tweaks.

const TWEAK_DEFAULTS = window.__REGCONTEST_TWEAKS || {
  theme: "stripe",
  accent: "#635BFF",
  displayFont: "Inter",
  density: "regular",
};

// ── Theme system (Stripe palette) ──────────────────────────────────────
const THEMES = {
  stripe: {
    "--bg": "#F6F9FC",
    "--bg-deep": "#EEF2F7",
    "--paper": "#FFFFFF",
    "--ink": "#0A2540",
    "--ink-2": "#1F3A5F",
    "--ink-3": "#425466",
    "--ink-4": "#8792A2",
    "--rule": "#E3E8EE",
    "--rule-soft": "#EDF1F6",
  },
  light: {
    "--bg": "#FFFFFF",
    "--bg-deep": "#F6F9FC",
    "--paper": "#FFFFFF",
    "--ink": "#0A2540",
    "--ink-2": "#1F3A5F",
    "--ink-3": "#425466",
    "--ink-4": "#8792A2",
    "--rule": "#E6EBF1",
    "--rule-soft": "#F0F3F7",
  },
  dark: {
    "--bg": "#0A2540",
    "--bg-deep": "#0E2A48",
    "--paper": "#0F2E50",
    "--ink": "#F6F9FC",
    "--ink-2": "#D7E0EC",
    "--ink-3": "#A6B5C9",
    "--ink-4": "#6E8199",
    "--rule": "rgba(255,255,255,.12)",
    "--rule-soft": "rgba(255,255,255,.07)",
  },
};

const ACCENTS = {
  "#635BFF": { "--ochre": "#635BFF", "--ochre-soft": "rgba(99,91,255,.10)",  "--ochre-deep": "#4B45C6" },
  "#0073E6": { "--ochre": "#0073E6", "--ochre-soft": "rgba(0,115,230,.10)",  "--ochre-deep": "#005BB8" },
  "#00A36C": { "--ochre": "#00A36C", "--ochre-soft": "rgba(0,163,108,.12)",  "--ochre-deep": "#00875A" },
  "#DF1B41": { "--ochre": "#DF1B41", "--ochre-soft": "rgba(223,27,65,.10)",  "--ochre-deep": "#B91536" },
};

const DISPLAY_FONTS = {
  "Inter":  "'Inter', system-ui, -apple-system, sans-serif",
  "System": "system-ui, -apple-system, 'Segoe UI', sans-serif",
};

function applyTheme(t) {
  const root = document.documentElement;
  const vars = { ...(THEMES[t.theme] || THEMES.stripe), ...(ACCENTS[t.accent] || ACCENTS["#635BFF"]) };
  vars["--display"] = DISPLAY_FONTS[t.displayFont] || DISPLAY_FONTS["Inter"];
  for (const [k, v] of Object.entries(vars)) root.style.setProperty(k, v);
}

// ── Sidebar icons (tiny SVGs) ──────────────────────────────────────────
const ic = {
  command:   <svg width="13" height="13" viewBox="0 0 16 16" fill="none"><rect x="1.5" y="1.5" width="6" height="6" stroke="currentColor"/><rect x="8.5" y="1.5" width="6" height="6" stroke="currentColor"/><rect x="1.5" y="8.5" width="6" height="6" stroke="currentColor"/><rect x="8.5" y="8.5" width="6" height="6" stroke="currentColor"/></svg>,
  decisions: <svg width="13" height="13" viewBox="0 0 16 16" fill="none"><path d="M2 4H14M2 8H14M2 12H10" stroke="currentColor" strokeWidth="1.4"/></svg>,
  artifact:  <svg width="13" height="13" viewBox="0 0 16 16" fill="none"><path d="M3 2H10L13 5V14H3V2Z" stroke="currentColor" strokeLinejoin="round"/><path d="M10 2V5H13" stroke="currentColor"/><path d="M5 8H11M5 10H11M5 12H8" stroke="currentColor"/></svg>,
  contest:   <svg width="13" height="13" viewBox="0 0 16 16" fill="none"><path d="M3 8L7 4M3 8L7 12M3 8H13" stroke="currentColor" strokeWidth="1.4" fill="none"/></svg>,
  drift:     <svg width="13" height="13" viewBox="0 0 16 16" fill="none"><path d="M1 12L4 8L7 10L11 4L15 7" stroke="currentColor" strokeWidth="1.4" fill="none"/></svg>,
  manifests: <svg width="13" height="13" viewBox="0 0 16 16" fill="none"><rect x="2" y="2" width="12" height="12" stroke="currentColor"/><path d="M5 6H11M5 9H11M5 12H8" stroke="currentColor"/></svg>,
  policies:  <svg width="13" height="13" viewBox="0 0 16 16" fill="none"><path d="M8 1L14 4V8C14 11 11 13.5 8 15C5 13.5 2 11 2 8V4L8 1Z" stroke="currentColor" fill="none"/></svg>,
  folder:    <svg width="13" height="13" viewBox="0 0 16 16" fill="none"><path d="M1.5 4H6L7 5.5H14.5V12.5C14.5 13 14 13.5 13.5 13.5H2.5C2 13.5 1.5 13 1.5 12.5V4Z" stroke="currentColor" fill="none"/></svg>,
  file:      <svg width="11" height="11" viewBox="0 0 16 16" fill="none"><path d="M3.5 1.5H10L12.5 4V14.5H3.5V1.5Z" stroke="currentColor" fill="none"/></svg>,
  chev:      <svg width="9" height="9" viewBox="0 0 8 8" fill="none"><path d="M2.5 1.5L5.5 4L2.5 6.5" stroke="currentColor" strokeWidth="1.4" fill="none" strokeLinecap="round"/></svg>,
  deck:      <svg width="13" height="13" viewBox="0 0 16 16" fill="none"><rect x="1.5" y="2" width="13" height="9" stroke="currentColor" fill="none"/><path d="M5 13.5H11" stroke="currentColor"/><path d="M8 11V13.5" stroke="currentColor"/></svg>,
  menu:      <svg width="14" height="14" viewBox="0 0 16 16" fill="none"><path d="M2 4H14M2 8H14M2 12H14" stroke="currentColor" strokeWidth="1.5"/></svg>,
  search:    <svg width="13" height="13" viewBox="0 0 16 16" fill="none"><circle cx="7" cy="7" r="5" stroke="currentColor" strokeWidth="1.4"/><path d="M11 11L14 14" stroke="currentColor" strokeWidth="1.4"/></svg>,
};

// ── Sidebar ───────────────────────────────────────────────────────────
function Sidebar({ route, onNav, docId }) {
  const tree = window.RC_DATA.DOC_TREE;
  const [openGroups, setOpenGroups] = React.useState({ Planning: true, Design: true, Paper: false, Project: false, "Other READMEs": false });
  const toggle = (g) => setOpenGroups((s) => ({ ...s, [g]: !s[g] }));

  return (
    <>
      <div className="side-group">
        <div className="side-h">Workspace</div>
        <div className={"side-item" + (route === "command" ? " on" : "")} onClick={() => onNav("command")}>
          <span className="ic">{ic.command}</span>
          <span className="lbl">Command</span>
        </div>
        <div className={"side-item" + (route === "decisions" ? " on" : "")} onClick={() => onNav("decisions")}>
          <span className="ic">{ic.decisions}</span>
          <span className="lbl">Decisions</span>
          <span className="cnt">{window.RC_DATA.DECISIONS.length}</span>
        </div>
        <div className={"side-item" + (route === "artifact" ? " on" : "")} onClick={() => onNav("artifact")}>
          <span className="ic">{ic.artifact}</span>
          <span className="lbl">Artifact viewer</span>
        </div>
        <div className={"side-item" + (route === "contestation" ? " on" : "")} onClick={() => onNav("contestation")}>
          <span className="ic">{ic.contest}</span>
          <span className="lbl">Contestation</span>
        </div>
        <div className={"side-item" + (route === "drift" ? " on" : "")} onClick={() => onNav("drift")}>
          <span className="ic">{ic.drift}</span>
          <span className="lbl">Drift & Health</span>
        </div>
        <div className={"side-item" + (route === "presentations" ? " on" : "")} onClick={() => onNav("presentations")}>
          <span className="ic">{ic.deck}</span>
          <span className="lbl">Presentations</span>
          <span className="cnt">3</span>
        </div>
      </div>

      <div className="side-group">
        <div className="side-h">Config</div>
        <div className={"side-item" + (route === "manifests" ? " on" : "")} onClick={() => onNav("manifests")}>
          <span className="ic">{ic.manifests}</span>
          <span className="lbl">Manifests</span>
          <span className="cnt">{window.RC_DATA.MANIFESTS.length}</span>
        </div>
        <div className={"side-item" + (route === "policies" ? " on" : "")} onClick={() => onNav("policies")}>
          <span className="ic">{ic.policies}</span>
          <span className="lbl">Policies</span>
          <span className="cnt">{window.RC_DATA.POLICIES.length}</span>
        </div>
      </div>

      <div className="side-group">
        <div className="side-h">
          <span>Docs</span>
          <span className="ct">{tree.reduce((n, g) => n + g.items.length, 0)} files</span>
        </div>
        {tree.map((g) => {
          const open = !!openGroups[g.group];
          return (
            <div key={g.group}>
              <div className={"side-folder" + (open ? " open" : "")} onClick={() => toggle(g.group)}>
                <span className="chev">{ic.chev}</span>
                <span className="ic">{ic.folder}</span>
                <span style={{ flex: 1 }}>{g.group}</span>
                <span style={{ fontFamily: "var(--mono)", fontSize: 10, color: "var(--ink-4)" }}>{g.items.length}</span>
              </div>
              {open ? (
                <div className="side-sub">
                  {g.items.map((it) => (
                    <div
                      key={it.id}
                      onClick={() => onNav("docs", it.id)}
                      className={"side-item" + (route === "docs" && docId === it.id ? " on" : "")}
                      title={it.path}
                    >
                      <span className="ic">{ic.file}</span>
                      <span className="lbl">{it.title}</span>
                    </div>
                  ))}
                </div>
              ) : null}
            </div>
          );
        })}
      </div>
    </>
  );
}

// ── Breadcrumb builder ────────────────────────────────────────────────
function buildCrumbs(route, args) {
  const map = {
    command:       ["Workspace", "Command"],
    decisions:     ["Workspace", "Decisions"],
    artifact:      ["Workspace", "Artifact Viewer", args && args.artifactId ? args.artifactId : "—"],
    contestation:  ["Workspace", "Contestation Simulator", args && args.artifactId ? args.artifactId : "—"],
    drift:         ["Workspace", "Drift & Health"],
    presentations: ["Workspace", "Presentations"],
    manifests:     ["Config", "Manifests"],
    policies:      ["Config", "Policy bundles"],
    docs:          ["Docs", args && args.docId ? args.docId : "—"],
  };
  return map[route] || ["—"];
}

// ── Top bar ───────────────────────────────────────────────────────────
function TopBar({ route, args, onToggleMenu }) {
  const crumbs = buildCrumbs(route, args);
  return (
    <div className="ws-top">
      <div className="top-l">
        <button className="icon-btn menu" onClick={onToggleMenu}>{ic.menu}</button>
        <div className="brand">
          <span className="mark"></span>
          <span>RegContest</span>
          <span className="ver">v0.1 · M.Tech 2026</span>
        </div>
        <span style={{ width: 1, height: 20, background: "var(--rule)", marginLeft: 4 }}></span>
        <div className="crumbs">
          {crumbs.map((c, i) => (
            <React.Fragment key={i}>
              <span className={i === crumbs.length - 1 ? "cur" : ""}>{c}</span>
              {i < crumbs.length - 1 ? <span className="sep">/</span> : null}
            </React.Fragment>
          ))}
        </div>
      </div>
      <div className="top-r">
        <span className="pill ochre"><span className="d"></span>personal_loan_in_v1</span>
        <span className="pill"><span className="d"></span>RBI DL §6</span>
        <span className="kbd"><b>⌘</b> <b>K</b> search</span>
      </div>
    </div>
  );
}

// ── Hash routing ──────────────────────────────────────────────────────
function parseHash() {
  const h = (window.location.hash || "#/command").slice(2);
  const [route, ...rest] = h.split("/");
  return { route: route || "command", arg: rest.join("/") };
}

function writeHash(route, arg) {
  const h = arg ? `#/${route}/${arg}` : `#/${route}`;
  if (window.location.hash !== h) window.location.hash = h;
}

// ── App root ──────────────────────────────────────────────────────────
function App() {
  const [t, setTweak] = useTweaks(TWEAK_DEFAULTS);
  React.useEffect(() => applyTheme(t), [t.theme, t.accent, t.displayFont]);

  const [hash, setHash] = React.useState(parseHash());
  React.useEffect(() => {
    const onHash = () => setHash(parseHash());
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  const [menuOpen, setMenuOpen] = React.useState(false);

  const nav = (route, arg) => {
    writeHash(route, arg);
    setMenuOpen(false);
    // Scroll main area to top on route change
    setTimeout(() => {
      const m = document.querySelector(".ws-main");
      if (m) m.scrollTop = 0;
    }, 0);
  };

  const route = hash.route;
  const arg = hash.arg;
  const args = { artifactId: arg, docId: arg };

  const decisions = window.RC_DATA.DECISIONS;

  let body = null;
  if (route === "command")       body = <CommandPage decisions={decisions} onNav={nav} />;
  else if (route === "decisions") body = <DecisionsPage decisions={decisions} onNav={nav} />;
  else if (route === "artifact")  body = <ArtifactPage artifactId={arg} decisions={decisions} onBack={() => nav("decisions")} onNav={nav} />;
  else if (route === "contestation") body = <ContestationPage decisions={decisions} artifactId={arg} onNav={nav} onBack={() => nav("decisions")} />;
  else if (route === "drift")     body = <DriftPage onNav={nav} />;
  else if (route === "presentations") body = <PresentationsPage onNav={nav} />;
  else if (route === "manifests") body = <ManifestsPage onNav={nav} />;
  else if (route === "policies")  body = <PoliciesPage onNav={nav} focusId={arg} />;
  else if (route === "docs")      body = <DocsPage docId={arg || "brief"} onChangeDoc={(id) => nav("docs", id)} />;
  else                            body = <CommandPage decisions={decisions} onNav={nav} />;

  return (
    <div className="ws">
      <TopBar route={route} args={args} onToggleMenu={() => setMenuOpen((v) => !v)} />
      <aside className={"ws-side" + (menuOpen ? " open" : "")}>
        <Sidebar route={route} onNav={nav} docId={args.docId} />
      </aside>
      <main className="ws-main">{body}</main>

      <TweaksPanel>
        <TweakSection label="Theme" />
        <TweakRadio
          label="Surface"
          value={t.theme}
          options={["stripe", "light", "dark"]}
          onChange={(v) => setTweak("theme", v)}
        />
        <TweakColor
          label="Accent"
          value={t.accent}
          options={["#635BFF", "#0073E6", "#00A36C", "#DF1B41"]}
          onChange={(v) => setTweak("accent", v)}
        />
        <TweakSection label="Typography" />
        <TweakSelect
          label="Display font"
          value={t.displayFont}
          options={Object.keys(DISPLAY_FONTS)}
          onChange={(v) => setTweak("displayFont", v)}
        />
        <TweakSection label="Quick nav" />
        <TweakButton label="Go to Command"      onClick={() => nav("command")} />
        <TweakButton label="Open Decisions"     onClick={() => nav("decisions")} />
        <TweakButton label="Open Presentations" onClick={() => nav("presentations")} />
        <TweakButton label="Open Project Brief" onClick={() => nav("docs", "brief")} />
        <TweakButton label="Open RBI §6 map"    onClick={() => nav("docs", "rbi")} />
      </TweaksPanel>
    </div>
  );
}

const root = ReactDOM.createRoot(document.getElementById("app"));
root.render(<App />);
