# -*- coding: utf-8 -*-
"""Hand-laid SVG design kit for the report diagrams, matching the approved
reference mock exactly: title block, tinted primary/exception bands, white
process cards with circular number badges and line icons, person-icon entity
cards, gold cylinder stores, solid-blue / dashed-red / dashed-blue flow
coding, and a boxed legend with shape samples.

Rendered to PNG at 2x by headless Chrome/Edge (see svgdiagrams.render_html).
"""

NAVY = "#16325C"
ROYAL = "#1A56B0"
RED = "#C62828"
DARKRED = "#8E1B1B"
INK = "#1F2430"
GRAY = "#4A5568"
BAND_BLUE = "#E9F1FC"
BAND_BLUE_BORDER = "#A9C7F0"
BAND_RED = "#FCE9E7"
BAND_RED_BORDER = "#F2BDB6"
GOLD_FILL = "#FBF3D9"
GOLD_BORDER = "#C9A23A"
FONT = "'Segoe UI', Arial, sans-serif"


def header(w, h):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{2*w}" height="{2*h}" '
            f'viewBox="0 0 {w} {h}" font-family="{FONT}">'
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="#FFFFFF"/>'
            '<defs>'
            f'<marker id="ab" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" '
            f'markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{ROYAL}"/></marker>'
            f'<marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" '
            f'markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{RED}"/></marker>'
            f'<marker id="an" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" '
            f'markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{NAVY}"/></marker>'
            '</defs>')


def title(cx, main, sub):
    return (f'<text x="{cx}" y="42" text-anchor="middle" font-size="33.6" '
            f'font-weight="800" fill="{NAVY}" letter-spacing="0.5">{main}</text>'
            f'<text x="{cx}" y="76" text-anchor="middle" font-size="23.5" '
            f'font-weight="600" fill="#3D5A80">{sub}</text>')


def band(x, y, w, h, label, kind="blue", label_pos="top"):
    fill, border, color = ((BAND_BLUE, BAND_BLUE_BORDER, ROYAL) if kind == "blue"
                          else (BAND_RED, BAND_RED_BORDER, RED))
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" '
         f'fill="{fill}" stroke="{border}" stroke-width="1.5"/>')
    if label_pos == "top":
        s += (f'<text x="{x + w/2}" y="{y + 27}" text-anchor="middle" font-size="19.0" '
              f'font-weight="800" fill="{color}" letter-spacing="0.8">{label}</text>')
    else:  # bottom-left, like the mock's exception band
        s += (f'<text x="{x + 24}" y="{y + h - 20}" font-size="19.0" '
              f'font-weight="800" fill="{color}" letter-spacing="0.8">{label}</text>')
    return s


# ----------------------------- icons (24x24 viewbox, stroke style) -----------
def _icon(paths, x, y, size, color, sw=1.9):
    sc = size / 24.0
    return (f'<g transform="translate({x},{y}) scale({sc})" fill="none" '
            f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" '
            f'stroke-linejoin="round">{paths}</g>')


def ic_person(x, y, size, color=NAVY):
    return _icon('<circle cx="12" cy="8" r="3.6"/>'
                 '<path d="M4.5,20.5 C4.5,15.5 8,13.5 12,13.5 C16,13.5 19.5,15.5 19.5,20.5"/>',
                 x, y, size, color)


def ic_shield(x, y, size, color=NAVY):
    return _icon('<path d="M12,2.5 L20,5.5 L20,11 C20,16.5 16.5,20 12,21.8 '
                 'C7.5,20 4,16.5 4,11 L4,5.5 Z"/>'
                 '<path d="M8.5,11.5 L11,14 L15.5,9"/>', x, y, size, color)


def ic_chart(x, y, size, color=NAVY):
    return _icon('<path d="M3.5,4 L3.5,20.5 L20.5,20.5"/>'
                 '<path d="M6.5,16 L10.5,11 L13.5,13.5 L19,6.5"/>'
                 '<circle cx="10.5" cy="11" r="1.1" fill="currentColor"/>'
                 '<circle cx="13.5" cy="13.5" r="1.1"/>', x, y, size, color)


