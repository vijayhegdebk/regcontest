/* RegContest final-review story demo -- the auditor (a tab of the right pane).
 *
 * Verify an artifact, tamper with a COPY of it, disclose one field with its
 * Merkle proof, and (optional) the zero-knowledge dominance proof. None of
 * these calls reaches the model. The zero-knowledge proof is built and verified
 * on the server in one call: a proof must never pass through the page, because
 * JavaScript would round its 256-bit integers.
 */
(function () {
  'use strict';
  var RC = window.RC, fmt = RC.fmt, esc = RC.esc, W = RC.words, sel = RC.sel;
  var audit = RC.audit = {};

  function st() { return RC.state.get(); }
  function current(s) { return sel.decision(s.audit.decisionId) || sel.auditable()[0] || null; }

  var CHECKS = [
    ['signature_valid', 'Signature', 'the bank\'s signature over the artifact'],
    ['derivation_complete', 'Derivation complete', 'every input is accounted for in the derivation tree'],
    ['rbi6_coverage_full', 'Obligation coverage', 'all five mapped obligations point to a populated artifact field'],
    ['merkle_root_valid', 'Merkle root', 'the root matches the artifact\'s fields']
  ];
  var DISCLOSABLE = ['decision', 'policy_bundle_version', 'model_version', 'issued_at', 'inputs'];

  function checkList(res) {
    return '<ul class="vchecks">' + CHECKS.map(function (c) {
      var ok = !!res[c[0]];
      return '<li class="' + (ok ? 'is-ok' : 'is-bad') + '"><span class="vc-ico">' + RC.icon(ok ? 'check' : 'x') + '</span><div><b>' + c[1] + (ok ? '' : ' fails') +
        '</b><span>' + c[2] + '</span></div></li>';
    }).join('') + '</ul>';
  }

  function section(s, id, icon, title, chip, body) {
    var open = s.audit.open === id;
    return '<div class="' + RC.cls('asec', open && 'is-open') + '"><button class="asec-h" data-act="audit-open" data-sec="' + id + '">' + RC.icon(icon) + '<span>' + title +
      '</span>' + (chip || '') + RC.icon(open ? 'chevU' : 'chevD', 'asec-chev') + '</button>' + (open ? '<div class="asec-b">' + body + '</div>' : '') + '</div>';
  }
  function okChip(ok, yes, no) { return '<span class="chip chip-' + (ok ? 'ok' : 'bad') + '">' + (ok ? yes : no) + '</span>'; }
  function short(v) { var t = typeof v === 'string' ? v : JSON.stringify(v); return t.length > 46 ? t.slice(0, 44) + '...' : t; }

  audit.render = function (s) {
    var d = current(s), list = sel.auditable();
    if (!d) {
      return '<div class="empty empty-audit">' + RC.icon('auditor') + '<div class="empty-t">No artifact has been issued yet</div><p>Submit an application first. The auditor then verifies its signed artifact without the model and without the bank\'s systems.</p></div>';
    }
    var a = s.audit, v = a.verify[d.id], art = d.res.artifact || {};
    var html = '<div class="aud"><label class="aud-pick"><span>Artifact under audit</span><select data-input="audit-pick">' + list.map(function (x) {
      return '<option value="' + esc(x.id) + '"' + (x.id === d.id ? ' selected' : '') + '>' + esc(sel.name(x)) + ' · ' + esc(x.id) + ' · ' + esc(x.res.decision) +
        (x.kind === 'reassess' ? ' (re-assessment)' : '') + '</option>';
    }).join('') + '</select></label>';

    // 1. verify
    var body = '<button class="btn btn-audit btn-block" data-act="audit-verify" data-testid="audit-verify">' + RC.icon('auditor') + '<span>Verify artifact</span></button>';
    if (v) {
      // "Model invoked" is the server's measurement: it counts the model's predict
      // calls while it verifies (model_calls), it does not assume there are none.
      var counted = (typeof v.model_calls === 'number') ? ' (' + RC.plural(v.model_calls, 'model call') + ' counted)' : '';
      body += '<div class="vres" data-testid="audit-result" data-valid="' + (v.valid ? 'true' : 'false') + '" data-model-calls="' + esc(v.model_calls === undefined ? '' : v.model_calls) + '">' +
        checkList(v) + '<div class="vres-note">' + RC.icon('cpu') +
        '<span>Model invoked: ' + (v.model_invoked ? 'yes' : 'no') + counted + '. Verified from the artifact alone' + (v.signature_scheme ? ' (' + esc(v.signature_scheme) + ')' : '') + '.</span></div>' +
        '<div class="rbi-cap" data-testid="obligations-mapped">Obligations: ' + (v.rbi6 || []).filter(function (r) { return r.satisfied; }).length + ' of ' + (v.rbi6 || []).length +
        ' mapped to an artifact field</div>' +
        '<table class="rbi"><thead><tr><th>Label</th><th>Obligation</th><th>Mapped to</th><th></th></tr></thead><tbody>' + (v.rbi6 || []).map(function (r) {
          // Retention is not something an artifact field can show: the slice declares it.
          var declared = /^audit_store/.test(String(r.artifact_field || ''));
          var mark = declared
            ? '<td class="is-declared" title="Retention is declared by the slice; this demo keeps artifacts in memory.">declared</td>'
            : '<td class="' + (r.satisfied ? 'is-ok' : 'is-bad') + '">' + RC.icon(r.satisfied ? 'check' : 'x') + '</td>';
          return '<tr data-mapped="' + (r.satisfied ? 'true' : 'false') + '"><td><code>' + esc(String(r.provision).replace('rbi.dl.', '')) + '</code></td><td>' + esc(r.obligation) + '</td><td><code>' + esc(r.artifact_field) +
            '</code></td>' + mark + '</tr>';
        }).join('') + '</tbody></table>' +
        '<div class="rbi-note">Five obligations as this project reads RBI\'s grievance-redressal rules. The labels 6.1 to 6.5 are the project\'s own, not RBI paragraph numbers.</div></div>';
    }
    html += section(s, 'verify', 'shield', 'Verify the artifact', v ? okChip(v.valid, 'all checks pass', 'checks fail') : '', body);

    // 2. tamper lab
    var t = a.tamper, tr = a.tamperRes && a.tamperRes.decisionId === d.id ? a.tamperRes : null;
    var flip = art.decision === 'approved' ? 'rejected' : 'approved';
    body = '<p class="asec-p">These switches edit a copy of the artifact in this page. The stored original is untouched.</p>' +
      '<button class="' + RC.cls('switch', t.decision && 'is-on') + '" data-act="tamper-toggle" data-which="decision"><span class="sw"></span><span>Change the decision from "' +
      esc(art.decision) + '" to "' + flip + '"</span></button>' +
      '<button class="' + RC.cls('switch', t.income && 'is-on') + '" data-act="tamper-toggle" data-which="income"><span class="sw"></span><span>Raise the stated income by Rs. 10,000</span></button>' +
      '<button class="btn btn-audit btn-block" data-act="audit-tamper-verify" data-testid="audit-tamper-verify">' + RC.icon('flask') + '<span>Verify the altered copy</span></button>';
    if (tr) {
      body += '<div class="vres ' + (tr.res.valid ? '' : 'vres-bad') + '" data-testid="audit-tamper-result" data-valid="' + (tr.res.valid ? 'true' : 'false') + '">' +
        '<div class="vres-edit">' + (tr.edits.length ? 'Altered: ' + esc(tr.edits.join('; ')) : 'Nothing was altered, so the copy still verifies.') + '</div>' + checkList(tr.res) + '</div>';
    }
    html += section(s, 'tamper', 'flask', 'Tamper lab', tr ? okChip(tr.res.valid, 'copy verifies', 'altered copy rejected') : '', body);

    // 3. selective disclosure
    var di = a.disclose, data = di.data && di.data.decision_id === d.id ? di.data : null;
    body = '<p class="asec-p">The bank reveals one field and a Merkle proof that it belongs to the signed artifact. Nothing else is revealed.</p>' +
      '<div class="dis-row"><select data-input="disclose-field">' + DISCLOSABLE.map(function (f) {
        return '<option value="' + f + '"' + (di.field === f ? ' selected' : '') + '>' + f + '</option>';
      }).join('') + '</select><button class="btn btn-audit" data-act="audit-disclose" data-testid="audit-disclose">Disclose with proof</button></div>';
    if (data) {
      body += '<div class="chain"><div class="ch-node ch-leaf"><small>disclosed field</small><b>' + esc(data.field) + ' = ' + esc(short(data.value)) + '</b></div>' +
        (data.proof || []).map(function (p) {
          return '<span class="ch-arrow">' + RC.icon('right') + '</span><div class="ch-node"><small>sibling ' + esc(p.position) + '</small><code>' + esc(String(p.sibling).slice(0, 8)) + '</code></div>';
        }).join('') + '<span class="ch-arrow">' + RC.icon('right') + '</span><div class="ch-node ch-root"><small>signed Merkle root</small><code>' +
        esc(fmt.hashShort(data.merkle_root, 8)) + '</code></div></div>' +
        '<div class="dis-row"><button class="btn btn-audit" data-act="audit-verify-disclosure" data-testid="audit-verify-disclosure">Verify disclosure</button>' +
        '<button class="btn btn-ghost" data-act="audit-forge" data-testid="audit-forge">Forge the value and verify</button></div>';
      if (di.res || di.forgedRes) {
        body += '<div class="dres" data-testid="audit-disclosure-result" data-valid="' + (di.res ? String(!!di.res.valid) : '') + '" data-forged-valid="' +
          (di.forgedRes ? String(!!di.forgedRes.valid) : '') + '">';
        if (di.res) {
          body += '<div class="dres-row ' + (di.res.valid ? 'is-ok' : 'is-bad') + '">' + RC.icon(di.res.valid ? 'check' : 'x') + '<div><b>Disclosed value ' +
            (di.res.valid ? 'verifies' : 'does not verify') + '</b><span>root signature ' + (di.res.root_signature_valid ? 'valid' : 'invalid') + ', inclusion proof ' +
            (di.res.inclusion_proof_valid ? 'valid' : 'invalid') + ' (' + (di.res.proof_length || (data.proof || []).length) + ' hashes)</span></div></div>';
        }
        if (di.forgedRes) {
          body += '<div class="dres-row ' + (di.forgedRes.valid ? 'is-ok' : 'is-bad') + '">' + RC.icon(di.forgedRes.valid ? 'check' : 'x') + '<div><b>Forged value ' +
            esc(short(di.forged)) + ' ' + (di.forgedRes.valid ? 'verifies' : 'is rejected') + '</b><span>inclusion proof ' +
            (di.forgedRes.inclusion_proof_valid ? 'valid' : 'invalid') + ': the hash chain no longer reaches the signed root</span></div></div>';
        }
        body += '</div>';
      }
    }
    html += section(s, 'disclose', 'link', 'Disclose one field', (di.res && data) ? okChip(di.res.valid, 'disclosure verifies', 'disclosure fails') : '', body);

    // 4. zero-knowledge (optional extra)
    var c = sel.approvedContest(d.id), z = a.zk && a.zk.decision_id === d.id ? a.zk : null;
    body = '<p class="asec-p">Optional, and slow by design: it takes a second or two. The server proves that the approved contest dominates a certificate without revealing the contested figures, then verifies the proof.</p>';
    if (!c) body += '<div class="pol-hint">Available once a contest on this artifact has been approved from the artifact.</div>';
    else body += '<button class="btn btn-audit btn-block" data-act="audit-zk" data-testid="audit-zk">' + RC.icon('lock') + '<span>Build and verify the zero-knowledge proof</span></button>';
    if (a.zkError) body += '<div class="inline-err">' + RC.icon('alert') + '<span>' + esc(a.zkError) + '</span></div>';
    if (z) {
      var plain = z.plain_redecision && z.plain_redecision.latency_ms, total = Number(z.prove_ms) + Number(z.verify_ms);
      var ratio = plain ? Math.round(total / plain) : null;
      body += '<div class="zk" data-testid="audit-zk-result" data-verified="' + String(!!z.verified) + '"><div class="zk-nums"><div><b>' + fmt.sec(z.prove_ms) + '</b><span>to prove</span></div><div><b>' +
        fmt.sec(z.verify_ms) + '</b><span>to verify</span></div><div><b>' + fmt.kib(z.size_bytes) + '</b><span>proof size</span></div></div>' +
        '<div class="dres-row ' + (z.verified ? 'is-ok' : 'is-bad') + '">' + RC.icon(z.verified ? 'check' : 'x') + '<div><b>Proof ' + (z.verified ? 'verifies' : 'does not verify') +
        '</b><span>' + esc(z.learned || '') + '</span></div></div>' +
        '<div class="zk-line">' + RC.icon('eye') + '<span>Stayed hidden: ' + esc((z.hidden_contested_values || []).map(W.short).join(', ')) + '</span></div>' +
        (z.forged_copy ? '<div class="dres-row ' + (z.forged_copy.verified ? 'is-ok' : 'is-bad') + '">' + RC.icon(z.forged_copy.verified ? 'check' : 'x') +
          '<div><b>Forged copy ' + (z.forged_copy.verified ? 'verifies' : 'is rejected') + '</b><span>' + esc((z.forged_copy.reasons || []).map(W.reason).join('; ')) + '</span></div></div>' : '') +
        (ratio ? '<div class="zk-cost">' + RC.modeText('Cost, measured live:', 'Cost, as recorded:') + ' ' + fmt.inr(Math.round(total)) + ' ms against ' + fmt.msFine(plain) + ' for the plain re-decision, about ' +
          fmt.inr(ratio) + ' times as much. Reported, not hidden.</div>' : '') + '</div>';
    }
    html += section(s, 'zk', 'lock', 'Zero-knowledge proof (optional)', z ? okChip(z.verified, 'proof verifies', 'proof fails') : '', body);
    return html + '</div>';
  };

  // --------------------------------------------------------------- actions
  RC.on('audit-open', function (ds) { RC.state.update(function (x) { x.audit.open = x.audit.open === ds.sec ? null : ds.sec; }); });
  RC.onInput('audit-pick', function (el) {
    RC.state.update(function (x) {
      x.audit.decisionId = el.value; x.audit.tamperRes = null; x.audit.zk = null; x.audit.zkError = null;
      x.audit.disclose = { field: x.audit.disclose.field, data: null, res: null, forged: null, forgedRes: null };
    });
  });
  RC.onInput('disclose-field', function (el) {
    RC.state.update(function (x) { x.audit.disclose = { field: el.value, data: null, res: null, forged: null, forgedRes: null }; });
  });

  RC.on('audit-verify', function () {
    var d = current(st());
    if (!d) return;
    return RC.api.call('POST', '/demo/api/verify', { artifact: d.res.artifact }).then(function (res) {
      RC.state.update(function (x) { x.audit.decisionId = d.id; x.audit.verify[d.id] = res; });
      RC.gesture.reveal(RC.$('.rbi-note'));         // the table and the note under it, on a short screen
    });
  });

  RC.on('tamper-toggle', function (ds) {
    RC.state.update(function (x) { x.audit.tamper[ds.which] = !x.audit.tamper[ds.which]; x.audit.tamperRes = null; });
  });
  RC.on('audit-tamper-verify', function () {
    var s = st(), d = current(s);
    if (!d) return;
    var copy = RC.json.clone(d.res.artifact), edits = [];
    if (s.audit.tamper.decision) {
      var to = copy.decision === 'approved' ? 'rejected' : 'approved';
      edits.push('decision "' + copy.decision + '" changed to "' + to + '"');
      copy.decision = to;
    }
    if (s.audit.tamper.income && copy.inputs) {
      var was = Number(copy.inputs.monthly_income);
      copy.inputs.monthly_income = was + 10000;
      edits.push('income ' + fmt.rs(was) + ' changed to ' + fmt.rs(was + 10000));
    }
    return RC.api.call('POST', '/demo/api/verify', { artifact: copy }).then(function (res) {
      RC.state.update(function (x) { x.audit.tamperRes = { decisionId: d.id, edits: edits, res: res }; });
      RC.gesture.reveal(RC.tid('audit-tamper-result'));
    });
  });

  RC.on('audit-disclose', function () {
    var s = st(), d = current(s);
    if (!d) return;
    var field = s.audit.disclose.field || 'decision';
    return RC.api.call('GET', '/demo/api/disclose/' + encodeURIComponent(d.id) + '/' + encodeURIComponent(field)).then(function (res) {
      RC.state.update(function (x) { x.audit.disclose = { field: field, data: res, res: null, forged: null, forgedRes: null }; });
    });
  });
  RC.on('audit-verify-disclosure', function () {
    var data = st().audit.disclose.data;
    if (!data) return;
    return RC.api.call('POST', '/demo/api/verify-disclosure', { disclosure: data }).then(function (res) {
      RC.state.update(function (x) { x.audit.disclose.res = res; });
      RC.gesture.reveal(RC.tid('audit-disclosure-result'));
    });
  });
  function forgeValue(v) {
    if (v === 'rejected') return 'approved';
    if (v === 'approved') return 'rejected';
    if (typeof v === 'number') return v + 1;
    if (typeof v === 'string') return v + '-forged';
    if (v && typeof v === 'object') {
      var c = RC.json.clone(v), k = Object.keys(c)[0];
      if (k !== undefined) c[k] = (typeof c[k] === 'number') ? c[k] + 10000 : 'forged';
      return c;
    }
    return 'forged';
  }
  RC.on('audit-forge', function () {
    var data = st().audit.disclose.data;
    if (!data) return;
    var forged = RC.json.clone(data);
    forged.value = forgeValue(data.value);
    return RC.api.call('POST', '/demo/api/verify-disclosure', { disclosure: forged }).then(function (res) {
      RC.state.update(function (x) { x.audit.disclose.forged = forged.value; x.audit.disclose.forgedRes = res; });
      RC.gesture.reveal(RC.tid('audit-disclosure-result'));
    });
  });

  RC.on('audit-zk', function () {
    var d = current(st()), c = d && sel.approvedContest(d.id);
    if (!c) return;
    var body = { decision_id: d.id, proposed_changes: c.changes.map(function (ch) { return { feature: ch.feature, to: ch.to }; }) };
    RC.toast(RC.modeText('Building and verifying the zero-knowledge proof on the server. This takes a second or two.',
      'Replaying the zero-knowledge proof that was built and verified on the server when this run was recorded.'), 'info', 2500);
    return RC.api.call('POST', '/demo/api/zk', body).then(function (res) {
      RC.state.update(function (x) { x.audit.zk = res; x.audit.zkError = null; });
      RC.gesture.reveal(RC.tid('audit-zk-result'));
    }, function (err) {
      if (err && err.status === 409) {
        RC.state.update(function (x) { x.audit.zkError = RC.api.detailText(err.detail) || err.message; });
        return;
      }
      throw err;
    });
  });
})();
