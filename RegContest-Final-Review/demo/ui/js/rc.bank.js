/* RegContest final-review story demo -- the bank's side (right pane).
 *
 * Tabs: Work queue (loan officer), Case file, Policy desk, Auditor (rc.audit.js).
 * The queue is derived from the decisions and contests of this session
 * (RC.sel.queue). Recording an officer decision is demo-layer bookkeeping kept
 * in the browser; the full re-assessment is a real server call that does run
 * the model.
 */
(function () {
  'use strict';
  var RC = window.RC, fmt = RC.fmt, esc = RC.esc, W = RC.words, sel = RC.sel;
  var bank = RC.bank = {};

  function st() { return RC.state.get(); }

  var TABS = [['queue', 'Work queue', 'inbox'], ['case', 'Case file', 'folder'], ['policy', 'Policy desk', 'sliders'], ['audit', 'Auditor', 'auditor']];

  bank.renderHead = function (s) {
    var q = sel.queue(), aud = s.bank.tab === 'audit';
    var sub = aud ? 'independent verification: no model, no bank systems' : (s.bank.tab === 'policy' ? 'policy desk' : 'loan officer\'s desk');
    return '<div class="' + RC.cls('pane-head', aud ? 'ph-audit' : 'ph-bank') + '"><span class="ph-ico">' + RC.icon(aud ? 'auditor' : 'bank') +
      '</span><span class="ph-t">' + (aud ? 'Auditor' : 'The bank') + '</span><span class="ph-s">' + sub + '</span><span class="ph-key">3</span></div>' +
      '<div class="tabs">' + TABS.map(function (t) {
        return '<button class="' + RC.cls('tab', 'tab-' + t[0], s.bank.tab === t[0] && 'is-on') + '" data-act="bank-tab" data-tab="' + t[0] + '">' + RC.icon(t[2]) +
          '<span class="tab-l">' + t[1] + '</span>' + (t[0] === 'queue' ? '<span class="' + RC.cls('tab-badge', !q.open.length && 'is-zero') +
          '" data-testid="queue-open-count">' + q.open.length + '</span>' : '') + '</button>';
      }).join('') + '</div>';
  };

  // ---------------------------------------------------------------- queue
  function mcChip(n) { return '<span class="' + RC.cls('mc', n ? 'mc-some' : 'mc-zero') + '">' + RC.icon('cpu') + 'model calls ' + n + '</span>'; }

  function queueView(s) {
    var q = sel.queue();
    var html = '<div class="q"><div class="q-h"><span>Needs a human</span><span class="' + RC.cls('count', q.open.length ? 'count-warn' : 'count-zero') + '">' + q.open.length + '</span></div>';
    if (!q.open.length) html += '<div class="q-empty">' + RC.icon('check') + '<span>Nothing is waiting for a loan officer.</span></div>';
    q.open.forEach(function (it) {
      html += '<button class="q-item" data-act="open-case" data-key="' + esc(it.key) + '" data-testid="queue-item"><span class="avatar">' + esc(sel.initials(it.who)) +
        '</span><span class="q-main"><b>' + esc(it.who) + '</b><span class="q-ask">' + esc(it.asked) + '</span><span class="q-why">' + RC.icon('alert') +
        '<span>Why it is here: ' + esc(it.why) + '</span></span></span><span class="chip chip-warn">' + RC.icon('clock') + '48 h</span></button>';
    });
    if (q.resolved.length) {
      html += '<div class="q-h"><span>Closed by a loan officer</span><span class="count count-zero">' + q.resolved.length + '</span></div>';
      q.resolved.forEach(function (it) {
        var ow = sel.officerWords(it.record.action);
        html += '<button class="q-auto" data-act="open-case" data-key="' + esc(it.key) + '"><span class="tone-dot tone-' + ow.tone + '"></span><span class="q-main"><b>' +
          esc(it.who) + '</b><span>' + esc(it.asked) + '</span></span><span class="chip chip-' + ow.tone + '">' + esc(ow.short) + '</span></button>';
      });
    }
    html += '<div class="q-h"><span>Decided automatically</span><span class="count count-ok">' + q.auto.length + '</span></div>';
    if (!q.auto.length) html += '<div class="q-empty q-empty-plain"><span>No decisions yet in this session.</span></div>';
    q.auto.forEach(function (it) {
      html += '<button class="q-auto" data-act="open-case" data-key="' + esc(it.key) + '"><span class="tone-dot tone-' + it.tone + '"></span><span class="q-main"><b>' +
        esc(it.who) + '</b><span>' + esc(it.what) + '</span></span>' + mcChip(it.modelCalls) + '</button>';
    });
    return html + '<div class="q-foot">Contests answered from the artifact never reach this queue and never call the model.</div></div>';
  }

  // ------------------------------------------------------------ case file
  function treeNode(n) {
    var label, kids = n.children || [];
    if (n.type === 'decision') label = '<b>Decision</b>';
    else if (n.type === 'policy_check') label = '<b>Policy check</b> ' + esc(n.clause_id || '') + ': ' + esc(n.outcome || '');
    else if (n.type === 'model_score') label = '<b>Model score</b> ' + fmt.score(n.score);
    else label = '<b>' + esc(W.pretty(n.type)) + '</b>';
    var leaves = kids.filter(function (k) { return k.type === 'feature'; }), inner = kids.filter(function (k) { return k.type !== 'feature'; });
    var html = '<li class="tn tn-' + esc(n.type) + '"><span class="tn-l">' + label + '</span>';
    if (leaves.length) {
      html += '<div class="tn-leaves">' + leaves.map(function (k) {
        return '<span class="leaf">' + esc(W.short(k.feature)) + ' <em>' + esc(W.value(k.feature, k.value)) + '</em></span>';
      }).join('') + '</div>';
    }
    if (n.top_contributions && n.top_contributions.length) {
      html += '<div class="tn-top">indicative factors: ' + n.top_contributions.map(function (c) {
        return esc(W.short(c.feature)) + ' (' + esc(c.direction) + ')';
      }).join(', ') + '</div>';
    }
    if (inner.length) html += '<ul>' + inner.map(treeNode).join('') + '</ul>';
    return html + '</li>';
  }

  function figures(res) {
    var f = res.features || res.application || {};
    return '<div class="figs">' + Object.keys(f).map(function (k) {
      return '<div class="fig"><span>' + esc(W.short(k)) + '</span><b>' + esc(W.value(k, f[k])) + '</b></div>';
    }).join('') + '</div>';
  }

  /** "No artifact issued", as the officer sees it (a refused application, or a
   *  re-assessment that ended refused). */
  function noArtifactBox(res, refId) {
    var mw = W.decision(res.model_decision);
    return '<div class="re-result re-refused tone-warn" data-testid="officer-no-artifact"><div class="re-top"><span class="re-word">No artifact issued</span></div>' +
      '<p class="re-why">' + esc(res.reason || '') + '</p>' +
      '<div class="re-nums"><div><b>' + fmt.score(res.score) + '</b><span>model score (' + esc(mw.upper.toLowerCase()) + ' on its own)</span></div><div><b>' +
      res.pipeline.model_calls.total + '</b><span>model call' + (res.pipeline.model_calls.total === 1 ? '' : 's') + '</span></div></div>' +
      '<div class="re-new"><code>' + esc('Code: ' + (res.code || 'regcontest/assembler.py generate_artifact()')) + '</code>' +
      (refId ? ' · reference <code>' + esc(refId) + '</code>' : '') + '</div></div>';
  }

  function officerBlock(s, cs) {
    var key = cs.key, o = s.officer[key] || {}, rec = o.record, c = cs.contest;
    var html = '<div class="sec sec-officer"><div class="sec-h">' + RC.icon('officer') + '<span>Loan officer\'s actions</span></div>';
    if (c) {
      var re = o.reassessId ? sel.decision(o.reassessId) : null;
      var reRefused = o.reassessRefusalId ? sel.refusal(o.reassessRefusalId) : null;
      if (reRefused) {
        html += '<div class="re-lead">Full pipeline on the contested figures:</div>' + noArtifactBox(reRefused.res, reRefused.id);
      } else if (re) {
        var w = W.decision(re.res.decision);
        html += '<div class="re-result tone-' + w.tone + '"><div class="re-top"><span class="re-word">' + w.upper + '</span><span>full pipeline on the contested figures</span></div>' +
          '<div class="re-nums"><div><b>' + fmt.score(re.res.score) + '</b><span>model score</span></div><div><b>' + re.res.pipeline.model_calls.total +
          '</b><span>model call' + (re.res.pipeline.model_calls.total === 1 ? '' : 's') + '</span></div></div>' +
          '<div class="re-new">New artifact <code>' + esc(re.id) + '</code> issued for the contested figures. The earlier record <code>' +
          esc(re.res.previous_decision_id || re.res.supersedes || c.decisionId) + '</code> is not revoked in this demo.</div></div>';
      } else {
        html += '<button class="btn btn-navy btn-block" data-act="officer-reassess" data-testid="officer-reassess"' + (rec ? ' disabled' : '') + '>' + RC.icon('cpu') +
          '<span>Run full re-assessment (this calls the model)</span></button>';
        if (o.reassessError) html += '<div class="inline-err">' + RC.icon('alert') + '<span>' + esc(o.reassessError) + '</span></div>';
      }
    }
    if (cs.kind === 'refusal') html += '<div class="re-lead">There is no artifact to work from: the officer decides on the application figures.</div>';
    if (rec) {
      var ow = sel.officerWords(rec.action);
      html += '<div class="recorded tone-' + ow.tone + '">' + RC.icon('check') + '<div><b>Recorded: ' + esc(ow.label) + '</b><span>' + esc(rec.note || '') +
        '</span><small>Customer notified on the app. Officer records are demo-layer bookkeeping in this page.</small></div></div>';
    } else {
      html += '<div class="pick-row">' + [['approve', 'Approve'], ['decline', 'Decline'], ['more_evidence', 'Ask for more evidence']].map(function (a) {
        return '<button class="' + RC.cls('pick', 'pick-' + a[0], s.bank.recordAction === a[0] && 'is-on') + '" data-act="officer-pick" data-action="' + a[0] + '">' + a[1] + '</button>';
      }).join('') + '</div><input class="note" type="text" data-input="officer-note" placeholder="Short note for the file" value="' + esc(s.bank.recordNote || '') + '">' +
        '<button class="btn btn-primary btn-block" data-act="officer-record" data-testid="officer-record"' + (s.bank.recordAction ? '' : ' disabled') + '>' +
        '<span>Record decision and notify customer</span></button>';
    }
    return html + '</div>';
  }

  function clauseSection(res) {
    return '<div class="sec"><div class="sec-h">' + RC.icon('scales') + '<span>Bound policy clause</span></div>' + (res.clauses || []).map(function (cl) {
      var ok = cl.outcome === 'satisfied';
      return '<div class="clause tone-' + (ok ? 'ok' : 'bad') + '"><div class="clause-t"><code>' + esc(cl.predicate) + '</code><span class="chip chip-' + (ok ? 'ok' : 'bad') + '">' +
        esc(cl.outcome) + '</span></div><div class="clause-m">actual ' + Number(cl.actual_value).toFixed(3) + ' against threshold ' + fmt.cut(cl.threshold) + ' · ' +
        esc(cl.title) + '</div><div class="clause-r">' + esc(W.clauseSource(cl.clause_id)) + '</div></div>';
    }).join('') + '</div>';
  }

  /** The case file of an application for which no artifact could be issued. */
  function refusalCaseView(s, cs) {
    var r = cs.refusal, res = r.res, mw = W.decision(res.model_decision);
    var html = '<div class="case" data-testid="case-refusal"><div class="case-head"><span class="avatar avatar-lg">' + esc(sel.initials(sel.name(r))) + '</span><div class="case-id"><b>' +
      esc(sel.name(r)) + '</b><span>Personal loan · no artifact · <code>' + esc(r.id) + '</code></span></div><div class="case-dec"><span class="chip chip-warn">NO ARTIFACT</span>' +
      '<span class="case-score">score ' + fmt.score(res.score) + '</span></div></div>';
    html += '<div class="sec sec-contest tone-warn"><div class="sec-h">' + RC.icon('stop') + '<span>No artifact issued</span></div>' +
      '<div class="ct-why">' + RC.icon('alert') + '<span>Why it is here: ' + esc(W.refusalWhy(res)) + '.</span></div>' +
      '<p class="re-why">' + esc(res.reason || '') + '</p>' +
      '<div class="ct-meta"><span class="ev">' + RC.icon('cpu') + 'the model\'s own outcome: ' + esc(mw.upper) + ', score ' + fmt.score(res.score) + '</span><span class="ev">' +
      RC.icon('cpu') + 'model calls ' + res.pipeline.model_calls.total + '</span><span class="ev">' + RC.icon('doc') + esc('Code: ' + (res.code || '')) + '</span></div></div>';
    html += officerBlock(s, cs);
    html += '<div class="sec"><div class="sec-h">' + RC.icon('list') + '<span>Application figures</span></div>' + figures(res) + '</div>';
    html += clauseSection(res);
    return html + '<div class="q-foot">Nothing about this application is in the Auditor tab: there is no artifact to verify.</div></div>';
  }

  function caseView(s) {
    var cs = sel.caseOf(s.bank.caseKey);
    if (cs && cs.kind === 'refusal') return refusalCaseView(s, cs);
    if (!cs || !cs.root) {
      return '<div class="empty">' + RC.icon('folder') + '<div class="empty-t">No case is open</div><p>Open one from the work queue.</p>' +
        '<button class="btn btn-ghost" data-act="bank-tab" data-tab="queue">Go to the work queue</button></div>';
    }
    var root = cs.root, res = root.res, art = res.artifact || {}, w = W.decision(res.decision), c = cs.contest;
    var html = '<div class="case"><div class="case-head"><span class="avatar avatar-lg">' + esc(sel.initials(sel.name(root))) + '</span><div class="case-id"><b>' +
      esc(sel.name(root)) + '</b><span>Personal loan · <code>' + esc(root.id) + '</code></span></div><div class="case-dec"><span class="chip chip-' + w.tone + '">' +
      w.upper + '</span><span class="case-score">score ' + fmt.score(res.score) + '</span></div></div>';

    var needsOfficer = (c && (c.res.result === 'escalated' || c.res.result === 'manual_review')) || (!c && res.decision === 'manual_review');
    if (c) {
      var k = W.kind(c.res), bounds = (c.res.checks || []).filter(function (x) { return x.id === 'bounds'; })[0];
      html += '<div class="sec sec-contest tone-' + k.tone + '"><div class="sec-h">' + RC.icon('swap') + '<span>' + (c.origin === 'replay' ? 'Replayed contest' : 'Contest') +
        ': ' + k.verdict.toLowerCase() + '</span></div><div class="ct-change">' + esc(c.changes.map(W.changeShort).join('; ')) + '</div>' +
        '<div class="ct-why">' + RC.icon(needsOfficer ? 'alert' : 'check') + '<span>' + (needsOfficer ? 'Why it is here: ' : 'Outcome: ') + esc(k.queue) + '. ' +
        esc(W.reason(c.res.reason)) + '</span></div>';
      if (bounds && bounds.status !== 'skipped') html += RC.engine.numberLine(bounds.lower, bounds.upper, bounds.cutoffs || c.res.cutoffs, bounds.decides);
      html += '<div class="ct-meta">' + (c.evidence ? '<span class="ev">' + RC.icon('clip') + esc(c.evidence.label) + ' (declared, not verified)</span>' : '<span class="ev">' +
        RC.icon('clip') + 'no evidence attached</span>') + '<span class="ev">' + RC.icon('cpu') + 'model calls ' + (c.res.model_calls || 0) + '</span><span class="ev">' +
        RC.icon('clock') + fmt.msFine(c.res.latency_ms) + '</span></div></div>';
    }
    if (needsOfficer) html += officerBlock(s, cs);
    else html += '<div class="auto-note">' + RC.icon('check') + '<span>Decided automatically. No officer action is needed.</span></div>';

    html += '<div class="sec"><div class="sec-h">' + RC.icon('list') + '<span>Application figures</span></div>' + figures(res) + '</div>';
    html += clauseSection(res);
    if (art.causal_derivation) {
      html += '<div class="sec"><div class="sec-h">' + RC.icon('tree') + '<span>Derivation tree: ' + esc(res.decision) + '</span></div><ul class="tree">' + treeNode(art.causal_derivation) + '</ul></div>';
    }
    var cf0 = (art.minimal_counterfactuals || [])[0];
    html += '<div class="sec"><div class="sec-h">' + RC.icon('doc') + '<span>Signed artifact (the record the customer holds)</span></div><div class="kv">' +
      '<div><span>Artifact</span><b><code>' + esc(art.decision_id || root.id) + '</code></b></div>' +
      '<div><span>Issued</span><b>' + esc(fmt.stamp(art.issued_at)) + '</b></div>' +
      '<div><span>Policy bundle</span><b><code>' + esc(art.policy_bundle_version) + '</code></b></div>' +
      '<div><span>Model version</span><b><code>' + esc(art.model_version) + '</code></b></div>' +
      '<div><span>Counterfactual validity</span><b>' + (cf0 ? esc(String(cf0.temporal_validity).replace(/^(\d+)d$/, '$1 days')) : 'none issued') + '</b></div>' +
      '<div><span>Envelope</span><b>' + ((res.validation && res.validation.valid) ? 'signature and Merkle root valid' : 'not valid') + '</b></div></div></div>';
    return html + '</div>';
  }

  // ----------------------------------------------------------- policy desk
  function policyView(s) {
    var p = s.policy || {}, shipped = !!p.is_shipped_policy, stale = p.stale_artifacts || [];
    var approved = sel.approvedContest(s.mainId), main = sel.main();
    var replayed = RC.story.findContest(s, 'esc_stale', true);
    var html = '<div class="pol"><div class="' + RC.cls('pol-card', !shipped && 'is-changed') + '"><div class="pol-row"><div class="pol-big"><b>' + fmt.cut(p.foir_cap) +
      '</b><span>FOIR cap</span></div><div class="pol-info"><div><span>Policy bundle</span><code>' + esc(p.policy_bundle_version) + '</code></div>' +
      '<div><span>Clause</span><code>' + esc(p.clause_id) + '</code></div><div><span>Score cutoffs</span><b>review ' + fmt.cut(p.review_cutoff) + ' · approve ' +
      fmt.cut(p.approve_cutoff) + '</b></div></div></div><div class="pol-reg">' + esc(p.clause_title || '') + ' · ' + esc(W.clauseSource(p.clause_id)) + '</div>' +
      (!shipped ? '<div class="pol-flag">' + RC.icon('alert') + 'Changed for this demo. Shipped cap: ' + fmt.cut(p.shipped_foir_cap) + '</div>' : '') + '</div>' +
      '<div class="pol-actions"><button class="btn btn-amber" data-act="policy-tighten" data-testid="policy-tighten"' + (shipped ? '' : ' disabled') +
      '>Tighten FOIR cap to 0.40</button><button class="btn btn-ghost" data-act="policy-restore" data-testid="policy-restore"' + (shipped ? ' disabled' : '') +
      '>Restore ' + fmt.cut(p.shipped_foir_cap) + '</button></div>';
    if (!shipped) {
      html += '<div class="pol-stale">' + RC.icon('alert') + '<div><b>' + RC.plural(stale.length, 'artifact') + '</b> issued under the old cap ' + (stale.length === 1 ? 'is' : 'are') +
        ' now stale. Any contest replayed against ' + (stale.length === 1 ? 'it' : 'them') + ' is refused and sent to a loan officer.' +
        (stale.length ? '<div class="stale-ids">' + stale.map(function (a) { return '<code>' + esc(a.decision_id) + '</code>'; }).join(' ') + '</div>' : '') + '</div></div>';
    } else if (replayed) {
      html += '<div class="pol-ok">' + RC.icon('check') + '<span>Policy restored to the shipped cap ' + fmt.cut(p.foir_cap) + '. Artifacts issued under it are valid again.</span></div>';
    }
    if (approved && main) {
      html += '<button class="btn btn-navy btn-block" data-act="policy-replay"' + (shipped ? ' disabled' : '') + '>' + RC.icon('play') + '<span>Replay ' +
        esc(sel.name(main).split(' ')[0]) + '\'s approved contest now</span></button>';
      if (shipped && !replayed) html += '<div class="pol-hint">Tighten the cap first: the replay shows what happens to a contest that was approved under the old policy.</div>';
    } else {
      html += '<div class="pol-hint">Once a contest has been approved from an artifact, it can be replayed here after a policy change.</div>';
    }
    if (replayed) {
      var findings = ((replayed.res.drift && replayed.res.drift.findings) || []).map(function (f) { return f.kind; });
      html += '<div class="pol-replay"><div class="pr-h"><span class="chip chip-warn">ESCALATED</span><span>replay refused: the artifact is stale</span></div>' +
        '<div class="pr-f">' + findings.map(function (f) { return '<code>' + esc(f) + '</code>'; }).join(' ') + '</div><div class="pr-m">Model calls ' +
        (replayed.res.model_calls || 0) + ' · sent to the work queue</div></div>';
    }
    return html + '</div>';
  }

  bank.render = function (s) {
    if (s.bank.tab === 'case') return caseView(s);
    if (s.bank.tab === 'policy') return policyView(s);
    if (s.bank.tab === 'audit') return RC.audit.render(s);
    return queueView(s);
  };

  // --------------------------------------------------------------- actions
  RC.on('bank-tab', function (ds) { RC.state.update(function (x) { x.bank.tab = ds.tab; }); });
  RC.on('open-case', function (ds) {
    RC.state.update(function (x) {
      if (x.bank.caseKey !== ds.key) { x.bank.recordAction = null; x.bank.recordNote = ''; }
      x.bank.caseKey = ds.key; x.bank.tab = 'case';
    });
  });
  RC.on('officer-pick', function (ds) { RC.state.update(function (x) { x.bank.recordAction = ds.action; }); });
  RC.onInput('officer-note', function (el) { RC.state.update(function (x) { x.bank.recordNote = el.value; }); });

  RC.on('officer-reassess', function () {
    var s = st(), cs = sel.caseOf(s.bank.caseKey);
    if (!cs || !cs.contest) return;
    var c = cs.contest, key = cs.key;
    var body = {
      decision_id: c.decisionId,
      proposed_changes: c.changes.map(function (ch) { return { feature: ch.feature, to: ch.to }; }),
      applicant: cs.root.applicant || null
    };
    return RC.api.call('POST', '/demo/api/reassess', body).then(function (res) {
      if (res && res.refused) {
        // The full pipeline ended with no artifact: shown as that, not as an error,
        // and "Ask for more evidence" is preselected for the officer.
        var rid = res.refusal_id;
        RC.state.update(function (x) {
          x.seq += 1;
          x.refusals[rid] = { id: rid, kind: 'refused', origin: 'reassess', seq: x.seq, applicant: res.applicant || cs.root.applicant, rootId: c.rootId, res: res };
          x.refusalOrder.push(rid);
          if (res.policy) x.policy = res.policy;
          x.officer[key] = x.officer[key] || {};
          x.officer[key].reassessRefusalId = rid; x.officer[key].reassessError = null;
          x.bank.recordAction = 'more_evidence';
          x.bank.recordNote = 'Full re-assessment on the contested figures: no artifact could be issued.';
          x.engine = { view: 'pipeline', decisionId: rid, cid: null, anim: { kind: 'pipeline', decisionId: rid, step: 0 }, expanded: null };
        });
        return RC.engine.playPipeline(rid);
      }
      var id = res.decision_id, w = W.decision(res.decision);
      RC.state.update(function (x) {
        x.seq += 1;
        x.decisions[id] = { id: id, kind: 'reassess', seq: x.seq, applicant: res.applicant || cs.root.applicant, rootId: c.rootId,
          previousId: res.previous_decision_id || res.supersedes || c.decisionId, res: res };
        x.order.push(id);
        if (res.policy) x.policy = res.policy;
        x.officer[key] = x.officer[key] || {};
        x.officer[key].reassessId = id; x.officer[key].reassessError = null;
        x.bank.recordAction = res.decision === 'approved' ? 'approve' : (res.decision === 'rejected' ? 'decline' : 'more_evidence');
        x.bank.recordNote = 'Full re-assessment on the contested figures: ' + w.upper.toLowerCase() + ' (score ' + fmt.score(res.score) + ').';
        x.engine = { view: 'pipeline', decisionId: id, cid: null, anim: { kind: 'pipeline', decisionId: id, step: 0 }, expanded: null };
      });
      return RC.engine.playPipeline(id);
    }, function (err) {
      var lost = RC.isStoryLost(err);
      if (lost || (err && err.status >= 400 && err.status < 500)) {
        RC.state.update(function (x) {
          x.officer[key] = x.officer[key] || {};
          x.officer[key].reassessError = lost ? RC.MSG_STORY_LOST
            : 'The automated pipeline cannot take this case: ' + (RC.api.detailText(err.detail) || err.message);
        });
        if (!lost) return;
      }
      throw err;                                   // RC.fail shows the toast
    });
  });

  RC.on('officer-record', function () {
    var s = st(), key = s.bank.caseKey, action = s.bank.recordAction;
    if (!key || !action) return;
    RC.state.update(function (x) {
      x.seq += 1;
      x.officer[key] = x.officer[key] || {};
      x.officer[key].record = { action: action, note: String(x.bank.recordNote || '').trim(), seq: x.seq };
      x.bank.recordAction = null; x.bank.recordNote = '';
    });
  });

  function setPolicy(cap) {
    return RC.api.call('POST', '/demo/api/policy', { foir_cap: cap }).then(function (res) {
      RC.state.update(function (x) { x.policy = res; });
    });
  }
  bank.setPolicy = setPolicy;
  RC.on('policy-tighten', function () { return setPolicy(0.4); });
  RC.on('policy-restore', function () {
    var p = st().policy || {};
    return setPolicy(p.shipped_foir_cap || 0.5);
  });
  RC.on('policy-replay', function () {
    var s = st(), c = sel.approvedContest(s.mainId);
    if (!c) return;
    return RC.submitContest(c.body || { decision_id: c.decisionId, proposed_changes: c.changes.map(function (ch) { return { feature: ch.feature, to: ch.to }; }) }, c.rootId, 'replay', c.cfId || null);
  });
})();