def ic_cube(x, y, size, color=NAVY):
    return _icon('<path d="M12,2.8 L20.5,7.4 L20.5,16.6 L12,21.2 L3.5,16.6 L3.5,7.4 Z"/>'
                 '<path d="M3.5,7.4 L12,12 L20.5,7.4"/>'
                 '<path d="M12,12 L12,21.2"/>', x, y, size, color)


def ic_refresh(x, y, size, color=NAVY):
    return _icon('<path d="M19.5,9 A8.2,8.2 0 0,0 5.5,7 L4,9"/>'
                 '<path d="M4,4.5 L4,9 L8.5,9"/>'
                 '<path d="M4.5,15 A8.2,8.2 0 0,0 18.5,17 L20,15"/>'
                 '<path d="M20,19.5 L20,15 L15.5,15"/>', x, y, size, color)


def ic_warning(x, y, size, color=RED):
    return _icon('<path d="M12,3.5 L21.5,20 L2.5,20 Z"/>'
                 '<path d="M12,9.5 L12,14.5"/>'
                 '<circle cx="12" cy="17.2" r="0.6" fill="currentColor"/>',
                 x, y, size, color)


def ic_db(x, y, size, color="#C07F13"):
    return _icon('<ellipse cx="12" cy="5.5" rx="7.5" ry="2.8"/>'
                 '<path d="M4.5,5.5 L4.5,18.5 C4.5,20 7.9,21.2 12,21.2 '
                 'C16.1,21.2 19.5,20 19.5,18.5 L19.5,5.5"/>'
                 '<path d="M4.5,10 C4.5,11.5 7.9,12.7 12,12.7 C16.1,12.7 19.5,11.5 19.5,10"/>'
                 '<path d="M4.5,14.2 C4.5,15.7 7.9,16.9 12,16.9 C16.1,16.9 19.5,15.7 19.5,14.2"/>',
                 x, y, size, color)


def ic_list(x, y, size, color=NAVY):
    return _icon('<path d="M8,6 L20,6 M8,12 L20,12 M8,18 L20,18"/>'
                 '<circle cx="4.5" cy="6" r="1"/><circle cx="4.5" cy="12" r="1"/>'
                 '<circle cx="4.5" cy="18" r="1"/>', x, y, size, color)


def ic_check(x, y, size, color=NAVY):
    return _icon('<circle cx="12" cy="12" r="9"/>'
                 '<path d="M7.5,12.5 L10.5,15.5 L16.5,8.5"/>', x, y, size, color)


def ic_badge(x, y, size, color=NAVY):
    return _icon('<circle cx="12" cy="9" r="5.5"/>'
                 '<path d="M8.5,13.5 L7,21 L12,18 L17,21 L15.5,13.5"/>', x, y, size, color)


def ic_lock(x, y, size, color=NAVY):
    return _icon('<rect x="5" y="10.5" width="14" height="10" rx="2"/>'
                 '<path d="M8,10.5 L8,7.5 A4,4 0 0,1 16,7.5 L16,10.5"/>'
                 '<circle cx="12" cy="15.5" r="1.4"/>', x, y, size, color)


def ic_doc(x, y, size, color=NAVY):
    return _icon('<path d="M6,2.8 L14.5,2.8 L19,7.3 L19,21.2 L6,21.2 Z"/>'
                 '<path d="M14.5,2.8 L14.5,7.3 L19,7.3"/>'
                 '<path d="M9,12 L16,12 M9,15.5 L16,15.5"/>', x, y, size, color)


def ic_scale(x, y, size, color=NAVY):
    return _icon('<path d="M12,4 L12,20"/><path d="M7,20 L17,20"/>'
                 '<path d="M4,7 L20,7"/>'
                 '<path d="M6.5,7 L4,12.5 A2.8,2.5 0 0,0 9,12.5 Z"/>'
                 '<path d="M17.5,7 L15,12.5 A2.8,2.5 0 0,0 20,12.5 Z"/>',
                 x, y, size, color)


def ic_tree(x, y, size, color=NAVY):
    return _icon('<circle cx="12" cy="5" r="2.2"/><circle cx="6" cy="18" r="2.2"/>'
                 '<circle cx="18" cy="18" r="2.2"/>'
                 '<path d="M12,7.2 L12,11 M12,11 L6,15.8 M12,11 L18,15.8"/>',
                 x, y, size, color)


