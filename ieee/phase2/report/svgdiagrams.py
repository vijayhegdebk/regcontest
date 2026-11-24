# -*- coding: utf-8 -*-
"""Report diagrams as hand-laid SVG in the approved reference design,
rendered to PNG by headless Chrome/Edge at 2x. See svgkit.py for the kit."""

import os
import subprocess
import tempfile

import svgkit as K

HERE = os.path.dirname(os.path.abspath(__file__))
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


def _browser():
    for b in BROWSERS:
        if os.path.exists(b):
            return b
    raise SystemExit("no Chrome/Edge found for headless diagram rendering")


def render_svg(svg, w, h, out_png):
    # Chrome resolves a relative --screenshot path against its own working
    # directory, which silently breaks the render: always pass it absolute.
    out_png = os.path.abspath(out_png)
    html = ('<!doctype html><html><head><meta charset="utf-8"></head>'
            '<body style="margin:0;padding:0">' + svg + "</body></html>")
    fd, path = tempfile.mkstemp(suffix=".html")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(html)
    try:
        if os.path.exists(out_png):
            os.unlink(out_png)  # never let a stale file mask a failed render
        cmd = [_browser(), "--headless=new", "--disable-gpu", "--no-sandbox",
               f"--screenshot={out_png}", f"--window-size={2*w},{2*h}",
               "--hide-scrollbars", "file:///" + path.replace("\\", "/")]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if not os.path.exists(out_png):
            raise SystemExit("headless render failed:\n"
                             + (r.stderr or r.stdout or "no output")[-1500:])
    finally:
        os.unlink(path)


def entity_h(x, y, w, h, text, color=K.NAVY, fs=19.0):
    """Compact horizontal entity card: person icon left, label right."""
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#FFFFFF" '
         f'stroke="{color}" stroke-width="2"/>')
    s += K.ic_person(x + 16, y + h/2 - 13, 26, color)
    s += (f'<text x="{x + 52}" y="{y + h/2 + 6}" font-size="{fs}" '
          f'font-weight="700" fill="{color}">{text}</text>')
    return s


# ============================================================================
# Figure 3.4 - Level-1 DFD, contest-time plane (the reference mock, corrected)
# ============================================================================
def fig34(out_png):
    W, H = 1700, 950
    s = K.header(W, H)
    s += K.title(W/2, "LEVEL-1 DATA FLOW DIAGRAM", "Contest-Time Re-decisioning Plane")

    # primary band + processes
    s += K.band(320, 110, 1250, 225, "PRIMARY DECISION FLOW", "blue", "top")
    s += K.entity_card(75, 170, 130, 122, ["Customer"])
    s += K.process_card(365, 165, 196, 140, "2.1", K.ic_shield, ["Verify", "Signature"])
    s += K.process_card(690, 165, 196, 140, "2.2", K.ic_chart, ["Drift Check", "(graded)"])
    s += K.process_card(1015, 165, 200, 140, "2.3", K.ic_cube, ["Certificate +", "Box Bound Test"])
    s += K.process_card(1355, 165, 180, 140, "2.4", K.ic_refresh, ["Auto", "Re-decision"])

    s += K.flow([(205, 235), (365, 235)])
    s += K.label(285, 222, ["contestation"])
    s += K.flow([(561, 235), (690, 235)])
    s += K.label(625, 202, ["verified", "artifact"])
    s += K.flow([(886, 235), (1015, 235)])
    s += K.label(950, 202, ["valid /", "degraded"])
    s += K.flow([(1215, 235), (1355, 235)])
    s += K.label(1285, 202, ["bounds pin", "one band"])

    # stores + dashed access
    s += K.store(360, 400, 178, 96, "D1", "Artifact Store")
    s += K.store(685, 400, 178, 96, "D2", "Manifest Registry")
    s += K.bidir_dash(447, 335, 400)
    s += K.label(433, 358, ["stored artifact", "+ public key"], anchor="end")
    s += K.bidir_dash(772, 335, 400)
    s += K.label(758, 358, ["current policy /", "model versions"], anchor="end")

    # customer sink
    s += entity_h(1370, 424, 165, 62, "Customer")
    s += K.flow([(1445, 305), (1445, 424)])
    s += K.label(1458, 356, ["re-decision", "(model_invoked = false)"], anchor="start", fs=16.2)

    # exception band + escalate
    s += K.band(320, 520, 1250, 215, "EXCEPTION / ESCALATION FLOW", "red", "bottomleft")
    s += K.process_card(770, 598, 205, 118, "2.5", K.ic_warning,
                        ["Escalate", "with Findings"], border=K.RED, badge_fill=K.RED)

    s += K.flow([(550, 305), (550, 575), (830, 575), (830, 598)], "reddash")
    s += K.label(538, 530, ["signature", "invalid"], anchor="end")
    s += K.flow([(875, 305), (875, 598)], "reddash")
    s += K.label(889, 462, ["stale", "artifact"], anchor="start")
    s += K.flow([(1120, 305), (1120, 575), (918, 575), (918, 598)], "reddash")
    s += K.label(1134, 462, ["interval spans", "a cutoff"], anchor="start")

    # escalation to the credit officer
    s += entity_h(1310, 626, 205, 64, "Credit Officer", color=K.DARKRED)
    s += K.flow([(975, 658), (1310, 658)], "red")
    s += K.label(1142, 622, ["escalated case", "+ findings"], fs=16.8)

    s += K.legend(85, 790, 1530, 100,
                  note="The Customer entity is repeated for readability.")
    s += "</svg>"
    render_svg(s, W, H, out_png)




