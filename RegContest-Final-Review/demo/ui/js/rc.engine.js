/* RegContest final-review story demo -- the middle pane, "Under the hood".
 *
 *   A. Decision pipeline   after apply / officer re-assessment (pipeline.stages)
 *   B. Re-decision runtime after a contest (the five checks, the number line)
 *
 * Every figure is read from the server's response. The only thing slowed down
 * is the animation, and the caption says so.
 */
(function () {
  'use strict';
  var RC = window.RC, fmt = RC.fmt, esc = RC.esc, W = RC.words, sel = RC.sel;
  var engine = RC.engine = {};

  function st() { return RC.state.get(); }

  // ----------------------------------------------------------- number line
  /** The proof picture: bands split by the two cutoffs, and the proven range. */
  engine.numberLine = function (lower, upper, cutoffs, decides) {
    var review = cutoffs.review, approve = cutoffs.approve;
    var lo = (lower === null || lower === undefined) ? 0 : Number(lower);
    var hi = (upper === null || upper === undefined) ? 1 : Number(upper);
    var openL = lower === null || lower === undefined, openR = upper === null || upper === undefined;
    var point = !openL && !openR && Math.abs(hi - lo) < 0.004;
    var left = (lo * 100).toFixed(2), width = Math.max(0.6, (hi - lo) * 100).toFixed(2);
    var range = '<div class="' + RC.cls('nl-range', openL && 'open-l', openR && 'open-r', point && 'is-point') + '" style="left:' + left + '%;width:' + width + '%">' +
      (point ? '<span class="nl-v nl-v-mid">' + fmt.score(lo) + '</span>'
        : '<span class="nl-v nl-v-lo">' + (openL ? 'no lower bound' : fmt.score(lo)) + '</span><span class="nl-v nl-v-hi">' + (openR ? 'no upper bound' : fmt.score(hi)) + '</span>') +
      '</div>';
    return '<div class="nl"><div class="nl-plot">' + range +
      '<div class="nl-track"><div class="nl-band b-rej" style="width:' + (review * 100) + '%"></div><div class="nl-band b-rev" style="width:' +
      ((approve - review) * 100) + '%"></div><div class="nl-band b-app" style="width:' + ((1 - approve) * 100) + '%"></div></div>' +
      '<div class="nl-cut nl-cut-l" style="left:' + (review * 100) + '%"><span>' + fmt.cut(review) + '</span></div>' +
      '<div class="nl-cut nl-cut-r" style="left:' + (approve * 100) + '%"><span>' + fmt.cut(approve) + '</span></div>' +
      '<div class="nl-names"><span style="left:' + (review * 50) + '%">reject</span><span style="left:' + ((review + approve) * 50) +
      '%">review</span><span style="left:' + ((1 + approve) * 50) + '%">approve</span></div></div>' +
      '<div class="nl-read ' + (decides ? 'is-decided' : 'is-open') + '">' +
      (decides ? 'Score range proven from the certificates: it lies inside one band, so the runtime decides.'
        : 'Score range proven from the certificates: it crosses a cutoff, so the runtime does not decide.') + '</div></div>';
  };

  // ------------------------------------------------------------- pipeline
  var CALL_WORDS = { scoring: ['score', 'scores'], counterfactuals: ['counterfactual check', 'counterfactual checks'], certificates: ['certificate point', 'certificate points'] };

  function callBreakdown(mc) {
    var parts = [];
    Object.keys(mc.by_stage || {}).forEach(function (k) {
      var n = mc.by_stage[k], w = CALL_WORDS[k] || [k, k];
      if (n) parts.push(n + ' ' + (n === 1 ? w[0] : w[1]));
    });
    return parts.join(' + ');
  }

  function peek(d, stageId) {
    var res = d.res, art = res.artifact || {}, v;
    switch (stageId) {
      case 'intake': v = res.features; break;
      case 'policy': v = res.clauses; break;
      case 'scoring': v = { score: res.score, model_version: art.model_version, monotone_features: art.monotone_features }; break;
      case 'adjudication': v = { decision: res.decision, decision_cutoffs: art.decision_cutoffs }; break;
      case 'derivation_tree': v = art.causal_derivation; break;
      case 'completeness_gate': v = { derivation_complete: res.validation && res.validation.derivation_complete }; break;
      case 'counterfactuals': v = art.minimal_counterfactuals; break;
      case 'appeal_path': v = art.appeal_path; break;
      case 'certificates': v = (art.score_certificates || []).slice(0, 3); break;
      case 'rbi6_mapping': v = art.regulation_mapping; break;
      case 'rbi6_gate': v = { rbi6_coverage_full: res.validation && res.validation.rbi6_coverage_full }; break;
      case 'commitments': v = (art.certificate_commitments || []).slice(0, 1); break;
      case 'merkle_root': v = { merkle_root: art.merkle_root }; break;
      case 'sign': v = { signature: art.signature, merkle_root_signature: art.merkle_root_signature }; break;
      default: v = null;
    }
    if (v === null || v === undefined) return '';
    var text = JSON.stringify(v, function (k, x) { return (typeof x === 'string' && x.length > 72) ? x.slice(0, 60) + '...' : x; }, 1);
    if (text.length > 900) text = text.slice(0, 900) + '\n... (shortened)';
    return text;
  }

  function stageCard(stage, i, anim, expanded) {
    var lit = !anim || i < anim.step, now = !!anim && i === anim.step - 1, skipped = stage.status === 'skipped';
    return '<button class="' + RC.cls('stage-card', 'owner-' + stage.owner, lit && 'is-lit', now && 'is-now', skipped && 'is-skipped', expanded === stage.id && 'is-open') +
      '" data-act="expand-stage" data-id="' + esc(stage.id) + '" title="' + esc(stage.summary || '') + '">' +
      '<span class="st-ico">' + RC.icon.stage(stage.id) + '</span><span class="st-main"><span class="st-l">' + esc(stage.label) + '</span>' +
      '<span class="st-s">' + esc(skipped ? 'skipped: ' + (stage.summary || '') : (stage.summary || '')) + '</span></span>' +
      '<span class="st-side">' + (skipped ? '<span class="st-ms">skipped</span>' : '<span class="st-ms">' + fmt.ms(stage.ms) + '</span>') +
      (stage.model_calls > 0 ? '<span class="mc-badge">' + RC.icon('cpu') + 'model x' + stage.model_calls + '</span>' : '') + '</span></button>';
  }

  function countLeaves(node) {
    if (!node) return 0;
    var n = node.type === 'feature' ? 1 : 0;
    (node.children || []).forEach(function (c) { n += countLeaves(c); });
    return n;
  }

  function artifactCard(d) {
    var res = d.res, art = res.artifact || {}, v = res.validation || {};
    var cfs = (art.minimal_counterfactuals || []).length, cls = (art.bound_policy_clauses || []).length;
    var opts = ((art.appeal_path && art.appeal_path.options) || []).length, certs = (art.score_certificates || []).length;
    var sla = art.appeal_path && art.appeal_path.escalation_sla_hours;
    var scheme = String(art.signature || '').split(':')[0] || 'signature';
    return '<div class="artifact"><div class="art-env"><div class="art-sheet"><div class="art-h">' + RC.icon('doc') +
      '<span>Contestability artifact</span><span class="chip chip-' + (v.valid ? 'ok' : 'bad') + '">' + RC.icon(v.valid ? 'check' : 'x') + (v.valid ? 'valid' : 'not valid') + '</span></div>' +
      '<div class="art-grid"><div class="art-sec"><b>' + cfs + '</b><span>minimal counterfactual' + (cfs === 1 ? '' : 's') + '</span></div>' +
      '<div class="art-sec"><b>' + cls + '</b><span>bound policy clause' + (cls === 1 ? '' : 's') + '</span></div>' +
      '<div class="art-sec"><b>' + opts + '</b><span>appeal option' + (opts === 1 ? '' : 's') + (sla ? ', ' + sla + ' h escalation' : '') + '</span></div>' +
      '<div class="art-sec"><b>' + countLeaves(art.causal_derivation) + '</b><span>leaf derivation tree</span></div></div></div>' +
      '<div class="art-seal"><span>' + RC.icon('rosette') + certs + ' score certificate' + (certs === 1 ? '' : 's') + '</span><span>' + RC.icon('hash') + 'Merkle root ' +
      esc(fmt.hashShort(art.merkle_root, 8)) + '</span><span>' + RC.icon('pen') + esc(scheme) + ' signature</span></div></div>' +
      '<div class="art-meta"><code>' + esc(d.id) + '</code> · ' + fmt.kib(res.artifact_bytes) + ' · issued in the same request as the decision</div></div>';
  }

  function pipelineView(s, d) {
    var res = d.res, p = res.pipeline, anim = (s.engine.anim && s.engine.anim.kind === 'pipeline' && s.engine.anim.decisionId === d.id) ? s.engine.anim : null;
    var bank = '', rc = '';
    p.stages.forEach(function (stage, i) {
      var card = stageCard(stage, i, anim, s.engine.expanded);
      if (stage.owner === 'bank') bank += card; else rc += card;
    });
    var re = d.kind === 'reassess';
    var html = '<div class="eng eng-pipe"><div class="eng-top"><div class="eng-title">' +
      (re ? 'Officer re-assessment: the full pipeline, model included' : 'One request: the decision and its artifact') + '</div>' +
      '</div>' +
      '<div class="grp grp-bank"><div class="grp-h">' + RC.icon('bank') + '<span>The bank\'s own decision stack</span><span class="grp-ms">' + fmt.ms(p.decision_ms) + '</span></div><div class="stages">' + bank + '</div></div>' +
      '<div class="grp grp-rc"><div class="grp-h">' + RC.icon('shield') + '<span>What RegContest adds, in the same request</span><span class="grp-ms">' + fmt.ms(p.artifact_ms) + '</span></div><div class="stages">' + rc + '</div></div>';
    if (anim) {
      var now = p.stages[Math.min(p.stages.length, anim.step) - 1];
      html += '<div class="now-strip"><span class="slow-tag">animation slowed - real time ' + fmt.ms(p.total_ms) + '</span><span class="now-t">' +
        (now ? '<b>' + esc(now.label) + '</b> ' + esc(now.summary || '') : 'Request received') + '</span></div>';
      if (anim.step > p.stages.length) html += artifactCard(d);
      return html + '</div>';
    }
    if (s.engine.expanded) {
      var stg = p.stages.filter(function (x) { return x.id === s.engine.expanded; })[0];
      if (stg) {
        var pk = peek(d, stg.id);
        html += '<div class="st-detail"><div class="st-detail-h"><b>' + esc(stg.label) + '</b><button class="icon-btn" data-act="expand-stage" data-id="' + esc(stg.id) + '" title="Close">' + RC.icon('x') + '</button></div>' +
          '<p>' + esc(stg.what) + '</p><p class="st-sum">' + esc(stg.summary || '') + '</p><div class="st-code">' + RC.icon('doc') + '<code>' + esc(stg.code) + '</code></div>' +
          (pk ? '<pre class="peek">' + esc(pk) + '</pre>' : '') + '</div>';
      }
    }
    var mc = p.model_calls, breakdown = callBreakdown(mc);
    html += '<div class="totals"><div class="tot"><b>' + fmt.ms(p.decision_ms) + '</b><span>decision</span></div>' +
      '<div class="tot"><b>' + fmt.ms(p.artifact_ms) + '</b><span>artifact</span></div>' +
      '<div class="tot tot-mc"><b>' + mc.total + '</b><span>model call' + (mc.total === 1 ? '' : 's') + '</span></div></div>' +
      '<div class="measured">' + (breakdown ? '<b>Model calls: ' + esc(breakdown) + '.</b> ' : '') + 'Measured on ' + esc(p.measured_on || 'this machine, this request') + '.</div>';
    return html + artifactCard(d) + '</div>';
  }

  // -------------------------------------------------------------- runtime
  function checkRow(ch, state) {
    var tone = state === 'wait' ? 'wait' : (ch.status === 'pass' ? 'pass' : (ch.status === 'skipped' ? 'skipped' : (ch.decides === 'rejected' ? 'stop' : 'fail')));
    var ico = tone === 'pass' ? 'check' : (tone === 'skipped' ? 'minus' : (tone === 'wait' ? 'dot' : (tone === 'stop' ? 'x' : 'alert')));
    return '<li class="chk-i is-' + tone + (state === 'now' ? ' is-now' : '') + '"><span class="chk-ico">' + RC.icon(ico) + '</span><div class="chk-m"><div class="chk-l">' +
      RC.icon.check(ch.id) + '<span>' + esc(ch.label) + '</span></div><div class="chk-d">' + (state === 'wait' ? '' : esc(ch.detail || '')) + '</div></div></li>';
  }

  function runtimeView(s, c) {
    var res = c.res, checks = res.checks || [], anim = (s.engine.anim && s.engine.anim.kind === 'checks' && s.engine.anim.cid === c.cid) ? s.engine.anim : null;
    var step = anim ? anim.step : checks.length + 1;
    var k = W.kind(res), root = sel.decision(c.rootId);
    var html = '<div class="eng eng-rt"><div class="eng-top"><div class="eng-title">Re-decision runtime</div>' +
      '<div class="eng-who">Works from the artifact alone; this module never imports the model.</div></div>' +
      '<div class="rt-ask">' + (c.origin === 'replay' ? '<span class="chip chip-warn">replayed</span>' : '') + '<span class="rt-who">' + esc(sel.name(root)) +
      ' contests:</span><b>' + esc(c.changes.map(W.changeShort).join('; ')) + '</b></div><ol class="checks">';
    var bounds = null;
    checks.forEach(function (ch, i) {
      html += checkRow(ch, i < step ? (anim && i === step - 1 ? 'now' : 'done') : 'wait');
      if (ch.id === 'bounds') bounds = ch;
    });
    html += '</ol>';
    var boundsShown = bounds && bounds.status !== 'skipped' && step >= checks.length;
    if (boundsShown) html += engine.numberLine(bounds.lower, bounds.upper, bounds.cutoffs || res.cutoffs, bounds.decides);
    if (step > checks.length) {
      html += '<div class="verdict tone-' + k.tone + '"><div class="v-main"><div class="v-word" data-testid="engine-verdict" data-result="' + esc(res.result) + '">' + k.verdict + '</div>' +
        '<div class="v-sub">' + esc(k.sub) + '</div><div class="v-reason">' + esc(res.reason || '') + '</div></div>' +
        '<div class="v-nums"><div class="v-num v-num-mc"><b data-testid="engine-model-calls">' + (res.model_calls || 0) + '</b><span>model calls</span></div>' +
        '<div class="v-num"><b>' + fmt.msFine(res.latency_ms) + '</b><span>measured live</span></div></div></div>';
    } else {
      html += '<div class="verdict verdict-wait"><div class="v-sub">Checking the signed artifact...</div></div>';
    }
    return html + '</div>';
  }

  function idleView() {
    return '<div class="eng eng-idle"><div class="idle-ico">' + RC.icon('shield') + '</div><div class="idle-t">Nothing has run yet</div>' +
      '<p>When an application is submitted on the left, the bank\'s own decision stack and the RegContest stages light up here, with their measured times.</p>' +
      '<ul class="idle-facts"><li>' + RC.icon('doc') + '<span>The artifact is created <b>with</b> the decision, in the same request.</span></li>' +
      '<li>' + RC.icon('zap') + '<span>A contest is re-decided from the artifact with <b>zero model calls</b>.</span></li>' +
      '<li>' + RC.icon('officer') + '<span>When the mathematics cannot decide, the case goes to a <b>human</b>.</span></li></ul></div>';
  }

  engine.render = function (s) {
    var e = s.engine;
    if (e.view === 'pipeline' && sel.decision(e.decisionId)) return pipelineView(s, sel.decision(e.decisionId));
    if (e.view === 'runtime' && sel.contest(e.cid)) return runtimeView(s, sel.contest(e.cid));
    return idleView();
  };

  // ------------------------------------------------------------ animation
  function animStep(kind, key, id, step) {
    var ok = false;
    RC.state.update(function (x) {
      var a = x.engine.anim;
      if (a && a.kind === kind && a[key] === id) { a.step = step; ok = true; }
    });
    return ok;
  }
  function endAnim(kind, key, id) {
    RC.state.update(function (x) { var a = x.engine.anim; if (a && a.kind === kind && a[key] === id) x.engine.anim = null; });
  }

  /** Light the stages one after another (about 250 ms each; the real time is in the caption). */
  engine.playPipeline = function (id) {
    var d = sel.decision(id);
    if (!d || RC.opts.fast) { endAnim('pipeline', 'decisionId', id); return Promise.resolve(); }
    var stages = d.res.pipeline.stages, chain = RC.delay(450);
    stages.forEach(function (stage, i) {
      chain = chain.then(function () {
        if (!animStep('pipeline', 'decisionId', id, i + 1)) return null;
        RC.gesture.reveal(RC.$('.stage-card.is-now'));
        return RC.delay(stage.status === 'skipped' ? 120 : (stage.model_calls > 0 ? 620 : 250));
      });
    });
    return chain.then(function () {
      if (!animStep('pipeline', 'decisionId', id, stages.length + 1)) return null;
      RC.gesture.reveal(RC.$('.artifact'));
      return RC.delay(1300);
    }).then(function () { endAnim('pipeline', 'decisionId', id); });
  };

  /** Tick through the five checks, then show the verdict. */
  engine.playChecks = function (cid) {
    var c = sel.contest(cid);
    if (!c || RC.opts.fast) { endAnim('checks', 'cid', cid); return Promise.resolve(); }
    var n = (c.res.checks || []).length, chain = RC.delay(350);
    for (var i = 1; i <= n; i++) {
      (function (k) {
        chain = chain.then(function () {
          if (!animStep('checks', 'cid', cid, k)) return null;
          return RC.delay(k === n ? 900 : 430);
        });
      })(i);
    }
    return chain.then(function () {
      endAnim('checks', 'cid', cid);
      RC.gesture.reveal(RC.$('.verdict'));
      return RC.delay(300);
    });
  };

  RC.on('expand-stage', function (ds) {
    RC.state.update(function (x) { x.engine.expanded = x.engine.expanded === ds.id ? null : ds.id; });
    RC.gesture.reveal(RC.$('.st-detail'));
  });
})();
