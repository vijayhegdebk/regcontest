/* RegContest final-review story demo -- the customer's phone (Meridian app).
 *
 * Screens: home, form, deciding, decision, refused, contest, contesting, result.
 * "refused" is the application for which no artifact could be issued: the phone
 * says "No automatic decision" and the case waits for a loan officer.
 * Everything shown comes from the server's responses; the only arithmetic done
 * here is the form's live FOIR meter, (existing EMIs + requested EMI) / income.
 */
(function () {
  'use strict';
  var RC = window.RC, fmt = RC.fmt, esc = RC.esc, W = RC.words, sel = RC.sel;
  var cust = RC.customer = {};

  function st() { return RC.state.get(); }
  function fields() { return (RC.boot && RC.boot.form_fields) || []; }
  function digits(v) { return String(v === null || v === undefined ? '' : v).replace(/[^0-9.]/g, ''); }
  function shown(f, raw) { var d = digits(raw); if (d === '') return ''; return f.unit === 'inr' ? fmt.inr(Number(d)) : d; }
  function pct(x) { return String(Math.round(Number(x) * 1000) / 10) + '%'; }

  function rangeError(f, raw, required) {
    var d = digits(raw);
    if (d === '') return required ? 'Please enter a value.' : null;
    var v = Number(d);
    if (!isFinite(v)) return 'Please enter a number.';
    if (v < f.min || v > f.max) return 'Must be between ' + W.value(f.feature, f.min) + ' and ' + W.value(f.feature, f.max) + '.';
    return null;
  }

  var EVIDENCE_FILE = {
    emi_closure_letter: 'loan_closure_letter.pdf',
    salary_slip: 'salary_slips_last_3_months.pdf',
    reduced_amount_request: 'revised_loan_request.pdf'
  };
  function evidenceFor(features, root) {
    var cat = (RC.boot && RC.boot.evidence_catalog) || [];
    for (var i = 0; i < features.length; i++) {
      for (var j = 0; j < cat.length; j++) {
        if ((cat[j].affects || []).indexOf(features[i]) < 0) continue;
        var label = EVIDENCE_FILE[cat[j].type] || (cat[j].type + '.pdf');
        if (cat[j].type === 'emi_closure_letter' && root && root.applicant && root.applicant.persona_id === 'priya') label = 'bike_loan_closure_letter.pdf';
        return { type: cat[j].type, label: label, description: cat[j].description };
      }
    }
    return null;
  }

  // ------------------------------------------------------------------ parts
  function appBar(title, back) {
    return '<div class="app-bar">' + (back ? '<button class="app-back" data-act="' + back + '" title="Back">' + RC.icon('chevL') + '</button>' : RC.logo('app-logo')) +
      '<div class="app-bar-t"><b>' + esc(title) + '</b><span>Meridian Retail Bank</span></div></div>';
  }

  function fieldHtml(f, raw, err, inputName, note) {
    var pre = f.unit === 'inr' ? '<span class="fld-pre">Rs.</span>' : '';
    var suf = f.unit === 'months' ? '<span class="fld-suf">months</span>' : '';
    return '<label class="' + RC.cls('fld', err && 'has-err') + '"><span class="fld-l">' + esc(f.label) +
      (note ? '<small>' + esc(note) + '</small>' : '') + '</span>' +
      '<span class="fld-box">' + pre + '<input type="text" inputmode="numeric" autocomplete="off" data-input="' + inputName +
      '" data-feature="' + esc(f.feature) + '" value="' + esc(shown(f, raw)) + '" title="' + esc(f.hint || '') + '">' + suf + '</span>' +
      (err ? '<span class="fld-err">' + esc(err) + '</span>' : '') + '</label>';
  }

  function foirMeter(values, policy) {
    var inc = Number(digits(values.monthly_income)), ex = Number(digits(values.existing_emi_monthly)), req = Number(digits(values.requested_emi));
    var cap = policy ? policy.foir_cap : 0.5;
    var ok = inc > 0 && digits(values.existing_emi_monthly) !== '' && digits(values.requested_emi) !== '';
    var foir = ok ? (ex + req) / inc : null;
    var tone = foir === null ? 'idle' : (foir <= cap ? 'ok' : 'bad');
    return '<div class="foir-meter tone-' + tone + '"><div class="foir-top"><span>Obligations to income (FOIR)</span><b>' +
      (foir === null ? '--' : fmt.pct1(foir)) + '</b></div>' +
      '<div class="foir-bar"><div class="foir-fill" style="width:' + (foir === null ? 0 : Math.min(100, foir * 100)).toFixed(1) + '%"></div>' +
      '<div class="foir-cap" style="left:' + (cap * 100).toFixed(1) + '%"></div></div>' +
      '<div class="foir-note">bank limit ' + pct(cap) + (foir === null ? '' : (foir <= cap ? ' - within the limit' : ' - above the limit')) + '</div></div>';
  }

  function statusBlock(tone, icon, title, status, lines) {
    return '<div class="status status-' + tone + '"><div class="status-ico">' + RC.icon(icon) + '</div>' +
      '<div class="status-t" data-testid="phone-status" data-status="' + esc(status) + '">' + esc(title) + '</div>' +
      lines.filter(Boolean).map(function (l) { return '<div class="status-s">' + l + '</div>'; }).join('') + '</div>';
  }
  var TONE_ICON = { ok: 'check', bad: 'x', warn: 'clock' };

  function timelineHtml(rootId, currentCid) {
    var ev = sel.timeline(rootId);
    if (ev.length < 2) return '';
    return '<div class="card"><div class="card-h">This application so far</div><ol class="tl">' + ev.map(function (e) {
      var body = '<b>' + esc(e.title) + '</b>' + (e.note ? '<small>' + esc(e.note) + '</small>' : '');
      var inner = (e.type === 'contest' && e.cid && e.cid !== currentCid)
        ? '<button class="tl-link" data-act="view-contest" data-cid="' + e.cid + '">' + body + '</button>' : '<div>' + body + '</div>';
      return '<li class="tl-i tone-' + e.tone + (e.cid && e.cid === currentCid ? ' is-here' : '') + '"><span class="tl-dot"></span>' + inner + '</li>';
    }).join('') + '</ol></div>';
  }

  // ---------------------------------------------------------------- screens
  function homeScreen(s) {
    var personas = (RC.boot && RC.boot.personas) || [];
    var html = appBar('Personal loan') + '<div class="scr scr-home"><div class="hero"><div class="hero-t">Apply for a personal loan</div>' +
      '<div class="hero-s">A decision in seconds, with a signed record you can contest.</div></div><div class="sec-label">Apply as</div>';
    personas.forEach(function (p) {
      html += '<button class="persona" data-act="pick-persona" data-id="' + esc(p.id) + '"><span class="avatar">' + esc(p.avatar || sel.initials(p.name)) +
        '</span><span class="persona-m"><b>' + esc(p.name) + '</b><small>' + esc(p.blurb) + '</small></span></button>';
    });
    html += '<button class="persona persona-blank" data-act="blank-form"><span class="avatar avatar-blank">' + RC.icon('plus') +
      '</span><span class="persona-m"><b>Someone else</b><small>Start with a blank form.</small></span></button>';
    var apps = sel.applications().concat(sel.refusedApplications());
    if (apps.length) {
      html += '<div class="sec-label">Applications in this session</div>';
      apps.sort(function (a, b) { return b.seq - a.seq; }).forEach(function (d) {
        if (d.res.refused) {
          var rec = (s.officer['r:' + d.id] || {}).record, ow = rec ? sel.officerWords(rec.action) : null;
          html += '<button class="app-row" data-act="view-refusal" data-id="' + esc(d.id) + '" data-testid="app-row-refused"><span>' + esc(sel.name(d)) +
            '</span><span class="chip chip-' + (ow ? ow.tone : 'warn') + '">' + esc(ow ? ow.short : 'With an officer') + '</span></button>';
          return;
        }
        var w = W.decision(d.res.decision);
        html += '<button class="app-row" data-act="view-application" data-id="' + esc(d.id) + '"><span>' + esc(sel.name(d)) +
          '</span><span class="chip chip-' + w.tone + '">' + esc(w.label) + '</span></button>';
      });
    }
    return html + '<div class="synthetic-note">Synthetic applicants; the bank is fictional.</div></div>';
  }

  function formScreen(s) {
    var c = s.customer, f = fields(), v = c.form.values || {};
    var html = appBar('Your application', 'phone-home') + '<div class="scr scr-form">' +
      '<label class="fld"><span class="fld-l">Applicant name</span><span class="fld-box"><input type="text" autocomplete="off" data-input="form-name" value="' +
      esc(c.form.name || '') + '" placeholder="Full name"></span></label>';
    var big = f.filter(function (x) { return x.unit === 'inr'; }), small = f.filter(function (x) { return x.unit !== 'inr'; });
    big.forEach(function (x) { html += fieldHtml(x, v[x.feature], c.errors[x.feature], 'form-field'); });
    if (small.length) html += '<div class="fld-pair">' + small.map(function (x) { return fieldHtml(x, v[x.feature], c.errors[x.feature], 'form-field'); }).join('') + '</div>';
    html += foirMeter(v, s.policy);
    if (c.serverError) html += '<div class="inline-err">' + RC.icon('alert') + '<span>The bank could not take this application: ' + esc(c.serverError) + '</span></div>';
    return html + '<button class="btn btn-primary btn-block" data-act="submit-application" data-testid="phone-submit">Submit application</button></div>';
  }

  function waitScreen(title, sub) {
    return appBar('Personal loan') + '<div class="scr scr-wait"><div class="spinner"></div><div class="wait-t">' + esc(title) +
      '</div><div class="wait-s">' + esc(sub) + '</div></div>';
  }

  function cfSentence(cf) {
    return (cf.changes || []).map(function (ch) {
      var down = Number(ch.to) < Number(ch.from);
      return (down ? 'Reduce ' : 'Increase ') + W.noun(ch.feature) + ' from ' + W.value(ch.feature, ch.from) + ' to ' + W.value(ch.feature, ch.to);
    }).join(', and ');
  }
  function cfOption(art, cf) {
    var opts = (art.appeal_path && art.appeal_path.options) || [];
    for (var i = 0; i < opts.length; i++) if ((opts[i].would_satisfy || []).indexOf(cf.cf_id) >= 0) return opts[i];
    return null;
  }
  function validity(v) { var m = /^(\d+)d$/.exec(String(v || '')); return m ? 'valid ' + m[1] + ' days' : (v ? 'valid ' + v : ''); }

  function whyCard(d) {
    var res = d.res, byPolicy = sel.decidedBy(res) === 'policy';
    var html = '<div class="card"><div class="card-h">Why</div>';
    (res.clauses || []).forEach(function (c) {
      var ok = c.outcome === 'satisfied', isFoir = c.metric_id === 'foir';
      html += '<div class="why-row tone-' + (ok ? 'ok' : 'bad') + '"><span class="why-ico">' + RC.icon(ok ? 'check' : 'x') + '</span><div><b>' +
        (isFoir ? 'Obligations to income must not exceed ' + pct(c.threshold) : esc(c.title)) + '</b><span>' +
        (isFoir ? 'Yours: ' + fmt.pct1(c.actual_value) + (ok ? ', within the limit.' : ', above the limit. This clause alone declines the application.')
          : esc(c.predicate) + ': ' + esc(c.outcome)) + '</span><small>' + esc(W.clauseSource(c.clause_id)) + '</small></div></div>';
    });
    if (!byPolicy) {
      html += '<div class="why-score">The bank\'s credit model scored this application <b>' + fmt.score(res.score) + '</b>. Approval needs ' +
        fmt.cut(res.policy.approve_cutoff) + ' or more; below ' + fmt.cut(res.policy.review_cutoff) + ' is declined; in between, a loan officer decides.</div>';
    }
    var con = (res.contributions || []).slice(0, 3), max = 0;
    con.forEach(function (c) { max = Math.max(max, Math.abs(c.magnitude)); });
    if (con.length) {
      // Indicative only: these come from the slice's analytic scorer, not from an
      // attribution of the tree ensemble, and nothing in the re-decision uses them.
      var verified = res.decision === 'rejected' && ((res.artifact && res.artifact.minimal_counterfactuals) || []).length > 0;
      html += '<div class="factors"><div class="factors-h">Indicative factors</div>' + con.map(function (c) {
        var against = c.direction === '-';
        return '<div class="factor ' + (against ? 'is-against' : 'is-for') + '"><span class="f-name">' + esc(W.short(c.feature)) + ' <em>' +
          esc(W.value(c.feature, res.application[c.feature])) + '</em></span><span class="f-bar"><i style="width:' +
          Math.round(100 * Math.abs(c.magnitude) / (max || 1)) + '%"></i></span><span class="f-dir">' + (against ? 'against' : 'in favour') + '</span></div>';
      }).join('') + '<div class="factors-note">For information only.' +
        (verified ? ' The changes below are what was verified against the model.' : '') + '</div></div>';
    }
    return html + '</div>';
  }

  function compareCard(d, open) {
    var con = (d.res.contributions || []).filter(function (c) { return c.direction === '-'; });
    if (con.length < 2) con = (d.res.contributions || []);
    var reasons = con.slice(0, 2).map(function (c, i) { return 'Reason ' + (i + 1) + ': ' + esc(W.reasonCode(c.feature)) + '.'; });
    // The dock sticks to the bottom edge of the phone's visible area, whatever the
    // scroll position. Open, the notice is a sheet directly above the bar.
    var html = '<div class="' + RC.cls('compare-dock', open && 'is-open') + '" data-testid="compare-dock">';
    if (open) {
      html += '<div class="notice-old" data-testid="notice-old"><div class="no-h">Notice of adverse action</div><p>We are unable to approve your application at this time.</p><p>' +
        reasons.join('<br>') + '</p><p>You may raise a grievance with the bank.</p>' +
        '<div class="no-foot">Illustrative of a reason-code notice; not from a real bank.</div></div>';
    }
    return html + '<button class="compare-bar" data-act="toggle-compare" data-testid="compare-bar" aria-expanded="' + (open ? 'true' : 'false') + '">' +
      RC.icon(open ? 'chevD' : 'chevU') + '<span>Compare: the notice you would get today</span></button></div>';
  }

  function decisionScreen(s, d) {
    var res = d.res, art = res.artifact || {}, w = W.decision(res.decision);
    var sla = (art.appeal_path && art.appeal_path.escalation_sla_hours) || 48;
    var lines = [esc(sel.name(d)) + ' · personal loan', 'Reference <code>' + esc(d.id) + '</code>'];
    if (res.decision === 'manual_review') lines.push('A loan officer will review it within ' + sla + ' hours.');
    var html = appBar('Your decision', 'phone-home') + '<div class="scr scr-decision">' +
      statusBlock(w.tone, TONE_ICON[w.tone], w.label, res.decision, lines) + whyCard(d);
    var cfs = art.minimal_counterfactuals || [];
    if (res.decision === 'rejected') {
      html += '<div class="card cf-list"><div class="card-h">What would change this decision</div>';
      if (cfs.length) {
        html += '<div class="card-sub">Each change was checked against the bank\'s model when the decision was made.</div>';
        cfs.forEach(function (cf) {
          var opt = cfOption(art, cf);
          html += '<div class="cf"><div class="cf-t">' + esc(cfSentence(cf)) + '</div><div class="cf-m">' +
            (opt ? '<span>' + RC.icon('clip') + esc(opt.description) + '</span>' : '') + '</div>' +
            '<div class="cf-foot"><button class="btn btn-amber btn-sm" data-act="contest-cf" data-cf="' + esc(cf.cf_id) + '">Contest with this</button>' +
            '<span class="cf-valid">' + RC.icon('clock') + esc(validity(cf.temporal_validity)) + '</span></div></div>';
        });
      }
      html += '<button class="btn btn-ghost btn-block" data-act="contest-free">Something else has changed</button></div>';
    }
    html += timelineHtml(d.id, null);
    if (res.decision === 'rejected') html += compareCard(d, s.customer.compare);      // last: it docks at the bottom
    return html + '</div>';
  }

  /** No artifact could be issued: the customer gets no automatic decision. */
  function refusedScreen(s, r) {
    var res = r.res, rec = (s.officer['r:' + r.id] || {}).record;
    var who = esc(sel.name(r)) + ' · personal loan';
    var text = res.gate === 'completeness'
      ? 'The bank\'s system could not account for every figure of this application, so it is not allowed to send you an automatic decision. A loan officer will review your application within 48 hours.'
      : 'The bank\'s system could not verify any change that would reverse a rejection, so it is not allowed to send you an automatic rejection. A loan officer will review your application within 48 hours.';
    var block;
    if (rec) {
      var ow = sel.officerWords(rec.action);
      block = statusBlock(ow.tone, TONE_ICON[ow.tone], ow.label, 'officer_' + rec.action, [who, rec.note ? esc(rec.note) : '']);
    } else {
      block = statusBlock('warn', 'clock', 'No automatic decision', 'refused', [who, esc(text)]);
    }
    var violated = (res.binding_clauses || []).length > 0, mw = W.decision(res.model_decision);
    var own = violated
      ? 'Your obligations are above the bank\'s limit. On its own that would be: ' + esc(mw.label.toLowerCase()) + '.'
      : 'The bank\'s credit model scored this application <b>' + fmt.score(res.score) + '</b>. On its own that would be: ' + esc(mw.label.toLowerCase()) + '.';
    return appBar('Your application', 'phone-home') + '<div class="scr scr-refused">' + block +
      '<div class="card" data-testid="phone-refused-card"><div class="card-h">What happened</div>' +
      '<div class="why-score why-score-first">' + own + '</div>' +
      '<div class="why-score">No signed decision record was issued.' + (rec ? '' : ' Nothing is decided until the loan officer has reviewed it.') + '</div>' +
      '<div class="factors-note">Reference <code>' + esc(r.id) + '</code></div></div></div>';
  }

  function contestScreen(s, d) {
    var dr = s.customer.draft, art = d.res.artifact || {}, html = appBar('Contest the decision', 'back-to-decision') +
      '<div class="scr scr-contest"><div class="scr-sub">Reference <code>' + esc(d.id) + '</code>. Tell the bank what has changed.</div>';
    var changed = [];
    if (dr.cfId) {
      var cf = (art.minimal_counterfactuals || []).filter(function (c) { return c.cf_id === dr.cfId; })[0];
      ((cf && cf.changes) || []).forEach(function (ch) {
        changed.push(ch.feature);
        html += '<div class="chg"><div class="chg-l">' + esc(W.short(ch.feature)) + '</div><div class="chg-v"><span class="from">' +
          esc(W.value(ch.feature, ch.from)) + '</span>' + RC.icon('right') + '<span class="to">' + esc(W.value(ch.feature, ch.to)) + '</span></div></div>';
      });
    } else {
      html += '<div class="free-h">Enter only the figures that have changed.</div>';
      fields().forEach(function (f) {
        var raw = dr.values[f.feature];
        if (digits(raw) !== '' && Number(digits(raw)) !== Number(d.res.application[f.feature])) changed.push(f.feature);
        html += fieldHtml({ feature: f.feature, label: W.short(f.feature), unit: f.unit, hint: f.hint }, raw, (dr.errors || {})[f.feature],
          'draft-field', 'now ' + W.value(f.feature, d.res.application[f.feature]));
      });
      html += '<label class="chk"><input type="checkbox" data-input="draft-other"' + (dr.other ? ' checked' : '') +
        '><span>Something that is not on the form (for example, the purpose of the loan)</span></label>';
    }
    var ev = evidenceFor(changed, d);
    if (ev) {
      html += '<div class="evidence-chip">' + RC.icon('clip') + '<div><b>' + esc(ev.label) + '</b> attached<small>' + esc(ev.description) +
        '. In this demo evidence is declared, not verified.</small></div></div>';
    }
    if (dr.serverError) html += '<div class="inline-err">' + RC.icon('alert') + '<span>' + esc(dr.serverError) + '</span></div>';
    return html + '<button class="btn btn-primary btn-block" data-act="submit-contest" data-testid="contest-submit">Submit contest</button></div>';
  }

  function resultScreen(s, d, c) {
    var k = W.kind(c.res), rec = (s.officer['c:' + c.cid] || {}).record;
    var sla = (d.res.artifact && d.res.artifact.appeal_path && d.res.artifact.appeal_path.escalation_sla_hours) || 48;
    var what = c.changes.map(W.changeShort).join('; ');
    var block;
    if (rec) {
      var ow = sel.officerWords(rec.action);
      block = statusBlock(ow.tone, TONE_ICON[ow.tone], ow.label, 'officer_' + rec.action, [esc(what), rec.note ? esc(rec.note) : '']);
    } else if (c.res.result === 'approved') {
      block = statusBlock('ok', 'check', 'Approved', 'approved', [esc(what),
        'Re-decided in <b>' + fmt.msFine(c.res.latency_ms) + '</b> from your signed decision record. The bank\'s model was not re-run.']);
    } else if (c.res.result === 'rejected') {
      block = statusBlock('bad', 'x', 'Not approved', 'rejected', [esc(what), 'This change is provably not enough. ' + esc(k.customer)]);
    } else {
      block = statusBlock('warn', 'clock', 'With a loan officer', c.res.result, [esc(what),
        'We could not decide this automatically. A loan officer will review it within ' + sla + ' hours.', esc(k.customer)]);
    }
    return appBar('Your contest', 'back-to-decision') + '<div class="scr scr-result">' + block + timelineHtml(d.id, c.cid) +
      '<button class="btn btn-ghost btn-block" data-act="back-to-decision">Back to the decision</button></div>';
  }

  cust.render = function (s) {
    var c = s.customer, d = sel.decision(c.rootId);
    if (c.screen === 'form') return formScreen(s);
    if (c.screen === 'deciding') return waitScreen('Deciding', 'The bank\'s decision stack is running. Watch the middle panel.');
    if (c.screen === 'contesting') return waitScreen('Re-deciding', 'Your signed decision record is being checked.');
    if (c.screen === 'decision' && d) return decisionScreen(s, d);
    if (c.screen === 'refused' && sel.refusal(c.rootId)) return refusedScreen(s, sel.refusal(c.rootId));
    if (c.screen === 'contest' && d && c.draft) return contestScreen(s, d);
    if (c.screen === 'result' && d && sel.contest(c.cid)) return resultScreen(s, d, sel.contest(c.cid));
    return homeScreen(s);
  };

  // --------------------------------------------------------------- actions
  RC.on('phone-home', function () { RC.state.update(function (x) { x.customer.screen = 'home'; x.customer.draft = null; x.customer.compare = false; }); });
  RC.on('view-application', function (ds) {
    RC.state.update(function (x) { x.customer.rootId = ds.id; x.customer.cid = null; x.customer.draft = null; x.customer.screen = 'decision'; });
  });
  RC.on('view-refusal', function (ds) {
    if (!sel.refusal(ds.id)) return;
    RC.state.update(function (x) {
      x.customer.rootId = ds.id; x.customer.cid = null; x.customer.draft = null; x.customer.screen = 'refused';
      x.engine = { view: 'pipeline', decisionId: ds.id, cid: null, anim: null, expanded: null };
    });
  });
  RC.on('blank-form', function () {
    RC.state.update(function (x) {
      x.customer.personaId = null; x.customer.form = { name: '', values: {} }; x.customer.errors = {}; x.customer.serverError = null; x.customer.screen = 'form';
    });
  });
  RC.on('pick-persona', function (ds) {
    var p = sel.persona(ds.id);
    if (!p) return;
    RC.state.update(function (x) {
      x.customer.personaId = p.id; x.customer.form = { name: p.name, values: {} }; x.customer.errors = {}; x.customer.serverError = null; x.customer.screen = 'form';
    });
    var chain = Promise.resolve();
    fields().forEach(function (f) {
      chain = chain.then(function () { return RC.delay(140); }).then(function () {
        RC.state.update(function (x) { x.customer.form.values[f.feature] = String(p.application[f.feature]); });
      });
    });
    return chain;
  });
  RC.onInput('form-name', function (el) { RC.state.update(function (x) { x.customer.form.name = el.value; }); });
  RC.onInput('form-field', function (el) {
    var feature = el.getAttribute('data-feature'), f = W.field(feature);
    RC.state.update(function (x) {
      x.customer.form.values[feature] = digits(el.value);
      if (x.customer.errors[feature]) x.customer.errors[feature] = f ? rangeError(f, el.value, true) : null;
    });
  });
  RC.on('toggle-compare', function () { RC.state.update(function (x) { x.customer.compare = !x.customer.compare; }); });

  RC.on('submit-application', function () {
    var c = st().customer, errors = {}, bad = 0, application = {};
    fields().forEach(function (f) {
      var e = rangeError(f, c.form.values[f.feature], true);
      if (e) { errors[f.feature] = e; bad += 1; } else application[f.feature] = Number(digits(c.form.values[f.feature]));
    });
    if (bad) { RC.state.update(function (x) { x.customer.errors = errors; x.customer.serverError = null; }); return; }
    var applicant = { name: String(c.form.name || '').trim() || 'Walk-in applicant', persona_id: c.personaId || null };
    RC.state.update(function (x) { x.customer.errors = {}; x.customer.serverError = null; x.customer.screen = 'deciding'; });
    return RC.api.call('POST', '/demo/api/apply', { application: application, applicant: applicant }).then(function (res) {
      if (res && res.refused) {
        // No artifact was issued. The stages that ran are shown as usual; the phone
        // then says "No automatic decision" and the case is in the officer's queue.
        var rid = res.refusal_id;
        RC.state.update(function (x) {
          x.seq += 1;
          x.refusals[rid] = { id: rid, kind: 'refused', origin: 'apply', seq: x.seq, applicant: res.applicant || applicant, rootId: rid, res: res };
          x.refusalOrder.push(rid);
          if (res.policy) x.policy = res.policy;
          x.customer.rootId = rid; x.customer.cid = null;
          x.engine = { view: 'pipeline', decisionId: rid, cid: null, anim: { kind: 'pipeline', decisionId: rid, step: 0 }, expanded: null };
          x.ui.focus = 'engine';
        });
        return RC.engine.playPipeline(rid).then(function () {
          RC.state.update(function (x) { x.customer.screen = 'refused'; });
        });
      }
      var id = res.decision_id;
      RC.state.update(function (x) {
        x.seq += 1;
        x.decisions[id] = { id: id, kind: 'apply', seq: x.seq, applicant: res.applicant || applicant, rootId: id, previousId: null, res: res };
        x.order.push(id);
        if (!x.mainId && applicant.persona_id === 'priya') { x.mainId = id; x.audit.decisionId = id; }
        if (!x.audit.decisionId) x.audit.decisionId = id;
        if (res.policy) x.policy = res.policy;
        x.customer.rootId = id; x.customer.cid = null;
        x.engine = { view: 'pipeline', decisionId: id, cid: null, anim: { kind: 'pipeline', decisionId: id, step: 0 }, expanded: null };
        x.ui.focus = 'engine';
      });
      return RC.engine.playPipeline(id).then(function () {
        RC.state.update(function (x) { x.customer.screen = 'decision'; });
      });
    }, function (err) {
      if (err && err.status >= 400 && err.status < 500) {
        RC.state.update(function (x) { x.customer.screen = 'form'; x.customer.serverError = RC.api.detailText(err.detail) || err.message; });
        return;
      }
      RC.state.update(function (x) { x.customer.screen = 'form'; });
      throw err;
    });
  });

  RC.on('contest-cf', function (ds) {
    var d = sel.decision(st().customer.rootId);
    if (!d) return;
    RC.state.update(function (x) {
      x.customer.draft = { rootId: d.id, cfId: ds.cf, values: {}, other: false, errors: {}, serverError: null };
      x.customer.screen = 'contest'; x.customer.compare = false;
    });
  });
  RC.on('contest-free', function () {
    var d = sel.decision(st().customer.rootId);
    if (!d) return;
    RC.state.update(function (x) {
      x.customer.draft = { rootId: d.id, cfId: null, values: {}, other: false, errors: {}, serverError: null };
      x.customer.screen = 'contest'; x.customer.compare = false;
    });
  });
  RC.on('back-to-decision', function () {
    RC.state.update(function (x) { x.customer.draft = null; x.customer.cid = null; x.customer.screen = x.customer.rootId ? 'decision' : 'home'; });
  });
  RC.on('view-contest', function (ds) {
    var c = sel.contest(ds.cid);
    if (!c) return;
    RC.state.update(function (x) {
      x.customer.cid = c.cid; x.customer.rootId = c.rootId; x.customer.screen = 'result';
      x.engine = { view: 'runtime', decisionId: null, cid: c.cid, anim: null, expanded: null };
    });
  });
  RC.onInput('draft-field', function (el) {
    var feature = el.getAttribute('data-feature');
    RC.state.update(function (x) {
      if (!x.customer.draft) return;
      x.customer.draft.values[feature] = digits(el.value);
      if (x.customer.draft.errors) x.customer.draft.errors[feature] = null;
      x.customer.draft.serverError = null;
    });
  });
  RC.onInput('draft-other', function (el) {
    RC.state.update(function (x) { if (x.customer.draft) { x.customer.draft.other = !!el.checked; x.customer.draft.serverError = null; } });
  });

  /** Send one contest and play the runtime's checks. Shared by the phone and
   *  the policy desk's "replay" (origin 'replay'). Resolves to the contest.
   *  cfId is the artifact's counterfactual the contest was made from (or null):
   *  the story recognises its own contests by it, not by guessing from values. */
  RC.submitContest = function (body, rootId, origin, cfId) {
    if (origin === 'customer') RC.state.update(function (x) { x.customer.screen = 'contesting'; });
    return RC.api.call('POST', '/demo/api/contest', body).then(function (res) {
      var cid;
      RC.state.update(function (x) {
        x.seq += 1;
        cid = 'ct' + x.seq;
        x.contests.push({ cid: cid, seq: x.seq, decisionId: body.decision_id, rootId: rootId, changes: res.proposed_changes || body.proposed_changes,
          evidence: body.evidence || null, origin: origin, cfId: cfId || null, body: body, res: res });
        if (res.policy) x.policy = res.policy;
        x.engine = { view: 'runtime', decisionId: null, cid: cid, anim: { kind: 'checks', cid: cid, step: 0 }, expanded: null };
        x.ui.focus = 'engine';
      });
      return RC.engine.playChecks(cid).then(function () {
        if (origin === 'customer') RC.state.update(function (x) { x.customer.cid = cid; x.customer.draft = null; x.customer.screen = 'result'; });
        RC.pulseContest();
        return sel.contest(cid);
      });
    }, function (err) {
      if (origin === 'customer') {
        var lost = RC.isStoryLost(err), soft = !lost && err && err.status >= 400 && err.status < 500;
        RC.state.update(function (x) {
          x.customer.screen = x.customer.draft ? 'contest' : 'decision';
          if (lost && x.customer.draft) x.customer.draft.serverError = RC.MSG_STORY_LOST;
          if (soft && x.customer.draft) x.customer.draft.serverError = 'The bank could not take this contest: ' + (RC.api.detailText(err.detail) || err.message);
        });
        if (soft) return null;
      }
      throw err;                                   // RC.fail shows the toast (lost story, server down, ...)
    });
  };

  RC.on('submit-contest', function () {
    var s = st(), dr = s.customer.draft, d = dr && sel.decision(dr.rootId);
    if (!d) return;
    var changes = [], errors = {}, bad = 0, art = d.res.artifact || {};
    if (dr.cfId) {
      var cf = (art.minimal_counterfactuals || []).filter(function (c) { return c.cf_id === dr.cfId; })[0];
      ((cf && cf.changes) || []).forEach(function (ch) { changes.push({ feature: ch.feature, to: ch.to }); });
    } else {
      fields().forEach(function (f) {
        var raw = dr.values[f.feature];
        if (digits(raw) === '') return;
        var e = rangeError(f, raw, false);
        if (e) { errors[f.feature] = e; bad += 1; return; }
        if (Number(digits(raw)) !== Number(d.res.application[f.feature])) changes.push({ feature: f.feature, to: Number(digits(raw)) });
      });
      if (dr.other) changes.push({ feature: 'loan_purpose', to: 1 });
    }
    if (bad || !changes.length) {
      RC.state.update(function (x) {
        x.customer.draft.errors = errors;
        x.customer.draft.serverError = bad ? null : 'Enter at least one figure that differs from the application.';
      });
      return;
    }
    var body = { decision_id: d.id, proposed_changes: changes };
    var ev = evidenceFor(changes.map(function (c) { return c.feature; }), d);
    if (ev) body.evidence = { type: ev.type, label: ev.label };
    return RC.submitContest(body, d.id, 'customer', dr.cfId || null);
  });
})();