# ============================================================================
# Figure 3.3 - Level-1 DFD, decision-time plane
# ============================================================================
def fig33(out_png):
    W, H = 1900, 980
    s = K.header(W, H)
    s += K.title(W/2, "LEVEL-1 DATA FLOW DIAGRAM", "Decision-Time Plane")

    s += K.band(250, 110, 1560, 225, "PRIMARY DECISION FLOW", "blue", "top")
    s += K.entity_card(60, 170, 130, 122, ["Applicant"])
    xs = [285, 545, 805, 1065, 1325, 1585]
    cards = [
        ("1.1", K.ic_list, ["Derive", "Features"], 16.5),
        ("1.2", K.ic_shield, ["Evaluate", "Hard Clauses"], 16.5),
        ("1.3", K.ic_chart, ["Score (monotone", "ensemble)"], 15),
        ("1.4", K.ic_check, ["Apply", "Decision Rule"], 16.5),
        ("1.5", K.ic_badge, ["Build Witnesses", "+ Certificates"], 15),
        ("1.6", K.ic_lock, ["Gate, Assemble", "+ Sign"], 16.5),
    ]
    for x, (num, icon, lines, fs) in zip(xs, cards):
        s += K.process_card(x, 165, 180, 140, num, icon, lines, fs=fs)

    s += K.flow([(190, 235), (285, 235)])
    s += K.label(237, 222, ["application"], fs=13.5)
    s += K.flow([(465, 235), (545, 235)])
    s += K.label(505, 202, ["derived", "features"], fs=13.5)
    s += K.flow([(725, 235), (805, 235)])
    s += K.label(765, 188, ["clause", "outcomes", "+ features"], fs=13.0)
    s += K.flow([(985, 235), (1065, 235)])
    s += K.label(1025, 222, ["score"], fs=13.5)
    s += K.flow([(1245, 235), (1325, 235)])
    s += K.label(1285, 202, ["decision +", "band edges"], fs=13.5)
    s += K.flow([(1505, 235), (1585, 235)])
    s += K.label(1545, 202, ["witnesses +", "certificates"], fs=13.5)

    # stores
    s += K.store(505, 400, 180, 96, "D2", "Manifest Registry")
    s += K.bidir_dash(598, 335, 400)
    s += K.label(584, 358, ["manifest (features,", "clauses, bands)"], anchor="end", fs=15.1)
    s += K.store(765, 400, 180, 96, "D3", "Model Store")
    s += K.bidir_dash(855, 335, 400)
    s += K.label(841, 370, ["trained", "model"], anchor="end", fs=15.1)
    s += K.flow([(945, 448), (1415, 448), (1415, 335)], "bluedash")
    s += K.label(1180, 470, ["oracle scores for witness verification"], fs=15.1)
    s += K.store(1500, 400, 178, 96, "D1", "Artifact Store")
    s += K.flow([(1590, 335), (1590, 400)], "bluedash")
    s += K.label(1576, 362, ["append-only", "write"], anchor="end", fs=15.1)

    # applicant sink
    s += entity_h(1620, 620, 170, 62, "Applicant")
    s += K.flow([(1700, 305), (1700, 620)])
    s += K.label(1712, 566, ["decision +", "signed artifact"], anchor="start", fs=15.7)

    # exception band
    s += K.band(250, 560, 900, 190, "EXCEPTION / ESCALATION FLOW", "red", "bottomleft")
    s += entity_h(560, 620, 320, 70, "Manual Queue (Credit Officer)", color=K.DARKRED, fs=17.9)
    s += K.flow([(1740, 305), (1740, 530), (1716, 530)], "reddash")
    s += (f'<path d="M1716,530 A13,13 0 0 1 1690,530" fill="none" '
          f'stroke="{K.RED}" stroke-width="2.2" stroke-dasharray="8,6"/>')
    s += K.flow([(1690, 530), (720, 530), (720, 620)], "reddash")
    s += K.label(1240, 516, ["gate failure: routed to review"], fs=15.1)

    s += K.legend(85, 830, 1730, 100,
                  note="The Applicant entity is repeated for readability.")
    s += "</svg>"
    render_svg(s, W, H, out_png)