def ic_people(x, y, size, color=NAVY):
    return _icon('<circle cx="9" cy="8.5" r="3"/>'
                 '<path d="M3,20 C3,16 6,14.4 9,14.4 C12,14.4 15,16 15,20"/>'
                 '<circle cx="16.5" cy="9" r="2.4"/>'
                 '<path d="M16.5,14 C19.5,14 21.5,15.8 21.5,19"/>', x, y, size, color)


# ----------------------------- cards -----------------------------------------
def process_card(x, y, w, h, num, icon_fn, lines, accent=ROYAL, border=NAVY,
                 badge_fill="#1A4FA3", fs=18.5):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#FFFFFF" '
         f'stroke="{border}" stroke-width="2"/>')
    if num is not None:
        s += (f'<circle cx="{x + 26}" cy="{y + 26}" r="17" fill="{badge_fill}"/>'
              f'<text x="{x + 26}" y="{y + 32.5}" text-anchor="middle" font-size="15.7" '
              f'font-weight="800" fill="#FFFFFF">{num}</text>')
    icon_size = 45
    s += icon_fn(x + w/2 - icon_size/2, y + 18, icon_size,
                 RED if border == RED else accent)
    ty = y + 18 + icon_size + 20
    for i, ln in enumerate(lines):
        s += (f'<text x="{x + w/2}" y="{ty + i*22}" text-anchor="middle" '
              f'font-size="{fs}" font-weight="700" fill="{INK}">{ln}</text>')
    return s


def entity_card(x, y, w, h, lines, color=NAVY, fs=18.5):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#FFFFFF" '
         f'stroke="{color}" stroke-width="2"/>')
    n = len(lines)
    icon_size = 34
    icon_y = y + (h - icon_size - 8 - n*21) / 2
    s += ic_person(x + w/2 - icon_size/2, icon_y, icon_size, color)
    ty = icon_y + icon_size + 20
    for i, ln in enumerate(lines):
        s += (f'<text x="{x + w/2}" y="{ty + i*21}" text-anchor="middle" '
              f'font-size="{fs}" font-weight="700" fill="{color}">{ln}</text>')
    return s


def store(x, y, w, h, sid, name):
    ry = 14
    body_top = y + ry
    body_bot = y + h - ry
    s = (f'<path d="M{x},{body_top} L{x},{body_bot} A{w/2},{ry} 0 0,0 {x+w},{body_bot} '
         f'L{x+w},{body_top}" fill="{GOLD_FILL}" stroke="{GOLD_BORDER}" stroke-width="1.8"/>'
         f'<ellipse cx="{x + w/2}" cy="{body_top}" rx="{w/2}" ry="{ry}" '
         f'fill="{GOLD_FILL}" stroke="{GOLD_BORDER}" stroke-width="1.8"/>')
    cy = y + h/2 + 4
    s += ic_db(x + 22, cy - 26, 29)
    s += (f'<text x="{x + 58}" y="{cy - 4}" font-size="19.0" font-weight="800" '
          f'fill="{INK}">{sid}</text>'
          f'<text x="{x + 22}" y="{cy + 20}" font-size="17.4" font-weight="600" '
          f'fill="{INK}">{name}</text>')
    return s


# ----------------------------- connectors ------------------------------------
def flow(points, style="blue", width=2.6):
    """points: [(x,y),...]; style: blue | reddash | bluedash | red."""
    d = "M" + " L".join(f"{x},{y}" for x, y in points)
    if style == "blue":
        return f'<path d="{d}" fill="none" stroke="{ROYAL}" stroke-width="{width}" marker-end="url(#ab)"/>'
    if style == "red":
        return f'<path d="{d}" fill="none" stroke="{RED}" stroke-width="{width}" marker-end="url(#ar)"/>'
    if style == "reddash":
        return (f'<path d="{d}" fill="none" stroke="{RED}" stroke-width="2.2" '
                f'stroke-dasharray="8,6" marker-end="url(#ar)"/>')
    if style == "bluedash":
        return (f'<path d="{d}" fill="none" stroke="{ROYAL}" stroke-width="2.2" '
                f'stroke-dasharray="7,6" marker-end="url(#ab)"/>')
    raise ValueError(style)


