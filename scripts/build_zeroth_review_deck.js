// RegContest — Zeroth Review Deck
// Run: NODE_PATH=$(npm root -g) node build_deck.js

const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const {
  FaUserClock, FaShieldAlt, FaExclamationTriangle, FaFileContract,
  FaBalanceScale, FaUniversity, FaUserCheck, FaGavel, FaLayerGroup,
  FaSearchDollar, FaQuestion, FaCogs, FaCalendarAlt, FaArrowRight,
  FaCheckCircle, FaTimesCircle, FaBolt, FaBookOpen
} = require("react-icons/fa");

// ---------- Color palette: Midnight Executive (banking-appropriate) ----------
const NAVY = "0F2447";       // primary dark
const NAVY_DEEP = "081834";   // deeper for backgrounds
const ICE = "CADCFC";         // cool accent
const AMBER = "F2A341";       // sharp accent (CTA / highlight)
const RED = "C84B4B";         // problem indicator
const GREEN = "2F9E70";       // solution indicator
const TEXT = "1A2540";        // body text on light
const MUTED = "6B7280";       // secondary text
const WHITE = "FFFFFF";
const BG = "FFFFFF";          // light slide background
const CARD = "F4F6FB";        // very light card fill

// ---------- Icon helpers ----------
function renderIconSvg(IconComponent, color = "#000000", size = 256) {
  return ReactDOMServer.renderToStaticMarkup(
    React.createElement(IconComponent, { color, size: String(size) })
  );
}
async function iconPng(IconComponent, hexColor, size = 256) {
  const svg = renderIconSvg(IconComponent, "#" + hexColor, size);
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.3 x 7.5
  pres.title = "RegContest — Zeroth Review";
  pres.author = "M.Tech Project";

  const SW = 13.3, SH = 7.5;

  // Pre-render icons we'll reuse
  const icoClock = await iconPng(FaUserClock, AMBER);
  const icoShield = await iconPng(FaShieldAlt, NAVY);
  const icoWarn = await iconPng(FaExclamationTriangle, RED);
  const icoFile = await iconPng(FaFileContract, AMBER);
  const icoBalance = await iconPng(FaBalanceScale, NAVY);
  const icoBank = await iconPng(FaUniversity, NAVY);
  const icoUser = await iconPng(FaUserCheck, NAVY);
  const icoGavel = await iconPng(FaGavel, NAVY);
  const icoLayers = await iconPng(FaLayerGroup, AMBER);
  const icoSearch = await iconPng(FaSearchDollar, AMBER);
  const icoQ = await iconPng(FaQuestion, AMBER);
  const icoCogs = await iconPng(FaCogs, NAVY);
  const icoCal = await iconPng(FaCalendarAlt, AMBER);
  const icoArrow = await iconPng(FaArrowRight, AMBER);
  const icoCheck = await iconPng(FaCheckCircle, GREEN);
  const icoX = await iconPng(FaTimesCircle, RED);
  const icoBolt = await iconPng(FaBolt, AMBER);
  const icoBook = await iconPng(FaBookOpen, AMBER);

  // ============================================================
  // SLIDE 1 — Title (dark)
  // ============================================================
  {
    const s = pres.addSlide();
    s.background = { color: NAVY_DEEP };

    // Small motif: amber accent square top-left
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.7, y: 0.7, w: 0.25, h: 0.25, fill: { color: AMBER }, line: { color: AMBER }
    });
    s.addText("REGCONTEST", {
      x: 1.1, y: 0.55, w: 6, h: 0.5, fontFace: "Calibri", fontSize: 14,
      bold: true, color: AMBER, charSpacing: 6, margin: 0
    });

    s.addText("Contestability-by-Construction\nfor Agentic Banking Decisions", {
      x: 0.7, y: 2.2, w: 12, h: 2.0, fontFace: "Georgia", fontSize: 48,
      bold: true, color: WHITE, margin: 0, paraSpaceAfter: 0
    });

    s.addText(
      "A runtime framework that ships every AI banking decision with a verifiable receipt for contestation.",
      { x: 0.7, y: 4.45, w: 11.5, h: 0.7, fontFace: "Calibri", fontSize: 18,
        color: ICE, italic: true, margin: 0 }
    );

    // Footer line
    s.addShape(pres.shapes.LINE, {
      x: 0.7, y: 6.6, w: 1.2, h: 0, line: { color: AMBER, width: 2 }
    });
    s.addText("Zeroth Review  ·  M.Tech Project  ·  2026", {
      x: 0.7, y: 6.75, w: 8, h: 0.4, fontFace: "Calibri", fontSize: 12,
      color: ICE, margin: 0
    });
    s.addText("AI Governance & Runtime Governance for Agentic Systems in Regulated Banking", {
      x: 0.7, y: 7.05, w: 12, h: 0.35, fontFace: "Calibri", fontSize: 11,
      color: "9CB0D9", margin: 0
    });
  }

  // ============================================================
  // SLIDE 2 — The Problem (story, no jargon)
  // ============================================================
  {
    const s = pres.addSlide();
    s.background = { color: BG };

    s.addText("The Problem", {
      x: 0.7, y: 0.5, w: 8, h: 0.6, fontFace: "Georgia", fontSize: 32,
      bold: true, color: NAVY, margin: 0
    });
    s.addText("A scenario every banking customer recognises", {
      x: 0.7, y: 1.05, w: 10, h: 0.4, fontFace: "Calibri", fontSize: 14,
      color: MUTED, italic: true, margin: 0
    });

    // Left column: the story
    s.addImage({ data: icoClock, x: 0.7, y: 1.85, w: 0.5, h: 0.5 });
    s.addText("8 seconds to reject. 14 days to contest.", {
      x: 1.35, y: 1.85, w: 6, h: 0.5, fontFace: "Georgia", fontSize: 18,
      bold: true, color: NAVY, margin: 0, valign: "middle"
    });

    s.addText([
      { text: "A customer applies for a personal loan in the bank's app.\n", options: { breakLine: true } },
      { text: "An AI rejects the application in 8 seconds with a generic ", options: {} },
      { text: "\"Application not approved\"", options: { italic: true } },
      { text: " message.\n\n", options: { breakLine: true } },
      { text: "She calls customer care. The agent cannot see why the model rejected her.\n", options: { breakLine: true } },
      { text: "She raises a grievance. ", options: {} },
      { text: "14 days later", options: { bold: true, color: RED } },
      { text: ", a human reviewer confirms the rejection.\n\n", options: { breakLine: true } },
      { text: "She has lost two weeks. The bank has spent ", options: {} },
      { text: "₹2,000+ on manual review", options: { bold: true } },
      { text: ". Neither knows what would have changed the outcome.", options: {} }
    ], {
      x: 0.7, y: 2.55, w: 7.0, h: 3.5, fontFace: "Calibri", fontSize: 14,
      color: TEXT, lineSpacingMultiple: 1.3, margin: 0, valign: "top"
    });

    // Right column: stat callout card
    s.addShape(pres.shapes.RECTANGLE, {
      x: 8.4, y: 1.85, w: 4.2, h: 4.7,
      fill: { color: NAVY }, line: { color: NAVY }
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 8.4, y: 1.85, w: 0.08, h: 4.7,
      fill: { color: AMBER }, line: { color: AMBER }
    });

    s.addText("Today's reality", {
      x: 8.6, y: 2.0, w: 4, h: 0.4, fontFace: "Calibri", fontSize: 12,
      color: AMBER, bold: true, charSpacing: 3, margin: 0
    });

    s.addText("8 sec", {
      x: 8.6, y: 2.45, w: 4, h: 0.85, fontFace: "Georgia", fontSize: 54,
      bold: true, color: WHITE, margin: 0
    });
    s.addText("to make the decision", {
      x: 8.6, y: 3.30, w: 4, h: 0.35, fontFace: "Calibri", fontSize: 12,
      color: ICE, margin: 0
    });

    s.addText("14 days", {
      x: 8.6, y: 3.85, w: 4, h: 0.85, fontFace: "Georgia", fontSize: 54,
      bold: true, color: WHITE, margin: 0
    });
    s.addText("to process a contestation", {
      x: 8.6, y: 4.70, w: 4, h: 0.35, fontFace: "Calibri", fontSize: 12,
      color: ICE, margin: 0
    });

    s.addText("0", {
      x: 8.6, y: 5.25, w: 4, h: 0.85, fontFace: "Georgia", fontSize: 54,
      bold: true, color: AMBER, margin: 0
    });
    s.addText("standard mechanisms to do better", {
      x: 8.6, y: 6.10, w: 4, h: 0.35, fontFace: "Calibri", fontSize: 12,
      color: ICE, margin: 0
    });

    // Footer
    s.addText("As banks adopt AI agents, this gap widens — there is no longer a single model to inspect.", {
      x: 0.7, y: 6.85, w: 12, h: 0.4, fontFace: "Calibri", fontSize: 12,
      color: MUTED, italic: true, margin: 0
    });
  }

  // ============================================================
  // SLIDE 3 — What I'm building
  // ============================================================
  {
    const s = pres.addSlide();
    s.background = { color: BG };

    s.addText("What I'm Building", {
      x: 0.7, y: 0.5, w: 8, h: 0.6, fontFace: "Georgia", fontSize: 32,
      bold: true, color: NAVY, margin: 0
    });
    s.addText("A decision passport that travels with every AI-driven banking decision", {
      x: 0.7, y: 1.05, w: 12, h: 0.4, fontFace: "Calibri", fontSize: 14,
      color: MUTED, italic: true, margin: 0
    });

    // Hero statement
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.7, y: 1.75, w: 11.9, h: 1.4,
      fill: { color: CARD }, line: { color: CARD }
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.7, y: 1.75, w: 0.12, h: 1.4,
      fill: { color: AMBER }, line: { color: AMBER }
    });
    s.addText([
      { text: "Every AI banking decision generates a structured ", options: {} },
      { text: "Contestability Artifact", options: { bold: true, color: NAVY } },
      { text: " at decision time — a small, machine-verifiable receipt that says what happened, why, and exactly what would change it.", options: {} }
    ], {
      x: 1.0, y: 1.85, w: 11.4, h: 1.2, fontFace: "Georgia", fontSize: 17,
      color: TEXT, italic: true, margin: 0, valign: "middle", lineSpacingMultiple: 1.25
    });

    // 4 components in a row
    const cards = [
      { ico: icoSearch, title: "Minimal counterfactual", body: "What single change would flip this decision?" },
      { ico: icoFile, title: "Bound policy clauses", body: "Which exact rules constrained the outcome?" },
      { ico: icoArrow, title: "Pre-computed appeal path", body: "What evidence would overturn the decision?" },
      { ico: icoLayers, title: "Causal derivation tree", body: "How inputs → policy → decision, fully reconstructible." },
    ];
    const cardW = 2.85, cardH = 2.7, gap = 0.18;
    const totalW = cards.length * cardW + (cards.length - 1) * gap;
    const startX = (SW - totalW) / 2;
    const cardY = 3.55;

    cards.forEach((c, i) => {
      const x = startX + i * (cardW + gap);
      s.addShape(pres.shapes.RECTANGLE, {
        x, y: cardY, w: cardW, h: cardH,
        fill: { color: WHITE }, line: { color: "D5DCEA", width: 1 }
      });
      s.addImage({ data: c.ico, x: x + 0.25, y: cardY + 0.3, w: 0.45, h: 0.45 });
      s.addText(`0${i+1}`, {
        x: x + cardW - 0.7, y: cardY + 0.25, w: 0.5, h: 0.4,
        fontFace: "Georgia", fontSize: 16, bold: true, color: AMBER,
        align: "right", margin: 0
      });
      s.addText(c.title, {
        x: x + 0.25, y: cardY + 0.95, w: cardW - 0.5, h: 0.7,
        fontFace: "Georgia", fontSize: 15, bold: true, color: NAVY, margin: 0
      });
      s.addText(c.body, {
        x: x + 0.25, y: cardY + 1.65, w: cardW - 0.5, h: cardH - 1.85,
        fontFace: "Calibri", fontSize: 12, color: TEXT, margin: 0,
        lineSpacingMultiple: 1.3
      });
    });

    s.addText(
      "The bank generates this at decision time, not when someone complains. Contestation becomes deterministic — sub-second — without re-querying the original model.",
      { x: 0.7, y: 6.55, w: 11.9, h: 0.7, fontFace: "Calibri", fontSize: 12,
        color: MUTED, italic: true, align: "center", margin: 0 }
    );
  }

  // ============================================================
  // SLIDE 4 — Worked Example: Indian retail loan
  // ============================================================
  {
    const s = pres.addSlide();
    s.background = { color: BG };

    s.addText("Worked Example", {
      x: 0.7, y: 0.5, w: 8, h: 0.6, fontFace: "Georgia", fontSize: 32,
      bold: true, color: NAVY, margin: 0
    });
    s.addText("Personal loan rejection · Indian retail context", {
      x: 0.7, y: 1.05, w: 12, h: 0.4, fontFace: "Calibri", fontSize: 14,
      color: MUTED, italic: true, margin: 0
    });

    // Customer profile chip
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.7, y: 1.65, w: 11.9, h: 0.65,
      fill: { color: NAVY }, line: { color: NAVY }
    });
    s.addText([
      { text: "Customer: ", options: { bold: true, color: AMBER } },
      { text: "Loan ₹3,00,000  ·  CIBIL 720  ·  FOIR 52%  ·  Tenure 14 mo  ·  Existing EMIs ₹18,500/mo", options: { color: WHITE } }
    ], {
      x: 1.0, y: 1.65, w: 11.5, h: 0.65, fontFace: "Calibri", fontSize: 14,
      margin: 0, valign: "middle"
    });

    // Two columns: Today vs RegContest
    const colY = 2.55, colH = 4.3, leftX = 0.7, rightX = 6.95, colW = 5.65;

    // LEFT — Today
    s.addShape(pres.shapes.RECTANGLE, {
      x: leftX, y: colY, w: colW, h: colH,
      fill: { color: CARD }, line: { color: CARD }
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: leftX, y: colY, w: colW, h: 0.55,
      fill: { color: RED }, line: { color: RED }
    });
    s.addImage({ data: icoX, x: leftX + 0.2, y: colY + 0.1, w: 0.35, h: 0.35 });
    s.addText("TODAY", {
      x: leftX + 0.65, y: colY + 0.05, w: 4, h: 0.45,
      fontFace: "Calibri", fontSize: 14, bold: true, color: WHITE,
      charSpacing: 4, margin: 0, valign: "middle"
    });

    s.addText([
      { text: "→ ", options: { color: RED, bold: true } },
      { text: "Generic SMS: \"Application not approved.\"", options: { breakLine: true } },
      { text: " ", options: { breakLine: true } },
      { text: "→ ", options: { color: RED, bold: true } },
      { text: "Customer calls support; agent cannot see model reasons.", options: { breakLine: true } },
      { text: " ", options: { breakLine: true } },
      { text: "→ ", options: { color: RED, bold: true } },
      { text: "Grievance filed; manual review begins.", options: { breakLine: true } },
      { text: " ", options: { breakLine: true } },
      { text: "→ ", options: { color: RED, bold: true } },
      { text: "14 days later: same rejection, same opacity.", options: { breakLine: true } },
      { text: " ", options: { breakLine: true } },
      { text: "→ ", options: { color: RED, bold: true } },
      { text: "Customer never learns what to actually fix.", options: {} }
    ], {
      x: leftX + 0.3, y: colY + 0.75, w: colW - 0.6, h: colH - 0.95,
      fontFace: "Calibri", fontSize: 13, color: TEXT, margin: 0,
      lineSpacingMultiple: 1.2, valign: "top"
    });

    // RIGHT — RegContest
    s.addShape(pres.shapes.RECTANGLE, {
      x: rightX, y: colY, w: colW, h: colH,
      fill: { color: CARD }, line: { color: CARD }
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: rightX, y: colY, w: colW, h: 0.55,
      fill: { color: GREEN }, line: { color: GREEN }
    });
    s.addImage({ data: icoCheck, x: rightX + 0.2, y: colY + 0.1, w: 0.35, h: 0.35 });
    s.addText("WITH REGCONTEST", {
      x: rightX + 0.65, y: colY + 0.05, w: 4, h: 0.45,
      fontFace: "Calibri", fontSize: 14, bold: true, color: WHITE,
      charSpacing: 4, margin: 0, valign: "middle"
    });

    s.addText([
      { text: "→ ", options: { color: GREEN, bold: true } },
      { text: "Decision + artifact returned together.", options: { breakLine: true } },
      { text: " ", options: { breakLine: true } },
      { text: "→ ", options: { color: GREEN, bold: true } },
      { text: "Bound policy: internal credit clause 4.2.1 (RBI MD).", options: { breakLine: true } },
      { text: " ", options: { breakLine: true } },
      { text: "→ ", options: { color: GREEN, bold: true } },
      { text: "Cause: FOIR 52% > threshold 50%.", options: { breakLine: true } },
      { text: " ", options: { breakLine: true } },
      { text: "→ ", options: { color: GREEN, bold: true } },
      { text: "Counterfactual: reduce EMI by ₹2,500 OR document +₹4,800 income.", options: { breakLine: true } },
      { text: " ", options: { breakLine: true } },
      { text: "→ ", options: { color: GREEN, bold: true } },
      { text: "Submit evidence → re-decision in <1 second, no model re-query.", options: {} }
    ], {
      x: rightX + 0.3, y: colY + 0.75, w: colW - 0.6, h: colH - 0.95,
      fontFace: "Calibri", fontSize: 13, color: TEXT, margin: 0,
      lineSpacingMultiple: 1.2, valign: "top"
    });

    s.addText("Same decision. Same regulation. Dramatically different downstream cost.", {
      x: 0.7, y: 7.0, w: 11.9, h: 0.4, fontFace: "Calibri", fontSize: 12,
      color: MUTED, italic: true, align: "center", margin: 0
    });
  }

  // ============================================================
  // SLIDE 5 — Why this matters: Three stakeholders
  // ============================================================
  {
    const s = pres.addSlide();
    s.background = { color: BG };

    s.addText("Why It Matters", {
      x: 0.7, y: 0.5, w: 8, h: 0.6, fontFace: "Georgia", fontSize: 32,
      bold: true, color: NAVY, margin: 0
    });
    s.addText("Three stakeholders, three concrete value propositions", {
      x: 0.7, y: 1.05, w: 12, h: 0.4, fontFace: "Calibri", fontSize: 14,
      color: MUTED, italic: true, margin: 0
    });

    const groups = [
      {
        ico: icoUser,
        label: "FOR THE CUSTOMER",
        title: "Real recourse, not paperwork",
        body: "Today, the right to contest exists in law (RBI Digital Lending §6, EU AI Act Art. 86) but is slow and opaque in practice. The artifact converts contestation from \"argue with a human in 14 days\" to \"submit specific evidence, get an immediate re-decision.\""
      },
      {
        ico: icoBank,
        label: "FOR THE BANK",
        title: "Lower cost, stronger compliance",
        body: "Banks already pay heavily for grievance redressal. Most contestations become deterministic, sub-second processes. The artifact also forms a ready-made audit trail — direct evidence under SR 26-2 and RBI norms."
      },
      {
        ico: icoGavel,
        label: "FOR THE REGULATOR",
        title: "Decision-level observability",
        body: "Today regulators audit by sampling logs. With this system every decision is self-auditable because it carries its own justification. A step-change in regulatory observability without bespoke per-bank tooling."
      }
    ];

    const startY = 1.85, rowH = 1.65, gap = 0.15;
    groups.forEach((g, i) => {
      const y = startY + i * (rowH + gap);
      // Card
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.7, y, w: 11.9, h: rowH,
        fill: { color: WHITE }, line: { color: "D5DCEA", width: 1 }
      });
      // Left accent
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.7, y, w: 0.12, h: rowH,
        fill: { color: AMBER }, line: { color: AMBER }
      });
      // Icon
      s.addShape(pres.shapes.OVAL, {
        x: 1.05, y: y + 0.35, w: 0.95, h: 0.95,
        fill: { color: CARD }, line: { color: CARD }
      });
      s.addImage({ data: g.ico, x: 1.27, y: y + 0.57, w: 0.5, h: 0.5 });
      // Label
      s.addText(g.label, {
        x: 2.3, y: y + 0.25, w: 5, h: 0.35,
        fontFace: "Calibri", fontSize: 11, bold: true, color: AMBER,
        charSpacing: 4, margin: 0
      });
      // Title
      s.addText(g.title, {
        x: 2.3, y: y + 0.55, w: 9.8, h: 0.5,
        fontFace: "Georgia", fontSize: 18, bold: true, color: NAVY, margin: 0
      });
      // Body
      s.addText(g.body, {
        x: 2.3, y: y + 1.05, w: 10.0, h: rowH - 1.1,
        fontFace: "Calibri", fontSize: 12, color: TEXT,
        lineSpacingMultiple: 1.25, margin: 0, valign: "top"
      });
    });
  }

  // ============================================================
  // SLIDE 6 — How this is different (literature positioning)
  // ============================================================
  {
    const s = pres.addSlide();
    s.background = { color: BG };

    s.addText("How This Is Different", {
      x: 0.7, y: 0.5, w: 9, h: 0.6, fontFace: "Georgia", fontSize: 32,
      bold: true, color: NAVY, margin: 0
    });
    s.addText("Built on existing work — fills the one gap nobody has closed", {
      x: 0.7, y: 1.05, w: 12, h: 0.4, fontFace: "Calibri", fontSize: 14,
      color: MUTED, italic: true, margin: 0
    });

    // Comparison table
    const tableRows = [
      [
        { text: "Existing work", options: { bold: true, color: WHITE, fill: { color: NAVY }, align: "left" } },
        { text: "What it does", options: { bold: true, color: WHITE, fill: { color: NAVY }, align: "left" } },
        { text: "What's missing", options: { bold: true, color: WHITE, fill: { color: NAVY }, align: "left" } },
      ],
      [
        { text: "Sudjianto et al. 2026\n(Wells Fargo + Alan Turing)", options: { bold: true, color: NAVY, valign: "middle" } },
        { text: "Runtime governance for agentic AI in finance — telemetry, authorisation, conformance, drift, containment", options: { color: TEXT, valign: "middle" } },
        { text: "Bank-side oversight only. No customer-facing artifact.", options: { color: RED, valign: "middle", italic: true } },
      ],
      [
        { text: "MI9 / Wang et al. 2025\n(Barclays MRM)", options: { bold: true, color: NAVY, valign: "middle" } },
        { text: "Six-component runtime safety for agentic AI — agency-risk index, FSM conformance, graded containment", options: { color: TEXT, valign: "middle" } },
        { text: "No contestability component. Audit trail only.", options: { color: RED, valign: "middle", italic: true } },
      ],
      [
        { text: "Policy Cards\n(Mavračić 2025)", options: { bold: true, color: NAVY, valign: "middle" } },
        { text: "Machine-readable policy specifications with NIST / ISO / EU AI Act crosswalks", options: { color: TEXT, valign: "middle" } },
        { text: "Static policy specs, not bound to specific runtime decisions.", options: { color: RED, valign: "middle", italic: true } },
      ],
      [
        { text: "CAS\n(Contestability Assessment Score)", options: { bold: true, color: NAVY, valign: "middle" } },
        { text: "Composite score measuring how contestable a system is, across 8 properties", options: { color: TEXT, valign: "middle" } },
        { text: "Measures contestability externally; doesn't enact it inside decisions.", options: { color: RED, valign: "middle", italic: true } },
      ],
      [
        { text: "RegContest (this work)", options: { bold: true, color: WHITE, fill: { color: AMBER }, valign: "middle" } },
        { text: "Generates a structured contestability artifact at decision time, runtime-bound, with deterministic re-decisioning", options: { color: WHITE, bold: true, fill: { color: AMBER }, valign: "middle" } },
        { text: "Synthesises bank-side runtime governance with customer-side contestability.", options: { color: WHITE, fill: { color: AMBER }, valign: "middle", bold: true } },
      ],
    ];

    s.addTable(tableRows, {
      x: 0.7, y: 1.7, w: 11.9,
      colW: [2.8, 5.2, 3.9],
      rowH: [0.55, 0.95, 0.95, 0.95, 0.95, 1.0],
      fontFace: "Calibri",
      fontSize: 11,
      border: { pt: 0.5, color: "D5DCEA" },
      autoPage: false,
    });

    s.addText(
      "RegContest doesn't reinvent the wheel. It snaps the missing customer-side artifact onto the strongest current bank-side frameworks.",
      { x: 0.7, y: 7.0, w: 11.9, h: 0.4, fontFace: "Calibri", fontSize: 12,
        color: MUTED, italic: true, align: "center", margin: 0 }
    );
  }

  // ============================================================
  // SLIDE 7 — The skeptical question (anticipated objection)
  // ============================================================
  {
    const s = pres.addSlide();
    s.background = { color: BG };

    s.addText("The Obvious Question", {
      x: 0.7, y: 0.5, w: 9, h: 0.6, fontFace: "Georgia", fontSize: 32,
      bold: true, color: NAVY, margin: 0
    });
    s.addText("Anticipating what you're probably thinking", {
      x: 0.7, y: 1.05, w: 12, h: 0.4, fontFace: "Calibri", fontSize: 14,
      color: MUTED, italic: true, margin: 0
    });

    // Big quote panel
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.7, y: 1.85, w: 11.9, h: 1.5,
      fill: { color: NAVY }, line: { color: NAVY }
    });
    s.addImage({ data: icoQ, x: 1.0, y: 2.15, w: 0.7, h: 0.7 });
    s.addText("\"Isn't this just explainability with extra steps?\"", {
      x: 2.0, y: 1.85, w: 10.4, h: 1.5, fontFace: "Georgia", fontSize: 24,
      italic: true, color: WHITE, margin: 0, valign: "middle"
    });

    // Two answer cards
    const ansY = 3.85, ansH = 3.30, ansW = 5.85;
    // Left: Explainability
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.7, y: ansY, w: ansW, h: ansH,
      fill: { color: CARD }, line: { color: CARD }
    });
    s.addText("EXPLAINABILITY", {
      x: 0.95, y: ansY + 0.25, w: 5, h: 0.4, fontFace: "Calibri",
      fontSize: 12, bold: true, color: MUTED, charSpacing: 4, margin: 0
    });
    s.addText("Tells you why a decision was made.", {
      x: 0.95, y: ansY + 0.7, w: ansW - 0.5, h: 0.7,
      fontFace: "Georgia", fontSize: 18, bold: true, color: NAVY, margin: 0
    });
    s.addText([
      { text: "→ SHAP values, LIME, attention weights.\n", options: { breakLine: true } },
      { text: "→ Useful for the model engineer.\n", options: { breakLine: true } },
      { text: "→ Doesn't tell the customer ", options: {} },
      { text: "what to do next", options: { italic: true } },
      { text: ".", options: {} }
    ], {
      x: 0.95, y: ansY + 1.55, w: ansW - 0.5, h: ansH - 1.7,
      fontFace: "Calibri", fontSize: 13, color: TEXT,
      lineSpacingMultiple: 1.3, margin: 0, valign: "top"
    });

    // Right: Contestability
    const rightAnsX = 0.7 + ansW + 0.2;
    s.addShape(pres.shapes.RECTANGLE, {
      x: rightAnsX, y: ansY, w: ansW, h: ansH,
      fill: { color: NAVY }, line: { color: NAVY }
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x: rightAnsX, y: ansY, w: 0.12, h: ansH,
      fill: { color: AMBER }, line: { color: AMBER }
    });
    s.addText("CONTESTABILITY (THIS WORK)", {
      x: rightAnsX + 0.35, y: ansY + 0.25, w: 5.5, h: 0.4, fontFace: "Calibri",
      fontSize: 12, bold: true, color: AMBER, charSpacing: 4, margin: 0
    });
    s.addText("Tells you what would change it — and guarantees the change is processed correctly.", {
      x: rightAnsX + 0.35, y: ansY + 0.7, w: ansW - 0.6, h: 1.0,
      fontFace: "Georgia", fontSize: 17, bold: true, color: WHITE, margin: 0,
      lineSpacingMultiple: 1.15
    });
    s.addText([
      { text: "→ Counterfactuals + bound policies + appeal path.\n", options: { breakLine: true } },
      { text: "→ Useful for the affected customer.\n", options: { breakLine: true } },
      { text: "→ Comes with a ", options: {} },
      { text: "soundness guarantee", options: { bold: true, color: AMBER } },
      { text: " on re-decisioning.", options: {} }
    ], {
      x: rightAnsX + 0.35, y: ansY + 1.85, w: ansW - 0.6, h: ansH - 2.0,
      fontFace: "Calibri", fontSize: 13, color: ICE,
      lineSpacingMultiple: 1.3, margin: 0, valign: "top"
    });
  }

  // ============================================================
  // SLIDE 8 — Plan & Deliverables
  // ============================================================
  {
    const s = pres.addSlide();
    s.background = { color: BG };

    s.addText("Plan & Deliverables", {
      x: 0.7, y: 0.5, w: 8, h: 0.6, fontFace: "Georgia", fontSize: 32,
      bold: true, color: NAVY, margin: 0
    });
    s.addText("Six months · 25 hours/week · four phase gates", {
      x: 0.7, y: 1.05, w: 12, h: 0.4, fontFace: "Calibri", fontSize: 14,
      color: MUTED, italic: true, margin: 0
    });

    // Timeline
    const phases = [
      { wk: "Wk 1–4", title: "Foundation", body: "Reading, related-work table, schema sketch, paper outline." },
      { wk: "Wk 5–12", title: "Build core", body: "Artifact runtime, policy DSL, causal tree, re-decisioning, latency." },
      { wk: "Wk 13–20", title: "Evaluate & write", body: "Experiments, soundness statement, paper draft, OSS launch." },
      { wk: "Wk 21–24", title: "Viva", body: "Mock viva, optional provisional patent, defence." },
    ];
    const phaseW = 2.85, phaseH = 2.0, phaseGap = 0.18;
    const phaseTotalW = phases.length * phaseW + (phases.length - 1) * phaseGap;
    const phaseStartX = (SW - phaseTotalW) / 2;
    const phaseY = 1.85;

    phases.forEach((p, i) => {
      const x = phaseStartX + i * (phaseW + phaseGap);
      s.addShape(pres.shapes.RECTANGLE, {
        x, y: phaseY, w: phaseW, h: phaseH,
        fill: { color: CARD }, line: { color: CARD }
      });
      s.addShape(pres.shapes.OVAL, {
        x: x + 0.25, y: phaseY + 0.25, w: 0.5, h: 0.5,
        fill: { color: AMBER }, line: { color: AMBER }
      });
      s.addText(`${i+1}`, {
        x: x + 0.25, y: phaseY + 0.25, w: 0.5, h: 0.5,
        fontFace: "Georgia", fontSize: 18, bold: true, color: WHITE,
        align: "center", valign: "middle", margin: 0
      });
      s.addText(p.wk, {
        x: x + 0.85, y: phaseY + 0.28, w: phaseW - 1.0, h: 0.4,
        fontFace: "Calibri", fontSize: 11, bold: true, color: AMBER,
        charSpacing: 3, margin: 0
      });
      s.addText(p.title, {
        x: x + 0.25, y: phaseY + 0.85, w: phaseW - 0.5, h: 0.4,
        fontFace: "Georgia", fontSize: 16, bold: true, color: NAVY, margin: 0
      });
      s.addText(p.body, {
        x: x + 0.25, y: phaseY + 1.3, w: phaseW - 0.5, h: phaseH - 1.45,
        fontFace: "Calibri", fontSize: 11, color: TEXT,
        lineSpacingMultiple: 1.25, margin: 0, valign: "top"
      });
    });

    // Deliverables
    s.addText("Concrete deliverables", {
      x: 0.7, y: 4.15, w: 8, h: 0.4, fontFace: "Georgia", fontSize: 18,
      bold: true, color: NAVY, margin: 0
    });

    const dels = [
      { ico: icoCogs, t: "Working open-source prototype", b: "End-to-end on a banking-realistic credit dataset." },
      { ico: icoBolt, t: "Measured latency overhead", b: "Artifact generation within operational budget." },
      { ico: icoBalance, t: "Formal soundness statement", b: "Re-decisioning consistent with policy & oracle model." },
      { ico: icoBook, t: "Workshop paper submission", b: "Target: FAccT, AIES, or ICAIF." },
    ];
    const delsY = 4.7, delH = 1.05, delGap = 0.15;
    const delW = (SW - 1.4 - delGap) / 2;

    dels.forEach((d, i) => {
      const col = i % 2, row = Math.floor(i / 2);
      const x = 0.7 + col * (delW + delGap);
      const y = delsY + row * (delH + delGap);
      s.addShape(pres.shapes.RECTANGLE, {
        x, y, w: delW, h: delH,
        fill: { color: WHITE }, line: { color: "D5DCEA", width: 1 }
      });
      s.addImage({ data: d.ico, x: x + 0.25, y: y + 0.3, w: 0.45, h: 0.45 });
      s.addText(d.t, {
        x: x + 0.9, y: y + 0.15, w: delW - 1.0, h: 0.4,
        fontFace: "Georgia", fontSize: 14, bold: true, color: NAVY, margin: 0
      });
      s.addText(d.b, {
        x: x + 0.9, y: y + 0.55, w: delW - 1.0, h: 0.45,
        fontFace: "Calibri", fontSize: 11, color: TEXT, margin: 0
      });
    });

    s.addText("Grounded in RBI Digital Lending Guidelines §6 and EU AI Act Article 86.", {
      x: 0.7, y: 7.0, w: 11.9, h: 0.4, fontFace: "Calibri", fontSize: 12,
      color: MUTED, italic: true, align: "center", margin: 0
    });
  }

  // ============================================================
  // SLIDE 9 — Closing (dark)
  // ============================================================
  {
    const s = pres.addSlide();
    s.background = { color: NAVY_DEEP };

    // Motif accent
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.7, y: 0.7, w: 0.25, h: 0.25, fill: { color: AMBER }, line: { color: AMBER }
    });
    s.addText("THE ASK", {
      x: 1.1, y: 0.55, w: 6, h: 0.5, fontFace: "Calibri", fontSize: 14,
      bold: true, color: AMBER, charSpacing: 6, margin: 0
    });

    s.addText("A 6-month bet on something\nbanks will need within 18 months.", {
      x: 0.7, y: 2.1, w: 12, h: 2.0, fontFace: "Georgia", fontSize: 40,
      bold: true, color: WHITE, margin: 0, lineSpacingMultiple: 1.1
    });

    s.addText(
      "SR 26-2 (Apr 2026) explicitly puts agentic AI outside its scope, but tells banks they must still govern it. The market will need answers fast — RegContest is one of them.",
      { x: 0.7, y: 4.4, w: 12, h: 1.0, fontFace: "Calibri", fontSize: 16,
        color: ICE, italic: true, margin: 0, lineSpacingMultiple: 1.3 }
    );

    // Three asks
    const askY = 5.85;
    const asks = [
      "Approve the topic & scope",
      "Confirm guide alignment",
      "Flag any blind spots I've missed",
    ];
    const askW = 3.9, askGap = 0.15;
    asks.forEach((a, i) => {
      const x = 0.7 + i * (askW + askGap);
      s.addShape(pres.shapes.RECTANGLE, {
        x, y: askY, w: askW, h: 0.85,
        fill: { color: NAVY }, line: { color: AMBER, width: 1 }
      });
      s.addImage({ data: icoCheck, x: x + 0.25, y: askY + 0.25, w: 0.35, h: 0.35 });
      s.addText(a, {
        x: x + 0.75, y: askY, w: askW - 0.85, h: 0.85,
        fontFace: "Calibri", fontSize: 13, bold: true, color: WHITE,
        valign: "middle", margin: 0
      });
    });

    // Footer
    s.addShape(pres.shapes.LINE, {
      x: 0.7, y: 7.05, w: 1.2, h: 0, line: { color: AMBER, width: 2 }
    });
    s.addText("Thank you  ·  Questions welcome", {
      x: 0.7, y: 7.15, w: 8, h: 0.35, fontFace: "Calibri", fontSize: 12,
      color: ICE, margin: 0
    });
  }

  await pres.writeFile({ fileName: "/home/claude/regcontest/RegContest_Zeroth_Review.pptx" });
  console.log("DECK BUILT");
})().catch(e => { console.error(e); process.exit(1); });