# ============================================================================
# Figure 3.2 - Level-0 (context) DFD
# ============================================================================
def fig32(out_png):
    W, H = 1700, 960
    s = K.header(W, H)
    s += K.title(W/2, "LEVEL-0 DATA FLOW DIAGRAM", "Context Diagram")

    s += K.entity_card(80, 280, 155, 180, ["Applicant /", "Customer"])
    s += K.process_card(610, 265, 360, 215, "0", K.ic_refresh,
                        ["RegContest Decisioning +", "Contestability Runtime"], fs=18.5)
    s += entity_h(1300, 285, 240, 80, "Credit Officer", color=K.DARKRED)
    s += entity_h(1300, 420, 240, 85, "Auditor / Regulator")

    s += K.flow([(235, 300), (610, 300)])
    s += K.label(422, 288, ["application"], fs=15.7)
    s += K.flow([(610, 345), (235, 345)])
    s += K.label(422, 333, ["decision + signed artifact"], fs=15.7)
    s += K.flow([(235, 390), (610, 390)])
    s += K.label(422, 378, ["contestation"], fs=15.7)
    s += K.flow([(610, 435), (235, 435)])
    s += K.label(422, 423, ["re-decision / escalation notice"], fs=15.7)

    s += K.flow([(970, 310), (1300, 310)], "reddash")
    s += K.label(1135, 296, ["escalated case + findings"], fs=15.7)
    s += K.flow([(1300, 350), (970, 350)])
    s += K.label(1135, 375, ["manual outcome"], fs=15.7)

    s += K.flow([(970, 445), (1300, 445)])
    s += K.label(1135, 432, ["field value + Merkle proof"], fs=15.7)
    s += K.flow([(1300, 480), (970, 478)])
    s += K.label(1135, 502, ["disclosure request"], fs=15.7)

    s += K.store(500, 640, 190, 96, "D1", "Artifact Store")
    s += K.bidir_dash(660, 480, 640)
    s += K.label(646, 545, ["signed artifacts", "(append / read)"], anchor="end", fs=15.7)
    s += K.store(830, 640, 190, 96, "D2", "Manifest Registry")
    s += K.bidir_dash(905, 480, 640)
    s += K.label(919, 545, ["manifest +", "policy versions"], anchor="start", fs=15.7)

    s += K.legend(85, 815, 1530, 100)
    s += "</svg>"
    render_svg(s, W, H, out_png)


