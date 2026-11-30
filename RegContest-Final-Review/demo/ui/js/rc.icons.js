/* RegContest final-review story demo -- icons.
 *
 * Every icon is a small inline SVG drawn here (24 x 24 grid, 1.8 stroke, the
 * colour of the surrounding text). No icon font, no image file, no emoji.
 *
 *   RC.icon('check')            -> Safe HTML string
 *   RC.icon('check', 'ic-lg')   -> with an extra class
 *   RC.logo()                   -> the Meridian mark
 */
(function () {
  'use strict';
  var RC = window.RC;

  function p(d) { return '<path d="' + d + '"/>'; }
  function c(cx, cy, r) { return '<circle cx="' + cx + '" cy="' + cy + '" r="' + r + '"/>'; }
  function r(x, y, w, h, rx) { return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + (rx || 0) + '"/>'; }

  var ICONS = {
    // ---- actors
    user: c(12, 8, 3.6) + p('M5 20c0-3.6 3.1-6 7-6s7 2.4 7 6'),
    bank: p('M3.2 9.6 12 4l8.8 5.6') + p('M3.6 9.8h16.8') + p('M5.8 10v7.6') + p('M9.9 10v7.6') + p('M14.1 10v7.6') + p('M18.2 10v7.6') + p('M3.2 20h17.6'),
    shield: p('M12 3l7 2.8v5.4c0 4.4-2.9 7.7-7 9.3-4.1-1.6-7-4.9-7-9.3V5.8L12 3z') + p('M8.8 11.9l2.3 2.3 4.2-4.6'),
    officer: r(4, 5, 16, 14, 2) + c(9.4, 10.8, 2) + p('M6.4 16c.5-1.6 1.6-2.4 3-2.4s2.5.8 3 2.4') + p('M15 10h3') + p('M15 13.5h3'),
    auditor: c(10.5, 10.5, 6.2) + p('M15.2 15.2l5 5') + p('M7.9 10.7l1.8 1.8 3.1-3.4'),
    // ---- the bank's own stack
    inbox: p('M4 13l2.2-7.2A1.5 1.5 0 0 1 7.6 4.8h8.8a1.5 1.5 0 0 1 1.4 1L20 13') + p('M4 13v4.5A1.5 1.5 0 0 0 5.5 19h13a1.5 1.5 0 0 0 1.5-1.5V13h-4.5l-1 2h-5l-1-2H4z'),
    scales: p('M12 4v16') + p('M7.5 20h9') + p('M5 7h14') + p('M5 7l-2.4 5.8a2.7 2.7 0 0 0 4.8 0L5 7z') + p('M19 7l-2.4 5.8a2.7 2.7 0 0 0 4.8 0L19 7z'),
    cpu: r(6.5, 6.5, 11, 11, 1.6) + r(10, 10, 4, 4, 0.6) + p('M9.5 3.5v3') + p('M14.5 3.5v3') + p('M9.5 17.5v3') + p('M14.5 17.5v3') + p('M3.5 9.5h3') + p('M3.5 14.5h3') + p('M17.5 9.5h3') + p('M17.5 14.5h3'),
    split: p('M4 12h5.5') + p('M9.5 12l4-6H20') + p('M9.5 12l4 6H20') + p('M17.4 3.6 20 6l-2.6 2.4') + p('M17.4 15.6 20 18l-2.6 2.4'),
    // ---- what RegContest adds
    tree: r(9.5, 3, 5, 4, 1) + r(3, 17, 5, 4, 1) + r(9.5, 17, 5, 4, 1) + r(16, 17, 5, 4, 1) + p('M12 7v10') + p('M5.5 17v-2.5A2.5 2.5 0 0 1 8 12h8a2.5 2.5 0 0 1 2.5 2.5V17'),
    gate: c(12, 12, 8.5) + p('M8.2 12.3l2.6 2.6 5-5.4'),
    swap: p('M4 8h13.5') + p('M14 4.5 17.5 8 14 11.5') + p('M20 16H6.5') + p('M10 12.5 6.5 16l3.5 3.5'),
    route: c(6, 18, 2.2) + c(18, 6, 2.2) + p('M8.2 18H14a3 3 0 0 0 0-6h-4a3 3 0 0 1 0-6h5.8'),
    rosette: c(12, 9.5, 5.5) + p('M8.8 14.2 7.5 21l4.5-2.4 4.5 2.4-1.3-6.8') + p('M9.8 9.6l1.6 1.6 2.9-3.1'),
    listcheck: p('M10.5 6h9.5') + p('M10.5 12h9.5') + p('M10.5 18h9.5') + p('M3.5 6l1.4 1.4 2.6-2.6') + p('M3.5 12l1.4 1.4 2.6-2.6') + p('M3.5 18l1.4 1.4 2.6-2.6'),
    lock: r(5, 10.5, 14, 9.5, 2) + p('M8 10.5V8a4 4 0 0 1 8 0v2.5') + p('M12 14.3v2.2'),
    hash: p('M9 4 7 20') + p('M17 4l-2 16') + p('M4.5 9h16') + p('M3.5 15h16'),
    pen: p('M4 20l1-4L16.5 4.5a2.1 2.1 0 0 1 3 3L8 19l-4 1z') + p('M14.5 6.5l3 3'),
    // ---- status
    check: p('M5 12.5l4.5 4.5L19 7'),
    x: p('M6 6l12 12') + p('M18 6 6 18'),
    minus: p('M6 12h12'),
    alert: p('M12 4.5l8.5 14.5h-17L12 4.5z') + p('M12 10v4.2') + p('M12 17.1v.3'),
    stop: c(12, 12, 8.5) + p('M8.6 8.6l6.8 6.8') + p('M15.4 8.6l-6.8 6.8'),
    dot: c(12, 12, 3.2),
    // ---- arrows
    right: p('M5 12h14') + p('M13 6l6 6-6 6'),
    left: p('M19 12H5') + p('M11 6l-6 6 6 6'),
    chevR: p('M9 6l6 6-6 6'),
    chevL: p('M15 6l-6 6 6 6'),
    chevD: p('M6 9l6 6 6-6'),
    chevU: p('M6 15l6-6 6 6'),
    up: p('M12 19V5') + p('M6 11l6-6 6 6'),
    // ---- objects
    clock: c(12, 12, 8.5) + p('M12 7.5V12l3 2'),
    clip: p('M19 11.5l-7.2 7.2a4.2 4.2 0 0 1-6-6L13.5 5a2.8 2.8 0 0 1 4 4l-7.4 7.4a1.4 1.4 0 0 1-2-2L14.5 8'),
    doc: p('M7 3.5h7l4 4V19a1.5 1.5 0 0 1-1.5 1.5h-9.5A1.5 1.5 0 0 1 5.5 19V5A1.5 1.5 0 0 1 7 3.5z') + p('M14 3.5V8h4') + p('M9 12.5h6') + p('M9 16h6'),
    menu: p('M4 7h16') + p('M4 12h16') + p('M4 17h16'),
    keyboard: r(3, 6.5, 18, 11, 2) + p('M7 10.5h.4') + p('M10.4 10.5h.4') + p('M13.8 10.5h.4') + p('M17 10.5h.4') + p('M7.5 14.5h9'),
    info: c(12, 12, 8.5) + p('M12 11v5.5') + p('M12 7.6v.4'),
    refresh: p('M19.5 12a7.5 7.5 0 1 1-2.3-5.4') + p('M19.8 4.5v4.6h-4.6'),
    play: p('M8 5.5v13l10.5-6.5L8 5.5z'),
    card: r(3, 6, 18, 12.5, 2) + p('M3 10.5h18') + p('M7 15h3.5'),
    phone: r(7, 3, 10, 18, 2.2) + p('M11 18h2'),
    send: p('M4.5 12 20 4.5 15.5 20l-3.2-6.3L4.5 12z') + p('M12.3 13.7 20 4.5'),
    eye: p('M2.5 12s3.5-6.5 9.5-6.5 9.5 6.5 9.5 6.5-3.5 6.5-9.5 6.5S2.5 12 2.5 12z') + c(12, 12, 2.8),
    flask: p('M9.5 3.5h5') + p('M10.5 3.5v6L5.2 18.2a1.6 1.6 0 0 0 1.4 2.3h10.8a1.6 1.6 0 0 0 1.4-2.3L13.5 9.5v-6') + p('M8 15h8'),
    link: p('M10 14a4 4 0 0 0 5.7 0l3-3A4 4 0 0 0 13 5.3l-1.2 1.2') + p('M14 10a4 4 0 0 0-5.7 0l-3 3A4 4 0 0 0 11 18.7l1.2-1.2'),
    zap: p('M13 3 5 13.5h6L10.5 21 19 10.5h-6L13 3z'),
    list: p('M4 6.5h16') + p('M4 12h16') + p('M4 17.5h10'),
    folder: p('M3.5 7A1.5 1.5 0 0 1 5 5.5h4.2l2 2.2H19a1.5 1.5 0 0 1 1.5 1.5V17a1.5 1.5 0 0 1-1.5 1.5H5A1.5 1.5 0 0 1 3.5 17V7z'),
    sliders: p('M5 6h8') + p('M17 6h2') + c(15, 6, 2) + p('M5 12h2') + p('M11 12h8') + c(9, 12, 2) + p('M5 18h9') + p('M18 18h1') + c(16, 18, 2),
    bars: p('M5 20V11') + p('M10 20V4.5') + p('M15 20v-7') + p('M20 20V8'),
    plus: p('M12 5v14') + p('M5 12h14'),
    edit: p('M4 20h4L19 9a2.1 2.1 0 0 0-3-3L5 17v3z'),
    target: c(12, 12, 8.5) + c(12, 12, 4.5) + c(12, 12, 0.8),
    mail: r(3.5, 6, 17, 12.5, 2) + p('M4 7.5l8 6 8-6'),
    seal: c(12, 12, 7.5) + p('M12 2.6v2.2') + p('M12 19.2v2.2') + p('M2.6 12h2.2') + p('M19.2 12h2.2') + p('M5.4 5.4 7 7') + p('M17 17l1.6 1.6') + p('M5.4 18.6 7 17') + p('M17 7l1.6-1.6') + p('M8.8 12.2l2.2 2.2 4.2-4.6')
  };

  /** Stage id (from the server's pipeline) -> icon name. */
  var STAGE_ICON = {
    intake: 'inbox', policy: 'scales', scoring: 'cpu', adjudication: 'split',
    derivation_tree: 'tree', completeness_gate: 'gate', counterfactuals: 'swap', appeal_path: 'route',
    certificates: 'rosette', rbi6_mapping: 'listcheck', rbi6_gate: 'gate', commitments: 'lock',
    merkle_root: 'hash', sign: 'pen'
  };
  var CHECK_ICON = { signature: 'pen', drift: 'clock', region: 'target', policy: 'scales', bounds: 'rosette' };
  var ACTOR_ICON = { customer: 'user', bank: 'bank', regcontest: 'shield', officer: 'officer', auditor: 'auditor', all: 'bars' };

  RC.icon = function (name, cls) {
    var body = ICONS[name] || ICONS.dot;
    return RC.raw('<svg class="ic' + (cls ? ' ' + cls : '') + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" ' +
      'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">' + body + '</svg>');
  };
  RC.icon.stage = function (stageId, cls) { return RC.icon(STAGE_ICON[stageId] || 'dot', cls); };
  RC.icon.check = function (checkId, cls) { return RC.icon(CHECK_ICON[checkId] || 'dot', cls); };
  RC.icon.actor = function (actor, cls) { return RC.icon(ACTOR_ICON[actor] || 'dot', cls); };
  RC.icon.has = function (name) { return Object.prototype.hasOwnProperty.call(ICONS, name); };

  /** The Meridian mark: a globe meridian inside a rounded square. */
  RC.logo = function (cls) {
    return RC.raw('<svg class="logo' + (cls ? ' ' + cls : '') + '" viewBox="0 0 40 40" aria-hidden="true" focusable="false">' +
      '<rect x="1" y="1" width="38" height="38" rx="10" fill="#0F2447"/>' +
      '<circle cx="20" cy="20" r="11.5" fill="none" stroke="#CADCFC" stroke-width="2"/>' +
      '<ellipse cx="20" cy="20" rx="5" ry="11.5" fill="none" stroke="#CADCFC" stroke-width="2"/>' +
      '<path d="M8.5 20h23" stroke="#F2A341" stroke-width="2.4" stroke-linecap="round"/>' +
      '</svg>');
  };
})();
