/* RegContest final-review story demo -- core helpers.
 *
 * Plain browser JavaScript, no build step, no dependency. Every file in ui/js
 * attaches to the single global window.RC. Load order is fixed in index.html.
 */
(function () {
  'use strict';

  var RC = window.RC = window.RC || {};

  // ------------------------------------------------------------------ options
  var qs;
  try { qs = new URLSearchParams(window.location.search); } catch (e) { qs = new URLSearchParams(''); }

  RC.opts = {
    fast: qs.get('fast') === '1',                 // no animation delays (automated tests)
    record: qs.get('record') === '1',             // keep every API exchange in memory
    replay: qs.get('replay') === '1' || typeof window.RC_REPLAY !== 'undefined',
    notes: qs.get('notes') !== '0'                // presenter cue visible at start
  };
  RC.params = RC.opts;                            // the name rc.api.js and rc.state.js use

  /** Icons and logos are built as trusted HTML strings (see rc.icons.js). */
  RC.raw = function (html) { return String(html); };

  RC.json = {
    clone: function (v) { return v === undefined ? undefined : JSON.parse(JSON.stringify(v)); },
    /** Canonical JSON: object keys sorted, so equal request bodies compare equal. */
    canon: function canon(v) {
      if (v === null || v === undefined || typeof v !== 'object') return JSON.stringify(v === undefined ? null : v);
      if (Array.isArray(v)) return '[' + v.map(canon).join(',') + ']';
      var keys = Object.keys(v).sort(), out = [];
      for (var i = 0; i < keys.length; i++) {
        if (v[keys[i]] === undefined) continue;
        out.push(JSON.stringify(keys[i]) + ':' + canon(v[keys[i]]));
      }
      return '{' + out.join(',') + '}';
    }
  };

  // ------------------------------------------------------------------ strings
  var ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };

  RC.esc = function (value) {
    if (value === null || value === undefined) return '';
    return String(value).replace(/[&<>"']/g, function (c) { return ESC[c]; });
  };

  /** Join class names, skipping falsy entries. */
  RC.cls = function () {
    var out = [];
    for (var i = 0; i < arguments.length; i++) if (arguments[i]) out.push(arguments[i]);
    return out.join(' ');
  };

  RC.plural = function (n, one, many) { return n + ' ' + (n === 1 ? one : (many || one + 's')); };

  // ------------------------------------------------------------------- timing
  RC.delay = function (ms) {
    if (RC.opts.fast || !ms) return Promise.resolve();
    return new Promise(function (resolve) { window.setTimeout(resolve, ms); });
  };

  /** A real pause even in fast mode (used only where the DOM must settle). */
  RC.frame = function () {
    return new Promise(function (resolve) {
      window.requestAnimationFrame(function () { resolve(); });
    });
  };

  // --------------------------------------------------------------- formatting
  var fmt = RC.fmt = {};

  /** Indian digit grouping: 62,000 ; 1,45,000 ; 12,50,000. */
  fmt.inr = function (n) {
    if (n === null || n === undefined || n === '' || !isFinite(n)) return '';
    var num = Number(n);
    var neg = num < 0;
    var abs = Math.abs(num);
    var whole = Math.floor(abs + 1e-9);
    var frac = Math.round((abs - whole) * 100);
    if (frac === 100) { whole += 1; frac = 0; }
    var s = String(whole);
    if (s.length > 3) {
      var last3 = s.slice(-3);
      var rest = s.slice(0, -3).replace(/\B(?=(\d{2})+(?!\d))/g, ',');
      s = rest + ',' + last3;
    }
    if (frac) s += '.' + (frac < 10 ? '0' + frac : String(frac));
    return (neg ? '-' : '') + s;
  };

  fmt.rs = function (n) { return 'Rs. ' + fmt.inr(n); };

  fmt.score = function (x) {
    if (x === null || x === undefined || !isFinite(x)) return 'none';
    return Number(x).toFixed(3);
  };

  fmt.cut = function (x) { return Number(x).toFixed(2); };

  fmt.pct1 = function (x) {
    if (x === null || x === undefined || !isFinite(x)) return '';
    return (Number(x) * 100).toFixed(1) + '%';
  };

  /** Stage timings: "<0.1 ms", "1.7 ms", "11.4 ms", "83 ms". */
  fmt.ms = function (x) {
    if (x === null || x === undefined || !isFinite(x)) return '';
    var v = Number(x);
    if (v < 0.1) return '<0.1 ms';
    if (v < 20) return v.toFixed(1) + ' ms';
    return Math.round(v) + ' ms';
  };

  /** Re-decision latency: two decimals below 10 ms ("0.65 ms"). */
  fmt.msFine = function (x) {
    if (x === null || x === undefined || !isFinite(x)) return '';
    var v = Number(x);
    if (v < 10) return v.toFixed(2) + ' ms';
    if (v < 100) return v.toFixed(1) + ' ms';
    return Math.round(v) + ' ms';
  };

  /** Seconds for the slow path (zero-knowledge proof): "0.59 s". */
  fmt.sec = function (ms) {
    if (ms === null || ms === undefined || !isFinite(ms)) return '';
    return (Number(ms) / 1000).toFixed(2) + ' s';
  };

  fmt.kib = function (bytes) {
    if (bytes === null || bytes === undefined || !isFinite(bytes)) return '';
    return (Number(bytes) / 1024).toFixed(1) + ' KiB';
  };

  var MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  /** "24 Nov 2026" from an ISO timestamp (UTC, as the server issued it). */
  fmt.day = function (iso) {
    var d = new Date(iso);
    if (isNaN(d.getTime())) return String(iso || '');
    return d.getUTCDate() + ' ' + MONTHS[d.getUTCMonth()] + ' ' + d.getUTCFullYear();
  };

  /** "24 Nov 2026, 19:48 UTC". */
  fmt.stamp = function (iso) {
    var d = new Date(iso);
    if (isNaN(d.getTime())) return String(iso || '');
    var hh = d.getUTCHours(), mm = d.getUTCMinutes();
    return fmt.day(iso) + ', ' + (hh < 10 ? '0' : '') + hh + ':' + (mm < 10 ? '0' : '') + mm + ' UTC';
  };

  fmt.clock = function (seconds) {
    var s = Math.max(0, Math.floor(seconds));
    var m = Math.floor(s / 60);
    var r = s % 60;
    return m + ':' + (r < 10 ? '0' : '') + r;
  };

  fmt.hashShort = function (hex, n) {
    if (!hex) return '';
    var s = String(hex);
    var k = n || 8;
    return s.length > k * 2 + 1 ? s.slice(0, k) + '…' + s.slice(-4) : s;
  };

  // ------------------------------------------------------- product vocabulary
  // Short labels for compact places (chips, trees, queue rows). The long labels
  // of the application form come from the server (bootstrap.form_fields).
  var SHORT_LABEL = {
    monthly_income: 'Monthly income',
    existing_emi_monthly: 'Existing EMIs',
    requested_emi: 'Requested EMI',
    cibil_score: 'CIBIL score',
    employment_tenure_months: 'Time in current job',
    foir: 'FOIR'
  };

  var NOUN = {
    monthly_income: 'documented monthly income',
    existing_emi_monthly: 'existing EMIs',
    requested_emi: 'requested EMI',
    cibil_score: 'CIBIL score',
    employment_tenure_months: 'time in current job'
  };

  var REASON_CODE = {
    monthly_income: 'Income insufficient for amount requested',
    existing_emi_monthly: 'Level of existing obligations',
    requested_emi: 'Amount requested',
    cibil_score: 'Credit score',
    employment_tenure_months: 'Length of employment'
  };

  // The paths a contest can take, in the words each audience reads.
  var KIND = {
    approved: { tone: 'ok', verdict: 'APPROVED', sub: 'guaranteed by the signed certificates',
      queue: 'approved from the artifact', customer: '' },
    rejected_bound: { tone: 'bad', verdict: 'REJECTED', sub: 'guaranteed: this change is provably not enough',
      queue: 'rejected from the artifact',
      customer: 'Your signed decision record proves that the score stays below the bank\'s cutoff even with this change.' },
    rejected_policy: { tone: 'bad', verdict: 'REJECTED', sub: 'certain: the hard policy clause is still violated',
      queue: 'rejected by the hard policy clause',
      customer: 'With this change your obligations would still be above the bank\'s limit, which declines the application on its own.' },
    review_band: { tone: 'warn', verdict: 'MANUAL REVIEW', sub: 'the proven score range lies between the two cutoffs',
      queue: 'the proven score range lies between the cutoffs',
      customer: 'The proven score lies in the band where a loan officer decides.' },
    esc_bounds: { tone: 'warn', verdict: 'ESCALATED', sub: 'to a loan officer: the signed bounds do not pin a decision band',
      queue: 'the signed score bounds do not pin a decision band',
      customer: 'Your signed decision record cannot prove the outcome of this change either way, so a loan officer has to run the full assessment.' },
    esc_stale: { tone: 'warn', verdict: 'ESCALATED', sub: 'to a loan officer: the artifact is stale and is not replayed',
      queue: 'the artifact is stale after a policy change',
      customer: 'The bank\'s policy has changed since your decision record was issued, so it is not used to re-decide automatically.' },
    esc_region: { tone: 'warn', verdict: 'ESCALATED', sub: 'to a loan officer: the change is outside the re-decidable region',
      queue: 'the change is outside the re-decidable region',
      customer: 'This kind of change is not covered by your signed decision record.' },
    esc_signature: { tone: 'warn', verdict: 'ESCALATED', sub: 'to a loan officer: the artifact signature did not verify',
      queue: 'the artifact signature did not verify',
      customer: 'The decision record could not be verified.' },
    esc_other: { tone: 'warn', verdict: 'ESCALATED', sub: 'to a loan officer',
      queue: 'the runtime could not decide', customer: 'This could not be decided automatically.' }
  };

  RC.words = {
    short: function (feature) { return SHORT_LABEL[feature] || String(feature); },
    noun: function (feature) { return NOUN[feature] || String(feature); },
    reasonCode: function (feature) { return REASON_CODE[feature] || String(feature); },
    unit: function (feature) {
      var fields = (RC.boot && RC.boot.form_fields) || [];
      for (var i = 0; i < fields.length; i++) if (fields[i].feature === feature) return fields[i].unit;
      return null;
    },
    field: function (feature) {
      var fields = (RC.boot && RC.boot.form_fields) || [];
      for (var i = 0; i < fields.length; i++) if (fields[i].feature === feature) return fields[i];
      return null;
    },
    /** A feature value the way a customer would read it. */
    value: function (feature, v) {
      if (v === null || v === undefined || v === '') return 'not stated';
      var unit = RC.words.unit(feature);
      if (unit === 'inr') return fmt.rs(v);
      if (unit === 'months') return fmt.inr(v) + (Number(v) === 1 ? ' month' : ' months');
      if (unit === 'score') return String(Math.round(Number(v) * 100) / 100);
      if (feature === 'foir') return Number(v).toFixed(3);
      return String(v);
    },
    /** Customer wording, upper-case verdict and tone of a decision or contest result. */
    decision: function (d) {
      if (d === 'approved') return { label: 'Approved', upper: 'APPROVED', tone: 'ok' };
      if (d === 'rejected') return { label: 'Not approved', upper: 'REJECTED', tone: 'bad' };
      if (d === 'manual_review') return { label: 'Under review by a loan officer', upper: 'MANUAL REVIEW', tone: 'warn' };
      if (d === 'escalated') return { label: 'With a loan officer', upper: 'ESCALATED', tone: 'warn' };
      return { label: String(d || ''), upper: String(d || '').toUpperCase(), tone: 'warn' };
    },
    pretty: function (feature) {
      var s = String(feature || '').replace(/_/g, ' ');
      return s.charAt(0).toUpperCase() + s.slice(1);
    },
    /** One proposed change, compactly: "Existing EMIs Rs. 14,000 to Rs. 9,800". */
    changeShort: function (ch) {
      var known = !!SHORT_LABEL[ch.feature];
      var name = known ? SHORT_LABEL[ch.feature] : RC.words.pretty(ch.feature);
      if (!known) return name + ' (not an input of this product)';
      var from = (ch.from === null || ch.from === undefined) ? '' : RC.words.value(ch.feature, ch.from) + ' to ';
      return name + ' ' + from + RC.words.value(ch.feature, ch.to);
    },
    /** Which path a contest took through the runtime, from the server's checks. */
    contestKind: function (res) {
      if (!res) return 'esc_other';
      var checks = res.checks || [], failed = null, i;
      for (i = 0; i < checks.length; i++) if (checks[i].status === 'fail') { failed = checks[i]; break; }
      if (res.result === 'approved') return 'approved';
      if (res.result === 'rejected') return (failed && failed.id === 'policy') ? 'rejected_policy' : 'rejected_bound';
      if (res.result === 'manual_review') return 'review_band';
      if (failed && failed.id === 'drift') return 'esc_stale';
      if (failed && failed.id === 'region') return 'esc_region';
      if (failed && failed.id === 'bounds') return 'esc_bounds';
      if (failed && failed.id === 'signature') return 'esc_signature';
      return 'esc_other';
    },
    kindOf: function (kind) { return KIND[kind] || KIND.esc_other; },
    /** A contest's `reason`, as returned by the slice, written for people: a
     *  Python-style list such as ['clause_threshold_drift', 'policy_bundle_drift']
     *  becomes "clause threshold drift; policy bundle drift". Display only: the
     *  stored response is never changed. */
    reason: function (text) {
      if (text === null || text === undefined) return '';
      return String(text).replace(/\[\s*((?:'[^'\[\]]*'|"[^"\[\]]*")(?:\s*,\s*(?:'[^'\[\]]*'|"[^"\[\]]*"))*)\s*\]/g, function (all, items) {
        var list = items.match(/'[^']*'|"[^"]*"/g) || [];
        return list.map(function (q) { return q.slice(1, -1).replace(/_/g, ' '); }).join('; ');
      });
    },
    /** Why an application with no artifact is in the officer's queue. */
    refusalWhy: function (res) {
      return (res && res.gate === 'completeness')
        ? 'the derivation tree does not account for every input, so no artifact and no automatic decision is allowed'
        : 'no verified way to reverse the rejection exists, so no automatic rejection is allowed';
    },
    /** The bank's own policy clause, as the page names it. (The slice carries a
     *  placeholder regulator label for it, which the page does not print.) */
    clauseSource: function (clauseId) { return 'Bank credit policy · clause ' + String(clauseId || ''); },
    kind: function (res) { return RC.words.kindOf(RC.words.contestKind(res)); },
    decisionUpper: function (d) {
      if (d === 'approved') return 'APPROVED';
      if (d === 'rejected') return 'REJECTED';
      if (d === 'manual_review') return 'MANUAL REVIEW';
      if (d === 'escalated') return 'ESCALATED';
      return String(d || '').toUpperCase();
    },
    tone: function (d) {
      if (d === 'approved') return 'ok';
      if (d === 'rejected') return 'bad';
      return 'warn';
    }
  };

  // -------------------------------------------------------------------- icons
  // Small line icons drawn for this demo (24 x 24, stroke = currentColor).
  var ICON = {
    check: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    cross: '<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>',
    stop: '<circle cx="12" cy="12" r="8.5"/><path d="M8 12h8"/>',
    dash: '<path d="M7 12h10"/>',
    dot: '<circle cx="12" cy="12" r="3.2" fill="currentColor" stroke="none"/>',
    arrowRight: '<path d="M5 12h14M13 6l6 6-6 6"/>',
    arrowLeft: '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    arrowUp: '<path d="M12 19V5M6 11l6-6 6 6"/>',
    arrowDown: '<path d="M12 5v14M6 13l6 6 6-6"/>',
    chevronRight: '<path d="M9 6l6 6-6 6"/>',
    chevronDown: '<path d="M6 9l6 6 6-6"/>',
    chevronLeft: '<path d="M15 6l-6 6 6 6"/>',
    user: '<circle cx="12" cy="8.2" r="3.7"/><path d="M4.5 20c.8-4 3.8-6 7.5-6s6.700 2 7.500 6"/>',
    officer: '<circle cx="10" cy="8.200" r="3.700"/><path d="M2.800 20c.8-4 3.700-6 7.200-6 1.300 0 2.500.3 3.500.8"/><path d="M15 17.500l2.300 2.300 4.200-4.600"/>',
    phone: '<rect x="7" y="2.800" width="10" height="18.400" rx="2.300"/><path d="M10.800 18.300h2.400"/>',
    bank: '<path d="M3.500 9.500L12 4l8.500 5.500"/><path d="M5 9.800h14M6.500 10v7M10.200 10v7M13.800 10v7M17.500 10v7M4 19.800h16"/>',
    shield: '<path d="M12 3.200l7.200 2.700v5.600c0 4.400-3 7.800-7.200 9.300-4.200-1.500-7.200-4.900-7.200-9.300V5.900z"/><path d="M8.800 12l2.300 2.300 4.200-4.500"/>',
    scale: '<path d="M12 4v16M7 20h10M5 7h14"/><path d="M5 7l-2.500 6a2.900 2.900 0 005 0zM19 7l-2.500 6a2.900 2.900 0 005 0z"/>',
    cpu: '<rect x="6.500" y="6.500" width="11" height="11" rx="1.800"/><rect x="9.800" y="9.800" width="4.400" height="4.400"/><path d="M9.500 3.500v3M14.500 3.500v3M9.500 17.500v3M14.500 17.500v3M3.500 9.500h3M3.500 14.500h3M17.500 9.500h3M17.500 14.500h3"/>',
    rule: '<path d="M4 12h5"/><path d="M9 12c3 0 3-5.500 6-5.500h4M9 12c3 0 3 5.500 6 5.500h4"/><path d="M17 4.500l2.500 2-2.500 2M17 15.500l2.500 2-2.500 2"/>',
    inbox: '<path d="M4 13.500l2.300-8h11.400l2.300 8v5H4z"/><path d="M4 13.500h4.500a3.500 3.500 0 007 0H20"/>',
    tree: '<rect x="9" y="3" width="6" height="4.500" rx="1"/><rect x="3" y="16.500" width="6" height="4.500" rx="1"/><rect x="15" y="16.500" width="6" height="4.500" rx="1"/><path d="M12 7.500V12M6 16.500V12h12v4.500"/>',
    gate: '<rect x="4" y="4" width="16" height="16" rx="2.500"/><path d="M8 12.200l2.800 2.800 5.200-5.600"/>',
    swap: '<path d="M4 8.500h14M14.500 5l3.500 3.500-3.500 3.500M20 15.500H6M9.500 12L6 15.500 9.500 19"/>',
    route: '<circle cx="6" cy="18" r="2.300"/><circle cx="18" cy="6" r="2.300"/><path d="M8.300 18H14a3.500 3.500 0 000-7h-4a3.500 3.500 0 010-7h5.700"/>',
    certificate: '<circle cx="12" cy="9.500" r="5.500"/><path d="M9 14.300L7.500 21l4.500-2.300 4.500 2.300-1.500-6.700"/><path d="M9.800 9.600l1.600 1.600 2.900-3.100"/>',
    link: '<path d="M10 14a4 4 0 005.700 0l3-3a4 4 0 00-5.700-5.700l-1.200 1.200"/><path d="M14 10a4 4 0 00-5.700 0l-3 3a4 4 0 005.700 5.700l1.200-1.200"/>',
    lock: '<rect x="5.500" y="10.500" width="13" height="9.500" rx="2"/><path d="M8.500 10.500V8a3.500 3.500 0 017 0v2.500"/><path d="M12 14.300v2.200"/>',
    hash: '<path d="M9.500 4L8 20M16 4l-1.500 16M4.500 9h15.500M4 15h15.500"/>',
    pen: '<path d="M4 20l1-4.500L16.500 4a2.100 2.100 0 013 3L8 18.500z"/><path d="M14.500 6l3 3"/><path d="M13 20h7"/>',
    doc: '<path d="M7 3h7.500L19 7.500V21H7z"/><path d="M14.500 3v4.500H19"/><path d="M10 12h6M10 15.500h6"/>',
    envelope: '<rect x="3.500" y="5.500" width="17" height="13" rx="2"/><path d="M4 7l8 6 8-6"/>',
    clock: '<circle cx="12" cy="12" r="8.500"/><path d="M12 7.500V12l3 2"/>',
    alert: '<path d="M12 4l9 15.500H3z"/><path d="M12 10v4.500M12 17v.200"/>',
    info: '<circle cx="12" cy="12" r="8.500"/><path d="M12 11v5.500M12 7.800v.200"/>',
    menu: '<path d="M4.500 7h15M4.500 12h15M4.500 17h15"/>',
    refresh: '<path d="M19.500 12a7.500 7.500 0 11-2.300-5.400"/><path d="M19.800 4.500v4.200h-4.200"/>',
    keyboard: '<rect x="3" y="6.500" width="18" height="11" rx="2"/><path d="M6.500 10h.200M10 10h.200M13.500 10h.200M17 10h.200M7.500 14h9"/>',
    card: '<rect x="3" y="5.500" width="18" height="13" rx="2.200"/><path d="M3 10h18M6.500 15h4"/>',
    search: '<circle cx="10.800" cy="10.800" r="6.300"/><path d="M15.500 15.500L20 20"/>',
    eye: '<path d="M2.800 12S6 5.800 12 5.800 21.200 12 21.200 12 18 18.200 12 18.200 2.800 12 2.800 12z"/><circle cx="12" cy="12" r="2.800"/>',
    list: '<path d="M8.500 7h11M8.500 12h11M8.500 17h11M4.500 7h.200M4.500 12h.200M4.500 17h.200"/>',
    sliders: '<path d="M5 6h7M16 6h3M5 12h2M11 12h8M5 18h9M18 18h1"/><circle cx="14" cy="6" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="16" cy="18" r="2"/>',
    flask: '<path d="M9.500 3.500h5M10.500 3.500v5.500L5 18.500a1.600 1.600 0 001.400 2.500h11.200a1.600 1.600 0 001.400-2.500L13.500 9V3.500"/><path d="M8 15h8"/>',
    play: '<path d="M8 5.500v13l10.500-6.500z"/>',
    file: '<path d="M7 3h7.500L19 7.500V21H7z"/><path d="M14.500 3v4.500H19"/>',
    paperclip: '<path d="M19 11.500l-7.300 7.300a4.200 4.200 0 01-6-6l7.800-7.800a2.900 2.900 0 014.100 4.100l-7.700 7.700a1.500 1.500 0 01-2.200-2.200l6.800-6.700"/>',
    home: '<path d="M4 11l8-6.500 8 6.500"/><path d="M6 10v9.500h12V10"/><path d="M10 19.500v-5h4v5"/>',
    plus: '<path d="M12 5.500v13M5.500 12h13"/>',
    star: '<path d="M12 3.800l2.500 5.300 5.700.700-4.200 4 1.100 5.700-5.100-2.800-5.100 2.800 1.100-5.700-4.200-4 5.700-.700z"/>',
    layers: '<path d="M12 4l8.500 4.500L12 13 3.500 8.500z"/><path d="M3.500 12.500L12 17l8.500-4.500M3.500 16.500L12 21l8.500-4.500"/>',
    zk: '<circle cx="12" cy="12" r="8.500"/><path d="M4.500 8.500h15M4.500 15.500h15"/><path d="M9 12h.200M12 12h.200M15 12h.200"/>'
  };

  RC.icon = function (name, extraClass) {
    var body = ICON[name] || ICON.dot;
    return '<svg class="' + RC.cls('ico', extraClass) + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" ' +
      'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">' +
      body + '</svg>';
  };

  /** The fictional bank's mark: a meridian line through a globe. */
  RC.bankMark = function (extraClass) {
    return '<svg class="' + RC.cls('bankmark', extraClass) + '" viewBox="0 0 32 32" aria-hidden="true" focusable="false">' +
      '<rect x="1" y="1" width="30" height="30" rx="8" fill="#F2A341"/>' +
      '<circle cx="16" cy="16" r="9" fill="none" stroke="#081834" stroke-width="2"/>' +
      '<ellipse cx="16" cy="16" rx="3.800" ry="9" fill="none" stroke="#081834" stroke-width="2"/>' +
      '<path d="M7 16h18" stroke="#081834" stroke-width="2" stroke-linecap="round"/>' +
      '</svg>';
  };

  // ---------------------------------------------------------------- DOM utils
  RC.$ = function (selector, root) { return (root || document).querySelector(selector); };
  RC.$$ = function (selector, root) {
    return Array.prototype.slice.call((root || document).querySelectorAll(selector));
  };

  RC.tid = function (name) { return document.querySelector('[data-testid="' + name + '"]'); };

  // ------------------------------------------------------------ busy tracking
  // Every user-visible action (API call + its animation) runs inside RC.run().
  // RC.idle() resolves when nothing is in flight; the story engine waits on it.
  var active = 0;
  var idleWaiters = [];

  function settle() {
    active -= 1;
    if (active <= 0) {
      active = 0;
      var waiters = idleWaiters;
      idleWaiters = [];
      for (var i = 0; i < waiters.length; i++) waiters[i]();
    }
  }

  RC.run = function (fn) {
    active += 1;
    var p;
    try { p = Promise.resolve(fn()); } catch (err) { p = Promise.reject(err); }
    return p.then(function (v) { settle(); return v; }, function (err) {
      settle();
      RC.fail(err);
      return undefined;
    });
  };

  RC.idle = function () {
    if (!active) return Promise.resolve();
    return new Promise(function (resolve) { idleWaiters.push(resolve); });
  };

  RC.isBusy = function () { return active > 0; };

  // ------------------------------------------------------------------- toasts
  RC.toast = function (message, kind, holdMs) {
    var root = document.getElementById('toast-root');
    if (!root) return null;
    var el = document.createElement('div');
    el.className = 'toast toast-' + (kind || 'info');
    el.setAttribute('data-testid', 'toast');
    el.setAttribute('role', 'status');
    el.innerHTML = '<span class="toast-ico">' +
      RC.icon(kind === 'ok' ? 'check' : (kind === 'warn' ? 'alert' : 'info')) + '</span>' +
      '<span class="toast-msg">' + RC.esc(message) + '</span>';
    while (root.children.length >= 3) root.removeChild(root.firstChild);
    root.appendChild(el);
    var hold = holdMs || 6500;
    window.setTimeout(function () {
      el.classList.add('is-leaving');
      window.setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, 320);
    }, hold);
    return el;
  };

  RC.MSG_NOT_RECORDED = 'That action is not part of the recorded run. To carry on, press R, then Enter, and run the story again with the Right-arrow only.';
  RC.MSG_SERVER_DOWN = 'The demo server is not answering. Check that start_demo.bat is still running, then try again.';
  RC.MSG_STORY_LOST = 'The demo server no longer has this story: it was restarted, or the address was opened in a second tab. Press R, then Enter, to start again from step 1.';

  /** The live server answered, but it no longer holds the decision the page is
   *  working on (HTTP 404, "Unknown decision_id"). Retrying cannot help. */
  RC.isStoryLost = function (err) {
    return !!err && err.status === 404 && /decision_id/.test(String(err.detail || err.message));
  };

  /** What went wrong since the story engine last cleared this (see RC.story.next):
   *  it decides which advice the presenter gets after a step that did not complete. */
  RC.failLog = { lost: false, network: false, notRecorded: false };
  RC.clearFailLog = function () { RC.failLog.lost = false; RC.failLog.network = false; RC.failLog.notRecorded = false; };

  /** One of two wordings: the live one, or the one that is true for a REPLAY of a
   *  recorded run (nothing is measured or computed while a recording plays). */
  RC.modeText = function (liveText, replayText) {
    return (RC.api && RC.api.mode === 'replay') ? replayText : liveText;
  };

  /** Turn any failure into a calm message. Never throws. */
  RC.fail = function (err) {
    var message;
    if (!err) {
      message = 'Something went wrong. Nothing was changed.';
    } else if (err.code === 'NOT_RECORDED') {
      message = RC.MSG_NOT_RECORDED;
      RC.failLog.notRecorded = true;
    } else if (err.code === 'NETWORK') {
      message = RC.MSG_SERVER_DOWN;
      RC.failLog.network = true;
    } else if (RC.isStoryLost(err)) {
      message = RC.MSG_STORY_LOST;
      RC.failLog.lost = true;
    } else if (err.status) {
      message = 'The server declined this request: ' + String(err.detail || err.message);
    } else {
      message = 'Unexpected problem in the page: ' + String(err.message || err);
      if (window.console && window.console.warn) window.console.warn('[RC]', err);
    }
    // The same advice is not stacked twice (a step can fail in two places at once).
    var shown = RC.$$('#toast-root .toast-msg').some(function (el) { return el.textContent === message; });
    if (!shown) RC.toast(message, 'warn', (err && (err.code === 'NETWORK' || RC.isStoryLost(err))) ? 12000 : undefined);
    return message;
  };

  // ----------------------------------------------------------- event dispatch
  // Buttons carry data-act="name"; handlers are registered with RC.on().
  var handlers = {};
  var inputHandlers = {};

  RC.on = function (name, fn) { handlers[name] = fn; };
  RC.onInput = function (name, fn) { inputHandlers[name] = fn; };

  RC.scripted = false;   // true while the story engine presses a control

  RC.installDispatch = function () {
    document.addEventListener('click', function (ev) {
      var target = ev.target;
      if (!target || !target.closest) return;

      // A click anywhere inside a pane brings that pane into focus.
      var pane = target.closest('[data-pane]');
      if (pane && !RC.scripted && RC.setFocus) RC.setFocus(pane.getAttribute('data-pane'));

      var el = target.closest('[data-act]');
      if (!el) return;
      if (el.disabled || el.getAttribute('aria-disabled') === 'true') return;
      var fn = handlers[el.getAttribute('data-act')];
      if (!fn) return;
      ev.preventDefault();
      // Pointer clicks must not leave the button focused: Space is "Next".
      if (ev.detail > 0 && el.blur && el.tagName !== 'INPUT' && el.tagName !== 'SELECT' && el.tagName !== 'TEXTAREA') {
        el.blur();
      }
      RC.run(function () { return fn(el.dataset, el, ev); });
    });

    function onField(ev) {
      var el = ev.target;
      if (!el || !el.getAttribute) return;
      var name = el.getAttribute('data-input');
      if (!name || !inputHandlers[name]) return;
      // A field removed by a re-render fires "change" as it loses the focus: that is
      // not something the user did (its value was already stored on "input").
      if (RC.isRendering && RC.isRendering()) return;
      try { inputHandlers[name](el, ev); } catch (err) { RC.fail(err); }
    }
    document.addEventListener('input', onField);
    document.addEventListener('change', onField);
  };

  // ------------------------------------------------- scripted "user" gestures
  // The story engine drives the real controls: it scrolls a control into view,
  // shows a press ring, then fires the same click a presenter would.
  RC.gesture = {
    find: function (selector) {
      return typeof selector === 'string' ? document.querySelector(selector) : selector;
    },

    reveal: function (el) {
      if (el && el.scrollIntoView) {
        try { el.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: RC.opts.fast ? 'auto' : 'smooth' }); }
        catch (e) { el.scrollIntoView(); }
      }
    },

    /** Press a control and wait until everything it started has finished. */
    press: function (selector, holdMs) {
      var el = RC.gesture.find(selector);
      if (!el) return Promise.reject(new Error('Story could not find the control ' + selector));
      RC.gesture.reveal(el);
      el.classList.add('is-pressed');
      return RC.delay(holdMs === undefined ? 420 : holdMs).then(function () {
        var live = RC.gesture.find(selector) || el;
        live.classList.remove('is-pressed');
        el.classList.remove('is-pressed');
        RC.scripted = true;
        try { live.click(); } finally { RC.scripted = false; }
        return RC.idle();
      });
    },

    /** Type a value into an input, character by character. */
    type: function (selector, text, perCharMs) {
      var el = RC.gesture.find(selector);
      if (!el) return Promise.reject(new Error('Story could not find the field ' + selector));
      RC.gesture.reveal(el);
      var str = String(text);
      var step = perCharMs === undefined ? 55 : perCharMs;
      el.classList.add('is-typing');
      var chain = Promise.resolve();
      function put(value) {
        var live = RC.gesture.find(selector) || el;
        live.value = value;
        live.dispatchEvent(new Event('input', { bubbles: true }));
      }
      if (RC.opts.fast) {
        put(str);
      } else {
        put('');
        for (var i = 1; i <= str.length; i++) {
          (function (n) {
            chain = chain.then(function () { return RC.delay(step); }).then(function () { put(str.slice(0, n)); });
          })(i);
        }
      }
      return chain.then(function () {
        var live = RC.gesture.find(selector) || el;
        live.classList.remove('is-typing');
        el.classList.remove('is-typing');
        live.dispatchEvent(new Event('change', { bubbles: true }));
      });
    },

    /** Draw the eye to an element for a moment. */
    spotlight: function (selector, ms) {
      var el = RC.gesture.find(selector);
      if (!el) return Promise.resolve();
      RC.gesture.reveal(el);
      el.classList.add('is-spot');
      return RC.delay(ms === undefined ? 900 : ms).then(function () { el.classList.remove('is-spot'); });
    }
  };
})();