# ============================================================================
# Figure 3.1 - system architecture (two planes)
# ============================================================================
def fig31(out_png):
    W, H = 1700, 1230
    s = K.header(W, H)
    s += K.title(W/2, "SYSTEM ARCHITECTURE", "Two-Plane Contestability Runtime")

    s += K.band(80, 105, 1540, 580, "DECISION TIME &#183; THE ONLY TIME THE MODEL MAY BE CALLED", "blue", "top")
    row1 = [
        (110, K.ic_doc, ["Application", "(loan / card-limit", "/ overdraft)"]),
        (412, K.ic_list, ["Intake + Feature", "Derivation", "(manifest-driven)"]),
        (714, K.ic_scale, ["Policy Engine", "(hard clauses)"]),
        (1016, K.ic_chart, ["Monotone Scorer", "(XGBoost / LightGBM)"]),
        (1318, K.ic_check, ["Decision Rule", "(bands)"]),
    ]
    for x, icon, lines in row1:
        s += K.process_card(x, 150, 270, 150, None, icon, lines, fs=16.2)
    for x in (380, 682, 984, 1286):
        s += K.flow([(x, 225), (x + 32, 225)])

    row2 = [
        (130, K.ic_tree, ["Causal Derivation Tree", "+ Completeness Gate"]),
        (460, K.ic_people, ["Counterfactual", "Witnesses"]),
        (790, K.ic_badge, ["Band + Box", "Certificates"]),
        (1120, K.ic_doc, ["RBI Section 6 Mapping", "+ Evidence Gate"]),
    ]
    for x, icon, lines in row2:
        s += K.process_card(x, 345, 300, 120, None, icon, lines, fs=16.2)

    # scorer feeds the certificates; the decision rule feeds the assembler
    s += K.flow([(1151, 300), (1151, 322), (940, 322), (940, 345)])
    s += K.label(1058, 318, ["verified scores"], fs=15.1)
    s += K.flow([(1453, 300), (1453, 520)])
    s += K.label(1465, 400, ["decision"], anchor="start", fs=15.1)

    # assembler
    s += (f'<rect x="240" y="520" width="1220" height="110" rx="14" '
          f'fill="{K.GOLD_FILL}" stroke="{K.GOLD_BORDER}" stroke-width="2"/>')
    s += K.ic_lock(272, 555, 40)
    s += (f'<text x="865" y="568" text-anchor="middle" font-size="19.6" font-weight="800" '
          f'fill="{K.INK}">Artifact Assembler:&#160;&#160;gates, Merkle commitment, Ed25519 signature</text>'
          f'<text x="865" y="597" text-anchor="middle" font-size="17.4" font-weight="600" '
          f'fill="{K.INK}">&#8594; signed contestability artifact (cutoff-free)</text>')
    for cx in (280, 610, 940, 1270):
        s += K.flow([(cx, 465), (cx, 520)])

    s += K.band(80, 740, 1540, 330, "CONTEST TIME &#183; NO MODEL ACCESS", "blue", "top")
    s += K.flow([(850, 630), (850, 830)], "blue", width=3)
    s += K.label(864, 700, ["signed artifact"], anchor="start", fs=15.7)

    s += K.entity_card(140, 820, 230, 160, ["Customer Contestation", "(proposed changes)"], fs=16.2)
    s += K.process_card(450, 830, 540, 140, None, K.ic_refresh,
                        ["Re-decisioning Runtime:  verify signature,",
                         "drift check, certificate + box bounds"], fs=17.4)
    s += K.process_card(1090, 780, 260, 115, None, K.ic_check,
                        ["Re-decision", "(no model call)"], fs=16.8)
    s += K.process_card(1090, 925, 260, 115, None, K.ic_warning,
                        ["Escalate to", "Human Review"], border=K.RED, fs=16.8)

    s += K.flow([(370, 900), (450, 900)])
    s += K.flow([(990, 870), (1030, 870), (1030, 838), (1090, 838)])
    s += K.label(1042, 822, ["in bounds"], fs=15.1)
    s += K.flow([(990, 940), (1030, 940), (1030, 982), (1090, 982)], "reddash")
    s += K.label(1040, 1010, ["outside bounds"], fs=15.1)

    s += K.legend(85, 1105, 1530, 100)
    s += "</svg>"
    render_svg(s, W, H, out_png)


