// Small shared presentational components.
import React from "react";

export function Metric({ k, value, unit, foot, tone }) {
  return (
    <div className={"metric" + (tone ? " " + tone : "")}>
      <div className="k">{k}</div>
      <div className="v">{value}{unit ? <span className="u">{unit}</span> : null}</div>
      {foot ? <div className="foot">{foot}</div> : null}
    </div>
  );
}

export function Badge({ tone = "mut", children, dot }) {
  return <span className={"badge " + tone}>{dot ? <span className="d" style={{ background: "currentColor" }} /> : null}{children}</span>;
}

// Horizontal bar. value/max in same unit; pct optional override.
export function Bar({ label, value, max = 1, display, tone }) {
  const pct = Math.max(0, Math.min(100, (value / max) * 100));
  return (
    <div className="bar-row">
      <div className="lbl">{label}</div>
      <div className="bar-track"><div className={"bar-fill" + (tone ? " " + tone : "")} style={{ width: pct + "%" }} /></div>
      <div className="val">{display ?? value}</div>
    </div>
  );
}

export function Callout({ tone = "accent", children }) {
  return (
    <div className={"callout " + tone}>
      <div className="rail" />
      <div>{children}</div>
    </div>
  );
}

export function PageHead({ eyebrow, title, lead, right }) {
  return (
    <div className="page-head">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", gap: 20, flexWrap: "wrap" }}>
        <div>
          {eyebrow ? <div className="eyebrow">{eyebrow}</div> : null}
          <h1 className="page-title">{title}</h1>
        </div>
        {right}
      </div>
      {lead ? <p className="page-lead">{lead}</p> : null}
    </div>
  );
}

export const grade = (g) => {
  const tone = g === "excellent" ? "ok" : g === "good" ? "info" : g === "moderate" ? "warn" : "bad";
  return <Badge tone={tone}>{g}</Badge>;
};
