/* RegContest final-review story demo -- the one store.
 *
 * All case state lives in the browser: decisions, contests, officer records,
 * what each pane is showing, and where the story is. The store is mirrored to
 * sessionStorage so an accidental refresh restores the story where it was.
 *
 *   RC.state.get()          the state object (plain, JSON-serialisable)
 *   RC.state.update(fn)     mutate the state inside fn, then notify
 *   RC.state.changed()      notify without a mutator
 *   RC.state.subscribe(fn)  be told after every change
 *   RC.state.reset()        back to an empty story
 *   RC.sel.*                read-only views derived from the state
 *
 * Nothing in here talks to the server. API responses are stored exactly as
 * received (under `res`) and are never modified.
 */
(function () {
  'use strict';
  var RC = window.RC;

  var VERSION = 4;                              // 4: refusals, and what created each contest (cfId)
  var state = null;
  var listeners = [];
  var saveTimer = null;

  function fresh() {
    return {
      v: VERSION,
      mode: RC.api.mode,
      seq: 0,                                   // orders decisions, contests and officer records
      policy: null,                             // latest policy view returned by the server
      ui: { focus: 'customer', railCollapsed: false, cue: RC.params.notes, scoreboard: false },
      story: { index: 0, ran: {}, startedAt: null, frontier: -1, seen: {} },
      decisions: {},                            // id -> {id, kind, seq, applicant, rootId, previousId, res}
      order: [],                                // decision ids in the order they were issued
      refusals: {},                             // id -> {id, origin 'apply'|'reassess', seq, applicant, rootId, res}:
                                                //   applications for which NO artifact could be issued
      refusalOrder: [],
      mainId: null,                             // Priya's decision: the artifact the story is about
      contests: [],                             // {cid, seq, decisionId, rootId, changes, evidence, origin, cfId, res}
                                                //   cfId: the artifact's counterfactual it was made from, or null
      officer: {},                              // case key -> {reassessId, reassessRefusalId, reassessError, record}
      customer: {
        screen: 'home',                         // home | form | deciding | decision | refused | contest | contesting | result
        personaId: null,
        form: { name: '', values: {} },
        errors: {}, serverError: null,
        rootId: null,                           // the application the phone is showing (a decision id, or a refusal id)
        draft: null,                            // {rootId, values, other, cfId, errors, serverError}
        cid: null,                              // the contest whose result the phone is showing
        compare: false
      },
      engine: { view: 'idle', decisionId: null, cid: null, anim: null, expanded: null },
      bank: { tab: 'queue', caseKey: null, recordAction: null, recordNote: '' },
      audit: {
        decisionId: null, open: 'verify',
        verify: {},                             // decision id -> verify response
        tamper: { decision: false, income: false }, tamperRes: null,
        disclose: { field: 'decision', data: null, res: null, forged: null, forgedRes: null },
        zk: null, zkError: null
      },
      evidence: null,                           // GET /demo/api/evidence (closing scoreboard)
      card: null                                // GET /v2/demo/second-use-case, without the artifact
    };
  }

  function storageKey() {
    var mode = RC.api.mode;
    var suffix = (mode === 'replay' && RC.api.meta && RC.api.meta.recorded_at) ? '.' + RC.api.meta.recorded_at : '';
    return 'rc.final.state.v' + VERSION + '.' + mode + suffix;
  }

  function save() {
    saveTimer = null;
    try { window.sessionStorage.setItem(storageKey(), JSON.stringify(state)); } catch (e) { /* quota or disabled storage: the demo still runs */ }
  }
  function scheduleSave() {
    if (saveTimer !== null) return;
    saveTimer = window.setTimeout(save, 150);
  }

  /** After a reload nothing can still be in flight: settle every transient bit. */
  function settle(s) {
    s.engine.anim = null;
    var c = s.customer;
    if (c.screen === 'deciding') c.screen = (c.rootId && s.decisions[c.rootId]) ? 'decision' : ((c.rootId && s.refusals[c.rootId]) ? 'refused' : 'form');
    if (c.screen === 'refused' && !(c.rootId && s.refusals[c.rootId])) c.screen = 'home';
    if (c.screen === 'contesting') c.screen = (c.cid && RC.sel.contestIn(s, c.cid)) ? 'result' : (c.draft ? 'contest' : 'decision');
    if ((c.screen === 'decision' || c.screen === 'result' || c.screen === 'contest') && !(c.rootId && s.decisions[c.rootId])) c.screen = 'home';
    if (c.screen === 'result' && !RC.sel.contestIn(s, c.cid)) c.screen = 'decision';
    if (c.screen === 'contest' && !c.draft) c.screen = 'decision';
    return s;
  }

  RC.state = {
    get: function () { return state; },
    update: function (fn) { fn(state); RC.state.changed(); return state; },
    changed: function () {
      scheduleSave();
      for (var i = 0; i < listeners.length; i++) listeners[i](state);
    },
    subscribe: function (fn) { listeners.push(fn); },
    reset: function (policy) {
      var keepUi = state ? { railCollapsed: state.ui.railCollapsed, cue: state.ui.cue } : null;
      state = fresh();
      if (keepUi) { state.ui.railCollapsed = keepUi.railCollapsed; state.ui.cue = keepUi.cue; }
      if (policy) state.policy = policy;
      RC.state.changed();
      return state;
    },
    /** Load the mirrored state if there is a compatible one. Returns true when restored. */
    restore: function () {
      state = fresh();
      if (RC.api.recording) return false;            // a recording always starts from a clean story
      try {
        var raw = window.sessionStorage.getItem(storageKey());
        if (!raw) return false;
        var old = JSON.parse(raw);
        if (!old || old.v !== VERSION || old.mode !== RC.api.mode) return false;
        var base = fresh();
        for (var k in base) if (Object.prototype.hasOwnProperty.call(old, k)) base[k] = old[k];
        if (!RC.params.notes) base.ui.cue = false;
        state = settle(base);
        return true;
      } catch (e) { state = fresh(); return false; }
    },
    flush: function () { if (saveTimer !== null) { window.clearTimeout(saveTimer); save(); } },
    clearStored: function () { try { window.sessionStorage.removeItem(storageKey()); } catch (e) { /* ignore */ } }
  };

  // ------------------------------------------------------------- selectors
  var sel = RC.sel = {};

  sel.decision = function (id) { return id ? (state.decisions[id] || null) : null; };
  /** An application for which the assembler refused to issue an artifact. */
  sel.refusal = function (id) { return id ? (state.refusals[id] || null) : null; };
  /** One pipeline run by id: a decision with its artifact, or a refusal. */
  sel.run = function (id) { return sel.decision(id) || sel.refusal(id); };
  sel.refusedApplications = function () {
    return state.refusalOrder.map(sel.refusal).filter(function (r) { return r && r.origin === 'apply'; });
  };
  sel.main = function () { return sel.decision(state.mainId); };
  sel.contestIn = function (s, cid) {
    for (var i = 0; i < s.contests.length; i++) if (s.contests[i].cid === cid) return s.contests[i];
    return null;
  };
  sel.contest = function (cid) { return cid ? sel.contestIn(state, cid) : null; };
  sel.contestsOf = function (rootId) {
    return state.contests.filter(function (c) { return c.rootId === rootId; });
  };
  sel.applications = function () {
    return state.order.map(sel.decision).filter(function (d) { return d && d.kind === 'apply'; });
  };
  sel.name = function (d) { return (d && d.applicant && d.applicant.name) || 'Walk-in applicant'; };
  sel.initials = function (name) {
    var parts = String(name || '').trim().split(/\s+/).filter(Boolean);
    if (!parts.length) return 'A';
    return (parts[0].charAt(0) + (parts.length > 1 ? parts[parts.length - 1].charAt(0) : '')).toUpperCase();
  };
  sel.persona = function (id) {
    var list = (RC.boot && RC.boot.personas) || [];
    for (var i = 0; i < list.length; i++) if (list[i].id === id) return list[i];
    return null;
  };

  /** Why a decision came out as it did at decision time. */
  sel.decidedBy = function (res) {
    if (res.binding_clauses && res.binding_clauses.length) return 'policy';
    return 'score';
  };

  /** Model calls: at decision time, across contests, and in officer re-assessments.
   *  While a pipeline animation plays, the calls of the stages not yet lit are
   *  held back so the counter climbs in step with the picture. */
  sel.counters = function () {
    var out = { decision: 0, contest: 0, officer: 0, decisions: 0, contests: 0, reassessments: 0, refused: 0 };
    var anim = state.engine.anim;
    function calls(id, res) {
      var total = res.pipeline.model_calls.total;
      if (anim && anim.kind === 'pipeline' && anim.decisionId === id) {
        total = 0;
        var stages = res.pipeline.stages;
        for (var i = 0; i < stages.length && i < anim.step; i++) total += stages[i].model_calls || 0;
      }
      return total;
    }
    state.order.forEach(function (id) {
      var d = state.decisions[id];
      if (!d) return;
      var total = calls(id, d.res);
      if (d.kind === 'reassess') { out.officer += total; out.reassessments += 1; }
      else { out.decision += total; out.decisions += 1; }
    });
    // A refused application has no artifact, but the model WAS called for it.
    state.refusalOrder.forEach(function (id) {
      var r = state.refusals[id];
      if (!r) return;
      var total = calls(id, r.res);
      if (r.origin === 'reassess') { out.officer += total; out.reassessments += 1; }
      else { out.decision += total; out.refused += 1; }
    });
    state.contests.forEach(function (c) { out.contest += (c.res.model_calls || 0); out.contests += 1; });
    return out;
  };

  /** Case key helpers: "d:<decision id>" for a review-band application,
   *  "c:<contest id>" for a contest that needs a human,
   *  "r:<refusal id>" for an application with no artifact. */
  sel.caseOf = function (key) {
    if (!key) return null;
    var kind = key.charAt(0), id = key.slice(2);
    if (kind === 'r') { var r = sel.refusal(id); return r ? { key: key, kind: 'refusal', refusal: r, decision: null, contest: null, root: null } : null; }
    if (kind === 'd') { var d = sel.decision(id); return d ? { key: key, kind: 'decision', decision: d, contest: null, root: sel.decision(d.rootId) || d } : null; }
    var c = sel.contest(id);
    if (!c) return null;
    return { key: key, kind: 'contest', decision: sel.decision(c.decisionId), contest: c, root: sel.decision(c.rootId) };
  };

  /** The officer's work queue, derived from decisions and contests. */
  sel.queue = function () {
    var open = [], resolved = [], auto = [];
    sel.applications().forEach(function (d) {
      var res = d.res, key = 'd:' + d.id;
      if (res.decision === 'manual_review') {
        var item = {
          key: key, kind: 'decision', seq: d.seq, decision: d, contest: null, who: sel.name(d),
          asked: 'New personal-loan application',
          why: 'score ' + RC.fmt.score(res.score) + ' lies between the cutoffs ' + RC.fmt.cut(res.policy.review_cutoff) + ' and ' + RC.fmt.cut(res.policy.approve_cutoff),
          whyShort: 'score between the cutoffs',
          record: (state.officer[key] && state.officer[key].record) || null
        };
        (item.record ? resolved : open).push(item);
      } else {
        auto.push({
          key: key, kind: 'decision', seq: d.seq, decision: d, contest: null, who: sel.name(d),
          what: 'Application decided: ' + RC.words.decision(res.decision).label.toLowerCase(),
          tone: RC.words.decision(res.decision).tone,
          modelCalls: res.pipeline.model_calls.total, when: 'at decision time'
        });
      }
    });
    sel.refusedApplications().forEach(function (r) {
      var key = 'r:' + r.id;
      var item = {
        key: key, kind: 'refusal', seq: r.seq, decision: null, contest: null, refusal: r, who: sel.name(r),
        asked: 'New application: no artifact could be issued',
        why: RC.words.refusalWhy(r.res), whyShort: 'no artifact could be issued',
        record: (state.officer[key] && state.officer[key].record) || null
      };
      (item.record ? resolved : open).push(item);
    });
    state.contests.forEach(function (c) {
      var kind = RC.words.contestKind(c.res), key = 'c:' + c.cid, d = sel.decision(c.rootId);
      var asked = c.changes.map(RC.words.changeShort).join('; ');
      if (c.res.result === 'escalated' || c.res.result === 'manual_review') {
        var item = {
          key: key, kind: 'contest', seq: c.seq, decision: sel.decision(c.decisionId), contest: c, who: sel.name(d),
          asked: (c.origin === 'replay' ? 'Replayed contest: ' : 'Contest: ') + asked,
          why: RC.words.kindOf(kind).queue, whyShort: RC.words.kindOf(kind).queue, whyKind: kind,
          record: (state.officer[key] && state.officer[key].record) || null
        };
        (item.record ? resolved : open).push(item);
      } else {
        auto.push({
          key: key, kind: 'contest', seq: c.seq, decision: sel.decision(c.decisionId), contest: c, who: sel.name(d),
          what: (c.origin === 'replay' ? 'Replayed contest ' : 'Contest ') + (c.res.result === 'approved' ? 'approved' : 'rejected') + ' from the artifact: ' + asked,
          tone: c.res.result === 'approved' ? 'ok' : 'bad',
          modelCalls: c.res.model_calls || 0, when: 'at contest time'
        });
      }
    });
    var bySeq = function (a, b) { return b.seq - a.seq; };
    return { open: open.sort(bySeq), resolved: resolved.sort(bySeq), auto: auto.sort(bySeq) };
  };

  var OFFICER_WORDS = {
    approve: { label: 'Approved after review by a loan officer', tone: 'ok', short: 'Approved' },
    decline: { label: 'Declined after review by a loan officer', tone: 'bad', short: 'Declined' },
    more_evidence: { label: 'The loan officer asked for more evidence', tone: 'warn', short: 'More evidence requested' }
  };
  sel.officerWords = function (action) { return OFFICER_WORDS[action] || OFFICER_WORDS.more_evidence; };

  /** Everything that happened to one application, oldest first. */
  sel.timeline = function (rootId) {
    var d = sel.decision(rootId), events = [];
    if (!d) return events;
    var dw = RC.words.decision(d.res.decision);
    events.push({ seq: d.seq, type: 'decision', tone: dw.tone, title: 'Application decided: ' + dw.label.toLowerCase(), note: 'Signed decision record ' + d.id + ' issued' });
    var dRec = state.officer['d:' + d.id];
    if (dRec && dRec.record) {
      var w0 = sel.officerWords(dRec.record.action);
      events.push({ seq: dRec.record.seq, type: 'officer', tone: w0.tone, title: w0.label, note: dRec.record.note || '' });
    }
    state.contests.forEach(function (c) {
      if (c.rootId !== rootId || c.origin === 'replay') return;
      var k = RC.words.kind(c.res);
      var what = c.changes.map(RC.words.changeShort).join('; ');
      var title = c.res.result === 'approved' ? 'Contest approved from your signed record'
        : (c.res.result === 'rejected' ? 'Contest not approved: provably not enough' : 'Contest sent to a loan officer');
      events.push({ seq: c.seq, type: 'contest', tone: k.tone, title: title, note: what, cid: c.cid });
      var rec = state.officer['c:' + c.cid];
      if (rec && rec.record) {
        var w = sel.officerWords(rec.record.action);
        events.push({ seq: rec.record.seq, type: 'officer', tone: w.tone, title: w.label, note: rec.record.note || '', cid: c.cid });
      }
    });
    return events.sort(function (a, b) { return a.seq - b.seq; });
  };

  /** Issued artifacts the auditor can pick (personal-loan decisions, newest first). */
  sel.auditable = function () {
    return state.order.map(sel.decision).filter(Boolean).slice().reverse();
  };

  /** A contest on this decision that the runtime approved: the one the policy desk
   *  replays and the zero-knowledge proof is built for. The story's own contest (the
   *  one made from the artifact's first counterfactual, the bike loan) is preferred
   *  when it exists; otherwise the first approved one. */
  sel.approvedContest = function (decisionId) {
    var first = null;
    for (var i = 0; i < state.contests.length; i++) {
      var c = state.contests[i];
      if (c.decisionId !== decisionId || c.res.result !== 'approved' || c.origin === 'replay') continue;
      if (c.cfId === 'cf_existing_emi_monthly') return c;
      if (!first) first = c;
    }
    return first;
  };
})();