# ============================================================================
# Figure 3.5 - use case diagram
# ============================================================================
def _pill(x, y, w, h, icon_fn, text, color=K.NAVY, icolor=None):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="#FFFFFF" '
         f'stroke="{color}" stroke-width="2"/>')
    s += icon_fn(x + 34, y + h/2 - 15, 30, icolor or color)
    s += (f'<text x="{x + 84}" y="{y + h/2 + 6}" font-size="18.5" '
          f'font-weight="700" fill="{K.INK}">{text}</text>')
    return s


def fig35(out_png):
    W, H = 1500, 1060
    s = K.header(W, H)
    s += K.title(W/2, "USE CASE DIAGRAM", "Actors and Interactions")

    s += K.band(430, 115, 640, 870, "REGCONTEST", "blue", "top")
    pills = [
        (K.ic_doc, "Apply for a Credit Product", K.NAVY, None),
        (K.ic_badge, "Receive Decision + Signed Artifact", K.NAVY, None),
        (K.ic_refresh, "Contest a Decision", K.NAVY, None),
        (K.ic_check, "Receive Instant Re-decision", K.NAVY, None),
        (K.ic_warning, "Review Escalated / Refused Case", K.DARKRED, K.RED),
        (K.ic_shield, "Verify a Field by Selective Disclosure", K.NAVY, None),
    ]
    ys = [170, 295, 420, 545, 670, 795]
    for (icon, text, color, icolor), y in zip(pills, ys):
        s += _pill(490, y, 520, 92, icon, text, color, icolor)

    s += K.entity_card(110, 430, 180, 145, ["Applicant /", "Customer"])
    s += K.entity_card(1240, 550, 170, 135, ["Credit", "Officer"], color=K.DARKRED)
    s += K.entity_card(1240, 790, 170, 135, ["Auditor /", "Regulator"])

    for py in (216, 341, 466, 591):
        s += (f'<path d="M290,505 L490,{py}" stroke="{K.NAVY}" stroke-width="2.2" fill="none"/>')
    s += f'<path d="M1240,617 L1010,716" stroke="{K.DARKRED}" stroke-width="2.2" fill="none"/>'
    s += f'<path d="M1240,857 L1010,841" stroke="{K.NAVY}" stroke-width="2.2" fill="none"/>'
    s += "</svg>"
    render_svg(s, W, H, out_png)


# ============================================================================
def make_all(figdir):
    os.makedirs(figdir, exist_ok=True)
    out = {
        "architecture": os.path.join(figdir, "pes_fig31_architecture.png"),
        "dfd0": os.path.join(figdir, "pes_fig32_dfd0.png"),
        "dfd1": os.path.join(figdir, "pes_fig33_dfd1_decision.png"),
        "dfd2": os.path.join(figdir, "pes_fig34_dfd1_contest.png"),
        "usecase": os.path.join(figdir, "pes_fig35_usecase.png"),
    }
    fig31(out["architecture"])
    fig32(out["dfd0"])
    fig33(out["dfd1"])
    fig34(out["dfd2"])
    fig35(out["usecase"])
    return out



if __name__ == "__main__":
    for k, p in make_all(os.path.join(HERE, "figures")).items():
        print(k, "->", p)

