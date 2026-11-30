#!/usr/bin/env node
/*
 * RegContest -- FINAL review deck (whole project: Phase 1 + Phase 2).
 *
 *   node RegContest-Final-Review/deck/build_final_review_deck.js
 *
 * Writes, next to this file:
 *   PES2PGE24DS217_Final_Review_PPT_PES.pptx   the deck
 *   slide_index.json                           one record per slide (n, id, title, section, pes_heading, seconds, notes, ...)
 *
 * Every measured figure comes from numbers.json through N("id"); nothing measured is typed by hand.
 * Re-create numbers.json with:  python RegContest-Final-Review/deck/snapshot_numbers.py
 * Demo screenshots in ../demo/backup/screenshots/step-NN-<id>.png are picked up automatically on a rebuild.
 *
 * Layout: 23 main slides, then the appendix: a divider, twelve demo backup slides (one story step each),
 * the theorems in full, the RBI grievance-redressal mapping, reproduce and run, and the provenance table.
 */
"use strict";
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

/* ------------------------------------------------------------------------------------------------
 * CONSTANTS THE STUDENT MAY EDIT BY HAND
 * ---------------------------------------------------------------------------------------------- */
const TITLE_LINE_1 = "RegContest: Contestability-by-Construction";
const TITLE_LINE_2 = "for Regulated Banking AI";
const STUDENT = "Vijay Hegde BK";
const SRN = "PES2PGE24DS217";
const GUIDE = "Dr. Pulkit Dwivedi";
const PROGRAMME = "M.Tech in Data Science and Artificial Intelligence";
const UNIVERSITY = "PES University";
const REVIEW_DATE = "November 2026";
// Publication status: say only what is true today. No submission or acceptance is claimed.
const PUBLICATION_STATUS = {
  headline: "Manuscript complete",
  lines: ["Springer format, 13 pages", "Not yet submitted", "No acceptance is claimed"],
  venues: "Venues named as intended in the Phase-2 third review: FAccT, AIES, ICAIF workshop track. None is chosen yet.",
};
const DEMO_URL = "http://127.0.0.1:8000/";
const OUT_NAME = SRN + "_Final_Review_PPT_PES.pptx";

/* ------------------------------------------------------------------------------------------------
 * Numbers snapshot
 * ---------------------------------------------------------------------------------------------- */
const HERE = __dirname;
const SNAP_PATH = path.join(HERE, "numbers.json");
if (!fs.existsSync(SNAP_PATH)) {
  console.error("numbers.json is missing. Run: python RegContest-Final-Review/deck/snapshot_numbers.py");
  process.exit(2);
}
const SNAP = JSON.parse(fs.readFileSync(SNAP_PATH, "utf8"));
const USED = new Set();
function N(id) {
  const e = SNAP.entries[id];
  if (!e) throw new Error('numbers.json has no entry "' + id + '" (re-run snapshot_numbers.py or fix the id)');
  USED.add(id);
  return e.value;
}
const fx = (v, d) => Number(v).toFixed(d);
const int = (v) => Number(v).toLocaleString("en-US");
const pct0 = (v) => fx(v, 0) + "%";
const pct1 = (v) => fx(v, 1) + "%";
const pct2 = (v) => fx(v, 2) + "%";
const ms2 = (v) => fx(v, 2) + " ms";
const sec2 = (vms) => fx(Number(vms) / 1000, 2) + " s";
const rng = (a) => a[0] + "–" + a[1];

/* ------------------------------------------------------------------------------------------------
 * Style kit (same family as the earlier review decks)
 * ---------------------------------------------------------------------------------------------- */
const P = {
  NAVY: "0F2447", NAVY_DEEP: "081834", ICE: "CADCFC", AMBER: "F2A341", RED: "C84B4B", GREEN: "2F9E70",
  TEXT: "1A2540", MUTED: "6B7280", WHITE: "FFFFFF", CARD: "F4F6FB", LINE: "D5DCEA",
  AMBER_D: "B45F06", GREEN_D: "1F7A55", SLATE: "5B6478", AMBER_L: "FFF3DC", GREEN_L: "E4F4EC", RED_L: "FBE9E9", BLUE_L: "EEF3FB",
};
const F = { H: "Georgia", B: "Calibri", C: "Consolas" };
const X0 = 0.7, XR = 12.63, CW = 11.93;
// The footer carries no date: the month is only on the title slide (one text box, see REVIEW_DATE).
const SHORT = "RegContest · Final review";
const TAG_SLICE = "Vertical slice · synthetic · single process";
const TAG_BATTERY = () => "Four-dataset battery · German / HELOC / Taiwan · " + N("battery.seeds") + " seeds";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.title = TITLE_LINE_1 + " " + TITLE_LINE_2 + " — final review";
pres.author = STUDENT + " (" + SRN + ")";
pres.company = UNIVERSITY;
const SH = pres.shapes;

const DECK = [];
let cur = null;
const wc = (t) => (typeof t === "string" ? t : t.map((r) => r.text).join(" ")).split(/\s+/).filter((w) => /[A-Za-z0-9]/.test(w)).length;

function T(s, text, o, counted) {
  const sizes = [o.fontSize].concat(Array.isArray(text) ? text.map((r) => (r.options || {}).fontSize).filter(Boolean) : []);
  sizes.forEach((z) => { if (!z || z < 12) throw new Error("text under 12 pt on slide " + cur.id + ": " + JSON.stringify(text).slice(0, 60)); });
  s.addText(text, Object.assign({ fontFace: F.B, color: P.TEXT, margin: 0, valign: "top" }, o));
  if (counted) cur.words += wc(text);
}
const body = (s, text, o) => T(s, text, o, true);   // counts towards the slide's word budget
const lab = (s, text, o) => T(s, text, o, false);   // diagram label, tag, heading: not counted

/* The speaker script is the single source for what is said and for how long: when
 * script/FINAL_PRESENTATION_SCRIPT.md has a block "## Slide N -- Title (m:ss)", its spoken text
 * becomes the presenter notes of slide N and its time becomes the slide's target. The notes
 * written in this file are the fallback for slides the script does not cover (the appendix). */
function loadScript() {
  const file = path.join(HERE, "..", "script", "FINAL_PRESENTATION_SCRIPT.md");
  const out = {};
  try {
    const src = fs.readFileSync(file, "utf8").replace(/\r\n/g, "\n");
    const re = /^## Slide (\d+) \u2014 .*\((\d+):(\d\d)\)[ \t]*$/gm;
    const heads = [];
    let m;
    while ((m = re.exec(src))) heads.push({ n: Number(m[1]), seconds: Number(m[2]) * 60 + Number(m[3]), end: re.lastIndex });
    heads.forEach((h) => {
      let rest = src.slice(h.end);
      const stop = rest.search(/^(## |### |---[ \t]*$)/m);
      if (stop >= 0) rest = rest.slice(0, stop);
      const quote = rest.split("\n").filter((l) => /^>/.test(l)).map((l) => l.replace(/^>\s?/, "")).join(" ").replace(/\s+/g, " ").trim();
      const asked = (/^If asked here:\s*(.+)$/m.exec(rest) || [])[1];
      let notes = quote ? quote.replace(/\s*\*\*([^*]+)\*\*\s*/g, "\n>> $1\n").trim() : rest.replace(/\s+/g, " ").trim();
      notes = notes.replace(/\n{2,}/g, "\n").replace(/`/g, "");
      if (asked) notes += "\n[If asked here: " + asked.replace(/`/g, "").trim() + "]";
      if (notes) out[h.n] = { seconds: h.seconds, notes };
    });
  } catch (e) {
    console.warn("WARNING: speaker script not readable (" + e.message + "); using the notes built into this file.");
  }
  return out;
}
const SCRIPT = loadScript();
const DEMO_HANDOVER = "\n[Now switch to the browser. One Right-arrow per step; each cue line is shown in the story rail and listed in demo/DEMO_PLAN.md. " +
  "After step 12: the 90-second code walkthrough (redecision.py, then assembler.py), then back to the slides for the evidence.]";

function reg(meta, s) {
  const sc = SCRIPT[DECK.length + 1];
  if (sc) meta = Object.assign({}, meta, { notes: sc.notes + (meta.id === "demo" ? DEMO_HANDOVER : ""), seconds: sc.seconds, from_script: true });
  cur = Object.assign({ words: 0, slide: s, light: false }, meta);
  DECK.push(cur);
  if (!meta.notes) throw new Error("no notes for " + meta.id);
  s.addNotes(meta.notes);
  return s;
}

function light(meta) {
  const s = pres.addSlide();
  s.background = { color: P.WHITE };
  reg(meta, s);
  cur.light = true;
  if (meta.pes) lab(s, meta.pes.toUpperCase(), { x: X0, y: 0.17, w: 10.8, h: 0.26, fontSize: 12, bold: true, color: P.AMBER_D, charSpacing: 1.5 });
  const tl = meta.title.length;
  lab(s, meta.title, { x: X0, y: 0.45, w: 10.9, h: 0.6, fontFace: F.H, fontSize: tl > 54 ? 22 : tl > 46 ? 24 : tl > 38 ? 27 : 30, bold: true, color: P.NAVY, valign: "middle" });
  if (meta.sub) {
    // a subtitle too long for one line at 14 pt gets two lines at 13 pt; slide content starts at y = 1.57 or lower
    const two = meta.sub.length > 140;
    lab(s, meta.sub, { x: X0, y: two ? 1.0 : 1.06, w: CW, h: two ? 0.5 : 0.36, fontSize: two ? 13 : 14, italic: true, color: P.MUTED, valign: "middle" });
  }
  s.addImage({ path: path.join(HERE, "assets", "pes_logo_wordmark.png"), x: 11.78, y: 0.28, w: 0.85, h: 0.266 });
  s.addShape(SH.LINE, { x: X0, y: 7.02, w: CW, h: 0, line: { color: P.LINE, width: 0.75 } });
  lab(s, SHORT, { x: X0, y: 7.08, w: 6, h: 0.26, fontSize: 12, color: P.MUTED });
  return s;
}

function dark(meta, kicker, kickerSpacing) {
  const s = pres.addSlide();
  s.background = { color: P.NAVY_DEEP };
  reg(meta, s);
  s.addShape(SH.RECTANGLE, { x: 0.7, y: 0.7, w: 0.25, h: 0.25, fill: { color: P.AMBER } });
  lab(s, kicker, { x: 1.1, y: 0.62, w: 9.9, h: 0.4, fontSize: 14, bold: true, color: P.AMBER, charSpacing: kickerSpacing === undefined ? 5 : kickerSpacing, valign: "middle" });
  s.addShape(SH.ROUNDED_RECTANGLE, { x: 11.2, y: 0.5, w: 1.43, h: 0.64, fill: { color: P.WHITE }, line: { color: P.WHITE, width: 0.5 }, rectRadius: 0.06 });
  s.addImage({ path: path.join(HERE, "assets", "pes_logo_wordmark.png"), x: 11.34, y: 0.648, w: 1.15, h: 0.359 });
  return s;
}

function card(s, x, y, w, h, o) {
  o = o || {};
  s.addShape(SH.RECTANGLE, { x, y, w, h, fill: { color: o.fill || P.CARD }, line: { color: o.line || o.fill || P.CARD, width: 0.75 } });
  if (o.accent !== false) s.addShape(SH.RECTANGLE, { x, y, w: 0.08, h, fill: { color: o.accent || P.AMBER } });
}
function label(s, x, y, w, text, color) {
  lab(s, text, { x, y, w, h: 0.28, fontSize: 12, bold: true, color: color || P.AMBER_D, charSpacing: 1.2, valign: "middle" });
}
function rbox(s, x, y, w, h, text, o) {
  o = o || {};
  const line = { color: o.line || P.NAVY, width: o.lw || 1 };
  if (o.dash) line.dashType = o.dash;
  lab(s, text, { shape: SH.ROUNDED_RECTANGLE, rectRadius: 0.06, x, y, w, h, fill: { color: o.fill || P.WHITE }, line,
    color: o.color || P.TEXT, fontSize: o.fs || 12, bold: !!o.bold, italic: !!o.italic, align: o.align || "center", valign: o.valign || "middle", margin: 4 });
}
function arrow(s, x1, y1, x2, y2, o) {
  o = o || {};
  const line = { color: o.color || P.NAVY, width: o.width || 1.5 };
  if (o.head !== false) line.endArrowType = "triangle";
  if (o.dash) line.dashType = o.dash;
  s.addShape(SH.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), flipH: x2 < x1, flipV: y2 < y1, line });
}
function evTag(s, x, y, kind, text, box) {
  const c = kind === "slice" ? P.GREEN_D : P.NAVY;
  const t = text || (kind === "slice" ? TAG_SLICE : TAG_BATTERY());
  // box = { w, h } forces a size (a long tag on two lines); otherwise one line, sized from the text
  const w = box ? box.w : t.length * 0.08 + 0.3;
  lab(s, t, { shape: SH.ROUNDED_RECTANGLE, rectRadius: 0.05, x, y, w, h: box ? box.h : 0.28, fill: { color: P.WHITE }, line: { color: c, width: 1 },
    color: c, fontSize: 12, bold: true, align: "center", valign: "middle", margin: 2 });
  return w;
}
function bullets(s, items, o) {
  const gap = o.gap === undefined ? 8 : o.gap;
  const runs = items.map((t, i) => ({ text: t, options: { bullet: { indent: 16 }, breakLine: i < items.length - 1, paraSpaceAfter: gap } }));
  const oo = Object.assign({}, o); delete oo.gap;
  body(s, runs, oo);
}
function statTile(s, x, y, w, h, num, text, tag, tagColor, numSize) {
  card(s, x, y, w, h, { accent: tagColor });
  lab(s, num, { x: x + 0.25, y: y + 0.06, w: w - 0.4, h: 0.55, fontFace: F.H, fontSize: numSize || 30, bold: true, color: P.NAVY, valign: "middle" });
  body(s, text, { x: x + 0.25, y: y + 0.64, w: w - 0.4, h: h - 1.0, fontSize: 13 });
  lab(s, tag, { x: x + 0.25, y: y + h - 0.34, w: w - 0.4, h: 0.26, fontSize: 12, bold: true, color: tagColor, valign: "middle" });
}
const th = (t, o) => ({ text: t, options: Object.assign({ bold: true, color: P.WHITE, fill: { color: P.NAVY } }, o || {}) });
const td = (t, o) => ({ text: t, options: o || {} });
function table(s, rows, o) {
  if (o.fontSize < 12) throw new Error("table under 12 pt on " + cur.id);
  s.addTable(rows, Object.assign({ fontFace: F.B, color: P.TEXT, border: { type: "solid", pt: 0.5, color: P.LINE }, valign: "middle" }, o));
}
const CH = { catAxisLabelFontFace: F.B, catAxisLabelFontSize: 12, catAxisLabelColor: P.TEXT, valAxisLabelFontFace: F.B, valAxisLabelFontSize: 12,
  valAxisLabelColor: P.MUTED, dataLabelFontFace: F.B, dataLabelFontSize: 12, dataLabelColor: P.TEXT, legendFontFace: F.B, legendFontSize: 12,
  legendColor: P.TEXT, showTitle: false, valGridLine: { color: P.LINE, size: 0.5 }, catGridLine: { style: "none" } };

function pngSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}
function fitImage(s, file, x, y, w, h) {
  const d = pngSize(file);
  const k = Math.min(w / d.w, h / d.h);
  const iw = d.w * k, ih = d.h * k;
  s.addShape(SH.RECTANGLE, { x: x - 0.01, y: y - 0.01, w: iw + 0.02, h: ih + 0.02, fill: { color: P.WHITE }, line: { color: P.LINE, width: 1 } });
  s.addImage({ path: file, x, y, w: iw, h: ih });
  return { w: iw, h: ih };
}

/* ------------------------------------------------------------------------------------------------
 * Demo story (read from the demo UI so deck and demo cannot drift apart) and backup screenshots
 * ---------------------------------------------------------------------------------------------- */