def bidir_dash(x, y1, y2):
    """Vertical dashed blue store-access line with arrowheads both ends."""
    return (f'<path d="M{x},{y1+9} L{x},{y2-9}" fill="none" stroke="{ROYAL}" '
            f'stroke-width="2.2" stroke-dasharray="7,6" '
            f'marker-start="url(#ab)" marker-end="url(#ab)"/>')


def label(x, y, lines, anchor="middle", fs=17.4, color=GRAY, weight=600):
    return "".join(
        f'<text x="{x}" y="{y + i*20}" text-anchor="{anchor}" font-size="{fs}" '
        f'font-weight="{weight}" fill="{color}">{ln}</text>'
        for i, ln in enumerate(lines))


# ----------------------------- legend ----------------------------------------
def legend(x, y, w, h, note=None):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#FFFFFF" '
         f'stroke="#9AA4B2" stroke-width="1.6" stroke-dasharray="7,5"/>')
    cy = y + h/2
    s += (f'<text x="{x + 28}" y="{cy + 6}" font-size="19.0" font-weight="800" '
          f'fill="{INK}" letter-spacing="1">LEGEND</text>')
    cx = x + 140
    # process sample
    s += (f'<rect x="{cx}" y="{cy - 19}" width="58" height="38" rx="9" fill="#F4F8FE" '
          f'stroke="{NAVY}" stroke-width="1.6"/>'
          f'<rect x="{cx + 8}" y="{cy - 9}" width="28" height="18" rx="4" fill="#1A4FA3"/>'
          f'<text x="{cx + 22}" y="{cy + 4.5}" text-anchor="middle" font-size="12.3" '
          f'font-weight="800" fill="#FFF">X.X</text>')
    s += f'<text x="{cx + 68}" y="{cy + 5.5}" font-size="16.8" font-weight="600" fill="{INK}">Process</text>'
    cx += 160
    s += (f'<rect x="{cx}" y="{cy - 19}" width="52" height="38" rx="8" fill="#FFFFFF" '
          f'stroke="{NAVY}" stroke-width="1.6"/>')
    s += ic_person(cx + 15, cy - 12, 22)
    s += f'<text x="{cx + 62}" y="{cy + 5.5}" font-size="16.8" font-weight="600" fill="{INK}">External entity</text>'
    cx += 190
    s += (f'<rect x="{cx}" y="{cy - 17}" width="46" height="34" rx="7" fill="{GOLD_FILL}" '
          f'stroke="{GOLD_BORDER}" stroke-width="1.6"/>')
    s += ic_db(cx + 12, cy - 11, 21)
    s += f'<text x="{cx + 56}" y="{cy + 5.5}" font-size="16.8" font-weight="600" fill="{INK}">Data store</text>'
    cx += 165
    s += (f'<path d="M{cx},{cy} L{cx + 52},{cy}" stroke="{ROYAL}" stroke-width="2.6" '
          f'marker-end="url(#ab)"/>'
          f'<text x="{cx + 62}" y="{cy - 4}" font-size="16.8" font-weight="600" fill="{INK}">Normal flow</text>'
          f'<text x="{cx + 62}" y="{cy + 14}" font-size="14.0" fill="{GRAY}">(happy path)</text>')
    cx += 190
    s += (f'<path d="M{cx},{cy} L{cx + 52},{cy}" stroke="{RED}" stroke-width="2.2" '
          f'stroke-dasharray="8,6" marker-end="url(#ar)"/>'
          f'<text x="{cx + 62}" y="{cy - 4}" font-size="16.8" font-weight="600" fill="{INK}">Exception flow</text>'
          f'<text x="{cx + 62}" y="{cy + 14}" font-size="14.0" fill="{GRAY}">(fail closed)</text>')
    cx += 200
    s += (f'<path d="M{cx},{y + 14} L{cx},{y + h - 14}" stroke="#C6CDD6" stroke-width="1.4"/>')
    s += (f'<text x="{cx + 18}" y="{cy - 4}" font-size="15.1" font-weight="600" fill="{GRAY}">'
          'Rectangle = external entity&#160;&#160;|&#160;&#160;Rounded = process&#160;&#160;|&#160;&#160;Cylinder = data store</text>')
    if note:
        s += (f'<text x="{cx + 18}" y="{cy + 16}" font-size="15.1" font-weight="600" '
              f'fill="{ROYAL}">{note}</text>')
    return s
