/* RegContest final-review story demo -- bootstrap, rendering, top bar, menu,
 * modals, closing scoreboard and keyboard control.
 *
 * Rendering is deliberately simple: each region is rebuilt as an HTML string
 * from the store and written with innerHTML only when the string changed.
 */
(function () {
  'use strict';
  var RC = window.RC, fmt = RC.fmt, esc = RC.esc, sel = RC.sel, W = RC.words;
  var ui = RC.ui = { menu: false, modal: null, pulseUntil: 0 };
  var cache = {}, keys = {};

  function st() { return RC.state.get(); }

  // -------------------------------------------------------------- rendering
  function put(id, html, key) {
    var el = document.getElementById(id);
    if (!el) return;
    if (cache[id] !== html) {
      var active = document.activeElement, restore = null;
      if (active && el.contains(active) && active.getAttribute('data-input')) {
        restore = '[data-input="' + active.getAttribute('data-input') + '"]' +
          (active.getAttribute('data-feature') ? '[data-feature="' + active.getAttribute('data-feature') + '"]' : '');
      }
      el.innerHTML = html;
      cache[id] = html;
      if (restore) {
        var again = el.querySelector(restore);
        if (again) {
          again.focus();
          try { var n = again.value.length; again.setSelectionRange(n, n); } catch (e) { /* selects and checkboxes have no caret */ }
        }
      }
    }
    if (key !== undefined && keys[id] !== key) { keys[id] = key; el.scrollTop = 0; }
  }

  function paneHead(cls, icon, title, sub, key) {
    return '<div class="pane-head ' + cls + '"><span class="ph-ico">' + RC.icon(icon) + '</span><span class="ph-t">' + title + '</span><span class="ph-s">' + sub +
      '</span><span class="ph-key">' + key + '</span></div>';
  }

  function topbar(s) {
    var c = sel.counters(), p = s.policy || {}, replay = RC.api.mode === 'replay', meta = RC.api.meta || {};
    var badge = replay
      ? '<span class="badge badge-replay" data-testid="mode-badge">REPLAY - recorded from a real run on ' + esc(fmt.day(meta.recorded_at)) + ' (commit ' + esc(meta.commit || 'unknown') + ')</span>'
      : (RC.api.down
        ? '<span class="badge badge-down" data-testid="mode-badge" title="' + esc(RC.MSG_SERVER_DOWN) + '"><i></i>SERVER NOT ANSWERING</span>'
        : '<span class="badge badge-live" data-testid="mode-badge"><i></i>LIVE' + (RC.api.recording ? ' - recording' : '') + '</span>');
    var chip = '<span class="' + RC.cls('policy-chip', !p.is_shipped_policy && 'is-changed') + '" data-testid="policy-chip">' + RC.icon('scales') + 'FOIR cap ' +
      fmt.cut(p.foir_cap) + (p.is_shipped_policy ? '' : ' - changed for this demo') + '</span>';
    var pulse = Date.now() < ui.pulseUntil;
    var html = '<div class="tb-brand">' + RC.logo('tb-logo') + '<div><div class="tb-name">Meridian Retail Bank</div><div class="tb-tag">fictional bank · RegContest story demo</div></div></div>' +
      '<div class="tb-mid">' + badge + chip + '</div>' +
      '<div class="tb-counters"><span class="tb-cl">Model<br>calls</span>' +
      '<div class="ctr"><b data-testid="count-decision">' + c.decision + '</b><span>at decision</span></div>' +
      '<div class="' + RC.cls('ctr ctr-star', pulse && 'is-pulse') + '"><b data-testid="count-contest">' + c.contest + '</b><span>at contest' +
      (c.contests ? ' (' + RC.plural(c.contests, 'contest') + ')' : '') + '</span></div>' +
      (c.reassessments ? '<div class="ctr ctr-officer"><b data-testid="count-officer">' + c.officer + '</b><span>at officer review</span></div>' : '') + '</div>' +
      '<button class="tb-menu" data-act="menu-toggle" title="Menu">' + RC.icon('menu') + '</button>';
    if (ui.menu) {
      html += '<div class="menu">' +
        '<button class="menu-item" data-act="menu-card">' + RC.icon('card') + '<span>Another product: credit-card limit</span></button>' +
        '<button class="menu-item" data-act="menu-scoreboard">' + RC.icon('bars') + '<span>Closing scoreboard</span></button>' +
        '<button class="menu-item" data-act="menu-keys">' + RC.icon('keyboard') + '<span>Keyboard shortcuts</span></button>' +
        '<button class="menu-item" data-act="menu-about">' + RC.icon('info') + '<span>About this demo</span></button>' +
        '<button class="menu-item menu-danger" data-act="menu-restart">' + RC.icon('refresh') + '<span>Restart story</span></button></div>';
    }
    return html;
  }

  // ------------------------------------------------------------- scoreboard
  function stat(big, label, note, cls) {
    return '<div class="' + RC.cls('sb-stat', cls) + '"><b>' + big + '</b><div><span>' + label + '</span>' + (note ? '<small>' + note + '</small>' : '') + '</div></div>';
  }

  function scoreboard(s) {
    var c = sel.counters(), auto = 0, esc2 = 0, last = null, verified = 0;
    s.contests.forEach(function (x) {
      if (x.res.result === 'approved' || x.res.result === 'rejected') auto += 1; else esc2 += 1;
      last = x;
    });
    Object.keys(s.audit.verify).forEach(function (k) { if (s.audit.verify[k] && s.audit.verify[k].valid) verified += 1; });
    var live = stat(c.decision, 'model calls at decision time', RC.plural(c.decisions, 'application') + ' decided' +
        (c.refused ? '; ' + c.refused + ' more with no artifact, sent to a loan officer' : '')) +
      stat(c.contest, 'model calls across all contests', RC.plural(c.contests, 'contest') + ' answered by the runtime', 'is-star') +
      stat(last ? fmt.msFine(last.res.latency_ms) : 'none yet', 'last re-decision latency', RC.modeText('measured on this machine, single process', 'measured when recorded, single process')) +
      stat(auto + ' / ' + esc2, 'contests decided automatically / escalated', c.reassessments ? RC.plural(c.reassessments, 'officer re-assessment') + ' called the model ' + c.officer + ' time' + (c.officer === 1 ? '' : 's') : 'escalations go to a loan officer') +
      stat(verified, 'artifact' + (verified === 1 ? '' : 's') + ' verified by the auditor', 'no model, no bank systems');
    var ev = s.evidence, evalHtml = '', gaps = '';
    if (ev && ev.region) {
      var r = ev.region, wi = r.escalation.witness, ce = r.escalation.certificates, so = r.inside_region_soundness, la = r.redecision_latency;
      evalHtml = stat(so.agree_with_oracle + ' / ' + so.contestations, 'agreement with the full pipeline inside the region', 'every automatic answer matched a full re-run') +
        stat(wi.escalation_rate_pct + '% to ' + ce.escalation_rate_pct + '%', 'escalation, Phase 1 witness mode to Phase 2 certificates',
          'same ' + ce.random_contestations + ' contestations; ' + wi.auto_decided + ' then ' + ce.auto_decided + ' decided automatically') +
        stat(ce.unsound_auto_decisions, 'unsound automatic decisions', 'observed in ' + ce.random_contestations + ' tested contestations') +
        stat(Number(la.p50_ms).toFixed(2) + ' / ' + Number(la.p95_ms).toFixed(2) + ' ms', 're-decision latency, p50 / p95', la.n + ' re-decisions, single process, model not invoked') +
        '<div class="sb-src">' + RC.icon('doc') + '<span>' + esc(ev.source || '') + '</span></div>';
      gaps = ((ev.gaps && ev.gaps.open_gaps) || []).map(function (g) {
        return '<div class="sb-gap"><div class="sb-gap-t">' + RC.icon('minus') + '<b>' + esc(g.item) + '</b><span class="chip chip-plain">' + esc(String(g.status).replace(/_/g, ' ')) +
          '</span></div><p>' + esc(g.what_is_missing) + '</p></div>';
      }).join('');
    }
    return '<div class="sb" data-testid="scoreboard"><div class="sb-head"><div><div class="sb-title">What you just saw</div><div class="sb-sub2">Three kinds of statement, kept apart.</div></div>' +
      '<button class="btn btn-ghost" data-act="close-scoreboard">' + RC.icon('x') + '<span>Close</span></button></div><div class="sb-cols">' +
      '<div class="sb-col sb-live"><div class="sb-h" data-testid="scoreboard-left-title">' + RC.icon('zap') + RC.modeText('Live, this session', 'Recorded run') + '</div><div class="sb-sub">' +
      RC.modeText('Counted and timed by the system running in front of you.', 'Counted and timed by the real system when this run was recorded.') + '</div>' + live + '</div>' +
      '<div class="sb-col sb-eval"><div class="sb-h">' + RC.icon('bars') + 'Measured in the committed evaluation run</div><div class="sb-sub">Synthetic vertical slice; not this session.</div>' +
      (evalHtml || '<div class="sb-sub">The evaluation numbers could not be loaded.</div>') + '</div>' +
      '<div class="sb-col sb-not"><div class="sb-h">' + RC.icon('stop') + 'Not done, and not claimed</div><div class="sb-sub">Stated by the project itself.</div>' + gaps + '</div></div></div>';
  }

  // ----------------------------------------------------------------- modals
  var KEYS = [['Right arrow, Space, Page Down', 'Next step'], ['Left arrow, Page Up', 'Back (moves the highlight only)'], ['1 / 2 / 3', 'Focus the customer / under the hood / bank pane'],
    ['N', 'Show or hide the presenter cue'], ['H', 'Collapse or expand the story rail'], ['R', 'Restart the story (asks first)'], ['?', 'This list'], ['Esc', 'Close a dialogue or the scoreboard']];

  function modalBody(s) {
    var b = RC.boot || {};
    if (ui.modal === 'keys') {
      return ['Keyboard shortcuts', '<table class="keys">' + KEYS.map(function (k) { return '<tr><td><kbd>' + k[0] + '</kbd></td><td>' + k[1] + '</td></tr>'; }).join('') +
        '</table><p class="modal-note">Keys do nothing while you are typing in a field.</p>' +
        '<p class="modal-note">If a key does nothing, the cursor is in a field or a list: click an empty part of the story rail first.</p>'];
    }
    if (ui.modal === 'restart') {
      return ['Restart the story?', '<p>' + RC.modeText('This clears every artifact issued in this session on the demo server, restores the shipped policy and returns to step 1.',
        'This returns to step 1 and plays the recorded run again from its start.') + '</p>' +
        '<div class="modal-actions"><button class="btn btn-ghost" data-act="modal-close">Cancel</button><button class="btn btn-primary" data-act="restart-confirm" data-testid="restart-confirm">Restart story</button></div>'];
    }
    if (ui.modal === 'about') {
      var m = b.model || {}, bu = b.build || {};
      return ['About this demo', '<ul class="about">' +
        '<li>' + esc(b.disclaimer || 'Meridian Retail Bank is fictional; applicants are synthetic.') + '</li>' +
        '<li>Evidence attached to a contest is declared, not verified.</li>' +
        '<li>' + RC.modeText('Timings are measured live on this machine, in a single process.', 'Timings were measured when this run was recorded, in a single process.') + '</li>' +
        '<li>The FOIR cap is the fictional bank\'s own credit policy. The five grievance-redressal obligations are this project\'s reading of RBI\'s rules; their labels 6.1 to 6.5 are the project\'s own.</li>' +
        '<li>The evaluation numbers on the scoreboard come from the committed run on the synthetic vertical slice.</li>' +
        '<li>Not done: the expert user study, any integration with a real bank, the sustained load run.</li>' +
        '<li>Officer records and the work queue are demo-layer bookkeeping kept in this page.</li></ul>' +
        '<div class="kv kv-modal"><div><span>Mode</span><b>' + (RC.api.mode === 'replay' ? 'replay of a recorded run' : 'live') + '</b></div>' +
        '<div><span>Build commit</span><b><code>' + esc(bu.commit || 'unknown') + '</code></b></div>' +
        '<div><span>Reference implementation</span><b>' + esc(bu.slice || '') + '</b></div>' +
        '<div><span>Model</span><b>' + esc(m.kind || '') + (m.n_trees ? ', ' + m.n_trees + ' trees' : '') + '</b></div>' +
        '<div><span>Signature scheme</span><b>' + esc(b.signature_scheme || '') + '</b></div>' +
        '<div><span>Policy bundle</span><b><code>' + esc((s.policy || {}).policy_bundle_version || '') + '</code></b></div></div>'];
    }
    if (ui.modal === 'card') {
      var c = s.card;
      if (!c) return ['Another product: credit-card limit', '<p>Loading...</p>'];
      var w = W.decision(c.decision), ct = c.contest || {}, v = c.validation || {};
      return ['Another product: ' + esc(c.product || 'credit-card limit'), '<p class="modal-note">' + esc(W.clauseSource(c.clause_id)) + ' · manifest <code>' + esc(c.manifest_version || '') + '</code></p>' +
        '<div class="figs figs-modal">' + Object.keys(c.features || {}).map(function (k) { return '<div class="fig"><span>' + esc(W.pretty(k)) + '</span><b>' + esc(String(c.features[k])) + '</b></div>'; }).join('') + '</div>' +
        '<div class="card-flow"><div class="cfw"><span class="chip chip-' + w.tone + '">' + w.upper + '</span><span>decision, score ' + fmt.score(c.score) + '</span></div>' +
        '<div class="cfw"><span class="chip chip-plain">' + (c.counterfactuals || []).length + ' counterfactuals</span><span>' + esc(((c.counterfactuals || [])[0] || {}).description || '') + '</span></div>' +
        '<div class="cfw"><span class="chip chip-' + W.decision(ct.result).tone + '">contest ' + esc(W.decision(ct.result).upper) + '</span><span>' + fmt.msFine(ct.latency_ms) + ', model invoked: ' + (ct.model_invoked ? 'yes' : 'no') + '</span></div>' +
        '<div class="cfw"><span class="chip chip-' + (v.valid ? 'ok' : 'bad') + '">artifact ' + (v.valid ? 'valid' : 'not valid') + '</span><span>' + esc(W.reason(ct.reason)) + '</span></div></div>' +
        '<p class="modal-note">Different features, different monotone directions and a different hard clause: the same code path, selected by manifest. Nothing in the pipeline is specific to personal loans.</p>'];
    }
    return null;
  }
  function modal(s) {
    var m = ui.modal ? modalBody(s) : null;
    if (!m) return '';
    return '<div class="modal-back" data-act="modal-backdrop"><div class="modal" role="dialog" aria-modal="true"><div class="modal-h"><span>' + m[0] +
      '</span><button class="icon-btn" data-act="modal-close" title="Close">' + RC.icon('x') + '</button></div><div class="modal-b">' + m[1] + '</div></div></div>';
  }

  // Replacing a region's HTML can remove the field that has the keyboard focus; the
  // browser then fires that field's "change" event in the middle of the write. A
  // handler that re-rendered at that moment would replace the same region again and
  // the first write would fail ("The node to be removed is no longer a child of this
  // node"). So a render never runs inside another one: it is queued instead, and
  // RC.isRendering() lets the field handlers ignore events that a render caused.
  var rendering = false, renderAgain = false;
  RC.isRendering = function () { return rendering; };

  function render() {
    var s = st();
    if (!s || !RC.boot) return;
    if (rendering) { renderAgain = true; return; }
    rendering = true;
    try { renderNow(s); } finally { rendering = false; }
    if (renderAgain) { renderAgain = false; render(); }
  }

  function renderNow(s) {
    try {
      var app = document.getElementById('app');
      app.className = RC.cls('app', s.ui.railCollapsed && 'rail-collapsed', 'focus-' + s.ui.focus, 'mode-' + RC.api.mode);
      RC.$$('.pane').forEach(function (p) { p.classList.toggle('is-focus', p.getAttribute('data-pane') === s.ui.focus); });
      put('topbar', topbar(s));
      put('rail', RC.story.renderRail(s));
      put('phone-screen', RC.customer.render(s), s.customer.screen + '|' + s.customer.rootId + '|' + s.customer.cid);
      put('engine-body', RC.engine.render(s), s.engine.view + '|' + s.engine.decisionId + '|' + s.engine.cid);
      put('bank-head', RC.bank.renderHead(s));
      put('bank-body', RC.bank.render(s), s.bank.tab + '|' + s.bank.caseKey + '|' + s.audit.open);
      put('overlay', s.ui.scoreboard ? scoreboard(s) : '');
      put('modal-root', modal(s));
    } catch (err) { RC.fail(err); }
  }
  RC.render = render;

  // ---------------------------------------------------------- shared actions
  RC.setFocus = function (pane) {
    var s = st();
    if (s && s.ui.focus !== pane) RC.state.update(function (x) { x.ui.focus = pane; });
  };

  RC.pulseContest = function () {
    if (RC.opts.fast) return;
    ui.pulseUntil = Date.now() + 2400;
    render();
    window.setTimeout(render, 2500);
  };

  RC.openScoreboard = function () {
    var load = st().evidence ? Promise.resolve() : RC.api.call('GET', '/demo/api/evidence').then(function (res) {
      RC.state.update(function (x) { x.evidence = res; });
    });
    return load.then(function () { RC.state.update(function (x) { x.ui.scoreboard = true; }); });
  };

  /** Scroll only the pane's own scroller (never the page). */
  RC.gesture.reveal = function (el) {
    if (!el || !el.closest) return;
    var sc = el.closest('.scroller');
    if (!sc) return;
    var er = el.getBoundingClientRect(), sr = sc.getBoundingClientRect(), pad = 10, target = null;
    // The Compare dock sticks to the bottom of the phone: what it covers is not visible.
    var dock = sc.querySelector('.compare-dock'), bottom = sr.bottom;
    if (dock && !dock.contains(el)) bottom -= dock.getBoundingClientRect().height;
    if (er.top < sr.top + pad) target = sc.scrollTop - (sr.top + pad - er.top);
    else if (er.bottom > bottom - pad) target = sc.scrollTop + Math.min(er.bottom - bottom + pad, er.top - sr.top - pad);
    if (target === null) return;
    if (RC.opts.fast || !sc.scrollTo) sc.scrollTop = target;
    else sc.scrollTo({ top: target, behavior: 'smooth' });
  };

  function closeModal() { ui.modal = null; render(); }
  function openModal(name) { ui.menu = false; ui.modal = name; render(); }

  RC.on('menu-toggle', function () { ui.menu = !ui.menu; render(); });
  RC.on('menu-keys', function () { openModal('keys'); });
  RC.on('menu-about', function () { openModal('about'); });
  RC.on('menu-restart', function () { openModal('restart'); });
  RC.on('menu-scoreboard', function () { ui.menu = false; render(); return RC.openScoreboard(); });
  RC.on('menu-card', function () {
    openModal('card');
    if (st().card) return;
    return RC.api.call('GET', '/v2/demo/second-use-case').then(function (res) {
      var slim = RC.json.clone(res);
      // Kept: the id of the bound clause. Dropped: the artifact, and the slice's
      // placeholder regulator label and note, which this page does not print.
      slim.clause_id = ((((res.artifact || {}).bound_policy_clauses || [])[0]) || {}).clause_id || '';
      delete slim.artifact; delete slim.regulation; delete slim.note;
      RC.state.update(function (x) { x.card = slim; });
    }, function (err) { ui.modal = null; render(); throw err; });
  });
  RC.on('modal-close', closeModal);
  RC.on('modal-backdrop', function (ds, el, ev) { if (ev.target === el) closeModal(); });
  RC.on('restart-confirm', function () { ui.modal = null; render(); return RC.story.restart(); });
  RC.on('close-scoreboard', function () { RC.state.update(function (x) { x.ui.scoreboard = false; }); });
  RC.on('rail-collapse', function () { RC.state.update(function (x) { x.ui.railCollapsed = !x.ui.railCollapsed; }); });

  // ---------------------------------------------------------------- keyboard
  function onKey(ev) {
    if (ev.defaultPrevented || ev.ctrlKey || ev.metaKey || ev.altKey) return;
    var t = ev.target, tag = t && t.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || (t && t.isContentEditable)) return;
    var k = ev.key, s = st(), handled = true;
    if (ui.modal) {
      if (k === 'Escape') closeModal();
      else if (k === 'Enter' && ui.modal === 'restart') { ui.modal = null; render(); RC.story.restart(); }
      else handled = false;
    } else if (k === 'ArrowRight' || k === ' ' || k === 'Spacebar' || k === 'PageDown') RC.story.next();
    else if (k === 'ArrowLeft' || k === 'PageUp') RC.story.back();
    else if (k === '1') RC.setFocus('customer');
    else if (k === '2') RC.setFocus('engine');
    else if (k === '3') RC.setFocus('bank');
    else if (k === 'n' || k === 'N') RC.state.update(function (x) { x.ui.cue = !x.ui.cue; });
    else if (k === 'h' || k === 'H') RC.state.update(function (x) { x.ui.railCollapsed = !x.ui.railCollapsed; });
    else if (k === 'r' || k === 'R') openModal('restart');
    else if (k === '?') openModal('keys');
    else if (k === 'Escape') { if (ui.menu) { ui.menu = false; render(); } else if (s.ui.scoreboard) RC.state.update(function (x) { x.ui.scoreboard = false; }); }
    else handled = false;
    if (handled) ev.preventDefault();
  }

  // -------------------------------------------------------------------- boot
  function resetAll() {
    return RC.api.call('POST', '/demo/api/reset').then(function (res) {
      RC.state.reset((res && res.policy) || RC.boot.policy);
    });
  }

  function showFatal(err) {
    var box = document.getElementById('fatal'), detail = document.getElementById('fatal-detail');
    if (detail) {
      detail.textContent = (err && err.code === 'NO_RECORDING') ? 'Replay was requested, but this server has no recorded run yet.'
        : 'Detail: ' + String((err && err.message) || err || 'the page could not start');
    }
    if (box) { box.hidden = false; box.classList.add('is-now'); }
    var app = document.getElementById('app');
    if (app) app.style.display = 'none';
  }

  function boot() {
    RC.installDispatch();
    return RC.api.init().then(function () { return RC.api.call('GET', '/demo/api/bootstrap'); }).then(function (b) {
      RC.boot = b;
      var restored = RC.state.restore(), s = st();
      if (restored && RC.api.mode === 'live' && s.order.length) {
        return RC.api.call('GET', '/v1/artifacts/' + encodeURIComponent(s.order[0])).then(function () { return 'restored'; }, function (err) {
          if (err && err.status === 404) return resetAll().then(function () { return 'server-restarted'; });
          throw err;
        });
      }
      if (restored) return 'restored';
      return resetAll().then(function () { return 'fresh'; });
    }).then(function (how) {
      var s = st();
      if (!s.policy) s.policy = RC.boot.policy;
      var name = ((RC.boot.personas || [])[0] || {}).name || 'The customer';
      document.getElementById('head-customer').innerHTML = paneHead('ph-customer', 'user', 'Customer', esc(name.split(' ')[0]) + '\'s phone · Meridian app', '1');
      document.getElementById('head-engine').innerHTML = paneHead('ph-engine', 'shield', 'Under the hood', 'the bank\'s stack and RegContest', '2');
      var foot = document.getElementById('footer');
      if (foot) {
        foot.textContent = 'Demonstration only. Meridian Retail Bank is fictional; applicants are synthetic. ' +
          RC.modeText('Timings are measured live on this machine.', 'Timings were measured when this run was recorded.');
      }
      RC.api.onStatus = function () { render(); };
      RC.state.subscribe(render);
      render();
      document.addEventListener('keydown', onKey);
      document.addEventListener('click', function (ev) {
        if (ui.menu && ev.target && ev.target.closest && !ev.target.closest('.menu, [data-act="menu-toggle"]')) { ui.menu = false; render(); }
      });
      window.setInterval(function () {
        var el = document.getElementById('story-clock'), x = st();
        if (el && x) el.textContent = fmt.clock(RC.story.elapsed(x));
      }, 1000);
      window.addEventListener('beforeunload', function () { RC.state.flush(); });
      var fatal = document.getElementById('fatal');
      if (fatal) fatal.hidden = true;
      document.getElementById('app').classList.remove('is-loading');
      if (how === 'server-restarted') RC.toast('The demo server was restarted, so the story starts again from step 1.', 'warn', 9000);
      else if (how === 'restored' && s.order.length) RC.toast('The page was reloaded. The story continues where it was.', 'info', 3500);
      return true;
    });
  }

  RC.ready = boot().then(function () { return true; }, function (err) { showFatal(err); return false; });
})();