const STORY_FALLBACK = [
  ["meet", 1, "customer", "Meet Priya", "Meet Priya", "The Meridian app with Priya's application filled in."],
  ["apply", 1, "regcontest", "The bank decides", "She submits; the bank decides", "The bank stack runs, then RegContest builds the artifact in the same request. The model is consulted now."],
  ["notice", 1, "customer", "Rejected, with a way back", "Rejected, with the means to contest", "She is rejected. But look at what she receives: the clause that was checked, indicative factors, and three precise changes, each already verified to flip the decision."],
  ["bankview", 1, "officer", "The bank's view", "What the bank officer sees", "The case file holds the same signed artifact; nothing waits in the human queue."],
  ["contest", 2, "customer", "Priya contests", "Priya closes her bike loan and contests", "She lowers her existing EMI and attaches the loan closure letter."],
  ["redecide", 2, "regcontest", "Re-decided, no model", "Re-decided from the artifact alone", "Five checks pass and the certificate bound decides: approved, with no model call."],
  ["escalate", 2, "regcontest", "Cannot prove: escalate", "A change the artifact cannot prove", "The bounds do not pin a band, so the runtime escalates to the officer queue."],
  ["officer", 2, "officer", "The officer decides", "The officer decides, with the model", "The loan officer runs the full pipeline on the new figures. This path does call the model; it approves, and a fresh signed artifact is issued for the new figures. A human decides exactly where the mathematics stops."],
  ["drift", 3, "bank", "Policy changes", "The bank changes policy", "After the FOIR cap is tightened, the old artifact is refused as stale and escalated."],
  ["audit", 3, "auditor", "The auditor verifies", "The auditor verifies, without the model", "An auditor needs neither the model nor the bank's word. Signature, derivation completeness, obligation coverage and the Merkle root all verify from the artifact alone."],
  ["tamper", 3, "auditor", "Tamper and disclose", "Tamper, and disclose just one field", "A changed field fails verification; a single field is disclosed with its Merkle proof."],
  ["close", 3, "all", "What you just saw", "What you just saw", "Everything on the left came from the system running in front of you. The middle column is the committed evaluation run. The right column is what this project has not done."],
].map((r, i) => ({ n: i + 1, id: r[0], act: r[1], actor: r[2], short: r[3], title: r[4], say: r[5] }));

