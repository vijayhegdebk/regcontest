/* RegContest final-review story demo -- the twelve story steps and the engine.
 *
 *   RC.story.steps      [{id, act, actor, title, short, say, watch, focus, target_seconds, needs, run, isDone, show}]
 *                       (show, where present, puts the step's outcome back on screen when Next
 *                       reaches a step whose work was already done, without sending anything)
 *                       (the last step also has sayReplay / watchReplay: the wording that is
 *                       true when the page replays a recorded run; see RC.story.cue)
 *   RC.story.index      index of the highlighted step
 *   RC.story.next()     perform the next step exactly as a user would; Promise<boolean>
 *   RC.story.back()     move the highlight back (never undoes server state)
 *   RC.story.goTo(id)   move the highlight to a step
 *   RC.story.restart()  POST /demo/api/reset, clear client state, back to step 1
 *
 * A step's run() presses the real controls (RC.gesture.press), so the guided
 * story and operation by hand go through exactly the same code.
 */
(function () {
  'use strict';
  var RC = window.RC;
  var story = RC.story = {};

  function st() { return RC.state.get(); }
  function tid(name) { return '[data-testid="' + name + '"]'; }
  function act(name, attr, value) { return '[data-act="' + name + '"]' + (attr ? '[data-' + attr + '="' + value + '"]' : ''); }
  function press(selector, hold) { return RC.gesture.press(selector, hold); }
  function pause(ms) { return RC.delay(ms); }
  function focus(pane) { RC.setFocus(pane); return RC.delay(380).then(RC.frame); }
  function seen(id) { RC.state.update(function (x) { x.story.seen[id] = true; }); }
  function needMain() {
    if (!st().mainId) throw new Error('Story needs Priya\'s decision first (steps 1 and 2).');
  }
  function hasMain(s) { return !!s.mainId; }
  /** Stop a step with one clear message (no generic "did not complete" on top of it). */
  function stopStory(message) { var e = new Error(message); e.storyStop = true; return e; }
  function phoneDecision() {
    RC.state.update(function (x) {
      x.customer.rootId = x.mainId; x.customer.screen = 'decision'; x.customer.draft = null; x.customer.cid = null;
      x.customer.compare = false;                 // the Compare sheet would cover the controls the step presses
    });
  }
  function bankTab(tab) { return st().bank.tab === tab ? Promise.resolve() : press(act('bank-tab', 'tab', tab), 260); }
  /** Put a contest's result on the phone and its checks in the middle pane, without
   *  sending anything (used when a step's work was already done, e.g. by hand). */
  function showContest(c, phone) {
    if (!c) return;
    RC.state.update(function (x) {
      x.engine = { view: 'runtime', decisionId: null, cid: c.cid, anim: null, expanded: null };
      if (phone) { x.customer.rootId = c.rootId; x.customer.cid = c.cid; x.customer.draft = null; x.customer.screen = 'result'; x.customer.compare = false; }
    });
  }

  function findContest(s, kind, replay) {
    for (var i = 0; i < s.contests.length; i++) {
      var c = s.contests[i];
      if (c.rootId !== s.mainId) continue;
      if ((c.origin === 'replay') !== !!replay) continue;
      if (RC.words.contestKind(c.res) === kind) return c;
    }
    return null;
  }
  story.findContest = findContest;

  // The story acts on ITS OWN contests, whatever else was contested by hand:
  //   steps 5-6  the contest made from the artifact's counterfactual cf_existing_emi_monthly
  //              (existing EMI to 9,800), approved from the artifact;
  //   steps 7-8  the customer's contest whose single change is cibil_score to 760,
  //              escalated because the signed bounds do not pin a decision band.
  var EMI_CF = 'cf_existing_emi_monthly', CIBIL_TO = 760;

  function emiContest(s) {
    for (var i = 0; i < s.contests.length; i++) {
      var c = s.contests[i];
      if (c.rootId === s.mainId && c.origin === 'customer' && c.cfId === EMI_CF && c.res.result === 'approved') return c;
    }
    return null;
  }
  function cibilContest(s) {
    for (var i = 0; i < s.contests.length; i++) {
      var c = s.contests[i], ch = c.changes || [];
      if (c.rootId !== s.mainId || c.origin !== 'customer' || c.cfId) continue;
      if (ch.length === 1 && ch[0].feature === 'cibil_score' && Number(ch[0].to) === CIBIL_TO &&
          RC.words.contestKind(c.res) === 'esc_bounds') return c;
    }
    return null;
  }
  story.emiContest = emiContest;
  story.cibilContest = cibilContest;

  var ACTS = [{ n: 1, title: 'Decision' }, { n: 2, title: 'Contest' }, { n: 3, title: 'Trust' }];
  var ACTOR_LABEL = { customer: 'Customer', bank: 'Bank', regcontest: 'RegContest', officer: 'Bank officer', auditor: 'Auditor', all: 'Everyone' };

  var steps = [
    {
      id: 'meet', act: 1, actor: 'customer', short: 'Meet Priya', title: 'Meet Priya', focus: 'customer', target_seconds: 20,
      say: 'This is the loan app of Meridian Retail Bank, a fictional bank. Priya, a designer in Pune, is applying for a personal loan to consolidate her bike loan.',
      watch: 'Left: her application. Her obligations would be 41.9% of income, under the bank\'s 50% limit.',
      isDone: function (s) { return !!s.mainId || (s.customer.screen === 'form' && s.customer.personaId === 'priya'); },
      run: function () {
        RC.state.update(function (x) { x.customer.screen = 'home'; x.customer.draft = null; });
        return focus('customer').then(function () { return press(act('pick-persona', 'id', 'priya')); })
          .then(function () { return RC.gesture.spotlight('.foir-meter', 900); });
      }
    },
    {
      id: 'apply', act: 1, actor: 'regcontest', actorLabel: 'Bank stack, then RegContest', short: 'The bank decides',
      title: 'She submits; the bank decides', focus: 'engine', target_seconds: 50,
      say: 'Watch the middle panel. First the bank\'s own stack runs: intake, the FOIR policy check, the credit model, the decision rule. Then, in the same request, RegContest builds the contestability artifact. The model is consulted now, at decision time; her contest will not need it.',
      watch: 'Middle: navy stages are the bank\'s, green are RegContest. Top bar: model calls reach 30.',
      isDone: function (s) { return !!s.mainId; },
      run: function () {
        var s = st();
        var ready = (s.customer.screen === 'form' && s.customer.personaId === 'priya') ? Promise.resolve() : steps[0].run();
        return ready.then(function () { return press(tid('phone-submit')); });
      }
    },
    {
      id: 'notice', act: 1, actor: 'customer', short: 'Rejected, with a way back', title: 'Rejected, with the means to contest',
      focus: 'customer', target_seconds: 40,
      say: 'She is rejected. But look at what she receives: the clause that was checked, indicative factors, and three precise changes, each already verified to flip the decision.',
      watch: 'Left: "What would change this decision". The Compare bar at the bottom of the phone shows the reason-code notice she would get today.',
      needs: hasMain,
      isDone: function (s) { return !!s.story.seen.notice; },
      run: function () {
        needMain(); phoneDecision();
        return focus('customer').then(function () { return RC.gesture.spotlight('.cf-list', 1100); }).then(function () { seen('notice'); });
      }
    },
    {
      id: 'bankview', act: 1, actor: 'officer', short: 'The bank\'s view', title: 'What the bank officer sees', focus: 'bank', target_seconds: 20,
      say: 'On the bank\'s side nothing is waiting for a human. The officer\'s case file shows the same signed record the customer holds.',
      watch: 'Right: "Needs a human" is empty. The case file shows the clause, the derivation tree and the artifact.',
      needs: hasMain,
      isDone: function (s) { return !!s.story.seen.bankview; },
      run: function () {
        needMain();
        var key = 'd:' + st().mainId;
        return focus('bank').then(function () { return bankTab('queue'); }).then(function () { return pause(1800); })
          .then(function () { return press(act('open-case', 'key', key)); }).then(function () { seen('bankview'); });
      }
    },
    {
      id: 'contest', act: 2, actor: 'customer', short: 'Priya contests', title: 'Priya closes her bike loan and contests',
      focus: 'customer', target_seconds: 25,
      say: 'Priya closes her bike loan. Her existing EMI falls from 14,000 to 9,800, exactly the first option the artifact offered, and she attaches the closure letter.',
      watch: 'Left: the change and the attached letter. In this demo evidence is declared, not verified.',
      needs: hasMain,
      isDone: function (s) {
        return !!emiContest(s) ||
          (s.customer.screen === 'contest' && !!s.customer.draft && s.customer.draft.rootId === s.mainId && s.customer.draft.cfId === EMI_CF);
      },
      run: function () {
        needMain(); phoneDecision();
        return focus('customer').then(function () { return press(act('contest-cf', 'cf', EMI_CF)); })
          .then(function () { return RC.gesture.spotlight('.evidence-chip', 900); });
      }
    },
    {
      id: 'redecide', act: 2, actor: 'regcontest', short: 'Re-decided, no model', title: 'Re-decided from the artifact alone',
      focus: 'engine', target_seconds: 40,
      say: 'Approved, in about a millisecond, and the model was not called. Her new position is at least as good as a point the model already scored 0.525 at decision time. Because the model is monotone, that is a proof, not a prediction.',
      watch: 'Middle: five checks, the number line, the verdict. Top bar: model calls at contest stays at 0.',
      needs: hasMain,
      isDone: function (s) { return !!emiContest(s); },
      show: function (s) { showContest(emiContest(s), true); },
      run: function () {
        needMain();
        var s = st();
        var onForm = s.customer.screen === 'contest' && s.customer.draft && s.customer.draft.rootId === s.mainId && s.customer.draft.cfId === EMI_CF;
        var ready = onForm ? Promise.resolve() : steps[4].run();
        return ready.then(function () { return press(tid('contest-submit')); });
      }
    },
    {
      id: 'escalate', act: 2, actor: 'regcontest', short: 'Cannot prove: escalate', title: 'A change the artifact cannot prove',
      focus: 'engine', target_seconds: 35,
      say: 'Now a different claim: her credit score has improved to 760. No certificate lies along that axis, so nothing can be proven. The runtime does not guess. It hands the case to a human, with the reason attached.',
      watch: 'Middle: the proven range starts at 0.142 and has no upper bound, so it crosses both cutoffs. Right: the case is in the queue.',
      needs: hasMain,
      isDone: function (s) { return !!cibilContest(s); },
      show: function (s) {
        showContest(cibilContest(s), true);
        RC.state.update(function (x) { x.bank.tab = 'queue'; });
      },
      run: function () {
        needMain(); phoneDecision();
        return focus('customer').then(function () { return press(act('contest-free')); })
          .then(function () { return RC.gesture.type('[data-input="draft-field"][data-feature="cibil_score"]', String(CIBIL_TO), 110); })
          .then(function () { return pause(350); })
          .then(function () { return press(tid('contest-submit')); })
          .then(function () { return pause(1200); })
          .then(function () { return bankTab('queue'); });
      }
    },
    {
      id: 'officer', act: 2, actor: 'officer', short: 'The officer decides', title: 'The officer decides, with the model',
      focus: 'bank', target_seconds: 40,
      say: 'The loan officer runs the full pipeline on the new figures. This path does call the model; it approves, and a fresh signed artifact is issued for the new figures. A human decides exactly where the mathematics stops.',
      watch: 'Right: the officer\'s case file. Top bar: this model call is counted separately, "at officer review"; contest stays at 0.',
      needs: function (s) { return hasMain(s) && !!cibilContest(s); },
      isDone: function (s) {
        var c = cibilContest(s);
        return !!(c && s.officer['c:' + c.cid] && s.officer['c:' + c.cid].record);
      },
      show: function (s) {
        var c = cibilContest(s);
        if (!c) return;
        RC.state.update(function (x) {
          if (x.bank.caseKey !== 'c:' + c.cid) { x.bank.recordAction = null; x.bank.recordNote = ''; }
          x.bank.tab = 'case'; x.bank.caseKey = 'c:' + c.cid;
          x.customer.rootId = c.rootId; x.customer.cid = c.cid; x.customer.draft = null; x.customer.screen = 'result';
        });
      },
      run: function () {
        needMain();
        var c = cibilContest(st());
        if (!c) throw new Error('Story needs the escalated contest of step 7 first.');
        var key = 'c:' + c.cid;
        return focus('bank').then(function () { return bankTab('queue'); }).then(function () { return pause(500); })
          .then(function () { return press(tid('queue-item') + '[data-key="' + key + '"]'); })
          .then(function () { return pause(700); })
          .then(function () { var o = st().officer[key]; return (o && (o.reassessId || o.reassessRefusalId)) ? null : press(tid('officer-reassess')); })
          .then(function () { return pause(900); })
          .then(function () {
            // The story records what the re-assessment found, and only that: it presses
            // Approve when, and only when, the full pipeline came back approved.
            var o = st().officer[key] || {}, re = o.reassessId ? RC.sel.decision(o.reassessId) : null;
            if (!re) throw stopStory(RC.failLog.lost || RC.failLog.network || RC.failLog.notRecorded ? ''
              : 'The re-assessment did not produce a decision with an artifact, so the story records nothing. Decide this case by hand in the officer\'s case file.');
            if (re.res.decision !== 'approved') {
              throw stopStory('The re-assessment did not come back approved (' + RC.words.decision(re.res.decision).upper +
                '), so the story does not record an approval. Decide this case by hand in the officer\'s case file.');
            }
            return press(act('officer-pick', 'action', 'approve'), 300);
          })
          .then(function () { return press(tid('officer-record')); })
          .then(function () {
            RC.state.update(function (x) { x.customer.rootId = c.rootId; x.customer.cid = c.cid; x.customer.screen = 'result'; });
            return pause(600);
          });
      }
    },
    {
      id: 'drift', act: 3, actor: 'bank', short: 'Policy changes', title: 'The bank changes policy', focus: 'bank', target_seconds: 40,
      say: 'Promises age. If the bank tightens the FOIR cap from 0.50 to 0.40, every artifact issued under the old cap is stale. The contest that was approved a minute ago is now refused and sent to a human.',
      watch: 'Right: the policy desk; the chip in the top bar turns amber. Middle: the drift check stops the replay. The cap goes back to 0.50 when you move on.',
      needs: function (s) { return hasMain(s) && !!RC.sel.approvedContest(s.mainId); },
      isDone: function (s) { return !!findContest(s, 'esc_stale', true); },
      show: function (s) {
        showContest(findContest(s, 'esc_stale', true), false);
        RC.state.update(function (x) { x.bank.tab = 'policy'; });
      },
      run: function () {
        needMain();
        return focus('bank').then(function () { return bankTab('policy'); }).then(function () { return pause(500); })
          .then(function () { return st().policy.is_shipped_policy ? press(tid('policy-tighten')) : null; })
          .then(function () { return pause(1500); })
          .then(function () { return findContest(st(), 'esc_stale', true) ? null : press(act('policy-replay')); })
          .then(function () { return pause(2200); })
          .then(function () { RC.setFocus('bank'); return pause(400); });
      }
    },
    {
      id: 'audit', act: 3, actor: 'auditor', short: 'The auditor verifies', title: 'The auditor verifies, without the model',
      focus: 'bank', target_seconds: 25,
      say: 'An auditor needs neither the model nor the bank\'s word. Signature, derivation completeness, obligation coverage and the Merkle root all verify from the artifact alone.',
      watch: 'Right: four checks pass, and the obligations table shows 5 of 5 mapped, with no model call.',
      needs: hasMain,
      isDone: function (s) { return !!(s.mainId && s.audit.verify[s.mainId]); },
      show: function () { RC.state.update(function (x) { x.bank.tab = 'audit'; x.audit.decisionId = x.mainId; x.audit.open = 'verify'; }); },
      run: function () {
        needMain();
        return focus('bank').then(function () { return bankTab('audit'); })
          .then(function () {
            RC.state.update(function (x) { x.audit.decisionId = x.mainId; x.audit.open = 'verify'; });
            return pause(500);
          })
          .then(function () { return press(tid('audit-verify')); });
      }
    },
    {
      id: 'tamper', act: 3, actor: 'auditor', short: 'Tamper and disclose', title: 'Tamper, and disclose just one field',
      focus: 'bank', target_seconds: 35,
      say: 'Change one field and verification fails. And the bank can disclose a single field, only the decision, with a proof, revealing nothing else.',
      watch: 'Right: the altered copy fails signature and Merkle root. The disclosed field verifies; a forged value does not.',
      needs: hasMain,
      isDone: function (s) { return !!(s.audit.tamperRes && s.audit.disclose.res && s.audit.disclose.forgedRes); },
      run: function () {
        needMain();
        return focus('bank').then(function () { return bankTab('audit'); })
          .then(function () {
            RC.state.update(function (x) { x.audit.decisionId = x.mainId; x.audit.open = 'tamper'; });
            return pause(400);
          })
          .then(function () { return st().audit.tamper.decision ? null : press(act('tamper-toggle', 'which', 'decision'), 350); })
          .then(function () { return press(tid('audit-tamper-verify')); })
          .then(function () { return pause(4000); })              // long enough to point at the two failed checks
          .then(function () { return press(act('audit-open', 'sec', 'disclose'), 300); })
          .then(function () { return press(tid('audit-disclose')); })
          .then(function () { return pause(700); })
          .then(function () { return press(tid('audit-verify-disclosure')); })
          .then(function () { return pause(900); })
          .then(function () { return press(tid('audit-forge')); });
      }
    },
    {
      id: 'close', act: 3, actor: 'all', short: 'What you just saw', title: 'What you just saw', focus: 'engine', target_seconds: 20,
      say: 'Everything on the left came from the system running in front of you. The middle column is the committed evaluation run. The right column is what this project has not done.',
      sayReplay: 'Everything on the left came from the recorded run of the real system. The middle column is the committed evaluation run. The right column is what this project has not done.',
      watch: 'Scoreboard: live this session; the committed evaluation run (synthetic vertical slice); not done, and not claimed.',
      watchReplay: 'Scoreboard: the recorded run; the committed evaluation run (synthetic vertical slice); not done, and not claimed.',
      needs: hasMain,
      isDone: function (s) { return !!s.ui.scoreboard; },
      run: function () { return RC.openScoreboard(); }
    }
  ];

  var TOTAL_SECONDS = 0;
  steps.forEach(function (s) { TOTAL_SECONDS += s.target_seconds; });

  story.steps = steps;
  story.totalSeconds = TOTAL_SECONDS;
  story.busy = false;
  Object.defineProperty(story, 'index', { get: function () { var s = st(); return s ? s.story.index : 0; } });

  function safeDone(step, s) { try { return !!step.isDone(s); } catch (e) { return false; } }
  function ready(step, s) { try { return !step.needs || !!step.needs(s); } catch (e) { return false; } }

  /** The cue line and the "watch" line of a step, in the wording that is true for
   *  the current mode: a replay of a recorded run must not say "in front of you". */
  story.cue = function (step) {
    var replay = RC.api.mode === 'replay';
    return { say: (replay && step.sayReplay) || step.say, watch: (replay && step.watchReplay) || step.watch };
  };

  /* Step 9 leaves the tightened FOIR cap on screen for as long as the presenter
   * talks about it. Every other step assumes the shipped policy, so the cap is put
   * back -- through the real Restore button when the policy desk is showing -- before
   * the story moves on. */
  function ensureShippedPolicy() {
    var s = st(), p = s.policy;
    if (!p || p.is_shipped_policy) return Promise.resolve();
    if (s.bank.tab === 'policy' && RC.gesture.find(tid('policy-restore'))) {
      return press(tid('policy-restore')).then(function () { return pause(1100); });
    }
    return RC.bank.setPolicy(p.shipped_foir_cap || 0.5);
  }

  // ------------------------------------------------------------- the engine
  var running = null;

  story.next = function () {
    if (running) return running;
    var s = st(), i = s.story.index;
    if (s.story.ran[steps[i].id]) i += 1;
    if (i >= steps.length) return Promise.resolve(false);
    var step = steps[i];
    if (!ready(step, s)) {
      // A later step was picked in the rail before the steps it builds on have run.
      // Nothing is pressed: the highlight goes back to the first step that has not run.
      var first = -1;
      for (var j = 0; j < i; j++) if (!s.story.ran[steps[j].id] && !safeDone(steps[j], s)) { first = j; break; }
      if (first >= 0) {
        RC.state.update(function (x) { x.story.index = first; x.ui.scoreboard = false; x.ui.focus = steps[first].focus; });
        RC.toast('That step needs the earlier steps first. The highlight is back on step ' + (first + 1) + ': press Next.', 'warn');
        return Promise.resolve(false);
      }
    }
    RC.clearFailLog();
    story.busy = true;
    RC.state.update(function (x) {
      x.story.index = i;
      if (x.story.startedAt === null) x.story.startedAt = Date.now();
      if (step.id !== 'close') x.ui.scoreboard = false;
    });
    var work;
    var settle = function () { return step.id === 'drift' ? null : ensureShippedPolicy(); };
    if (safeDone(step, st())) {
      // Already done (by hand, or before Back): show its outcome again, send nothing.
      work = RC.idle().then(settle).then(function () {
        if (step.show) { try { step.show(st()); } catch (e) { /* showing is a courtesy; never fail a step on it */ } }
        RC.setFocus(step.focus); return RC.delay(200);
      });
    } else {
      work = RC.idle().then(settle).then(function () { return step.run(); });
    }
    running = work.then(function () { return RC.idle(); }).then(function () {
      running = null; story.busy = false;
      if (!safeDone(step, st())) {
        RC.state.changed();
        // "Press Next to try it again" only when trying again can work: not when the
        // server has lost the story (RC.fail has already said what to do), and not in
        // a replay (the recorded answer is used up; RC.fail has said so).
        // Nor when the server did not answer: RC.fail has said to check start_demo.bat, and a
        // restarted server no longer holds the story (the next Next says so).
        if (RC.api.mode !== 'replay' && !RC.failLog.lost && !RC.failLog.network) RC.toast('This step did not complete. Press Next to try it again, or do it by hand.', 'warn');
        return false;
      }
      RC.state.update(function (x) {
        x.story.ran[step.id] = true;
        if (i > x.story.frontier) x.story.frontier = i;
        if (step.id === 'close' && !x.story.endedAt) x.story.endedAt = Date.now();
      });
      return true;
    }, function (err) {
      running = null; story.busy = false;
      RC.state.changed();
      if (err && err.storyStop) { if (err.message) RC.toast(err.message, 'warn', 12000); }
      else if (!RC.failLog.lost && !RC.failLog.notRecorded) {
        RC.toast('This step could not be run automatically (' + String((err && err.message) || err) + '). You can carry on by hand.', 'warn');
      }
      return false;
    });
    return running;
  };

  function moveTo(i) {
    if (running) return;
    i = Math.max(0, Math.min(steps.length - 1, i));
    RC.state.update(function (x) { x.story.index = i; x.ui.scoreboard = false; x.ui.focus = steps[i].focus; });
  }
  story.back = function () { moveTo(st().story.index - 1); };
  story.goTo = function (id) {
    for (var i = 0; i < steps.length; i++) if (steps[i].id === id) { moveTo(i); return true; }
    return false;
  };

  story.restart = function () {
    if (running) { RC.toast('Wait for the current step to finish, then restart.', 'info'); return Promise.resolve(false); }
    return RC.api.call('POST', '/demo/api/reset').then(function (res) {
      if (RC.api.rewind) RC.api.rewind();
      RC.state.reset((res && res.policy) || (RC.boot && RC.boot.policy) || null);
      RC.state.flush();
      RC.toast(RC.modeText('The story starts again from step 1. Issued artifacts were cleared and the shipped policy restored.',
        'The story starts again from step 1. The recorded run plays again from its start.'), 'ok', 4000);
      return true;
    }, function (err) {
      // The server did not answer (or refused): nothing was cleared, and the page says so.
      RC.fail(err);
      return false;
    });
  };

  story.elapsed = function (s) {
    if (!s.story.startedAt) return 0;
    return ((s.story.endedAt || Date.now()) - s.story.startedAt) / 1000;
  };

  // ---------------------------------------------------------------- the rail
  story.renderRail = function (s) {
    var esc = RC.esc, cur = steps[s.story.index], cue = story.cue(cur);
    var html = '<div class="rail-head"><span class="rail-h">The story</span>' +
      '<button class="icon-btn" data-act="rail-collapse" title="Collapse or expand the rail (H)">' +
      RC.icon(s.ui.railCollapsed ? 'chevR' : 'chevL') + '</button></div><div class="rail-steps">';
    ACTS.forEach(function (a) {
      html += '<div class="act"><div class="act-name"><span class="act-num">' + a.n + '</span><span class="act-t">' + a.title + '</span></div>';
      steps.forEach(function (step, i) {
        if (step.act !== a.n) return;
        var done = !!s.story.ran[step.id] || safeDone(step, s);
        html += '<button class="' + RC.cls('step', 'actor-' + step.actor, i === s.story.index && 'is-current', done && 'is-done') +
          '" data-act="story-goto" data-id="' + step.id + '" data-testid="story-step-' + step.id + '" title="' + esc(step.title) + '">' +
          '<span class="step-dot"></span><span class="step-n">' + (i + 1) + '</span><span class="step-t">' + esc(step.short) + '</span>' +
          '<span class="step-tick">' + (done ? RC.icon('check') : '') + '</span></button>';
      });
      html += '</div>';
    });
    html += '</div>';

    var started = !!s.story.startedAt;
    var atEnd = s.story.index === steps.length - 1 && !!s.story.ran[cur.id];
    if (s.ui.cue) {
      html += '<div class="cue scroller" data-testid="cue"><div class="cue-head"><span class="actor-tag actor-' + cur.actor + '">' +
        RC.icon.actor(cur.actor) + '<span>' + esc(cur.actorLabel || ACTOR_LABEL[cur.actor]) + '</span></span>' +
        '<span class="cue-step">Step ' + (s.story.index + 1) + ' of ' + steps.length + '</span></div>' +
        '<div class="cue-say" data-testid="cue-say">' + esc(cue.say) + '</div>' +
        '<div class="cue-watch">' + RC.icon('eye') + '<span>' + esc(cue.watch) + '</span></div>' +
        (!started ? '<div class="cue-hint">Press Next (or the Right arrow) to begin.</div>' : '') + '</div>';
    } else {
      html += '<div class="cue-off" data-testid="cue"><span data-testid="cue-say" hidden>' + esc(cue.say) + '</span>Presenter cue hidden (N)</div>';
    }
    html += '<div class="rail-nav"><button class="btn btn-ghost" data-act="story-back" data-testid="story-back" title="Back (Left arrow)">' +
      RC.icon('left') + '<span>Back</span></button>' +
      '<button class="' + RC.cls('btn btn-primary btn-next', story.busy && 'is-busy') + '" data-act="story-next" data-testid="story-next" title="Next (Right arrow or Space)"' +
      (atEnd ? ' disabled' : '') + '><span>' + (story.busy ? 'Running' : (atEnd ? 'End' : 'Next')) + '</span>' + RC.icon('right') + '</button></div>' +
      '<div class="rail-clock" title="Elapsed since the first Next / target for the demo">' + RC.icon('clock') +
      '<span id="story-clock">' + RC.fmt.clock(story.elapsed(s)) + '</span><span class="clock-of">/ ' + RC.fmt.clock(TOTAL_SECONDS) + '</span></div>';
    return html;
  };

  // The handlers return nothing on purpose: a step presses real controls and
  // waits for RC.idle(), so the story itself must not count as "busy".
  RC.on('story-next', function () { story.next(); });
  RC.on('story-back', function () { story.back(); });
  RC.on('story-goto', function (ds) { story.goTo(ds.id); });
})();
