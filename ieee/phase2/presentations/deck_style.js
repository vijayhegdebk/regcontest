// Shared styling + helpers for RegContest review decks (pptxgenjs only — no native deps).
// Palette matches the Zeroth/First review decks (Midnight Executive).

const PALETTE = {
  NAVY: "0F2447",
  NAVY_DEEP: "081834",
  ICE: "CADCFC",
  AMBER: "F2A341",
  RED: "C84B4B",
  GREEN: "2F9E70",
  TEXT: "1A2540",
  MUTED: "6B7280",
  WHITE: "FFFFFF",
  BG: "FFFFFF",
  CARD: "F4F6FB",
  LINE: "D5DCEA",
};

const SW = 13.3, SH = 7.5;

function initDeck(pptxgen, title) {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.3 x 7.5
  pres.title = title;
  pres.author = "M.Tech Project — RegContest";
  return pres;
}

// Dark title slide
function titleSlide(pres, { kicker, title, subtitle, footer }) {
  const P = PALETTE;
  const s = pres.addSlide();
  s.background = { color: P.NAVY_DEEP };
  s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 0.7, w: 0.25, h: 0.25, fill: { color: P.AMBER }, line: { color: P.AMBER } });
  s.addText(kicker, { x: 1.1, y: 0.55, w: 11, h: 0.5, fontFace: "Calibri", fontSize: 14, bold: true, color: P.AMBER, charSpacing: 6, margin: 0 });
  s.addText(title, { x: 0.7, y: 2.1, w: 12, h: 2.2, fontFace: "Georgia", fontSize: 44, bold: true, color: P.WHITE, margin: 0, lineSpacingMultiple: 1.05 });
  if (subtitle) s.addText(subtitle, { x: 0.7, y: 4.55, w: 11.8, h: 0.9, fontFace: "Calibri", fontSize: 18, color: P.ICE, italic: true, margin: 0, lineSpacingMultiple: 1.2 });
  s.addShape(pres.shapes.LINE, { x: 0.7, y: 6.6, w: 1.2, h: 0, line: { color: P.AMBER, width: 2 } });
  s.addText(footer, { x: 0.7, y: 6.75, w: 11, h: 0.4, fontFace: "Calibri", fontSize: 12, color: P.ICE, margin: 0 });
  return s;
}

// Light content slide with heading; returns slide for further additions
function contentSlide(pres, heading, subhead) {
  const P = PALETTE;
  const s = pres.addSlide();
  s.background = { color: P.BG };
  s.addText(heading, { x: 0.7, y: 0.45, w: 12, h: 0.6, fontFace: "Georgia", fontSize: 30, bold: true, color: P.NAVY, margin: 0 });
  if (subhead) s.addText(subhead, { x: 0.7, y: 1.02, w: 12, h: 0.4, fontFace: "Calibri", fontSize: 14, color: P.MUTED, italic: true, margin: 0 });
  return s;
}

// Footer caption on a light slide
function caption(pres, s, text) {
  s.addText(text, { x: 0.7, y: 7.0, w: 11.9, h: 0.4, fontFace: "Calibri", fontSize: 12, color: PALETTE.MUTED, italic: true, align: "center", margin: 0 });
}

// A numbered amber chip (icon substitute)
function chip(pres, s, x, y, label) {
  const P = PALETTE;
  s.addShape(pres.shapes.OVAL, { x, y, w: 0.5, h: 0.5, fill: { color: P.AMBER }, line: { color: P.AMBER } });
  s.addText(label, { x, y, w: 0.5, h: 0.5, fontFace: "Georgia", fontSize: 16, bold: true, color: P.WHITE, align: "center", valign: "middle", margin: 0 });
}

// Card with left accent bar
function accentCard(pres, s, { x, y, w, h, fill = PALETTE.CARD, accent = PALETTE.AMBER }) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { color: fill === PALETTE.WHITE ? PALETTE.LINE : fill }, ...(fill === PALETTE.WHITE ? { line: { color: PALETTE.LINE, width: 1 } } : {}) });
  s.addShape(pres.shapes.RECTANGLE, { x, y, w: 0.1, h, fill: { color: accent }, line: { color: accent } });
}

// Shared, style-consistent references list (one slide).
const REFS = [
  "[1] Sudjianto et al. 2026 — Scalable Runtime Governance for Agentic AI in Financial Services. SSRN 6567199.",
  "[2] Wang et al. 2025 — MI9: Agentic Model Risk Management. arXiv:2508.03858.",
  "[3] Mavracic 2025 — Policy Cards. arXiv:2510.24383.",
  "[4] Explainable AI Systems Must Be Contestable (CAS). arXiv:2506.01662.",
  "[5] Toni et al. 2024 — Contestable AI Needs Computational Argumentation. arXiv:2405.10729.",
  "[6] Toni et al. 2025 — Time Can Invalidate Algorithmic Recourse. ACM FAccT.",
  "[7] Mothilal, Sharma, Tan 2020 — DiCE: Diverse Counterfactual Explanations. ACM FAT*.",
  "[8] Chen & Guestrin 2016 — XGBoost: A Scalable Tree Boosting System. ACM SIGKDD.",
  "[9] Reserve Bank of India — Guidelines on Digital Lending (Sep 2022; upd. 2024–25), Section 6.",
  "[10] EU AI Act (Reg. 2024/1689), Arts. 14 & 86; US FCRA, 15 U.S.C. §1681.",
];

// "Abstract" slide (satisfies the recurring "Title & Abstract" deliverable).
function abstractSlide(pres, text) {
  const P = PALETTE;
  const s = contentSlide(pres, "Abstract", "Title & Abstract — RegContest, Phase-1");
  s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 1.9, w: 11.9, h: 3.4, fill: { color: P.CARD }, line: { color: P.LINE, width: 1 } });
  s.addShape(pres.shapes.RECTANGLE, { x: 0.7, y: 1.9, w: 0.12, h: 3.4, fill: { color: P.AMBER }, line: { color: P.AMBER } });
  s.addText(text, { x: 1.1, y: 2.05, w: 11.1, h: 3.1, fontFace: "Calibri", fontSize: 15.5, color: P.TEXT, margin: 0, valign: "top", lineSpacingMultiple: 1.3 });
  caption(pres, s, "RBI Digital Lending §6 · personal-loan use case · all quantitative figures are targets until measured.");
  return s;
}

// "References" slide.
function referencesSlide(pres, refs) {
  const P = PALETTE;
  const s = contentSlide(pres, "References", "Tier-1/2 verified; full list in the Phase-1 report");
  s.addText((refs || REFS).map(r => ({ text: r + "\n", options: {} })),
    { x: 0.7, y: 1.7, w: 11.9, h: 5.0, fontFace: "Calibri", fontSize: 12.5, color: P.TEXT, margin: 0, valign: "top", lineSpacingMultiple: 1.35 });
  return s;
}

module.exports = { PALETTE, SW, SH, REFS, initDeck, titleSlide, contentSlide, caption, chip, accentCard, abstractSlide, referencesSlide };