function loadStory() {
  const file = path.join(HERE, "..", "demo", "ui", "js", "rc.story.js");
  try {
    const src = fs.readFileSync(file, "utf8");
    const re = /\bid:\s*'([a-z]+)',\s*act:\s*(\d)/g;
    const hits = [];
    let m;
    while ((m = re.exec(src))) hits.push({ id: m[1], act: Number(m[2]), at: m.index });
    // a field is a one-line string literal in single, double or back quotes
    const field = (seg, name) => {
      const f = new RegExp("\\b" + name + ":\\s*(['\"`])((?:(?!\\1)[^\\\\\\n]|\\\\.)*)\\1").exec(seg);
      return f ? f[2].replace(/\\(['"`\\])/g, "$1") : null;
    };
    const steps = hits.map((h, i) => {
      const seg = src.slice(h.at, i + 1 < hits.length ? hits[i + 1].at : src.length);
      return { n: i + 1, id: h.id, act: h.act, actor: field(seg, "actor"), short: field(seg, "short"), title: field(seg, "title"), say: field(seg, "say") };
    });
    const ok = steps.length === 12 && steps.every((st, i) => st.id === STORY_FALLBACK[i].id && st.title && st.say && st.short && st.actor);
    if (ok) return { steps, source: "demo/ui/js/rc.story.js" };
    console.warn("WARNING: could not parse twelve steps from rc.story.js; using the built-in step list.");
  } catch (e) {
    console.warn("WARNING: rc.story.js not readable (" + e.message + "); using the built-in step list.");
  }
  return { steps: STORY_FALLBACK, source: "built-in list" };
}
const STORY = loadStory();
const SHOT_DIR = path.join(HERE, "..", "demo", "backup", "screenshots");
const SHOTS = {};
if (fs.existsSync(SHOT_DIR)) {
  fs.readdirSync(SHOT_DIR).filter((f) => /^step-\d\d-[a-z]+\.png$/.test(f)).sort((a, b) => a.length - b.length || a.localeCompare(b)).forEach((f) => {
    const n = Number(f.slice(5, 7));
    if (n >= 1 && n <= 12 && !SHOTS[n]) SHOTS[n] = path.join(SHOT_DIR, f);
  });
}
const N_SHOTS = Object.keys(SHOTS).length;
const ACTOR = {
  customer: { name: "Customer", fill: P.NAVY, color: P.WHITE },
  regcontest: { name: "RegContest runtime", fill: P.GREEN_D, color: P.WHITE },
  officer: { name: "Bank", fill: P.AMBER, color: P.NAVY_DEEP },
  bank: { name: "Bank", fill: P.AMBER, color: P.NAVY_DEEP },
  auditor: { name: "Auditor", fill: P.SLATE, color: P.WHITE },
  all: { name: "Everyone", fill: P.NAVY_DEEP, color: P.WHITE },
};

/* ================================================================================================
 * 1. TITLE
 * ============================================================================================== */
{
  const s = dark({ id: "title", title: TITLE_LINE_1 + " " + TITLE_LINE_2, section: "Opening", pes: "Title", seconds: 20,
    notes: "Good morning. I am " + STUDENT + ", and this is the final review of my M.Tech project, RegContest, guided by " + GUIDE +
      ". It covers both phases of the project.\n>> In one sentence: every automated credit decision leaves behind a signed record that lets the customer contest it, and lets the bank re-decide that contest correctly without running the model again.\n" +
      "I will speak for about thirteen minutes on slides, with a live demonstration of about six and a half minutes on the reference implementation and a short code walkthrough in the middle." },
    "PROJECT PHASE 2 · END SEMESTER ASSESSMENT · FINAL REVIEW OF PHASES 1 AND 2", 2);
  lab(s, TITLE_LINE_1 + "\n" + TITLE_LINE_2, { x: 0.7, y: 1.55, w: 12, h: 2.2, fontFace: F.H, fontSize: 38, bold: true, color: P.WHITE, lineSpacingMultiple: 1.05, valign: "middle" });
  lab(s, "A signed decision-time artifact lets a contested credit decision be re-decided soundly without the model; measured on a vertical slice and four credit datasets.",
    { x: 0.7, y: 3.95, w: 11.8, h: 0.95, fontSize: 18, italic: true, color: P.ICE });
  s.addShape(SH.LINE, { x: 0.7, y: 5.5, w: 1.2, h: 0, line: { color: P.AMBER, width: 2 } });
  [["PRESENTED BY", STUDENT, "SRN " + SRN, 0.7, 4.6], ["GUIDE", GUIDE, "", 5.6, 4.6]].forEach((c) => {
    lab(s, c[0], { x: c[3], y: 5.66, w: c[4], h: 0.26, fontSize: 12, bold: true, color: P.AMBER, charSpacing: 2 });
    lab(s, c[1], { x: c[3], y: 5.93, w: c[4], h: 0.44, fontFace: F.H, fontSize: 21, bold: true, color: P.WHITE, valign: "middle" });
    if (c[2]) lab(s, c[2], { x: c[3], y: 6.38, w: c[4], h: 0.3, fontSize: 15, color: P.ICE, valign: "middle" });
  });
  // the only place the month appears: one text box, editable by hand in PowerPoint
  lab(s, PROGRAMME + " · " + UNIVERSITY + " · Final review, " + REVIEW_DATE, { x: 0.7, y: 6.82, w: 11.9, h: 0.32, fontSize: 14, color: P.ICE, valign: "middle" });
}

/* ================================================================================================
 * 2. AGENDA
 * ============================================================================================== */
{
  const s = light({ id: "agenda", title: "What you will see", sub: "Six blocks; the longest is the live demonstration on the reference implementation, with a short code walkthrough.",
    section: "Opening", pes: "Agenda", seconds: 25,
    notes: "Here is the plan for the next twenty-one minutes: the problem and the gap, the idea and the design, why the mechanism is sound, then a live demonstration with a short code walkthrough, the measured evidence, and the limits. After that I will take questions.\n" +
      ">> Every figure you will see is a measurement from a committed, seeded run. None of them is a production-performance claim, and I will say which evidence base each one comes from." });
  // minutes per block, as budgeted in script/FINAL_PRESENTATION_SCRIPT.md (slides 1-5, 6-9, 10-14, 15 + demo + code, 16-18, 19-22)
  const blocks = [["Problem and gap", 2.5], ["The idea and the design", 3], ["Proof, data and tools", 3], ["Live demonstration and code", 8.5], ["Evidence", 2], ["Limits and close", 2]];
  const total = blocks.reduce((a, b) => a + b[1], 0);
  const w = (CW - 5 * 0.15) / 6;
  let sx = X0;
  blocks.forEach((b, i) => {
    const x = X0 + i * (w + 0.15), demo = i === 3;
    s.addShape(SH.RECTANGLE, { x, y: 1.7, w, h: 2.45, fill: { color: demo ? P.NAVY : P.CARD }, line: { color: demo ? P.NAVY : P.LINE, width: 0.75 } });
    s.addShape(SH.RECTANGLE, { x, y: 1.7, w, h: 0.08, fill: { color: P.AMBER } });
    lab(s, "0" + (i + 1), { x: x + 0.18, y: 1.9, w: w - 0.3, h: 0.4, fontFace: F.H, fontSize: 20, bold: true, color: demo ? P.AMBER : P.AMBER_D });
    body(s, b[0], { x: x + 0.18, y: 2.4, w: w - 0.3, h: 0.9, fontSize: 16, bold: true, color: demo ? P.WHITE : P.NAVY });
    lab(s, b[1] + " min", { x: x + 0.18, y: 3.45, w: w - 0.3, h: 0.5, fontFace: F.H, fontSize: 24, bold: true, color: demo ? P.WHITE : P.TEXT, valign: "middle" });
    const sw = CW * b[1] / total;
    s.addShape(SH.RECTANGLE, { x: sx, y: 4.55, w: sw, h: 0.42, fill: { color: demo ? P.NAVY : (i % 2 ? P.ICE : P.LINE) }, line: { color: P.WHITE, width: 1 } });
    lab(s, String(b[1]), { x: sx, y: 4.55, w: sw, h: 0.42, fontSize: 12, bold: true, color: demo ? P.WHITE : P.NAVY, align: "center", valign: "middle" });
    sx += sw;
  });
  lab(s, "Time in proportion (minutes). Questions follow: about nine minutes.", { x: X0, y: 5.02, w: CW, h: 0.28, fontSize: 12, italic: true, color: P.MUTED });
  card(s, X0, 5.6, CW, 0.95, {});
  body(s, "Every figure is a measurement from a committed, seeded run — never a production-performance claim.",
    { x: X0 + 0.3, y: 5.6, w: CW - 0.5, h: 0.95, fontFace: F.H, fontSize: 18, italic: true, color: P.NAVY, valign: "middle" });
}

/* ================================================================================================
 * 3. PROBLEM STATEMENT
 * ============================================================================================== */
{
  const s = light({ id: "problem", title: "Decided in seconds, contested in days", sub: "Regulation already requires a grievance channel, an explanation and a notice of reasons. None prescribes a mechanism to contest at decision time.",
    section: "Problem and gap", pes: "Problem statement", seconds: 45,
    notes: "A bank's model can reject a loan in seconds. Contesting that decision is a manual grievance loop that takes days. Those two words are illustrative: they are motivation, not a measurement of any bank. Regulation already requires adjacent protections: a grievance channel under the RBI's digital lending rules, an explanation under Article 86 of the EU AI Act, and a notice of reasons under the United States adverse-action rules. None prescribes a mechanism to contest at decision time. The customer has no actionable handle, the bank has no cheap and auditable way to redress, and the regulator has no per-decision evidence of redress.\n" +
      ">> The problem: make every automated credit decision contestable from the moment it is made, and re-decidable soundly without re-running the model." });
  [["Seconds", "to decide", P.GREEN_D, P.GREEN_L, 0.7], ["Days", "to contest", P.RED, P.RED_L, 3.05]].forEach((t) => {
    s.addShape(SH.RECTANGLE, { x: t[4], y: 1.7, w: 2.2, h: 2.2, fill: { color: t[3] }, line: { color: t[3], width: 0.75 } });
    lab(s, t[0], { x: t[4], y: 2.1, w: 2.2, h: 0.8, fontFace: F.H, fontSize: 32, bold: true, color: t[2], align: "center", valign: "middle" });
    lab(s, t[1], { x: t[4], y: 2.95, w: 2.2, h: 0.4, fontSize: 18, color: P.TEXT, align: "center", valign: "middle" });
  });
  body(s, "Illustrative; motivation, not a measurement of any bank.", { x: 0.7, y: 4.0, w: 4.55, h: 0.3, fontSize: 12, italic: true, color: P.MUTED });
  [["Customer", "No actionable handle"], ["Bank", "No cheap, auditable redress"], ["Regulator", "No per-decision evidence of redress"]].forEach((r, i) => {
    const y = 1.7 + i * 0.78;
    rbox(s, 5.75, y, 1.6, 0.6, r[0], { fill: P.NAVY, line: P.NAVY, color: P.WHITE, fs: 14, bold: true });
    body(s, r[1], { x: 7.55, y, w: 5.05, h: 0.6, fontSize: 17, valign: "middle" });
  });
  // two runs with a line break, so that "Art. 14" is never split at the end of the first line
  body(s, [{ text: "Adjacent protections exist (RBI grievance redressal; EU AI Act Art. 86 explanation,", options: { breakLine: true } },
    { text: "Art. 14 oversight). The mechanism does not." }],
    { x: 5.75, y: 3.98, w: 6.85, h: 0.58, fontSize: 14, italic: true, color: P.MUTED });
  s.addShape(SH.RECTANGLE, { x: X0, y: 4.75, w: CW, h: 1.85, fill: { color: P.NAVY } });
  s.addShape(SH.RECTANGLE, { x: X0, y: 4.75, w: 0.08, h: 1.85, fill: { color: P.AMBER } });
  label(s, X0 + 0.35, 4.9, 6, "THE PROBLEM, PRECISELY", P.AMBER);
  body(s, "Make every automated credit decision contestable from the moment it is made, and re-decidable soundly without re-running the model.",
    { x: X0 + 0.35, y: 5.25, w: CW - 0.7, h: 1.2, fontFace: F.H, fontSize: 21, color: P.WHITE });
}

/* ================================================================================================
 * 4. ABSTRACT AND SCOPE
 * ============================================================================================== */
{
  const s = light({ id: "abstract", title: "Abstract and scope", sub: "What the project builds, what it measures, and what it deliberately leaves out.",
    section: "Problem and gap", pes: "Abstract and scope", seconds: 40,
    notes: "The abstract in plain words. RegContest makes each automated credit decision contestable by construction. Together with the decision, the bank emits a signed artifact holding counterfactuals, the regulation-bound clauses, an appeal path and a derivation tree. A separate runtime answers a contest from that artifact alone. It never calls the model, and it escalates whatever it cannot prove.\n" +
      ">> The scope is deliberately narrow: one personal-loan vertical slice bound to five grievance-redressal obligations, monotone-constrained gradient boosting, and four datasets.\n" +
      "Out of scope by design: real bank data, deployment, deep non-monotone models, verification of the customer's documents, and the user study, for which only the protocol exists." });
  card(s, X0, 1.6, CW, 1.7, {});
  label(s, X0 + 0.3, 1.68, 4, "ABSTRACT");
  body(s, "RegContest makes each automated credit decision contestable by construction. With the decision, the bank emits a signed artifact: counterfactuals, regulation-bound clauses, an appeal path and a derivation tree. A separate runtime re-decides a contest from the artifact alone, never calling the model, and escalates whatever it cannot prove.",
    { x: X0 + 0.3, y: 2.0, w: CW - 0.55, h: 1.25, fontSize: 16 });
  const g = { color: P.GREEN_D, bold: true }, r = { color: P.RED, bold: true };
  table(s, [
    [th("In scope"), th("Out of scope, by design")],
    [td("Personal-loan vertical slice, synthetic applicants"), td("Real bank data")],
    [td("RBI grievance redressal: five obligations (my reading)"), td("Deployment in a bank")],
    [td("Monotone-constrained gradient boosting"), td("Non-monotone deep models")],
    [td("Four datasets: three public, one synthetic"), td("Verifying the customer's evidence documents")],
    [td("A second use case, by manifest (card limit)"), td("The user study: protocol only, not run")],
  ], { x: X0, y: 3.6, w: CW, colW: [CW / 2, CW / 2], rowH: 0.48, fontSize: 14 });
  void g; void r;
}

/* ================================================================================================
 * 5. LITERATURE SURVEY
 * ============================================================================================== */
{
  const s = light({ id: "literature", title: "Literature survey and the research gap", sub: "Governance work serves the bank; contestability work states requirements. Neither hands the customer a mechanism.",
    section: "Problem and gap", pes: "Literature survey", seconds: 50,
    notes: "The literature falls into three groups. First, bank-side runtime governance: Szpruch and colleagues, and MI9. These govern the bank's own agents at run time, but they give the affected customer no handle. Second, contestability research: Moreira and colleagues set out what a contestable system needs, and Leofante and colleagues argue for computational argumentation; neither gives a decision-time mechanism. Third, recourse: DiCE produces counterfactuals after the fact, and De Toni and colleagues show that recourse can expire over time. Szpruch and colleagues and Moreira and colleagues are the two base works named in the Phase-1 record.\n" +
      ">> The gap: nobody gives the customer a decision-time, verifiable mechanism that re-decides a contest soundly without the model. That is what this project builds." });
  const rows = [
    ["[1] Szpruch et al., 2026 · base work", "Run-time governance for a bank's AI agents", "No handle for the affected customer"],
    ["[2] Wang et al., 2025 (MI9)", "Integrated run-time governance of agents", "Governs the agent, not the contest"],
    ["[3] Mavracic, 2025 (Policy Cards)", "Machine-readable run-time rules for AI agents", "Governs the agent, not the affected customer"],
    ["[4] Moreira et al., 2025 · base work", "Requirements for contestable explainable AI", "No decision-time mechanism"],
    ["[5] Leofante et al., 2024", "Argumentation as a basis for contestable AI", "No sound re-decision for credit decisions"],
    ["[6] De Toni et al., 2024", "Shows that recourse can expire over time", "No guard that refuses stale recourse"],
    ["[7] Mothilal et al., 2020 (DiCE)", "Diverse counterfactual explanations", "Post hoc: explains, cannot re-decide"],
  ];
  table(s, [[th("Work"), th("What it gives"), th("What it leaves open")]].concat(rows.map((r) => [td(r[0], { bold: true, color: P.NAVY }), td(r[1]), td(r[2])])),
    { x: X0, y: 1.6, w: CW, colW: [3.75, 4.09, 4.09], rowH: 0.45, fontSize: 14 });
  card(s, X0, 5.45, CW, 1.2, {});
  label(s, X0 + 0.3, 5.53, 4, "RESEARCH GAP");
  body(s, "No prior work gives the customer a decision-time, verifiable mechanism that re-decides a contest soundly without the model.",
    { x: X0 + 0.3, y: 5.83, w: CW - 0.55, h: 0.78, fontFace: F.H, fontSize: 18, italic: true, color: P.NAVY });
}

/* ================================================================================================
 * 6. OBJECTIVES AND CONTRIBUTIONS
 * ============================================================================================== */
{
  const s = light({ id: "contributions", title: "Objectives and contributions", sub: "Phase 1 built the mechanism and proved it sound; Phase 2 made the provable region large enough to matter.",
    section: "The idea and the design", pes: "Objectives · Contributions", seconds: 45,
    notes: "The contributions, by phase. Phase 1 gave four: the by-construction contestability artifact; the soundness of the re-decidable region, as two theorems; a causal derivation tree that is checked for completeness; and grievance-redressal obligations enforced in code rather than in a document.\n" +
      ">> Phase 2 is the novelty phase: score and box certificates that enlarge the region the runtime can decide, a leakage-minimal artifact whose band certificates carry no scores and no cutoffs, a guard against stale recourse, verifiable disclosure, a second use case, and an evaluation on four datasets with a machine-checked box-soundness proof.\n" +
      "Two code bases carry this. Today's demo runs the reference implementation: score certificates, the drift guard, disclosure and the second use case. The box and band certificates, the leakage bounds and the Lean proof are in the four-dataset harness that the Phase-2 report describes.\n" +
      "The research is the artifact, the theorems and the certificates. XGBoost, Ed25519 signatures and FastAPI are reused engineering." });
  label(s, X0, 1.58, 9, "PHASE 1 · JANUARY – JUNE 2026 · THE MECHANISM");
  const p1 = [["RC1", "By-construction contestability artifact"], ["RC2", "Re-decidable-region soundness: two theorems"], ["RC3", "Completeness-bearing causal derivation tree"], ["RC4", "Grievance-redressal obligations enforced in code"]];
  const w1 = (CW - 3 * 0.15) / 4;
  p1.forEach((c, i) => {
    const x = X0 + i * (w1 + 0.15);
    card(s, x, 1.9, w1, 1.4, {});
    lab(s, c[0], { x: x + 0.25, y: 1.98, w: 1.5, h: 0.4, fontFace: F.H, fontSize: 20, bold: true, color: P.AMBER_D });
    body(s, c[1], { x: x + 0.25, y: 2.42, w: w1 - 0.4, h: 0.82, fontSize: 15, color: P.NAVY });
  });
  label(s, X0, 3.48, 9, "PHASE 2 · MAY – OCTOBER 2026 · THE NOVELTY PHASE", P.GREEN_D);
  const p2 = ["Larger provable region: score and box certificates", "Leakage-minimal artifact: cutoff-free band certificates", "Recourse-drift guard",
    "Verifiable disclosure: Merkle and zero-knowledge", "Generality: manifest, second use case", "Four datasets; machine-checked box soundness"];
  const w2 = (CW - 5 * 0.15) / 6;
  p2.forEach((c, i) => {
    const x = X0 + i * (w2 + 0.15);
    card(s, x, 3.8, w2, 1.55, { accent: P.GREEN });
    lab(s, "0" + (i + 1), { x: x + 0.2, y: 3.86, w: 1, h: 0.36, fontFace: F.H, fontSize: 18, bold: true, color: P.GREEN_D });
    body(s, c, { x: x + 0.2, y: 4.24, w: w2 - 0.28, h: 1.06, fontSize: 13, color: P.NAVY });
  });
  // where each Phase-2 item runs: two code bases (the demo's reference implementation; the report's harness)
  body(s, [{ text: "Reference implementation (today's demo): ", options: { bold: true, color: P.GREEN_D } }, { text: "score certificates, drift guard, disclosure, second use case. " },
    { text: "Four-dataset harness (the report): ", options: { bold: true, color: P.NAVY } }, { text: "box and band certificates, leakage bounds, Lean proof." }],
    { x: X0, y: 5.47, w: CW, h: 0.62, fontSize: 13.5, valign: "middle" });
  body(s, [{ text: "Original research: ", options: { bold: true, color: P.NAVY } }, { text: "artifact, theorems, certificates.   " },
    { text: "Reused engineering: ", options: { bold: true, color: P.NAVY } }, { text: "XGBoost, Ed25519, FastAPI." }],
    { x: X0, y: 6.25, w: CW, h: 0.45, fontSize: 15, valign: "middle" });
}

/* ================================================================================================
 * 7. THE IDEA -- THE CONTESTABILITY ARTIFACT
 * ============================================================================================== */
{
  const s = light({ id: "artifact", title: "The idea: the contestability artifact", sub: "One signed record per decision, read by three different people for three different purposes.",
    section: "The idea and the design", pes: "Proposed methodology / approach", seconds: 45,
    notes: "This is the idea in one picture. An automated decision co-emits a signed envelope. Inside it are four components from Phase 1: minimal counterfactuals, the policy clauses bound to the regulation, a pre-computed appeal path, and a causal derivation tree. Phase 2 added certificates, a Merkle root over the fields, and commitments for zero-knowledge proofs. The artifact in today's demo carries score certificates; the band and box certificates are in the harness that the report describes.\n" +
      "Three readers use the same record. The customer reads what would change the decision. The bank officer reads why, and where an appeal goes. The auditor verifies it without the model.\n" +
      ">> It is emitted with the decision, never reconstructed afterwards. That is what by construction means." });
  s.addShape(SH.RECTANGLE, { x: 0.7, y: 1.6, w: 7.6, h: 4.2, fill: { color: P.WHITE }, line: { color: P.NAVY, width: 2 } });
  s.addShape(SH.RECTANGLE, { x: 0.7, y: 1.6, w: 7.6, h: 0.5, fill: { color: P.NAVY } });
  lab(s, "SIGNED CONTESTABILITY ARTIFACT", { x: 0.95, y: 1.6, w: 4.6, h: 0.5, fontSize: 14, bold: true, color: P.WHITE, valign: "middle", charSpacing: 1 });
  lab(s, "Ed25519 signature", { x: 5.6, y: 1.6, w: 2.5, h: 0.5, fontSize: 13, color: P.AMBER, align: "right", valign: "middle" });
  label(s, 0.95, 2.2, 5, "FOUR COMPONENTS · PHASE 1", P.NAVY);
  const comp = [["Minimal counterfactuals", "the exact changes that flip it"], ["Regulation-bound policy clauses", "what was checked, under which rule"],
    ["Pre-computed appeal path", "where a contest goes, and how fast"], ["Causal derivation tree", "every input the decision used"]];
  comp.forEach((c, i) => {
    const x = 0.95 + (i % 2) * 3.65, y = 2.52 + Math.floor(i / 2) * 0.9;
    rbox(s, x, y, 3.5, 0.78, [{ text: c[0], options: { bold: true, fontSize: 14, color: P.NAVY, breakLine: true } }, { text: c[1], options: { fontSize: 12, color: P.MUTED } }],
      { fill: P.CARD, line: P.LINE, fs: 12 });
  });
  label(s, 0.95, 4.38, 5, "ADDED IN PHASE 2");
  [["Certificates", "score (demo); band and box (report)"], ["Merkle root", "one hash over all fields"], ["Commitments", "hide the contested values"]].forEach((c, i) => {
    rbox(s, 0.95 + i * 2.41, 4.7, 2.28, 0.86, [{ text: c[0], options: { bold: true, fontSize: 13, color: P.AMBER_D, breakLine: true } }, { text: c[1], options: { fontSize: 12, color: P.MUTED } }],
      { fill: "FFF9EE", line: P.AMBER_D, dash: "dash", fs: 12 });
  });
  [["Customer", "What would change the decision"], ["Bank officer", "Why, and the appeal path"], ["Auditor / regulator", "Verify it without the model"]].forEach((r, i) => {
    const y = 1.7 + i * 1.42;
    rbox(s, 9.2, y, 3.43, 1.15, [{ text: r[0], options: { bold: true, fontSize: 15, color: P.NAVY, breakLine: true } }, { text: r[1], options: { fontSize: 14, color: P.TEXT } }],
      { fill: P.CARD, line: P.LINE, fs: 14 });
    arrow(s, 9.2, y + 0.575, 8.33, y + 0.575, { width: 2 });
  });
  body(s, "Emitted WITH the decision, never reconstructed afterwards.", { x: X0, y: 6.05, w: CW, h: 0.6, fontFace: F.H, fontSize: 21, italic: true, color: P.NAVY, valign: "middle" });
}

/* ================================================================================================
 * 8. DESIGN APPROACH, CONSTRAINTS AND ASSUMPTIONS
 * ============================================================================================== */
{
  const s = light({ id: "design", title: "Design approach, constraints, assumptions", sub: "Three ways to answer a contest were considered; one keeps the model out of the appeal and stays auditable.",
    section: "The idea and the design", pes: "Design approach · Constraints, assumptions and dependencies", seconds: 50,
    notes: "I considered three designs. A post-hoc explanation explains a decision but cannot re-decide it. Re-running the model on appeal needs the model, the whole pipeline and time, and the answer is not auditable. The by-construction artifact re-decides from a signed record without the model, so I chose it.\n" +
      ">> The chosen design has a real drawback: escalation is never zero, and it needs a monotone-constrained or tree model.\n" +
      "The soundness result rests on four assumptions: the artifact records every input; hard policy clauses are monotone thresholds; the scorer is monotone on the declared features; and the decision rule is monotone in the score. Box certificates do not need the third." });
  label(s, X0, 1.58, 5, "DESIGN ALTERNATIVES", P.NAVY);
  table(s, [
    [th("Alternative"), th("What it does"), th("Verdict")],
    [td("Post-hoc explanation", { bold: true }), td("Explains; cannot re-decide"), td("Rejected", { color: P.RED, bold: true })],
    [td("Re-run the model on appeal", { bold: true }), td("Needs the model, the pipeline and time; not auditable"), td("Rejected", { color: P.RED, bold: true })],
    [td("By-construction artifact", { bold: true, fill: { color: P.GREEN_L } }), td("Re-decides from a signed record, without the model", { fill: { color: P.GREEN_L } }), td("Chosen", { color: P.GREEN_D, bold: true, fill: { color: P.GREEN_L } })],
  ], { x: X0, y: 1.92, w: 6.2, colW: [2.1, 2.95, 1.15], rowH: [0.42, 0.62, 0.8, 0.8], fontSize: 14 });
  card(s, X0, 5.0, 6.2, 1.55, {});
  label(s, X0 + 0.3, 5.08, 5.5, "DRAWBACK OF THE CHOSEN DESIGN");
  body(s, "Escalation is non-zero by design, and it needs a monotone-constrained or tree model.", { x: X0 + 0.3, y: 5.42, w: 5.7, h: 1.05, fontSize: 16 });
  label(s, 7.2, 1.58, 5.4, "ASSUMPTIONS A1–A4, AS IN THE REPORT", P.NAVY);
  const a = (k) => td(k, { bold: true, color: P.AMBER_D, align: "center" });
  table(s, [
    [a("A1"), td("Derivation completeness: the artifact records every input the decision depended on")],
    [a("A2"), td("Hard policy clauses are monotone threshold predicates over derived metrics")],
    [a("A3"), td("The scorer is monotone on the declared features (box certificates do not need this)")],
    [a("A4"), td("The decision rule is monotone in the score")],
  ], { x: 7.2, y: 1.92, w: 5.43, colW: [0.65, 4.78], rowH: 0.66, fontSize: 14 });
  card(s, 7.2, 5.0, 5.43, 1.55, { accent: P.NAVY });
  label(s, 7.5, 5.08, 4.5, "DEPENDENCIES", P.NAVY);
  body(s, "A pinned model file, a declarative policy bundle and an Ed25519 signing key. No production data was available or used.", { x: 7.5, y: 5.42, w: 4.95, h: 1.05, fontSize: 15 });
}

/* ================================================================================================
 * 9. ARCHITECTURE
 * ============================================================================================== */
{
  const s = light({ id: "architecture", title: "Architecture: Phase 1 + Phase 2", sub: "The model is consulted only at decision time. At contest time the runtime works from the signed artifact alone.",
    section: "The idea and the design", pes: "Architecture · Overall design", seconds: 60,
    notes: "The top band is decision time: the application goes through the bank's own stack. In the same request the RegContest assembler builds the artifact, and it has two refusal gates: it will not emit an artifact with an incomplete derivation tree or incomplete obligation coverage.\n" +
      "The bottom band is contest time. The runtime checks the signature, the drift guard, the region, the policy clauses and the certificate bounds, and then approves, rejects, sends to manual review, or escalates to an officer who runs the full pipeline. That path does call the model, and a new signed artifact is issued.\n" +
      ">> The model is consulted only at decision time. At contest time it is never called. Amber marks what Phase 2 added." });
  // actors
  rbox(s, 0.7, 2.2, 1.15, 2.85, "Customer", { fill: P.NAVY, line: P.NAVY, color: P.WHITE, fs: 13, bold: true });
  rbox(s, 0.7, 5.5, 1.15, 0.52, "Bank officer", { fill: P.AMBER, line: P.AMBER, color: P.NAVY_DEEP, fs: 12, bold: true });
  rbox(s, 0.7, 6.2, 1.15, 0.52, "Auditor", { fill: P.SLATE, line: P.SLATE, color: P.WHITE, fs: 12, bold: true });
  // decision-time band
  s.addShape(SH.RECTANGLE, { x: 2.05, y: 1.55, w: 10.58, h: 1.9, fill: { color: P.BLUE_L }, line: { color: P.LINE, width: 0.75 } });
  lab(s, "DECISION TIME · the model is consulted", { x: 2.2, y: 1.6, w: 6, h: 0.28, fontSize: 12, bold: true, color: P.NAVY, valign: "middle" });
  lab(s, "amber = added in Phase 2", { x: 9.0, y: 1.6, w: 3.5, h: 0.28, fontSize: 12, bold: true, color: P.AMBER_D, align: "right", valign: "middle" });
  rbox(s, 2.2, 2.25, 1.15, 0.78, "Application", { bold: true });
  const br = (t, o) => ({ text: t, options: Object.assign({ breakLine: true }, o || {}) });
  rbox(s, 3.65, 1.95, 2.3, 1.38, [br("BANK STACK", { bold: true, color: P.NAVY }), br("Intake"), br("Policy engine"), br("Credit model"), { text: "Decision rule" }], { line: P.NAVY, lw: 1.25 });
  rbox(s, 6.25, 1.95, 3.0, 1.38, [br("REGCONTEST ASSEMBLER", { bold: true, color: P.GREEN_D }), br("Counterfactuals · Derivation tree"), br("Obligation mapping · Signature"),
    br("Certificates · Merkle root", { bold: true, color: P.AMBER_D }), { text: "Two refusal gates", options: { italic: true, color: P.RED } }], { line: P.GREEN_D, lw: 1.5 });
  rbox(s, 9.55, 2.25, 1.3, 0.78, "Signed artifact", { fill: P.NAVY, color: P.WHITE, bold: true });
  rbox(s, 11.15, 2.25, 1.35, 0.78, "Artifact store", { fill: P.WHITE, bold: true });
  arrow(s, 1.85, 2.64, 2.2, 2.64); arrow(s, 3.35, 2.64, 3.65, 2.64); arrow(s, 5.95, 2.64, 6.25, 2.64); arrow(s, 9.25, 2.64, 9.55, 2.64); arrow(s, 10.85, 2.64, 11.15, 2.64);
  // contest-time band
  s.addShape(SH.RECTANGLE, { x: 2.05, y: 3.62, w: 10.58, h: 1.7, fill: { color: "EAF6F0" }, line: { color: P.LINE, width: 0.75 } });
  lab(s, "CONTEST TIME · no model", { x: 2.2, y: 3.66, w: 3.1, h: 0.28, fontSize: 12, bold: true, color: P.GREEN_D, valign: "middle" });
  rbox(s, 2.2, 4.2, 1.15, 0.78, "Contest + evidence", { bold: true });
  rbox(s, 3.65, 4.0, 3.6, 1.2, [br("RE-DECISION RUNTIME", { bold: true, color: P.GREEN_D }), br("Signature · Region test · Policy re-check"),
    br("Drift guard · Certificate bounds", { bold: true, color: P.AMBER_D }), { text: "never imports the model", options: { italic: true, color: P.MUTED } }], { line: P.GREEN_D, lw: 1.5 });
  rbox(s, 7.55, 4.0, 2.2, 0.52, "Approve · Reject · Manual review", { fill: P.GREEN_D, line: P.GREEN_D, color: P.WHITE, bold: true });
  rbox(s, 7.55, 4.68, 2.2, 0.52, "ESCALATE", { fill: P.AMBER, line: P.AMBER, color: P.NAVY_DEEP, bold: true });
  lab(s, "answered from the artifact alone", { x: 9.9, y: 4.0, w: 1.75, h: 0.52, fontSize: 12, italic: true, color: P.GREEN_D, valign: "middle" });
  arrow(s, 1.85, 4.59, 2.2, 4.59); arrow(s, 3.35, 4.59, 3.65, 4.59); arrow(s, 7.25, 4.26, 7.55, 4.26); arrow(s, 7.25, 4.94, 7.55, 4.94);
  // artifact feeds the runtime (elbow)
  arrow(s, 10.2, 3.03, 10.2, 3.535, { head: false, color: P.NAVY }); arrow(s, 10.2, 3.535, 5.45, 3.535, { head: false }); arrow(s, 5.45, 3.535, 5.45, 4.0);
  lab(s, "the artifact only", { x: 5.6, y: 3.66, w: 1.8, h: 0.28, fontSize: 12, italic: true, color: P.NAVY, valign: "middle" });
  // officer row
  rbox(s, 2.2, 5.5, 4.9, 0.52, "Full re-assessment: the model IS called; a new signed artifact is issued", { line: P.AMBER_D, lw: 1.25 });
  rbox(s, 7.55, 5.5, 2.2, 0.52, "Officer queue, reason attached", { fill: P.AMBER_L, line: P.AMBER_D });
  arrow(s, 8.65, 5.2, 8.65, 5.5); arrow(s, 7.55, 5.76, 7.1, 5.76); arrow(s, 1.85, 5.76, 2.2, 5.76);
  // auditor row
  rbox(s, 2.2, 6.2, 9.1, 0.52, [{ text: "Verifies from the artifact alone: signature · derivation completeness · obligation coverage · " },
    { text: "Merkle root · one-field disclosure · zero-knowledge proof", options: { bold: true, color: P.AMBER_D } }], { line: P.SLATE, lw: 1.25 });
  arrow(s, 1.85, 6.46, 2.2, 6.46);
  arrow(s, 11.82, 3.03, 11.82, 6.46, { head: false, color: P.SLATE }); arrow(s, 11.82, 6.46, 11.3, 6.46, { color: P.SLATE });
}

/* ================================================================================================
 * 10. WHY MODEL-FREE RE-DECISION IS SOUND
 * ============================================================================================== */
{
  const s = light({ id: "soundness", title: "Why model-free re-decision is sound", sub: "The runtime answers only when signed bounds on the new score fall on one side of a cutoff.",
    section: "How it is proved", pes: "Proposed methodology", seconds: 55,
    notes: "The picture is the score axis with the two cutoffs, 0.40 for review and 0.50 for approval. From the artifact the runtime computes bounds on the new score. If the lower bound is at or above the approval cutoff, it approves. If the upper bound is below the review cutoff, it rejects. If the bounds straddle a cutoff, it escalates.\n" +
      "The bounds come from monotone dominance: a position at least as good as a point the model already scored cannot score lower.\n" +
      ">> Theorem 1: inside the re-decidable region the runtime equals the full pipeline. Theorem 2: outside it, the runtime always escalates. Correctly, or not at all." });
  const ax = 1.0, L = 5.0, px = (v) => ax + v * L;
  [[0, 0.4, P.RED_L, "REJECT", P.RED], [0.4, 0.5, P.AMBER_L, "REVIEW", P.AMBER_D], [0.5, 1, P.GREEN_L, "APPROVE", P.GREEN_D]].forEach((z) => {
    s.addShape(SH.RECTANGLE, { x: px(z[0]), y: 2.0, w: (z[1] - z[0]) * L, h: 2.75, fill: { color: z[2] }, line: { color: z[2], width: 0.5 } });
    const cx = (px(z[0]) + px(z[1])) / 2;
    lab(s, z[3], { x: cx - 0.9, y: 1.68, w: 1.8, h: 0.28, fontSize: 12, bold: true, color: z[4], align: "center", valign: "middle" });
  });
  arrow(s, px(0.4), 2.0, px(0.4), 4.75, { head: false, dash: "dash", color: P.MUTED, width: 1 });
  arrow(s, px(0.5), 2.0, px(0.5), 4.75, { head: false, dash: "dash", color: P.MUTED, width: 1 });
  arrow(s, ax, 4.75, ax + L + 0.15, 4.75, { color: P.TEXT });
  [[0, "0"], [0.4, "0.40"], [0.5, "0.50"], [1, "1"]].forEach((t) => lab(s, t[1], { x: px(t[0]) - 0.3, y: 4.8, w: 0.6, h: 0.26, fontSize: 12, bold: true, align: "center" }));
  lab(s, "model score · review cutoff 0.40 · approve cutoff 0.50", { x: ax, y: 5.08, w: 5.2, h: 0.26, fontSize: 12, italic: true, color: P.MUTED });
  const bars = [[0.53, 1.0, 2.4, P.GREEN, "Lower bound at or above the approve cutoff: APPROVE"], [0.14, 0.34, 3.2, P.RED, "Upper bound below the review cutoff: REJECT"],
    [0.14, 0.455, 4.0, P.AMBER, "Bounds straddle a cutoff: ESCALATE to a human"]];
  bars.forEach((b) => {
    s.addShape(SH.RECTANGLE, { x: px(b[0]), y: b[2], w: (b[1] - b[0]) * L, h: 0.3, fill: { color: b[3] }, line: { color: P.TEXT, width: 0.75 } });
    lab(s, b[4], { x: 6.3, y: b[2] - 0.12, w: 2.15, h: 0.6, fontSize: 12, bold: true, color: P.TEXT, valign: "middle" });
  });
  body(s, [{ text: "Monotone dominance: ", options: { bold: true, color: P.NAVY } }, { text: "a position at least as good as a point the model already scored cannot score lower. That is a proof, not a prediction." }],
    { x: X0, y: 5.6, w: 7.75, h: 1.0, fontSize: 16 });
  card(s, 8.75, 1.6, 3.88, 1.6, {});
  label(s, 9.0, 1.68, 3.5, "THEOREM 1 · SOUNDNESS", P.NAVY);
  body(s, "Inside the re-decidable region, the runtime's answer equals the full pipeline's.", { x: 9.0, y: 2.0, w: 3.5, h: 1.15, fontSize: 15 });
  card(s, 8.75, 3.35, 3.88, 1.6, {});
  label(s, 9.0, 3.43, 3.5, "THEOREM 2 · ESCALATION", P.NAVY);
  body(s, "Outside it, the runtime always escalates. It never guesses.", { x: 9.0, y: 3.75, w: 3.5, h: 1.15, fontSize: 15 });
  s.addShape(SH.RECTANGLE, { x: 8.75, y: 5.1, w: 3.88, h: 1.5, fill: { color: P.NAVY } });
  body(s, "Correctly, or not at all.", { x: 8.75, y: 5.1, w: 3.88, h: 1.5, fontFace: F.H, fontSize: 22, italic: true, bold: true, color: P.WHITE, align: "center", valign: "middle" });
}

/* ================================================================================================
 * 11. PHASE 2 -- ENLARGING THE PROVABLE REGION
 * ============================================================================================== */
{
  const e4 = { w: N("slice.e4.witness.escalation_pct"), c: N("slice.e4.cert.escalation_pct"), n: N("slice.e4.n") };
  const ds = ["german", "heloc", "taiwan"];
  const dom = ds.map((d) => fx(N("battery." + d + ".mixed.dominance_pct"), 1)).join(" / ");
  const bb = ds.map((d) => fx(N("battery." + d + ".mixed.bandbox_pct"), 1)).join(" / ");
  const s = light({ id: "region", title: "Phase 2: enlarging the provable region", sub: "Phase 1 could only prove ‘dominates a counterfactual witness’, so most contests escalated. Two certificates change that.",
    section: "How it is proved", pes: "Proposed methodology · Phase 2", seconds: 55,
    notes: "In Phase 1 the runtime could only prove that a contest dominates a counterfactual witness, so most contests escalated. Phase 2 adds two certificates. Score certificates are a signed lattice of points that the model scored at decision time; they give a lower and an upper bound, so adverse moves and the manual-review band become decidable. In the report's harness they carry decision bands, with no scores and no cutoffs. Box certificates give certified interval bounds over a box of feature values, exact per tree, and the changed feature need not be monotone.\n" +
      ">> On the vertical slice, escalation fell from " + pct2(e4.w) + " to " + pct2(e4.c) + " over " + int(e4.n) + " contestations; that is a random battery. On the three public datasets, mixed-feature escalation with dominance certificates alone was " + dom + " percent; adding box certificates brings it to " + bb + " percent." });
  card(s, X0, 1.6, 3.75, 3.85, {});
  label(s, X0 + 0.3, 1.68, 3.3, "SCORE CERTIFICATES");
  bullets(s, ["A signed lattice of points the model scored at decision time", "A lower and an upper bound on the new score", "Adverse moves and the manual-review band become decidable",
    "In the report's harness they carry decision bands: no scores, no cutoffs"],
    { x: X0 + 0.3, y: 2.03, w: 3.3, h: 3.35, fontSize: 15, gap: 7 });
  card(s, 8.88, 1.6, 3.75, 3.85, { accent: P.GREEN });
  label(s, 9.18, 1.68, 3.3, "BOX CERTIFICATES", P.GREEN_D);
  bullets(s, ["Exact per-tree interval bounds over a box of feature values", "The changed feature need not be monotone", "Soundness machine-checked in Lean 4 (idealised integer theorem)"],
    { x: 9.18, y: 2.03, w: 3.3, h: 3.35, fontSize: 15 });
  // 2-D sketch
  s.addShape(SH.RECTANGLE, { x: 4.65, y: 1.6, w: 4.03, h: 3.85, fill: { color: P.WHITE }, line: { color: P.LINE, width: 0.75 } });
  arrow(s, 5.0, 5.05, 5.0, 1.95, { color: P.TEXT, width: 1.25 }); arrow(s, 5.0, 5.05, 8.5, 5.05, { color: P.TEXT, width: 1.25 });
  lab(s, "feature 2, better", { x: 5.1, y: 1.66, w: 2, h: 0.26, fontSize: 12, italic: true, color: P.MUTED });
  lab(s, "feature 1, better", { x: 6.4, y: 5.1, w: 2.1, h: 0.28, fontSize: 12, italic: true, color: P.MUTED, align: "right" });
  s.addShape(SH.RECTANGLE, { x: 6.55, y: 2.05, w: 1.9, h: 1.85, fill: { color: P.GREEN, transparency: 75 }, line: { color: P.GREEN_D, width: 0.75 } });
  s.addShape(SH.RECTANGLE, { x: 7.45, y: 2.05, w: 1.0, h: 0.95, fill: { color: P.GREEN, transparency: 60 }, line: { color: P.GREEN_D, width: 0.75 } });
  lab(s, "provably approve", { x: 6.6, y: 3.2, w: 1.8, h: 0.28, fontSize: 12, bold: true, color: P.GREEN_D, align: "center" });
  s.addShape(SH.OVAL, { x: 6.47, y: 3.82, w: 0.16, h: 0.16, fill: { color: P.GREEN_D } });
  s.addShape(SH.OVAL, { x: 7.37, y: 2.92, w: 0.16, h: 0.16, fill: { color: P.GREEN_D } });
  lab(s, "certificate points", { x: 6.3, y: 4.02, w: 2.2, h: 0.26, fontSize: 12, color: P.GREEN_D });
  s.addShape(SH.RECTANGLE, { x: 5.2, y: 2.35, w: 1.15, h: 1.05, fill: { color: P.AMBER, transparency: 75 }, line: { color: P.AMBER_D, width: 1.5, dashType: "dash" } });
  lab(s, "box: certified bounds", { x: 5.2, y: 3.43, w: 1.25, h: 0.44, fontSize: 12, bold: true, color: P.AMBER_D });
  s.addShape(SH.OVAL, { x: 5.42, y: 4.42, w: 0.16, h: 0.16, fill: { color: P.RED } });
  lab(s, "decided point", { x: 5.1, y: 4.62, w: 1.4, h: 0.26, fontSize: 12, color: P.RED });
  // before / after band
  s.addShape(SH.LINE, { x: X0, y: 5.6, w: CW, h: 0, line: { color: P.LINE, width: 0.75 } });
  lab(s, pct2(e4.w) + " → " + pct2(e4.c), { x: X0, y: 5.66, w: 5.8, h: 0.46, fontFace: F.H, fontSize: 26, bold: true, color: P.NAVY, valign: "middle" });
  body(s, "escalation over " + int(e4.n) + " contestations", { x: X0, y: 6.14, w: 5.8, h: 0.26, fontSize: 13 });
  evTag(s, X0, 6.64, "slice");
  lab(s, dom + "%  →  " + bb + "%", { x: 6.75, y: 5.66, w: 5.88, h: 0.46, fontFace: F.H, fontSize: 20, bold: true, color: P.NAVY, valign: "middle" });
  body(s, "mixed-feature escalation: dominance certificates only → with box certificates · German / HELOC / Taiwan", { x: 6.75, y: 6.14, w: 5.88, h: 0.46, fontSize: 13 });
  evTag(s, 6.75, 6.64, "battery");
}

/* ================================================================================================
 * 12. PHASE 2 -- TRUST AND GENERALITY
 * ============================================================================================== */
{
  const zkP = N("slice.zk.prove_s"), zkV = N("slice.zk.verify_s"), zkK = N("slice.zk.proof_kib");
  const drift = ["german", "heloc", "taiwan", "synthetic"].map((d) => N("battery." + d + ".drift.guard_escalation_pct"));
  const driftAll = Math.min.apply(null, drift);
  const s = light({ id: "trust", title: "Phase 2: trust and generality", sub: "Four additions around the core mechanism, each with one measured fact.",
    section: "The idea and the design", pes: "Design details", seconds: 45,
    notes: "The drift guard: when the policy or the model changes, old artifacts are marked stale and never replayed. In the ablation, with the guard switched off, " + N("battery.drift.noguard_unsound_total") + " of " + int(N("battery.drift.noguard_auto_total")) + " automatic replays were unsound; with it on, " + pct0(driftAll) + " of stale replays were escalated.\n" +
      "Verifiable disclosure: one field can be disclosed with a Merkle proof, and the reference implementation has a zero-knowledge dominance proof; the report's harness does not. Its cost is real: in the recorded run " + rng(zkP) + " seconds to prove and " + rng(zkV) + " to verify, against " + ms2(N("slice.e2.redecision_p50_ms")) + " for the plain re-decision.\n" +
      ">> The multi-agent trace is provenance, not autonomy: the outcome is identical to the single pipeline. And a credit-card limit product runs through the same code by manifest: " + int(N("card.artifacts")) + " artifacts from " + int(N("card.applications")) + " synthetic applications, all fully covered; " + N("card.refused") + " applications got no artifact." });
  const w = (CW - 0.15) / 2, h = 2.48;
  const tiles = [
    ["Drift guard", "Stale artifacts are refused: valid, degraded or stale.", pct0(driftAll), "of stale replays escalated, guard on", "battery", "Four-dataset battery · drift ablation · " + N("battery.seeds") + " seeds"],
    ["Verifiable disclosure", "Merkle proof of one field; zero-knowledge dominance proof.", rng(zkP) + " s", "to build the zero-knowledge proof, about " + zkK + " KiB", "slice", "Vertical slice only · not in the report's harness"],
    ["Multi-agent provenance", "A typed trace of which agent did what.", "Identical", "outcome to the single pipeline (tested)", "slice", "Vertical slice · test suite"],
    ["Second use case", "Credit-card limit, same code, by manifest.", int(N("card.fully_covered")) + " / " + int(N("card.artifacts")), "emitted artifacts fully covered; " + N("card.refused") + " of " + int(N("card.applications")) + " applications got no artifact", "battery", "Four-dataset harness · synthetic applications · simulation"],
  ];
  tiles.forEach((t, i) => {
    const x = X0 + (i % 2) * (w + 0.15), y = 1.6 + Math.floor(i / 2) * (h + 0.15);
    card(s, x, y, w, h, { accent: t[4] === "slice" ? P.GREEN : P.NAVY });
    lab(s, t[0], { x: x + 0.3, y: y + 0.1, w: w - 0.5, h: 0.42, fontFace: F.H, fontSize: 19, bold: true, color: P.NAVY, valign: "middle" });
    body(s, t[1], { x: x + 0.3, y: y + 0.58, w: w - 0.5, h: 0.32, fontSize: 15 });
    lab(s, t[2], { x: x + 0.3, y: y + 1.05, w: 2.4, h: 0.6, fontFace: F.H, fontSize: 26, bold: true, color: t[4] === "slice" ? P.GREEN_D : P.NAVY, valign: "middle" });
    body(s, t[3], { x: x + 2.75, y: y + 0.96, w: w - 2.95, h: 0.78, fontSize: 14, valign: "middle" });
    evTag(s, x + 0.3, y + h - 0.42, t[4], t[5]);
  });
}

/* ================================================================================================
 * 13. DATA AND MODEL
 * ============================================================================================== */
{
  const auc = { lr: N("model.real.lr.auc"), free: N("model.real.xgb_free.auc"), mono: N("model.real.xgb_mono.auc") };
  const tr = { n: N("slice.train.n"), train: N("slice.train.n_train"), test: N("slice.train.n_test") };
  const ev = { apps: N("slice.decisions.applications"), art: N("slice.e5.artifacts"), refused: N("slice.decisions.refused") };
  const s = light({ id: "data", title: "Data and model", sub: "One synthetic slice, one public Kaggle set for fidelity, three public datasets for the battery; a monotone-constrained model throughout.",
    section: "Evidence", pes: "Data and model", seconds: 45,
    notes: "The data. The slice model is trained on " + int(tr.n) + " disclosed synthetic Indian retail applications, " + int(tr.train) + " to train and " + int(tr.test) + " held out. The slice evaluation then draws " + ev.apps + " fresh applications: " + ev.art + " get an artifact and " + ev.refused + " are refused: the outcome was a rejection and no verified way back was found, so no automatic decision is released. " +
      "The public Kaggle loan-approval set, " + int(N("data.real.n")) + " rows mapped to the slice's five features with two of the five synthesised, is used for fidelity and for the model comparison. The Phase-2 battery uses UCI German Credit, FICO HELOC and UCI Taiwan Default. For HELOC, every figure describes the " + int(N("heloc.kept")) + " retained rows; " + int(N("heloc.dropped")) + " rows with special codes were excluded.\n" +
      ">> Monotonicity costs accuracy and buys provability. On the public Kaggle set, unconstrained XGBoost reaches an AUC of " + fx(auc.free, 3) + " and the monotone model " + fx(auc.mono, 3) + ": about " + N("model.real.auc_cost_points") + " AUC points. The gap between the models is the result, not the level.\n" +
      "On the three public datasets the monotone model's AUC is between " + fx(N("battery.real.auc_min"), 3) + " and " + fx(N("battery.real.auc_max"), 3) + "." });
  label(s, X0, 1.58, 5, "DATASETS", P.NAVY);
  const sl = { color: P.GREEN_D, bold: true }, ba = { color: P.NAVY, bold: true };
  table(s, [
    [th("Dataset"), th("Rows", { align: "right" }), th("Role")],
    [td("Synthetic Indian retail applications"), td(int(tr.n), { align: "right" }), td("Slice: model training (" + int(tr.train) + " train / " + int(tr.test) + " test)", sl)],
    [td("Kaggle loan approval (public, mapped)"), td(int(N("data.real.n")), { align: "right" }), td("Slice: fidelity, model comparison", sl)],
    [td("UCI German Credit"), td(int(N("german.rows")), { align: "right" }), td("Battery", ba)],
    [td("FICO HELOC (retained rows)"), td(int(N("heloc.kept")) + " of " + int(N("heloc.total_rows")), { align: "right" }), td("Battery", ba)],
    [td("UCI Taiwan Default"), td(int(N("taiwan.rows")), { align: "right" }), td("Battery", ba)],
  ], { x: X0, y: 1.92, w: 6.75, colW: [3.0, 1.4, 2.35], rowH: [0.42, 0.6, 0.6, 0.42, 0.42, 0.42], fontSize: 13 });
  body(s, "Slice evaluation: " + ev.apps + " fresh synthetic applications; " + ev.art + " artifacts, " + ev.refused + " refused.",
    { x: X0, y: 4.93, w: 6.75, h: 0.3, fontSize: 14, color: P.TEXT, valign: "middle" });
  body(s, "AUC on the three public datasets, monotone XGBoost: " + fx(N("battery.real.auc_min"), 3) + " – " + fx(N("battery.real.auc_max"), 3),
    { x: X0, y: 5.42, w: 6.75, h: 0.3, fontSize: 15, bold: true, color: P.NAVY });
  evTag(s, X0, 5.82, "battery");
  lab(s, "AUC ON THE PUBLIC KAGGLE SET · " + int(N("data.real.n_test")) + " TEST ROWS", { x: 7.75, y: 1.58, w: 4.88, h: 0.28, fontSize: 12, bold: true, color: P.NAVY, charSpacing: 0.8, valign: "middle" });
  s.addChart(pres.charts.BAR, [{ name: "AUC", labels: ["Logistic regression", "XGBoost, unconstrained", "XGBoost, monotone (chosen)"], values: [auc.lr, auc.free, auc.mono] }],
    Object.assign({}, CH, { x: 7.65, y: 1.9, w: 4.98, h: 3.0, barDir: "col", chartColors: ["9AA5B8", "9AA5B8", P.NAVY], showValue: true, dataLabelFormatCode: "0.000",
      dataLabelPosition: "outEnd", dataLabelFontBold: true, valAxisMinVal: 0.5, valAxisMaxVal: 1.0, valAxisMajorUnit: 0.1, valAxisLabelFormatCode: "0.0", showLegend: false, barGapWidthPct: 60,
      showValAxisTitle: true, valAxisTitle: "AUC (axis starts at 0.5, chance)", valAxisTitleFontSize: 12, valAxisTitleColor: P.MUTED }));
  body(s, "Monotonicity costs accuracy and buys provability.", { x: 7.75, y: 4.98, w: 4.88, h: 0.75, fontFace: F.H, fontSize: 17, italic: true, color: P.NAVY });
  body(s, N("model.real.auc_cost_points") + " AUC points on this data.", { x: 7.75, y: 5.8, w: 4.88, h: 0.3, fontSize: 14 });
  evTag(s, 7.75, 6.2, "slice", "Vertical-slice track · public Kaggle set · 2 of 5 features synthesised", { w: 4.88, h: 0.44 });
}

/* ================================================================================================
 * 14. TECHNOLOGIES USED
 * ============================================================================================== */
{
  const s = light({ id: "technologies", title: "Technologies used", sub: "What this project runs today, and what is only a production design target.",
    section: "The idea and the design", pes: "Technologies used", seconds: 25,
    notes: "The technology, briefly. Everything on the left runs today: Python with pydantic for the typed artifact, FastAPI for the service, XGBoost with monotone constraints, Ed25519 signatures, a SHA-256 Merkle tree, Pedersen commitments with sigma-protocol range proofs written in pure Python, pytest with " + N("repo.tests_passed") + " passing tests, and Lean 4 for the box-soundness proof.\n" +
      ">> The right-hand column is a production design target and is not in the slice: OPA and Rego, DiCE, an MLflow registry and a write-once artifact store. The slice uses its own counterfactual search, a declarative policy bundle and a pinned model file." });
  label(s, X0, 1.58, 6, "RUNS TODAY", P.GREEN_D);
  const run = [["Python 3.10", "one readable codebase"], ["pydantic", "typed artifact schema"], ["FastAPI / uvicorn", "small HTTP service"], ["XGBoost, monotone constraints", "provable score ordering"],
    ["Ed25519 (cryptography)", "fast signed envelope"], ["SHA-256 Merkle tree", "disclose one field"], ["Pedersen commitments, sigma-protocol range proofs", "hide contested values"],
    ["pytest", N("repo.tests_passed") + " tests pass"], ["Lean 4", "box-soundness proof, four-dataset track"], ["React / Vite portal", "three-role web portal"], ["Plain-JS story demo", "today's live demonstration"]];
  const w = 1.9, g = 0.12, h = 1.42;
  run.forEach((t, i) => {
    const x = X0 + (i % 4) * (w + g), y = 1.92 + Math.floor(i / 4) * (h + g);
    s.addShape(SH.RECTANGLE, { x, y, w, h, fill: { color: P.CARD }, line: { color: P.LINE, width: 0.75 } });
    s.addShape(SH.RECTANGLE, { x, y, w, h: 0.07, fill: { color: P.GREEN } });
    lab(s, t[0], { x: x + 0.12, y: y + 0.16, w: w - 0.24, h: 0.7, fontSize: 13, bold: true, color: P.NAVY });
    lab(s, t[1], { x: x + 0.12, y: y + 0.9, w: w - 0.24, h: 0.45, fontSize: 12, color: P.MUTED });
  });
  label(s, 9.0, 1.58, 3.65, "DESIGN TARGET · NOT IN THE SLICE");
  [["OPA / Rego policy engine", "the slice uses a declarative policy bundle"], ["DiCE", "the slice has its own counterfactual search"], ["MLflow model registry", "the slice pins one model file"],
    ["WORM artifact store", "the slice keeps artifacts in process"]].forEach((t, i) => {
    const y = 1.92 + i * 1.155;
    rbox(s, 9.0, y, 3.63, 1.03, [{ text: t[0], options: { bold: true, fontSize: 13, color: P.AMBER_D, breakLine: true } }, { text: t[1], options: { fontSize: 12, color: P.MUTED } }],
      { fill: "FFF9EE", line: P.AMBER_D, dash: "dash", fs: 12 });
  });
}

/* ================================================================================================
 * 15. DEMONSTRATION
 * ============================================================================================== */
{
  const shot = SHOTS[6];
  const s = light({ id: "demo", title: "Demonstration: twelve steps, three acts", sub: "One applicant, one rejection, two contests, one policy change, one audit — live on the reference implementation.",
    section: "Live demonstration", pes: "100% code · Demo", seconds: 30,
    notes: "Now the live demonstration. It is one story in twelve steps and three acts. Act one, the decision: Priya applies to a fictional bank and is rejected, with the means to contest. Act two, the contest: she closes a loan and contests; the runtime re-decides from the artifact alone, and a second claim that cannot be proven is escalated to an officer. Act three, trust: the bank changes policy, and an auditor verifies and tampers with the record.\n" +
      ">> Please watch one counter: model calls at contest. It stays at zero.\n" +
      "The demo runs on the unmodified reference implementation. The bank is fictional and the applicants are synthetic." });
  const W = shot ? 8.05 : CW, aw = 1.4, g = 0.08, sw = (W - aw - 4 * g) / 4;
  const acts = ["Decision", "Contest", "Trust"];
  acts.forEach((a, r) => {
    const y = 1.65 + r * 1.07;
    lab(s, [{ text: "ACT " + (r + 1), options: { bold: true, color: P.AMBER_D, fontSize: 12, breakLine: true } }, { text: a, options: { bold: true, color: P.NAVY, fontSize: 15 } }],
      { x: X0, y, w: aw, h: 0.95, fontSize: 12, valign: "middle" });
    STORY.steps.filter((st) => st.act === r + 1).forEach((st, i) => {
      const ac = ACTOR[st.actor] || ACTOR.all;
      lab(s, [{ text: st.n + "  ", options: { bold: true, fontSize: 14 } }, { text: st.short, options: { bold: true, fontSize: 12 } }],
        { shape: SH.PENTAGON, x: X0 + aw + g + i * (sw + g), y, w: sw, h: 0.95, fill: { color: ac.fill }, color: ac.color, fontSize: 12, align: "left", valign: "middle", margin: [2, 22, 2, 8] });
    });
  });
  let lx = X0 + aw + g;
  ["customer", "regcontest", "officer", "auditor"].forEach((k) => {
    s.addShape(SH.RECTANGLE, { x: lx, y: 4.94, w: 0.2, h: 0.2, fill: { color: ACTOR[k].fill } });
    lab(s, ACTOR[k].name, { x: lx + 0.28, y: 4.9, w: 1.7, h: 0.28, fontSize: 12, color: P.TEXT, valign: "middle" });
    lx += k === "regcontest" ? 2.05 : 1.35;
  });
  card(s, X0, 5.35, W, 0.82, {});
  label(s, X0 + 0.3, 5.4, 3, "WHAT TO WATCH");
  body(s, "The counter ‘model calls at contest’ stays at 0.", { x: X0 + 0.3, y: 5.68, w: W - 0.5, h: 0.42, fontSize: 17, bold: true, color: P.NAVY, valign: "middle" });
  lab(s, DEMO_URL, { x: X0, y: 6.32, w: 2.9, h: 0.4, fontFace: F.C, fontSize: 15, bold: true, color: P.NAVY, valign: "middle" });
  body(s, "Runs on the unmodified reference implementation. Fictional bank, synthetic applicants.", { x: 3.6, y: 6.32, w: CW - 2.9, h: 0.4, fontSize: 14, color: P.TEXT, valign: "middle" });
  if (shot) {
    const d = fitImage(s, shot, 8.95, 1.65, 3.68, 3.2);
    lab(s, "Step 6, re-decided from the artifact alone (screenshot of the demo)", { x: 8.95, y: 1.72 + d.h, w: 3.68, h: 0.5, fontSize: 12, italic: true, color: P.MUTED });
  }
}

/* ================================================================================================
 * 16. EXPERIMENTAL RESULTS -- SOUNDNESS AND REGION
 * ============================================================================================== */
{
  const ds = ["german", "heloc", "taiwan"];
  const dom = ds.map((d) => Number(fx(N("battery." + d + ".mixed.dominance_pct"), 1)));
  const bb = ds.map((d) => Number(fx(N("battery." + d + ".mixed.bandbox_pct"), 1)));
  const wA = N("slice.e4.witness.auto"), wE = N("slice.e4.witness.escalated"), cA = N("slice.e4.cert.auto"), cE = N("slice.e4.cert.escalated");
  const s = light({ id: "results", title: "Results: soundness and region", sub: "Escalation fell sharply on both evidence bases, and no unsound automatic decision was observed.",
    section: "Evidence", pes: "Experimental results", seconds: 60,
    notes: "The results. On the left, the vertical slice, a random battery: of " + int(N("slice.e4.n")) + " contestations, Phase 1 auto-decided " + wA + " and escalated " + wE + ", which is " + pct2(N("slice.e4.witness.escalation_pct")) + ". With certificates, " + cA + " are auto-decided and " + cE + " escalated: " + pct2(N("slice.e4.cert.escalation_pct")) + ".\n" +
      "On the right, the four-dataset battery, mixed-feature contestations: German " + pct1(dom[0]) + " to " + pct1(bb[0]) + ", HELOC " + pct1(dom[1]) + " to " + pct1(bb[1]) + ", Taiwan " + pct1(dom[2]) + " to " + pct1(bb[2]) + ".\n" +
      ">> No unsound automatic decision was observed in " + int(N("battery.evaluations")) + " tested evaluations. That is an observation; for untested inputs the guarantee rests on the theorem under its assumptions.\n" +
      "Of those evaluations, " + int(N("battery.sweep_evaluations")) + " are the certificate-budget sweep, and about " + int(N("battery.automatic_answers")) + " were automatic answers; the rest were escalations, which cannot be unsound. " +
      "Inside the region the runtime agreed with the full pipeline " + N("slice.e3.agree") + " times out of " + N("slice.e3.contestations") + ". " +
      "On the slice, " + N("slice.decisions.refused") + " of " + N("slice.decisions.applications") + " applications were refused; the " + N("slice.e5.fully_covered") + " of " + N("slice.e5.artifacts") + " is coverage over the artifacts that were emitted." });
  evTag(s, X0, 1.57, "slice");
  body(s, "Escalation " + pct2(N("slice.e4.witness.escalation_pct")) + " → " + pct2(N("slice.e4.cert.escalation_pct")) + " of " + int(N("slice.e4.n")) + " contestations",
    { x: X0, y: 1.9, w: 5.85, h: 0.3, fontSize: 15, bold: true, color: P.NAVY, valign: "middle" });
  s.addChart(pres.charts.BAR, [{ name: "Auto-decided", labels: ["Phase 1: witness dominance", "Phase 2: certificates"], values: [wA, cA] },
    { name: "Escalated", labels: ["Phase 1: witness dominance", "Phase 2: certificates"], values: [wE, cE] }],
    Object.assign({}, CH, { x: X0, y: 2.2, w: 5.85, h: 2.3, barDir: "bar", barGrouping: "stacked", chartColors: [P.GREEN, P.AMBER], showValue: true, dataLabelPosition: "ctr",
      dataLabelColor: P.NAVY_DEEP, dataLabelFontBold: true, catAxisOrientation: "maxMin", valAxisHidden: true, valGridLine: { style: "none" }, showLegend: true, legendPos: "b", barGapWidthPct: 55,
      valAxisMaxVal: N("slice.e4.n") }));
  evTag(s, 6.78, 1.57, "battery");
  body(s, "Mixed-feature escalation, before and after (%)", { x: 6.78, y: 1.9, w: 5.85, h: 0.3, fontSize: 15, bold: true, color: P.NAVY, valign: "middle" });
  s.addChart(pres.charts.BAR, [{ name: "Dominance certificates only", labels: ["German", "HELOC", "Taiwan"], values: dom }, { name: "Band + box artifact", labels: ["German", "HELOC", "Taiwan"], values: bb }],
    Object.assign({}, CH, { x: 6.78, y: 2.2, w: 5.85, h: 2.3, barDir: "col", barGrouping: "clustered", chartColors: ["9AA5B8", P.NAVY], showValue: true, dataLabelPosition: "outEnd",
      dataLabelFormatCode: "0.0", dataLabelFontBold: true, valAxisMinVal: 0, valAxisMaxVal: 100, valAxisMajorUnit: 25, showLegend: true, legendPos: "b", barGapWidthPct: 60 }));
  const tw = (CW - 0.3) / 3;
  statTile(s, X0, 4.6, tw, 1.72, N("battery.unsound") + " of " + int(N("battery.evaluations")), "unsound automatic decisions observed in tested evaluations", "FOUR-DATASET BATTERY", P.NAVY);
  statTile(s, X0 + tw + 0.15, 4.6, tw, 1.72, N("slice.e3.agree") + " / " + N("slice.e3.contestations"), "agreement with the full pipeline inside the region", "VERTICAL SLICE", P.GREEN_D);
  statTile(s, X0 + 2 * (tw + 0.15), 4.6, tw, 1.72, N("slice.e5.fully_covered") + " / " + N("slice.e5.artifacts"),
    "emitted artifacts with all five obligations mapped; " + N("slice.decisions.refused") + " of " + N("slice.decisions.applications") + " applications were refused", "VERTICAL SLICE", P.GREEN_D);
  body(s, "Observed in testing; for untested inputs the guarantee rests on the theorem under its assumptions. Box soundness is machine-checked in Lean 4 (idealised integer theorem).",
    { x: X0, y: 6.42, w: CW, h: 0.52, fontSize: 13, italic: true, color: P.MUTED });
}

/* ================================================================================================
 * 17. PERFORMANCE EVALUATION
 * ============================================================================================== */
{
  const st = [["Counterfactual search", "slice.e1b.counterfactuals_p50_ms"], ["Score certificates", "slice.e1b.certificates_p50_ms"], ["Model score", "slice.e1b.model_score_p50_ms"], ["Sign", "slice.e1b.sign_p50_ms"]];
  const L = N("load.c500.concurrency");
  const s = light({ id: "performance", title: "Performance evaluation", sub: "The cost is paid once, at decision time. Re-decision takes about a millisecond and needs no model access.",
    section: "Evidence", pes: "Performance evaluation", seconds: 45,
    notes: "Performance. On the vertical slice the artifact adds " + ms2(N("slice.e1.overhead_p95_ms")) + " at the 95th percentile to a decision; almost all of it is the counterfactual search, with a median of " + ms2(N("slice.e1b.counterfactuals_p50_ms")) + ". In the four-dataset harness, which is a different code base, the search is batched and pre-screened against the hard clauses. It is still on the decision path, with a median of " + fx(N("battery.timing.cf_search_p50_ms"), 1) + " milliseconds, and the overhead is " + fx(N("battery.timing.overhead_p95_ms"), 1) + " milliseconds, measured on synthetic applications.\n" +
      ">> Re-decision on the slice takes " + ms2(N("slice.e2.redecision_p50_ms")) + " at the median and " + ms2(N("slice.e2.redecision_p95_ms")) + " at the 95th percentile, single process, and needs no model access. Speed is not the argument: a full re-run with the model has a median of " + ms2(N("slice.e2.full_rerun_p50_ms")) + ".\n" +
      "Under load on one machine, on synthetic applications, " + L + " concurrent clients gave " + N("load.c500.throughput_rps") + " requests per second with a decide p95 of " + sec2(N("load.c500.decide_p95_ms")) + " and " + N("load.c500.errors") + " errors. The sustained thirty-minute run was not executed." });
  evTag(s, X0, 1.57, "slice");
  body(s, "Where decision time goes: per-stage median (ms)", { x: X0, y: 1.9, w: 6.3, h: 0.3, fontSize: 15, bold: true, color: P.NAVY, valign: "middle" });
  s.addChart(pres.charts.BAR, [{ name: "Median ms", labels: st.map((r) => r[0]), values: st.map((r) => Number(fx(N(r[1]), 2))) }],
    Object.assign({}, CH, { x: X0, y: 2.2, w: 6.3, h: 3.05, barDir: "bar", chartColors: [P.NAVY], showValue: true, dataLabelFormatCode: "0.00", dataLabelPosition: "outEnd", dataLabelFontBold: true,
      catAxisOrientation: "maxMin", valAxisHidden: true, valGridLine: { style: "none" }, showLegend: false, barGapWidthPct: 50, valAxisMinVal: 0, valAxisMaxVal: 65 }));
  const tiles = [
    [ms2(N("slice.e1.overhead_p95_ms")), "decision-time artifact overhead, p95, " + N("slice.e1.n") + " decisions", "VERTICAL SLICE", P.GREEN_D],
    [fx(N("battery.timing.overhead_p95_ms"), 1) + " ms", "after the Phase-2 search optimisation, p95, median of " + N("battery.timing.runs") + " runs", "FOUR-DATASET HARNESS · SYNTHETIC APPLICATIONS", P.NAVY],
    [fx(N("slice.e2.redecision_p50_ms"), 2) + " / " + ms2(N("slice.e2.redecision_p95_ms")), "re-decision p50 / p95; model not invoked", "VERTICAL SLICE", P.GREEN_D],
  ];
  // number on the left with its evidence-base label under it (full width, one line); the description on the right
  tiles.forEach((t, i) => {
    const y = 1.6 + i * 1.25;
    card(s, 7.3, y, 5.33, 1.15, { accent: t[3] });
    lab(s, t[0], { x: 7.55, y: y + 0.06, w: 2.75, h: 0.72, fontFace: F.H, fontSize: 25, bold: true, color: P.NAVY, valign: "middle" });
    body(s, t[1], { x: 10.42, y: y + 0.06, w: 2.13, h: 0.72, fontSize: 13, valign: "middle" });
    lab(s, t[2], { x: 7.55, y: y + 0.82, w: 4.98, h: 0.26, fontSize: 12, bold: true, color: t[3], valign: "middle" });
  });
  card(s, X0, 5.45, CW, 1.35, {});
  label(s, X0 + 0.3, 5.52, 9, "UNDER LOAD · SINGLE MACHINE · FOUR-DATASET HARNESS · SYNTHETIC APPLICATIONS");
  body(s, L + " concurrent clients: " + N("load.c500.throughput_rps") + " requests/s, decide p95 " + sec2(N("load.c500.decide_p95_ms")) + ", " + N("load.c500.errors") + " errors in " + int(N("load.c500.requests")) +
    " requests. The sustained 30-minute run was not executed.", { x: X0 + 0.3, y: 5.85, w: CW - 0.55, h: 0.9, fontSize: 16 });
}

/* ================================================================================================
 * 18. COMPARISON WITH EXISTING SYSTEMS
 * ============================================================================================== */
{
  const crit = [["Quantified", "quantified"], ["Verified to flip", "verified_flip"], ["Actionable", "actionable"], ["Evidence-mapped", "evidence_mapped"]];
  const art = crit.map((c) => N("slice.e6.artifact." + c[1] + "_pct")), base = crit.map((c) => N("slice.e6.baseline." + c[1] + "_pct"));
  const s = light({ id: "comparison", title: "Comparison with existing systems", sub: "Against today's reason-code notice on computed criteria, and against related work by capability.",
    section: "Evidence", pes: "Comparison with existing systems", seconds: 45,
    notes: "Two comparisons. On the left, the artifact's recourse against today's reason-code notice, scored on four mechanical criteria: quantified, verified to flip the decision, actionable, and mapped to evidence. The artifact scores " + pct0(art[0]) + " on all four. The reason-code baseline scores " + pct1(base[2]) + " on actionable and zero on the other three. That is " + N("slice.e6.artifact.items") + " recourse items from " + N("slice.e6.rejected_artifacts") + " rejected artifacts against " + N("slice.e6.baseline.items") + " baseline items.\n" +
      ">> These criteria are computed, not judged by people, and three of the four hold for the artifact by construction. The protocol of the human study is fixed in advance, in Appendix E of the report; the study has not been run.\n" +
      "On the right is my qualitative reading of related work: only RegContest combines a customer-side handle, decision-time production, model-free sound re-decision and a binding to regulation." });
  evTag(s, X0, 1.57, "slice");
  body(s, "Recourse quality on four mechanical criteria (% of items)", { x: X0, y: 1.9, w: 5.9, h: 0.3, fontSize: 15, bold: true, color: P.NAVY, valign: "middle" });
  s.addChart(pres.charts.BAR, [{ name: "Artifact recourse", labels: crit.map((c) => c[0]), values: art }, { name: "Reason-code baseline", labels: crit.map((c) => c[0]), values: base }],
    Object.assign({}, CH, { x: X0, y: 2.2, w: 5.9, h: 3.3, barDir: "col", barGrouping: "clustered", chartColors: [P.GREEN, "9AA5B8"], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0",
      dataLabelFontBold: true, valAxisMinVal: 0, valAxisMaxVal: 115, valAxisMajorUnit: 20, showLegend: true, legendPos: "b", barGapWidthPct: 60 }));
  body(s, N("slice.e6.artifact.items") + " recourse items from " + N("slice.e6.rejected_artifacts") + " rejected artifacts; " + N("slice.e6.baseline.items") + " baseline reason-code items.",
    { x: X0, y: 5.58, w: 5.9, h: 0.5, fontSize: 13, color: P.TEXT });
  const Y = td("Yes", { color: P.GREEN_D, bold: true, align: "center" }), No = td("No", { color: P.RED, bold: true, align: "center" }), Pa = td("Partial", { color: P.AMBER_D, bold: true, align: "center" });
  const hc = { align: "center", fontSize: 12 };
  table(s, [
    [th("Approach"), th("Customer-side handle", hc), th("Made at decision time", hc), th("Sound re-decision, no model", hc), th("Bound to regulation", hc)],
    [td("Reason-code notice", { bold: true }), Pa, Y, No, Pa],
    [td("Post-hoc explanation (DiCE, SHAP)", { bold: true }), Pa, No, No, No],
    [td("Bank-side runtime governance [1][2][3]", { bold: true }), No, Y, No, Pa],
    [td("RegContest", { bold: true, color: P.NAVY, fill: { color: P.GREEN_L } }), td("Yes", { color: P.GREEN_D, bold: true, align: "center", fill: { color: P.GREEN_L } }), td("Yes", { color: P.GREEN_D, bold: true, align: "center", fill: { color: P.GREEN_L } }),
      td("Yes, inside the region", { color: P.GREEN_D, bold: true, align: "center", fill: { color: P.GREEN_L } }), td("Yes: five obligations", { color: P.GREEN_D, bold: true, align: "center", fill: { color: P.GREEN_L } })],
  ], { x: 6.9, y: 1.6, w: 5.73, colW: [1.85, 0.97, 0.85, 0.96, 1.1], rowH: [0.85, 0.66, 0.66, 0.66, 0.66], fontSize: 13 });
  body(s, "Mechanical criteria are computed, not judged; three of the four hold for the artifact by construction. The table is a qualitative reading of the cited work. The human study has not been run.",
    { x: X0, y: 6.25, w: CW, h: 0.6, fontSize: 13, italic: true, color: P.MUTED });
}

/* ================================================================================================
 * 19. FROM THE PHASE-1 ESA TO TODAY
 * ============================================================================================== */
{
  const s = light({ id: "progress", title: "From the Phase-1 ESA to today", sub: "Six items were committed on the Phase-1 ESA deck. Five are done; the sixth is honestly not.",
    section: "Limits and close", pes: "Suggestions from review · Project progress", seconds: 40,
    notes: "At the Phase-1 review I committed to six items. Enlarging the re-decidable region is done and measured. The drift detector is done and tested. Multi-agent flows are done, scoped as provenance and not autonomy. Cryptographic verifiability is done in the reference implementation, with Merkle disclosure and a zero-knowledge dominance proof. The second use case is done and measured.\n" +
      ">> The sixth item is not done: the user-study protocol is fixed in advance, in Appendix E of the report, but the study has not been run, and bank integration is out of scope.\n" +
      "No panel remarks were recorded from the earlier reviews, so this slide tracks my own commitments. Phase 1 ran from January to June 2026 and Phase 2 from May to October." });
  const done = (t) => td(t, { color: P.GREEN_D, bold: true });
  table(s, [
    [th("#", { align: "center" }), th("Committed at the Phase-1 ESA"), th("Status today")],
    [td("1", { align: "center" }), td("Enlarge the re-decidable region"), done("Done, measured: escalation " + pct2(N("slice.e4.witness.escalation_pct")) + " → " + pct2(N("slice.e4.cert.escalation_pct")) + " (slice)")],
    [td("2", { align: "center" }), td("Recourse-drift detector"), done("Done, tested: stale artifacts are refused")],
    [td("3", { align: "center" }), td("Multi-agent flows"), done("Done, scoped as provenance, not autonomy")],
    [td("4", { align: "center" }), td("Cryptographic verifiability"), done("Done in the reference implementation: Merkle disclosure and a zero-knowledge dominance proof")],
    [td("5", { align: "center" }), td("Second use case"), done("Done, measured: card limit by manifest")],
    [td("6", { align: "center" }), td("User study and bank integration"), td("Protocol fixed in advance (report, Appendix E); study NOT run. Bank integration out of scope.", { color: P.RED, bold: true })],
  ], { x: X0, y: 1.6, w: CW, colW: [0.6, 3.6, 7.73], rowH: [0.42, 0.42, 0.42, 0.42, 0.6, 0.42, 0.6], fontSize: 14 });
  // timeline Jan..Nov 2026 (11 months)
  const tx = (m) => 1.0 + (m - 1) / 11 * 11.3;
  rbox(s, tx(1), 5.1, tx(7) - tx(1), 0.34, "Phase 1 · January – June 2026", { fill: P.NAVY, line: P.NAVY, color: P.WHITE, bold: true });
  rbox(s, tx(5), 5.52, tx(11) - tx(5), 0.34, "Phase 2 · May – October 2026", { fill: P.GREEN_D, line: P.GREEN_D, color: P.WHITE, bold: true });
  rbox(s, tx(11) - 0.9, 5.1, tx(12) - tx(11) + 0.9, 0.34, "Final review", { fill: P.AMBER, line: P.AMBER, color: P.NAVY_DEEP, bold: true });
  arrow(s, 1.0, 5.98, 12.3, 5.98, { color: P.MUTED, width: 1 });
  body(s, "No panel remarks were recorded from the earlier reviews; this slide tracks my own commitments.", { x: X0, y: 6.3, w: CW, h: 0.4, fontSize: 15, italic: true, color: P.TEXT, valign: "middle" });
}

/* ================================================================================================
 * 20. LIMITATIONS
 * ============================================================================================== */
{
  const lo = pct0(N("battery.real.mixed.bandbox_min_pct")).replace("%", ""), hi = pct0(N("battery.real.mixed.bandbox_max_pct"));
  const slo = pct0(N("battery.real.selfint.bandbox_min_pct")).replace("%", ""), shi = pct0(N("battery.real.selfint.bandbox_max_pct"));
  const refused = N("slice.decisions.refused"), apps = N("slice.decisions.applications");
  const s = light({ id: "limitations", title: "Limitations", sub: "What this project does not show, stated before you ask.",
    section: "Limits and close", pes: "Limitations", seconds: 40,
    notes: "The limits, stated plainly. Escalation is never zero, and it depends on what customers ask: on the public datasets between " + lo + " and " + hi + " of mixed-feature contests, and between " + slo + " and " + shi + " of self-interested contests, still go to a human. Soundness is conditional on the assumptions: it needs a monotone-constrained or tree model. Zero observed unsound decisions is an observation, not a proof over all inputs. " +
      "Not every rejection gets an artifact: on the slice " + refused + " of " + apps + " applications had no verified way back and went to a human. The contests are simulated, and the customer's evidence is declared, not verified.\n" +
      ">> And three things were not done: the user study, any deployment in a bank, and the sustained load run. I do not claim them." });
  // item 1 is two runs with a line break after the colon, so that a range such as 25–48% is never split at its dash
  const items = [[{ text: "Escalation is non-zero and depends on what customers ask:", options: { breakLine: true } },
    { text: lo + "–" + hi + " of mixed-feature and " + slo + "–" + shi + " of self-interested contests on the public datasets." }],
    "Soundness is conditional on the assumptions: a monotone-constrained or tree model.",
    "Zero observed unsound decisions is not a proof over all inputs.",
    "Not every rejection gets an artifact: on the slice " + refused + " of " + apps + " applications had no verified way back and went to a human.",
    "Contests are simulated, and the customer's evidence is declared, not verified.",
    "No user study, no bank deployment, no sustained load run."];
  const w = (CW - 0.15) / 2;
  items.forEach((t, i) => {
    const x = X0 + (i % 2) * (w + 0.15), y = 1.6 + Math.floor(i / 2) * 1.65;
    card(s, x, y, w, 1.5, { accent: i === 5 ? P.RED : P.AMBER });
    lab(s, String(i + 1), { x: x + 0.25, y, w: 0.5, h: 1.5, fontFace: F.H, fontSize: 26, bold: true, color: i === 5 ? P.RED : P.AMBER_D, valign: "middle" });
    body(s, t, { x: x + 0.85, y, w: w - 1.05, h: 1.5, fontSize: 17, valign: "middle" });
  });
}

/* ================================================================================================
 * 21. PUBLICATION STATUS AND FUTURE WORK
 * ============================================================================================== */
{
  const s = light({ id: "publication", title: "Publication status and future work", sub: "The paper is written and not submitted. Nothing more is claimed.",
    section: "Limits and close", pes: "Journal paper publication proof · Future work", seconds: 35,
    notes: "On publication I will be exact. The manuscript is complete, in Springer format, thirteen pages. It has not been submitted yet, and I claim no acceptance. Earlier in Phase 2, I named FAccT, AIES and an ICAIF workshop track as intended venues; none is chosen.\n" +
      ">> So what I can show today is a finished manuscript, not a publication proof.\n" +
      "Future work follows from the limits: run the expert-panel study, whose protocol is in Appendix E of the report, pilot in a bank sandbox, mechanise the proof at the floating-point level, go beyond tree models, and verify the evidence a customer submits." });
  card(s, X0, 1.6, 5.85, 5.0, { accent: P.NAVY });
  label(s, X0 + 0.35, 1.72, 5, "PUBLICATION", P.NAVY);
  body(s, PUBLICATION_STATUS.headline, { x: X0 + 0.35, y: 2.1, w: 5.3, h: 0.6, fontFace: F.H, fontSize: 26, bold: true, color: P.NAVY, valign: "middle" });
  bullets(s, PUBLICATION_STATUS.lines, { x: X0 + 0.35, y: 2.9, w: 5.3, h: 1.7, fontSize: 18, gap: 10 });
  body(s, PUBLICATION_STATUS.venues, { x: X0 + 0.35, y: 5.3, w: 5.25, h: 1.15, fontSize: 14, italic: true, color: P.MUTED });
  card(s, 6.78, 1.6, 5.85, 5.0, { accent: P.GREEN });
  label(s, 7.13, 1.72, 5, "FUTURE WORK", P.GREEN_D);
  bullets(s, ["Run the E7 expert-panel study (protocol: report, Appendix E)", "Bank sandbox pilot", "Mechanise the float-level proof", "Beyond tree models", "Verified evidence intake"],
    { x: 7.13, y: 2.2, w: 5.3, h: 4.2, fontSize: 18, gap: 14 });
}

/* ================================================================================================
 * 22. CONCLUSION
 * ============================================================================================== */
{
  const s = dark({ id: "conclusion", title: "Conclusion", section: "Limits and close", pes: "Conclusion", seconds: 30,
    notes: "To conclude. Credit decisions are automated; contesting them is not. RegContest supplies a mechanism: a signed artifact emitted with the decision, a runtime that re-decides a contest from that artifact where the answer is provable, and escalation to a human everywhere else.\n" +
      ">> It is sound and model-free where it decides, it escalates where it cannot, and its obligations are mapped in code and verifiable by a third party.\n" +
      "No unsound automatic decision was observed in " + int(N("battery.evaluations")) + " tested evaluations. The user study, bank deployment and sustained load run remain open. Thank you. I will now show the code, and then I welcome your questions." },
    "CONCLUSION");
  lab(s, "Credit decisions are automated.\nContesting them is not.", { x: 0.7, y: 1.55, w: 11.9, h: 1.7, fontFace: F.H, fontSize: 36, bold: true, color: P.WHITE, valign: "middle" });
  lab(s, "RegContest emits a signed artifact with every automated credit decision it releases, re-decides a contest from it without the model wherever the answer is provable, and hands everything else to a human. " +
    "No unsound automatic decision was observed in " + int(N("battery.evaluations")) + " tested evaluations.",
    { x: 0.7, y: 3.5, w: 11.9, h: 1.5, fontSize: 18, italic: true, color: P.ICE });
  ["Sound and model-free where it decides", "Escalates where it cannot", "Obligations mapped in code, verifiable by a third party"].forEach((t, i) => {
    lab(s, t, { shape: SH.RECTANGLE, x: 0.7 + i * 4.05, y: 5.35, w: 3.9, h: 0.95, fill: { color: P.NAVY }, line: { color: P.AMBER, width: 1 }, fontSize: 15, bold: true, color: P.WHITE, align: "center", valign: "middle", margin: 6 });
  });
  s.addShape(SH.LINE, { x: 0.7, y: 6.62, w: 1.2, h: 0, line: { color: P.AMBER, width: 2 } });
  lab(s, "Thank you  ·  Questions welcome", { x: 0.7, y: 6.72, w: 8, h: 0.4, fontSize: 14, color: P.ICE, valign: "middle" });
}

/* ================================================================================================
 * 23. REFERENCES
 * ============================================================================================== */
{
  const bib = N("repo.bibliography_entries");
  const s = light({ id: "references", title: "References", sub: "IEEE style · the journal manuscript carries the full bibliography (" + bib + " entries)",
    section: "Limits and close", pes: "References", seconds: 0,
    notes: "These are the eleven references the slides rely on, in IEEE style. The full bibliography, with " + bib + " entries, is in the journal manuscript; the Phase-2 report has its own reference list. References one to three are the bank-side governance frameworks, four and five the contestability requirements, six and seven recourse and counterfactual explanations, eight the model, nine and ten the regulation, and eleven the datasets. Reference nine is the 2022 circular, which has since been repealed and consolidated into the 2025 Directions. >> I do not present this slide; it is here for the record and for questions." });
  const refs = [
    "[1] L. Szpruch, A. Sudjianto, T. Bhatti, G. Ang, “Scalable runtime governance for agentic AI in financial services,” SSRN 6567199, 2026.",
    "[2] C. L. Wang, T. Singhal, A. Kelkar, J. Tuo, “MI9: An integrated runtime governance framework for agentic AI,” arXiv:2508.03858, 2025.",
    "[3] J. Mavracic, “Policy cards: Machine-readable runtime governance for autonomous AI agents,” arXiv:2510.24383, 2025.",
    "[4] C. Moreira et al., “Explainable AI systems must be contestable: Here’s how to make it happen,” arXiv:2506.01662, 2025.",
    "[5] F. Leofante et al., “Contestable AI needs computational argumentation,” arXiv:2405.10729, 2024.",
    "[6] G. De Toni, S. Teso, B. Lepri, A. Passerini, “Time can invalidate algorithmic recourse,” arXiv:2410.08007, 2024.",
    "[7] R. K. Mothilal, A. Sharma, C. Tan, “Explaining machine learning classifiers through diverse counterfactual explanations,” Proc. ACM FAT*, 2020.",
    "[8] T. Chen, C. Guestrin, “XGBoost: A scalable tree boosting system,” Proc. ACM SIGKDD, 2016.",
    "[9] Reserve Bank of India, “Guidelines on digital lending,” RBI/2022-23/111, Sep. 2022, para. 6 (grievance redressal); repealed and consolidated into the RBI (Digital Lending) Directions, May 2025.",
    "[10] Regulation (EU) 2024/1689 (AI Act), Arts. 14 and 86; Fair Credit Reporting Act, 15 U.S.C. 1681.",
    "[11] Data: UCI Statlog German Credit; FICO HELOC (Explainable ML Challenge, 2018); UCI Default of Credit Card Clients (Taiwan); a public Kaggle loan-approval set.",
  ];
  lab(s, refs.map((t, i) => ({ text: t, options: { breakLine: i < refs.length - 1, paraSpaceAfter: 6 } })), { x: X0, y: 1.65, w: CW, h: 5.2, fontSize: 13.5 });
}

/* ================================================================================================
 * APPENDIX
 * ============================================================================================== */
{
  const s = dark({ id: "backup-divider", title: "Backup", section: "Appendix", pes: "Appendix", seconds: 0,
    notes: "Backup slides, shown only if a question needs them: screenshots of the demonstration, one per step, in case the live system cannot be shown, the theorems in full, the RBI grievance-redressal mapping, how to reproduce the slice results and run the demo, and where every number on these slides comes from. >> Nothing in the appendix is new material; it is the detail behind the main deck." }, "APPENDIX");
  lab(s, "Backup", { x: 0.7, y: 2.3, w: 12, h: 1.2, fontFace: F.H, fontSize: 44, bold: true, color: P.WHITE, valign: "middle" });
  lab(s, (N_SHOTS ? "Demo screenshots, one per step · " : "") + "Theorems in full · RBI grievance-redressal mapping · Reproduce and run · Where every number comes from",
    { x: 0.7, y: 3.7, w: 11.8, h: 0.9, fontSize: 18, italic: true, color: P.ICE });
}

/* Demo backup: one story step per slide, the full 16:9 screenshot (only for steps whose screenshot exists) */
const BACKUP_NOTE = ">> A screenshot of the same system, taken earlier; the figures on screen were measured when it was captured.";
if (N_SHOTS === 0) {
  console.warn("WARNING: no screenshots in demo/backup/screenshots/ (step-NN-<id>.png) -- the twelve demo backup slides are NOT emitted. Rebuild after they exist.");
} else {
  const ACTS = ["Decision", "Contest", "Trust"];
  STORY.steps.forEach((st) => {
    if (!SHOTS[st.n]) { console.warn("WARNING: no screenshot for step " + st.n + "; its backup slide is skipped."); return; }
    const s = light({ id: "backup-demo-" + String(st.n).padStart(2, "0"), title: "Demo backup: step " + st.n + " \u2014 " + st.title,
      sub: "Screenshot of the story demo on the reference implementation; values on screen were measured when it was captured.",
      section: "Appendix", pes: "Demo backup", seconds: 0, notes: st.say + "\n" + BACKUP_NOTE });
    // the picture as large as fits between the subtitle and the footer rule; the cue in a column beside it
    const d = fitImage(s, SHOTS[st.n], X0, 1.6, 9.4, 5.3);
    const cx = X0 + d.w + 0.2, cw = XR - cx;
    if (cw < 2.3) throw new Error("backup slide " + st.n + ": the cue column is only " + cw.toFixed(2) + " in wide");
    const ac = ACTOR[st.actor] || ACTOR.all;
    rbox(s, cx, 1.6, cw, 0.42, ac.name, { fill: ac.fill, line: ac.fill, color: ac.color, fs: 13, bold: true });
    lab(s, String(st.n), { x: cx, y: 2.14, w: 0.95, h: 0.8, fontFace: F.H, fontSize: 40, bold: true, color: P.NAVY, valign: "middle" });
    lab(s, [{ text: "STEP " + st.n + " OF " + STORY.steps.length, options: { bold: true, color: P.AMBER_D, fontSize: 12, breakLine: true } },
      { text: "Act " + st.act + " · " + (ACTS[st.act - 1] || ""), options: { color: P.MUTED, fontSize: 12 } }],
      { x: cx + 1.0, y: 2.14, w: cw - 1.0, h: 0.8, fontSize: 12, valign: "middle" });
    s.addShape(SH.LINE, { x: cx, y: 3.06, w: cw, h: 0, line: { color: P.LINE, width: 0.75 } });
    label(s, cx, 3.14, cw, "CUE LINE");
    body(s, st.say, { x: cx, y: 3.46, w: cw, h: 6.9 - 3.46, fontSize: 13, color: P.TEXT });
  });
}

/* A7: theorems in full */
{
  const s = light({ id: "backup-theorems", title: "Theorems in full", sub: "Theorems 1 and 2 as in the Phase-1 report and the manuscript. Box soundness is Theorem 4.1 of the Phase-2 report, and the only mechanised one.",
    section: "Appendix", pes: "Backup · Theory", seconds: 0,
    notes: "The theorems in full, for questions. Theorem 1 says that under assumptions A1 to A4 the runtime's automatic answer inside the re-decidable region equals the full pipeline's. Theorem 2 says everything outside that region is escalated. The corollary is conditional: under the assumptions no automatic re-decision disagrees with the pipeline. Theorems 1 and 2 are numbered as in the Phase-1 report and the manuscript. Box soundness is Theorem 4.1 of the Phase-2 report and the only mechanised result; the header of the Lean file calls it Theorem 1, which is not Theorem 1 on this slide. >> The Lean 4 proof covers the idealised integer box-soundness theorem; the floating-point implementation uses conservative outward rounding and is checked empirically, not mechanised." });
  const th4 = [
    ["THEOREM 1 · SOUNDNESS INSIDE THE REGION", "Under A1–A4, for every contestation inside the re-decidable region R(A) of an artifact A, the runtime's automatic decision equals the decision of the full pipeline on the contested inputs."],
    ["THEOREM 2 · COMPLETENESS OF ESCALATION", "Every contestation outside R(A) is escalated to a human. The runtime never returns an automatic decision that it cannot derive from the artifact."],
    ["COROLLARY · CONDITIONAL", "Under A1–A4, no automatic re-decision disagrees with the full pipeline. Observed: " + N("battery.unsound") + " unsound in " + int(N("battery.evaluations")) + " tested evaluations (battery); " + N("slice.e3.agree") + " / " + N("slice.e3.contestations") + " agreement (slice)."],
    ["BOX SOUNDNESS · THEOREM 4.1 OF THE PHASE-2 REPORT", "For every tree ensemble s, every box B and every x in B, the computed interval contains s(x). This needs no monotonicity on the changed feature."],
  ];
  th4.forEach((t, i) => {
    const y = 1.6 + i * 1.3;
    card(s, X0, y, 6.3, 1.18, { accent: i === 3 ? P.GREEN : P.AMBER });
    label(s, X0 + 0.25, y + 0.04, 5.9, t[0], P.NAVY);
    lab(s, t[1], { x: X0 + 0.25, y: y + 0.34, w: 5.9, h: 0.8, fontSize: 12.5 });
  });
  const a = (k) => td(k, { bold: true, color: P.AMBER_D, align: "center" });
  table(s, [
    [th(""), th("Assumption"), th("How it is met")],
    [a("A1"), td("Derivation completeness: the artifact records every input the decision depended on"), td("Emission gate: the assembler refuses an incomplete derivation tree")],
    [a("A2"), td("Hard policy clauses are monotone threshold predicates over derived metrics"), td("Declared in the manifest; re-evaluated analytically at contest time")],
    [a("A3"), td("The scorer is monotone on the declared features"), td("Constrained training and a static check per shipped model; box certificates do not need A3")],
    [a("A4"), td("The decision rule is monotone in the score"), td("By construction: a two-threshold band on a scalar")],
  ], { x: 7.2, y: 1.6, w: 5.43, colW: [0.55, 2.5, 2.38], rowH: [0.36, 0.72, 0.72, 0.9, 0.6], fontSize: 12 });
  card(s, 7.2, 5.5, 5.43, 1.28, { accent: P.NAVY });
  label(s, 7.45, 5.54, 5, "LEAN 4 · SCOPE", P.NAVY);
  lab(s, "Lean 4 mechanises the idealised integer, order-theoretic box-soundness theorem. The float64 implementation uses conservative outward rounding and is checked empirically; the proof does not verify the Python code.",
    { x: 7.45, y: 5.84, w: 5.05, h: 0.92, fontSize: 12 });
}

/* RBI grievance-redressal mapping: five obligations as the project reads them (the labels are the project's own) */
{
  const cov = { full: N("slice.e5.fully_covered"), art: N("slice.e5.artifacts"), refused: N("slice.decisions.refused"), apps: N("slice.decisions.applications") };
  const s = light({ id: "backup-rbi", title: "RBI grievance-redressal mapping",
    sub: "Five obligations as this project reads them. The labels 6.1 to 6.5 are the project's own, not RBI paragraph numbers. The assembler refuses to emit an artifact with incomplete coverage.",
    section: "Appendix", pes: "Backup · Regulation", seconds: 0,
    notes: "The mapping from five grievance-redressal obligations, as this project reads them, to artifact fields. The labels 6.1 to 6.5 are the project's own, not RBI paragraph numbers; the report and the code call this mapping \"RBI section 6\". Each of the five obligations is mapped to a field, and the assembler refuses to emit an artifact unless coverage is complete. " +
      "On the vertical slice " + cov.full + " of " + cov.art + " emitted artifacts were fully covered; " + cov.refused + " of " + cov.apps + " applications were refused, so that figure holds by construction. " +
      "As I read it, paragraph 6 of the RBI's 2022 Guidelines on Digital Lending requires a nodal grievance-redressal officer and allows escalation to the RBI ombudsman after 30 days, and the Guidelines were replaced by the Digital Lending Directions of 2025. The reasons and retention rows are this project's wider reading of fair-practice duties, not the text of paragraph 6. " +
      ">> This shows that the mapping is mechanically satisfiable. It is not regulatory approval, and the retention obligation is only declared in the slice; a write-once store is a production design target." });
  const f = (t) => td(t, { fontFace: F.C, fontSize: 12, color: P.NAVY });
  const gate = "Emission gate: the assembler refuses to emit without it";
  table(s, [
    [th("Label (project's own)"), th("Obligation"), th("Artifact field"), th("Enforced where")],
    [td("6.1", { bold: true }), td("Inform the customer of the reasons for adverse action"), f("bound_policy_clauses"), td(gate)],
    [td("6.2", { bold: true }), td("Designated grievance redressal route"), f("appeal_path.escalation"), td(gate)],
    [td("6.3", { bold: true }), td("Defined SLA for resolution"), f("appeal_path.options[]\n.expected_redecision_latency_ms"), td(gate)],
    [td("6.4", { bold: true }), td("Retain grievance records for five years or more"), f("audit_store(retention)"), td("Declared in the slice; a WORM store is a production design target")],
    [td("6.5", { bold: true }), td("Clear, specific, actionable reasons"), f("minimal_counterfactuals"), td(gate)],
  ], { x: X0, y: 1.68, w: CW, colW: [1.9, 3.1, 3.9, 3.03], rowH: [0.4, 0.54, 0.54, 0.54, 0.54, 0.54], fontSize: 13 });
  body(s, "RBI's Guidelines on Digital Lending (2022), para. 6, require a nodal grievance-redressal officer and allow escalation to the RBI ombudsman after 30 days; they were replaced by the Digital Lending Directions, 2025. " +
    "The reasons and retention rows are this project's wider reading of fair-practice duties, not the text of para. 6.",
    { x: X0, y: 4.92, w: CW, h: 0.5, fontSize: 13, color: P.TEXT });
  body(s, "For a non-rejection there is no adverse action, so the reasons, appeal and recourse obligations are met trivially. Source of the mapping: regcontest/regulation.py.",
    { x: X0, y: 5.5, w: CW, h: 0.45, fontSize: 13, color: P.MUTED });
  body(s, "Coverage measured: " + cov.full + " / " + cov.art + " emitted artifacts; " + cov.refused + " of " + cov.apps + " applications were refused. Mechanical satisfiability, not regulatory approval.",
    { x: X0, y: 6.05, w: CW, h: 0.32, fontSize: 14, bold: true, color: P.NAVY, valign: "middle" });
  evTag(s, X0, 6.5, "slice");
}

/* A9: reproduce and run */
{
  const s = light({ id: "backup-reproduce", title: "Reproduce and run", sub: "Slice figures regenerate with these commands; four-dataset figures are read from committed result files (file and key on the provenance slides). Timings vary by machine.",
    section: "Appendix", pes: "Backup · Reproducibility", seconds: 0,
    notes: "How to reproduce. In the reference implementation, python -m pytest -q runs the " + N("repo.tests_passed") + " tests; the test client needs the package httpx. python scripts/eval.py and python scripts/eval_recourse.py regenerate the slice's evaluation files, and the timings vary by machine. On Windows there is no make: use the slice's own interpreter, .venv\\Scripts\\python.exe. " +
      "The four-dataset figures are not regenerated by these commands; they are read from committed result files. The demo launcher starts the story demo, and its check option runs the self-test. The numbers snapshot script copies every figure, with its source file and key, into numbers.json, and the deck builder reads only that file. " +
      ">> Nothing on these slides is typed by hand; each figure is read from a committed file, listed with its key in the provenance table." });
  s.addShape(SH.RECTANGLE, { x: X0, y: 1.66, w: 7.1, h: 5.14, fill: { color: P.NAVY_DEEP } });
  const c = (t) => ({ text: t, options: { color: P.ICE, breakLine: true } }), k = (t) => ({ text: t, options: { color: P.AMBER, breakLine: true } });
  // the commands behind the slice's Makefile targets test / eval / eval-recourse (there is no make on Windows)
  lab(s, [k("# reference implementation: tests and evaluation"), c("cd regcontest-vertical-slice"), c("python -m pytest -q          # " + N("repo.tests_passed") + " tests (needs httpx)"), c("python scripts/eval.py       # eval_results.json"),
    c("python scripts/eval_recourse.py  # eval_recourse_results.json"), k("# Windows: use .venv\\Scripts\\python.exe"), c(" "), k("# live demo, from the repository root (Windows: start_demo.bat)"), c("python RegContest-Final-Review/demo/run_demo.py"),
    c("python RegContest-Final-Review/demo/run_demo.py --check"), c(" "), k("# this deck, from the repository root"), c("python RegContest-Final-Review/deck/snapshot_numbers.py"),
    { text: "node RegContest-Final-Review/deck/build_final_review_deck.js", options: { color: P.ICE } }],
    { x: X0 + 0.25, y: 1.8, w: 6.7, h: 4.85, fontFace: F.C, fontSize: 12.5, lineSpacingMultiple: 1.12 });
  label(s, 8.1, 1.64, 4.5, "REPOSITORY LAYOUT", P.NAVY);
  const lay = [["regcontest-vertical-slice/", "reference implementation (submitted; read-only)"], ["RegContest-Final-Review/demo/", "story demo: server, page, launchers"],
    ["RegContest-Final-Review/deck/", "this deck, its builder, numbers.json"], ["RegContest-Final-Review/script/", "speaker script and question preparation"],
    ["data/ and ieee/experiments/", "committed result files (the second is a separate track: values copied, never imported)"]];
  lay.forEach((r, i) => {
    const y = 1.98 + i * 0.97;
    lab(s, r[0], { x: 8.1, y, w: 4.53, h: 0.3, fontFace: F.C, fontSize: 13, bold: true, color: P.NAVY, valign: "middle" });
    body(s, r[1], { x: 8.1, y: y + 0.32, w: 4.53, h: 0.55, fontSize: 13, color: P.TEXT });
  });
}

/* A10: provenance of every number (generated from numbers.json; only figures this deck uses) */
{
  const ids = Object.keys(SNAP.entries).filter((id) => USED.has(id));
  const base = { vertical_slice: "slice", four_dataset_battery: "battery", repo_fact: "repo" };
  // entries of the four-dataset base that were measured on synthetic applications (timing, load, card limit) are shown as "harness"
  const baseOf = (e) => (e.population ? "harness" : base[e.evidence_base] || e.evidence_base);
  const val = (e) => {
    const v = e.value;
    const t = Array.isArray(v) ? v.join("–") : typeof v === "boolean" ? (v ? "yes" : "no") : typeof v === "number" ? String(v) : String(v);
    return e.unit && e.unit !== "%" ? t + " " + e.unit.replace(" (low, high)", "") : t + (e.unit === "%" ? "%" : "");
  };
  const rows = ids.map((id) => {
    const e = SNAP.entries[id];
    const src = e.source_file + " :: " + e.json_path;
    return { cells: [td(id, { bold: true, color: P.NAVY }), td(val(e)), td(baseOf(e)), td(src)], h: 0.1 + 0.2 * Math.max(Math.ceil(src.length / 90), Math.ceil(id.length / 38), Math.ceil(val(e).length / 16)) };
  });
  const pages = [];
  let page = [], acc = 0;
  rows.forEach((r) => { if (acc + r.h > 4.85 && page.length) { pages.push(page); page = []; acc = 0; } page.push(r); acc += r.h; });
  if (page.length) pages.push(page);
  pages.forEach((pg, i) => {
    const s = light({ id: "backup-provenance-" + (i + 1), title: "Where every number comes from (" + (i + 1) + " of " + pages.length + ")",
      sub: ids.length + " figures used in this deck, generated from numbers.json (snapshot of commit " + SNAP.commit + "; " + Object.keys(SNAP.entries).length + " entries in all). Base: slice, battery, repo; harness = the battery's code base, measured on synthetic applications.",
      section: "Appendix", pes: "Backup · Provenance", seconds: 0,
      notes: "The provenance table, part " + (i + 1) + " of " + pages.length + ". Each row is a figure used on the slides or in my notes, with its value, its evidence base, and the committed file and key it was read from. Slice means the vertical slice, battery means the four-dataset result files, harness means the same Phase-2 code base measured on synthetic applications (timing, load test, card limit), and repo means a fact about the repository. >> If you doubt a number, this is where to look: the file and the key are both named." });
    table(s, [[th("Figure"), th("Value"), th("Base"), th("Source file :: key")]].concat(pg.map((r) => r.cells)),
      { x: X0, y: 1.66, w: CW, colW: [3.25, 1.6, 0.8, 6.28], rowH: [0.32].concat(pg.map((r) => r.h)), fontSize: 12 });
  });
}

/* ------------------------------------------------------------------------------------------------
 * Slide numbers, index, write
 * ---------------------------------------------------------------------------------------------- */
const TOTAL = DECK.length;
DECK.forEach((d, i) => {
  d.n = i + 1;
  if (d.light) d.slide.addText(d.n + " / " + TOTAL, { x: 11.13, y: 7.08, w: 1.5, h: 0.26, fontFace: F.B, fontSize: 12, color: P.MUTED, align: "right", margin: 0, valign: "top" });
});
const index = DECK.map((d) => ({ n: d.n, id: d.id, title: d.title, section: d.section, pes_heading: d.pes, seconds: d.seconds, notes: d.notes,
  body_words: d.words, notes_words: wc(d.notes), notes_from_script: !!d.from_script, appendix: d.section === "Appendix" }));
fs.writeFileSync(path.join(HERE, "slide_index.json"), JSON.stringify(index, null, 2) + "\n");

const out = path.join(HERE, OUT_NAME);
pres.writeFile({ fileName: out }).then(() => {
  const main = index.filter((d) => !d.appendix);
  console.log("n   id                      sec  body  notes");
  index.forEach((d) => console.log(String(d.n).padEnd(3), d.id.padEnd(24), String(d.seconds).padStart(3), String(d.body_words).padStart(5), String(d.notes_words).padStart(6),
    (!d.appendix && d.body_words > 70 ? "  <-- over 70 body words" : "") + (!d.appendix && !d.notes_from_script ? "  <-- notes NOT taken from the speaker script" : "")));
  const secs = main.reduce((a, d) => a + d.seconds, 0);
  console.log("\n" + index.length + " slides (" + main.length + " main, " + (index.length - main.length) + " appendix); speaking time on slides " + secs + " s = " + (secs / 60).toFixed(1) + " min");
  console.log("presenter notes and timings taken from script/FINAL_PRESENTATION_SCRIPT.md for " + index.filter((d) => d.notes_from_script).length + " slides");
  console.log("story steps from: " + STORY.source + "; demo screenshots found: " + N_SHOTS + " of 12");
  console.log(USED.size + " of " + Object.keys(SNAP.entries).length + " snapshot figures used");
  console.log("wrote " + path.relative(process.cwd(), out));
  console.log("wrote " + path.relative(process.cwd(), path.join(HERE, "slide_index.json")));
}).catch((e) => { console.error(e); process.exit(1); });
