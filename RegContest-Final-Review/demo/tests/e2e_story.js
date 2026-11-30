#!/usr/bin/env node
/* End-to-end check of the guided story demo (no test framework).
 *
 *   node tests/e2e_story.js [target] [--extras]
 *
 *   target   the live server (default http://127.0.0.1:8000/), or the offline replay file
 *            (a path or a file:// URL, e.g. offline/RegContest_Final_Demo_Offline.html).
 *   --extras after the story also drive the explorations that the recording contains
 *            (three other applicants, one applicant with no possible artifact, the
 *            zero-knowledge proof, the second use case) and, against the live server,
 *            the refused-application checks on a fresh story.
 *            The explorations are always on for the offline file.
 *
 * Live: start the demo server first (run_demo.py --no-browser --port 8000).
 * The script opens the page with ?fast=1, presses the real Next button twelve times and
 * asserts the outcome of every step through the page's data-testid hooks. It fails on any
 * console error, page error, failed request, HTTP error status or request to another origin.
 *
 * After the story it checks, each on a fresh story of its own:
 *   layout     the Compare bar and the reason-code notice stay inside the phone, and the
 *              presenter cue fits, at 1366x768, 1536x864, 1920x1080 and 1280x720; the Next
 *              button and the step list stay visible at 1366x625 and 1093x614;
 *   order      Next on a step whose earlier steps have not run moves the highlight back;
 *              the documented express paths still work;
 *   what-ifs   (live) a hand-typed what-if after step 3 does not derail steps 5 to 12;
 *   recovery   (live) a lost story and a server that does not answer give the right advice.
 *
 * Offline file: the SAME story assertions run with the network switched off, and any request
 * at all (other than loading the file itself) is a failure. In addition: the REPLAY badge is
 * shown, the recorded explorations replay, and an action that is not in the recording gives
 * the calm "not part of the recorded run" toast and no error.
 *
 * One PASS/FAIL line per check; exit code 1 on failure.
 * Needs Node and Playwright (with Chromium) on the machine that runs the test;
 * the demo itself needs neither.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');
const { chromium } = require('playwright');
const drive = require('../tools/story_driver.js');

const args = process.argv.slice(2);
const wantExtras = args.includes('--extras');
const target = args.find((a) => !a.startsWith('--')) || 'http://127.0.0.1:8000/';
const url = /^(https?|file):/i.test(target) ? new URL(target) : pathToFileURL(path.resolve(target));
const offline = url.protocol === 'file:';
const selfUrl = url.origin + url.pathname;        // for file: URLs origin is "null"; see isOwn()
url.searchParams.set('fast', '1');
const origin = url.origin;

const tid = drive.tid;
const IDS = ['meet', 'apply', 'notice', 'bankview', 'contest', 'redecide', 'escalate', 'officer', 'drift', 'audit', 'tamper', 'close'];
const MSG_STORY_LOST = 'The demo server no longer has this story: it was restarted, or the address was opened in a second tab. Press R, then Enter, to start again from step 1.';
const MSG_SERVER_DOWN = 'The demo server is not answering. Check that start_demo.bat is still running, then try again.';
// Wording that must not be on the page any more (see the audit): the clause labels are the
// project's own, obligations are "mapped", a re-assessment issues a new artifact.
const FORBIDDEN = [/Master Direction/i, /discharg/i, /RBI section/i, /RBI DL/i, /section[- ]6/i, /supersede/i, /\xa7/];
let failures = 0;

function report(ok, label, detail) {
  if (!ok) failures += 1;
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${label}${detail ? '  -- ' + detail : ''}`);
}
const firstLine = (err) => String(err && err.message ? err.message.split('\n')[0] : err);

/** Is this request one the page is allowed to make? */
function isOwn(u) {
  if (u.startsWith('data:') || u.startsWith('about:') || u.startsWith('blob:')) return true;
  if (offline) return u.split('?')[0].split('#')[0] === url.href.split('?')[0].split('#')[0];   // the file itself, nothing else
  return u.startsWith(origin + '/');
}

/** A page in a context of its own (so: a fresh story), with every problem collected in `problems`. */
async function newPage(browser, problems, viewport) {
  const context = await browser.newContext({ viewport: viewport || { width: 1366, height: 768 } });
  if (offline) {
    await context.setOffline(true);
    await context.route(/^https?:/i, (route) => route.abort());
  }
  const page = await context.newPage();
  page.on('console', (m) => {
    if (m.type() === 'error') problems.push('console error: ' + m.text());
    // RC.fail() writes "[RC] ..." as a warning when the page itself went wrong (the
    // presenter would see "Unexpected problem in the page"): that is a failure too.
    else if (m.type() === 'warning' && /^\[RC\]/.test(m.text())) problems.push('page problem: ' + m.text().split('\n')[0]);
  });
  page.on('pageerror', (e) => problems.push('page error: ' + e.message));
  page.on('requestfailed', (r) => problems.push('request failed: ' + r.method() + ' ' + r.url()));
  page.on('request', (r) => { if (!isOwn(r.url())) problems.push((offline ? 'request made by the offline file: ' : 'request to another origin: ') + r.url()); });
  page.on('response', (r) => { if (r.status() >= 400) problems.push('HTTP ' + r.status() + ': ' + r.url()); });
  return page;
}

const textOf = async (page, name) => {
  const el = await page.$(tid(name));
  return el ? (await el.textContent()).trim() : null;
};
const attrOf = async (page, name, a) => {
  const el = await page.$(tid(name));
  return el ? el.getAttribute(a) : null;
};
const toastsOf = (page) => page.$$eval(tid('toast'), (els) => els.map((e) => e.textContent.trim()));

/** Press the real Next button and wait until that step has finished. */
async function next(page, id) {
  await page.click(tid('story-next'));
  await drive.waitStep(page, id, 30000);
}
/** Press Next (or a key) and wait until the story engine is idle again, whatever the outcome. */
async function settle(page) {
  await page.waitForFunction(() => !window.RC.story.busy && !window.RC.isBusy(), null, { timeout: 30000 });
  await drive.idle(page);
}

/** Is box `a` fully inside box `b` (half a pixel of tolerance)? */
function inside(a, b) {
  return !!a && !!b && a.x >= b.x - 0.5 && a.y >= b.y - 0.5 && a.x + a.width <= b.x + b.width + 0.5 && a.y + a.height <= b.y + b.height + 0.5;
}
/** The presenter cue: the height its text needs, the height of its box, and whether it overflows. */
const cueFit = (page) => page.evaluate(() => {
  const c = document.querySelector('.cue');
  if (!c || !c.children.length) return null;
  const cs = getComputedStyle(c), kids = c.children;
  const text = kids[kids.length - 1].getBoundingClientRect().bottom - kids[0].getBoundingClientRect().top;
  return { need: Math.ceil(text + parseFloat(cs.paddingTop) + parseFloat(cs.paddingBottom)), have: c.clientHeight, over: c.scrollHeight > c.clientHeight };
});

/** The phone, the Compare dock and what is around it, measured in ONE pass (so that a
 *  layout transition cannot fall between two measurements). */
const rects = (page) => page.evaluate(() => {
  const box = (el) => { if (!el) return null; const r = el.getBoundingClientRect(); return { x: r.x, y: r.y, width: r.width, height: r.height }; };
  const q = (sel) => document.querySelector(sel);
  const notice = box(q('[data-testid="notice-old"]'));
  let noticeOnTop = false;
  if (notice) {
    const el = document.elementFromPoint(notice.x + notice.width / 2, notice.y + notice.height / 2);
    noticeOnTop = !!(el && el.closest('.notice-old'));
  }
  return {
    phone: box(q('#phone-screen')), bar: box(q('[data-testid="compare-bar"]')), dock: box(q('[data-testid="compare-dock"]')),
    notice: notice, noticeOnTop: noticeOnTop, free: box(q('[data-act="contest-free"]')),
    cfs: Array.from(document.querySelectorAll('.cf')).slice(0, 2).map(box)
  };
});

(async () => {
  if (offline && !fs.existsSync(decodeURIComponent(url.pathname.replace(/^\/([A-Za-z]:)/, '$1')))) {
    console.error('FAIL  the offline file does not exist: ' + selfUrl + '  (build it with: python tools/build_offline.py)');
    process.exit(1);
  }
  console.log(`Target: ${offline ? 'OFFLINE REPLAY FILE, network off' : 'LIVE SERVER'}  ${url.href}`);

  const browser = await chromium.launch();
  const problems = [];
  const page = await newPage(browser, problems);

  const text = (name) => textOf(page, name);
  const attr = (name, a) => attrOf(page, name, a);
  const state = () => drive.state(page);
  const focused = (pane) => page.evaluate((p) => document.querySelector(`[data-testid="pane-${p}"]`).classList.contains('is-focus'), pane);

  const ready = await drive.open(page, url.toString());
  report(ready === true, 'page is interactive (RC.ready)');
  if (ready !== true) { await browser.close(); process.exit(1); }

  const badge = await text('mode-badge');
  if (offline) {
    const meta = await page.evaluate(() => window.RC.api.meta || {});
    report(/^REPLAY/.test(badge || '') && /recorded from a real run/.test(badge || '') && !!meta.commit && (badge || '').includes(meta.commit),
      'REPLAY badge is shown, with the date and commit of the recording', badge);
  } else {
    report(/^(LIVE|REPLAY)/.test(badge || ''), 'mode badge is shown', badge);
  }
  const footer = await page.textContent('#footer');
  report(offline ? /Timings were measured when this run was recorded\.$/.test(footer) && !/live/i.test(footer)
    : /Timings are measured live on this machine\.$/.test(footer), 'the footer says how the timings were obtained in this mode', footer);

  const steps = await page.evaluate(() => window.RC.story.steps.map((s) => ({ id: s.id, title: s.title, say: s.say, watch: s.watch, actor: s.actor,
    sayReplay: s.sayReplay || null, shown: window.RC.story.cue(s).say })));
  report(steps.length === 12 && steps.every((s) => s.id && s.title && s.say && s.watch && s.actor) && steps.map((s) => s.id).join() === IDS.join(),
    'RC.story.steps has twelve complete steps, in the fixed order');
  // The cue lines that the deck, the script and the demo plan quote word for word.
  const CUES = {
    notice: 'She is rejected. But look at what she receives: the clause that was checked, indicative factors, and three precise changes, each already verified to flip the decision.',
    officer: 'The loan officer runs the full pipeline on the new figures. This path does call the model; it approves, and a fresh signed artifact is issued for the new figures. A human decides exactly where the mathematics stops.',
    audit: 'An auditor needs neither the model nor the bank\'s word. Signature, derivation completeness, obligation coverage and the Merkle root all verify from the artifact alone.',
    close: 'Everything on the left came from the system running in front of you. The middle column is the committed evaluation run. The right column is what this project has not done.'
  };
  const CLOSE_REPLAY = 'Everything on the left came from the recorded run of the real system. The middle column is the committed evaluation run. The right column is what this project has not done.';
  const byId = {};
  steps.forEach((s) => { byId[s.id] = s; });
  const wrong = Object.keys(CUES).filter((id) => byId[id].say !== CUES[id]);
  report(wrong.length === 0 && byId.close.sayReplay === CLOSE_REPLAY && steps.filter((s) => s.sayReplay).length === 1 &&
    byId.close.shown === (offline ? CLOSE_REPLAY : CUES.close) && steps.every((s) => s.id === 'close' || s.shown === s.say),
    'cue lines of steps 3, 8, 10 and 12 are word for word as agreed; step 12 shows its replay variant only in a replay', wrong.join(', '));

  const checks = {
    meet: async () => {
      const income = await page.inputValue('[data-input="form-field"][data-feature="monthly_income"]');
      const say = await text('cue-say');
      return [income === '62,000' && !!(await page.$(tid('phone-submit'))) && !!say && (await focused('customer')), `income field "${income}"`];
    },
    apply: async () => {
      const s = await state(), d = s.decisions[s.mainId];
      const st = {};
      d.res.pipeline.stages.forEach((x) => { st[x.id] = x; });
      const ok = (await attr('phone-status', 'data-status')) === 'rejected' && (await text('count-decision')) === '30' && (await text('count-contest')) === '0' &&
        d.res.validation.valid === true && d.res.pipeline.stages.length === 14 &&
        st.rbi6_mapping.label === 'Obligation mapping' && /^5 of 5 grievance-redressal obligations mapped to an artifact field$/.test(st.rbi6_mapping.summary) &&
        /^11 points: the application's own score plus 10 scored now \(10 model calls\)$/.test(st.certificates.summary) &&
        st.scoring.model_calls === 1 && d.res.model_invoked === true;
      return [ok, `decision ${d.res.decision}, score ${d.res.score}, model calls at decision ${await text('count-decision')}; certificates: ${st.certificates.summary}`];
    },
    notice: async () => {
      const n = await page.$$eval('[data-act="contest-cf"]', (els) => els.length);
      const phone = await page.textContent('#phone-screen');
      const ok = n === 3 && (await focused('customer')) && /Indicative factors/.test(phone) &&
        /For information only\. The changes below are what was verified against the model\./.test(phone) &&
        /Bank credit policy . clause internal\.credit\.4\.2\.1/.test(phone) && !/Main factors behind the score/.test(phone) &&
        !!(await page.$(tid('compare-bar')));
      return [ok, `${n} verified changes offered; "Indicative factors"; the clause is named as the bank's credit policy`];
    },
    bankview: async () => {
      const open = await text('queue-open-count');
      const bank = await page.textContent('#bank-body');
      return [open === '0' && !!(await page.$('.case')) && (await focused('bank')) && /indicative factors:/.test(bank) && !/top contributions/.test(bank) &&
        /Bank credit policy . clause internal\.credit\.4\.2\.1/.test(bank), `open queue ${open}, case file shown`];
    },
    contest: async () => {
      const chip = await page.textContent('.evidence-chip');
      return [!!(await page.$(tid('contest-submit'))) && /bike_loan_closure_letter\.pdf/.test(chip) && /declared, not verified/.test(chip), 'contest form with declared evidence'];
    },
    redecide: async () => {
      const v = await text('engine-verdict'), mc = await text('engine-model-calls');
      const eng = await page.textContent('#engine-body');
      const ok = v === 'APPROVED' && mc === '0' && (await text('count-contest')) === '0' && (await attr('phone-status', 'data-status')) === 'approved' &&
        (offline ? /as recorded/.test(eng) && !/measured live/.test(eng) : /measured live/.test(eng));
      return [ok, `verdict ${v}, model calls ${mc}`];
    },
    escalate: async () => {
      const v = await text('engine-verdict'), mc = await text('engine-model-calls'), open = await text('queue-open-count');
      const items = await page.$$eval(tid('queue-item'), (els) => els.length);
      return [v === 'ESCALATED' && mc === '0' && open === '1' && items === 1 && (await text('count-contest')) === '0', `verdict ${v}, model calls ${mc}, open queue ${open}`];
    },
    officer: async () => {
      const s = await state();
      const re = Object.values(s.decisions).find((d) => d.kind === 'reassess');
      const note = (await page.$('.re-new')) ? (await page.textContent('.re-new')).replace(/\s+/g, ' ').trim() : '';
      const ok = !!re && re.res.decision === 'approved' && re.res.previous_decision_id === s.mainId && re.res.supersedes === s.mainId &&
        re.res.pipeline.model_calls.total >= 1 &&
        (await text('count-officer')) === String(re.res.pipeline.model_calls.total) && (await text('count-contest')) === '0' &&
        (await text('queue-open-count')) === '0' && (await attr('phone-status', 'data-status')) === 'officer_approve' &&
        note === `New artifact ${re.id} issued for the contested figures. The earlier record ${s.mainId} is not revoked in this demo.`;
      return [ok, re ? `re-assessment ${re.res.decision} (score ${re.res.score}); on screen: "${note}"` : 'no re-assessment'];
    },
    drift: async () => {
      const s = await state();
      const c = s.contests.find((x) => x.origin === 'replay');
      const kinds = c && c.res.drift ? c.res.drift.findings.map((f) => f.kind).sort().join(',') : '';
      const chip = await text('policy-chip');
      // D18: the slice's reason holds a Python list; the page writes it for people,
      // and the finding codes stay visible as code chips on the policy desk.
      const shown = ((await page.textContent('.v-reason')) || '').trim();
      const codes = await page.$$eval('.pol-replay .pr-f code', (els) => els.map((e) => e.textContent.trim()).sort().join(','));
      const ok = !!c && c.res.result === 'escalated' && c.res.model_calls === 0 && kinds === 'clause_threshold_drift,policy_bundle_drift' &&
        c.cfId === 'cf_existing_emi_monthly' &&
        shown === 'artifact is stale under current deployment: clause threshold drift; policy bundle drift' &&
        /\['clause_threshold_drift', 'policy_bundle_drift'\]/.test(c.res.reason) && codes === 'clause_threshold_drift,policy_bundle_drift' &&
        !/\['/.test((await page.textContent('#app')) || '') &&
        s.policy.is_shipped_policy === false && /0\.40/.test(chip) && /changed/.test(chip) && (await text('count-contest')) === '0';
      return [ok, `replay ${c ? c.res.result : 'missing'} [${kinds}], on screen "${shown}", policy chip "${chip}"`];
    },
    audit: async () => {
      const valid = await attr('audit-result', 'data-valid'), calls = await attr('audit-result', 'data-model-calls');
      const mapped = await page.$$eval('.rbi tbody tr[data-mapped="true"]', (els) => els.length);
      const ticks = await page.$$eval('.rbi tbody td.is-ok', (els) => els.length);
      const declared = await page.$$eval('.rbi tbody td.is-declared', (els) => els.map((e) => e.textContent.trim() + '|' + e.getAttribute('title')));
      const head = await page.$$eval('.rbi thead th', (els) => els.map((e) => e.textContent.trim()).filter(Boolean).join(','));
      const txt = ((await page.textContent(tid('audit-result'))) || '').replace(/\s+/g, ' ');
      const s = await state(), chip = await text('policy-chip');
      const restored = s.policy.is_shipped_policy === true && /0\.50/.test(chip) && !/changed/.test(chip);
      const ok = valid === 'true' && restored && mapped === 5 && ticks === 4 && declared.length === 1 &&
        declared[0] === 'declared|Retention is declared by the slice; this demo keeps artifacts in memory.' &&
        head === 'Label,Obligation,Mapped to' && /Obligation coverage/.test(txt) &&
        /all five mapped obligations point to a populated artifact field/.test(txt) &&
        /Obligations: 5 of 5 mapped to an artifact field/.test(txt) &&
        /Five obligations as this project reads RBI's grievance-redressal rules\. The labels 6\.1 to 6\.5 are the project's own, not RBI paragraph numbers\./.test(txt) &&
        calls === '0' && /Model invoked: no \(0 model calls counted\)/.test(txt);
      return [ok, `artifact valid ${valid}, obligations mapped ${mapped}/5 (${ticks} ticks, ${declared.length} "declared"), model calls counted ${calls}, policy chip back to "${chip}"`];
    },
    tamper: async () => {
      const s = await state(), t = s.audit.tamperRes && s.audit.tamperRes.res;
      const dv = await attr('audit-disclosure-result', 'data-valid'), fv = await attr('audit-disclosure-result', 'data-forged-valid');
      const ok = !!t && t.valid === false && t.signature_valid === false && t.merkle_root_valid === false && dv === 'true' && fv === 'false' &&
        t.model_calls === 0 && s.audit.disclose.res.model_calls === 0 && s.audit.disclose.res.model_invoked === false;
      return [ok, `altered copy valid ${t && t.valid}, disclosure valid ${dv}, forged valid ${fv}`];
    },
    close: async () => {
      const board = await page.$(tid('scoreboard'));
      const txt = board ? await board.textContent() : '';
      const left = await text('scoreboard-left-title'), say = await text('cue-say');
      const mode = offline
        ? left === 'Recorded run' && /Counted and timed by the real system when this run was recorded\./.test(txt) && /measured when recorded, single process/.test(txt) &&
          /^Everything on the left came from the recorded run of the real system\./.test(say)
        : left === 'Live, this session' && /Counted and timed by the system running in front of you\./.test(txt) &&
          /^Everything on the left came from the system running in front of you\./.test(say);
      const ok = !!board && /453 \/ 453/.test(txt) && /72\.94%/.test(txt) && /17\.89%/.test(txt) && /User study/.test(txt) && mode &&
        (await text('count-decision')) === '30' && (await text('count-contest')) === '0';
      return [ok, `scoreboard with "${left}", committed evaluation numbers and the not-done list`];
    }
  };

  const seenText = [], cues = [];
  for (let i = 0; i < steps.length; i++) {
    const s = steps[i];
    const label = `step ${String(i + 1).padStart(2, ' ')} ${s.id.padEnd(9, ' ')} ${s.title}`;
    try {
      await next(page, s.id);
      const [ok, detail] = await checks[s.id]();
      report(!!ok, label, detail);
      seenText.push(await page.evaluate(() => document.body.innerText));
      cues.push(await cueFit(page));
    } catch (err) {
      report(false, label, firstLine(err));
    }
  }

  const toasts = await toastsOf(page);
  report(toasts.length === 0, 'no warning toast during the story', toasts.join(' | '));
  await page.keyboard.press('?');
  const keysHelp = await page.evaluate(() => { const m = document.querySelector('.modal'); return m ? m.innerText : ''; });
  await page.keyboard.press('Escape');
  report(/If a key does nothing, the cursor is in a field or a list: click an empty part of the story rail first\./.test(keysHelp),
    'the keyboard help says what to do when a key does nothing');
  const cueBad = cues.map((c, i) => (!c || c.over ? `step ${i + 1}: ${c ? c.need + ' > ' + c.have : 'no cue'}` : null)).filter(Boolean);
  report(cues.length === 12 && cueBad.length === 0, 'the presenter cue fits its box at every step (1366x768)', cueBad.join('; '));

  if (offline || wantExtras) {
    for (const r of await drive.runExtras(page)) report(r.ok, 'after the story: ' + r.name, r.detail);
    report((await text('count-contest')) === '0', 'contest model-call counter is still 0 after the explorations');
    seenText.push(await page.evaluate(() => document.body.innerText));
  }
  const bad = [];
  seenText.forEach((t, i) => FORBIDDEN.forEach((re) => { const m = re.exec(t); if (m) bad.push(`after step ${i + 1}: "${t.slice(Math.max(0, m.index - 30), m.index + 40).replace(/\s+/g, ' ')}"`); }));
  report(bad.length === 0, 'the page never shows the withdrawn wording (RBI section 6, discharged, supersedes, Master Direction)', bad.slice(0, 3).join(' | '));
  report(problems.length === 0, offline ? 'no console error and no request of any kind (network off)' : 'no console error, failed request, HTTP error or foreign request',
    problems.slice(0, 5).join(' | '));

  if (offline) {
    // An action that is NOT in the recording: a contest with a made-up value, typed by hand.
    const problems2 = [];
    const p2 = await newPage(browser, problems2);
    let ok = false, detail = '';
    try {
      await drive.open(p2, url.toString());
      for (let i = 0; i < 3; i++) await p2.evaluate(() => window.RC.story.next());          // meet, apply, notice
      await p2.click('[data-act="contest-free"]');
      await p2.fill('[data-input="draft-field"][data-feature="existing_emi_monthly"]', '12345');
      await p2.click(tid('contest-submit'));
      await p2.waitForFunction((sel) => Array.from(document.querySelectorAll(sel)).some((e) => /not part of the recorded run/.test(e.textContent)), tid('toast'), { timeout: 10000 });
      await drive.idle(p2);
      const toast = (await toastsOf(p2)).join(' | ');
      const s2 = await drive.state(p2);
      const alive = !!(await p2.$(tid('contest-submit'))) && (await p2.evaluate(() => document.getElementById('fatal').hidden === true)) && s2.contests.length === 0;
      ok = alive && toast === 'That action is not part of the recorded run. To carry on, press R, then Enter, and run the story again with the Right-arrow only.';
      detail = `toast "${toast}"; the contest form is still usable, no contest was invented`;
    } catch (err) { detail = firstLine(err); }
    report(ok, 'an action that is not in the recording gives the calm toast, with what to do', detail);
    report(problems2.length === 0, 'the unrecorded action causes no console error and no request', problems2.slice(0, 5).join(' | '));
    await p2.context().close();
  }
  await page.context().close();

  // ------------------------------------------------------------------ layout
  console.log('\n--- layout: Compare bar, reason-code notice, presenter cue ---');
  const SIZES = [[1366, 768, 15], [1536, 864, 16.5], [1920, 1080, 20], [1280, 720, 14]];
  for (const [w, h, rootPx] of SIZES) {
    const probs = [], p = await newPage(browser, probs, { width: w, height: h });
    const name = `${w}x${h}`;
    try {
      await drive.open(p, url.toString());
      const fits = [];
      for (const id of IDS.slice(0, 3)) { await next(p, id); fits.push(await cueFit(p)); }
      await p.waitForTimeout(500);                                  // the pane-width transition (0.35 s) has ended
      const px = await p.evaluate(() => parseFloat(getComputedStyle(document.documentElement).fontSize));
      let m = await rects(p);
      const cfsClear = m.cfs.length === 2 && m.cfs.every((c) => inside(c, m.phone) && c.y + c.height <= m.dock.y + 0.5);
      report(px === rootPx && inside(m.bar, m.phone) && cfsClear, `${name}: after step 3 the Compare bar is fully inside the phone and clear of the first two changes`,
        `root font ${px}px; bar ${m.bar ? Math.round(m.bar.y) + '..' + Math.round(m.bar.y + m.bar.height) : 'missing'}, phone ${Math.round(m.phone.y)}..${Math.round(m.phone.y + m.phone.height)}; ` +
        `"Something else has changed" ${inside(m.free, m.phone) && m.free.y + m.free.height <= m.dock.y + 0.5 ? 'is visible too' : 'needs a scroll'}`);

      await p.click(tid('compare-bar'));                            // a real mouse click: the bar must be reachable
      await drive.idle(p);
      m = await rects(p);
      const noticeText = m.notice ? await p.textContent(tid('notice-old')) : '';
      report(inside(m.notice, m.phone) && inside(m.bar, m.phone) && m.noticeOnTop && m.notice.y + m.notice.height <= m.bar.y + 0.5 &&
        /Notice of adverse action/.test(noticeText) && /Reason 1:/.test(noticeText) && /Reason 2:/.test(noticeText),
        `${name}: one click shows the whole reason-code notice inside the phone, above the bar`,
        m.notice ? `notice ${Math.round(m.notice.y)}..${Math.round(m.notice.y + m.notice.height)}, bar from ${Math.round(m.bar.y)}` : 'no notice');
      // whatever the scroll position
      let scrolledOk = true;
      for (const where of [0, 1e6]) {
        await p.evaluate((y) => { document.getElementById('phone-screen').scrollTop = y; }, where);
        m = await rects(p);
        scrolledOk = scrolledOk && inside(m.bar, m.phone) && inside(m.notice, m.phone);
      }
      await p.click(tid('compare-bar'));
      await drive.idle(p);
      const gone = !(await p.$(tid('notice-old')));
      for (const where of [0, 1e6]) {
        await p.evaluate((y) => { document.getElementById('phone-screen').scrollTop = y; }, where);
        m = await rects(p);
        scrolledOk = scrolledOk && inside(m.bar, m.phone);
      }
      report(gone && scrolledOk, `${name}: a second click hides the notice; the bar stays visible at the top and at the bottom of the phone's scroll`);

      for (const id of IDS.slice(3)) { await next(p, id); fits.push(await cueFit(p)); }
      const over = fits.map((c, i) => (!c || c.over ? `step ${i + 1}: ${c ? c.need + ' > ' + c.have : 'no cue'}` : null)).filter(Boolean);
      report(fits.length === 12 && over.length === 0, `${name}: the presenter cue fits its box at all twelve steps`,
        over.length ? over.join('; ') : `box ${fits[0].have}px, longest cue needs ${Math.max.apply(null, fits.map((c) => c.need))}px`);
      report(probs.length === 0 && (await toastsOf(p)).length === 0, `${name}: no console error, no warning toast`, probs.slice(0, 3).join(' | '));
    } catch (err) { report(false, `${name}: layout checks`, firstLine(err)); }
    await p.context().close();
  }
  for (const [w, h] of [[1366, 625], [1093, 614]]) {
    const probs = [], p = await newPage(browser, probs, { width: w, height: h });
    try {
      await drive.open(p, url.toString());
      await next(p, 'meet'); await next(p, 'apply');
      const view = { x: 0, y: 0, width: w, height: h };
      const nextBox = await (await p.$(tid('story-next'))).boundingBox();
      const stepBoxes = await p.$$eval('[data-act="story-goto"]', (els) => els.map((e) => { const r = e.getBoundingClientRect(); return { x: r.x, y: r.y, width: r.width, height: r.height }; }));
      const c = await cueFit(p);
      report(inside(nextBox, view) && stepBoxes.length === 12 && stepBoxes.every((b) => inside(b, view)) && probs.length === 0,
        `${w}x${h}: the Next button and all twelve steps of the rail are visible`, `cue needs ${c.need}px of ${c.have}px (it may scroll here)`);
    } catch (err) { report(false, `${w}x${h}: short-screen checks`, firstLine(err)); }
    await p.context().close();
  }

  // ------------------------------------------------------------------- order
  console.log('\n--- order: a step whose earlier steps have not run; the express paths ---');
  {
    const probs = [], p = await newPage(browser, probs);
    try {
      await drive.open(p, url.toString());
      await p.click(tid('story-step-redecide'));
      await p.click(tid('story-next'));
      await settle(p);
      let s = await drive.state(p), t = await toastsOf(p);
      report(s.story.index === 0 && s.order.length === 0 && Object.keys(s.story.ran).length === 0 &&
        t.join('|') === 'That step needs the earlier steps first. The highlight is back on step 1: press Next.',
        'fresh page, step 6 picked in the rail, Next: nothing runs, the highlight goes back to step 1', t.join(' | '));
      await p.click(tid('story-step-close'));
      await p.click(tid('story-next'));
      await settle(p);
      s = await drive.state(p);
      report(s.story.index === 0 && !s.ui.scoreboard && !s.story.ran.close, 'fresh page, step 12 picked in the rail, Next: no scoreboard of zeros');
      // the documented three-minute express path: 1, 2, 3, then 6, 10 and 12 from the rail
      for (const id of ['meet', 'apply', 'notice']) await next(p, id);
      for (const id of ['redecide', 'audit', 'close']) { await p.click(tid('story-step-' + id)); await next(p, id); }
      s = await drive.state(p);
      report(!!(await p.$(tid('scoreboard'))) && s.contests.length === 1 && s.contests[0].cfId === 'cf_existing_emi_monthly' && s.contests[0].res.result === 'approved' &&
        (await textOf(p, 'count-decision')) === '30' && (await textOf(p, 'count-contest')) === '0',
        'express path 1, 2, 3, rail 6, rail 10, rail 12: step 6 performs step 5 itself; scoreboard 30 / 0');
      // after it, step 8 needs step 7: the highlight goes to the first step that has not run
      await p.keyboard.press('Escape');
      await p.click(tid('story-step-officer'));
      await p.click(tid('story-next'));
      await settle(p);
      s = await drive.state(p); t = await toastsOf(p);
      report(IDS[s.story.index] === 'bankview' && !s.story.ran.officer && t.some((x) => x === 'That step needs the earlier steps first. The highlight is back on step 4: press Next.'),
        'step 8 picked before step 7: the highlight goes back to the first step that has not run (4)', t.join(' | '));
      report(probs.length === 0, 'order checks: no console error', probs.slice(0, 3).join(' | '));
    } catch (err) { report(false, 'order checks', firstLine(err)); }
    await p.context().close();
  }
  {
    const probs = [], p = await newPage(browser, probs);
    try {
      await drive.open(p, url.toString());
      for (const id of ['meet', 'apply']) await next(p, id);
      for (const id of ['redecide', 'close']) { await p.click(tid('story-step-' + id)); await next(p, id); }
      report(!!(await p.$(tid('scoreboard'))) && (await textOf(p, 'count-decision')) === '30' && (await textOf(p, 'count-contest')) === '0' &&
        (await toastsOf(p)).length === 0 && probs.length === 0, 'five-minute path 1, 2, rail 6, rail 12 works, with no toast');
    } catch (err) { report(false, 'five-minute path', firstLine(err)); }
    await p.context().close();
  }

  if (!offline) {
    // -------------------------------------------------------------- what-ifs
    console.log('\n--- what-ifs typed by hand after step 3 must not derail the story ---');
    const scenarios = [
      { name: 'Monthly income 74,400 (approved from the artifact)', changes: { monthly_income: 74400 }, result: 'approved' },
      { name: 'Existing EMIs 11,900 (escalated)', changes: { existing_emi_monthly: 11900 }, result: 'escalated' }
    ];
    for (const sc of scenarios) {
      const probs = [], p = await newPage(browser, probs);
      try {
        await drive.open(p, url.toString());
        for (const id of IDS.slice(0, 3)) await next(p, id);
        await drive.contestByHand(p, sc.changes);
        const first = (await drive.state(p)).contests[0];
        for (const id of IDS.slice(3)) { await p.keyboard.press('ArrowRight'); await drive.waitStep(p, id, 30000); }
        const s = await drive.state(p), mine = s.contests.filter((c) => c.origin === 'customer');
        const feature = Object.keys(sc.changes)[0];
        const whatIf = mine.find((c) => !c.cfId && c.changes.length === 1 && c.changes[0].feature === feature && Number(c.changes[0].to) === sc.changes[feature]);
        const emi = mine.find((c) => c.cfId === 'cf_existing_emi_monthly' && Number(c.changes[0].to) === 9800 && c.res.result === 'approved');
        const cibil = mine.find((c) => !c.cfId && c.changes.length === 1 && c.changes[0].feature === 'cibil_score' && Number(c.changes[0].to) === 760 && c.res.result === 'escalated');
        const replayed = s.contests.find((c) => c.origin === 'replay');
        const off = cibil ? (s.officer['c:' + cibil.cid] || {}) : {};
        const re = off.reassessId ? s.decisions[off.reassessId] : null;
        const otherRecords = Object.keys(s.officer).filter((k) => !cibil || k !== 'c:' + cibil.cid).filter((k) => s.officer[k].record);
        const ok = first.res.result === sc.result && mine.length === 3 && !!whatIf && !!emi && !!cibil && Object.keys(s.story.ran).length === 12 &&
          !!replayed && replayed.cfId === 'cf_existing_emi_monthly' &&
          !!re && re.res.decision === 'approved' && Number(re.res.score).toFixed(3) === '0.895' && !!off.record && off.record.action === 'approve' &&
          otherRecords.length === 0 &&
          (await textOf(p, 'count-decision')) === '30' && (await textOf(p, 'count-contest')) === '0' &&
          (await textOf(p, 'count-officer')) === String(re.res.pipeline.model_calls.total) && !!(await p.$(tid('scoreboard')));
        report(ok, `what-if "${sc.name}" after step 3, then Right-arrow to the end: steps 5 to 12 act on their own contests`,
          `contests: ${mine.map((c) => c.changes.map((ch) => ch.feature + '=' + ch.to).join('+') + ' ' + c.res.result).join('; ')}; step 8 recorded ${off.record ? off.record.action : 'nothing'} of the ${re ? Number(re.res.score).toFixed(3) : '?'} re-assessment; step 9 replayed ${replayed ? replayed.changes[0].feature : '?'}`);
        const warn = await p.$$eval('.toast-warn', (els) => els.map((e) => e.textContent.trim()));
        report(warn.length === 0 && probs.length === 0, `what-if "${sc.name}": no warning toast, no console error`, warn.concat(probs).slice(0, 3).join(' | '));
      } catch (err) { report(false, `what-if "${sc.name}"`, firstLine(err)); }
      await p.context().close();
    }

    {
      // The examiner asks "and if her CIBIL score improves?" before step 7, and the presenter
      // types 760 by hand. Step 7's work is then already done: Next must not send it again,
      // and it must put THAT contest on screen (not leave step 6's approval under a cue that
      // talks about a range with no upper bound).
      const probs = [], p = await newPage(browser, probs);
      try {
        await drive.open(p, url.toString());
        for (const id of IDS.slice(0, 6)) await next(p, id);
        await drive.contestByHand(p, { cibil_score: 760 });
        const before = (await drive.state(p)).contests.length;
        await p.keyboard.press('ArrowRight');
        await drive.waitStep(p, 'escalate', 30000);
        let s = await drive.state(p);
        const cibil = s.contests.find((c) => c.origin === 'customer' && !c.cfId && c.changes.length === 1 && c.changes[0].feature === 'cibil_score' && Number(c.changes[0].to) === 760);
        const verdict = await attrOf(p, 'engine-verdict', 'data-result');
        const view = s.engine.view;
        const shown = view === 'runtime' && !!cibil && s.engine.cid === cibil.cid && s.customer.cid === cibil.cid;
        for (const id of IDS.slice(7)) { await p.keyboard.press('ArrowRight'); await drive.waitStep(p, id, 30000); }
        s = await drive.state(p);
        const off = cibil ? (s.officer['c:' + cibil.cid] || {}) : {};
        const warn = await p.$$eval('.toast-warn', (els) => els.map((e) => e.textContent.trim()));
        report(before === 2 && shown && verdict === 'escalated' && (await drive.phoneStatus(p)) !== null && s.contests.filter((c) => c.origin === 'customer').length === 2 &&
          !!off.record && off.record.action === 'approve' && Object.keys(s.story.ran).length === 12 && warn.length === 0 && probs.length === 0,
          'what-if "CIBIL score 760" typed by hand before step 7: step 7 shows that contest (escalated), sends nothing, and step 8 approves it',
          `middle pane shows ${view} / verdict ${verdict}; customer contests ${s.contests.filter((c) => c.origin === 'customer').length}; ${warn.concat(probs).slice(0, 2).join(' | ')}`);
      } catch (err) { report(false, 'what-if "CIBIL score 760" typed by hand before step 7', firstLine(err)); }
      await p.context().close();
    }

    {
      // Step 8 records what the re-assessment found, and only that. Here the full pipeline's
      // real answer is altered on its way back to the page so that it reads "rejected".
      const probs = [], p = await newPage(browser, probs);
      try {
        await drive.open(p, url.toString());
        for (const id of IDS.slice(0, 7)) await next(p, id);
        await p.route('**/demo/api/reassess', async (route) => {
          const res = await route.fetch(), body = await res.json();
          body.decision = 'rejected';
          await route.fulfill({ response: res, json: body });
        });
        await p.click(tid('story-next'));
        await settle(p);
        const s = await drive.state(p), t = await toastsOf(p);
        const cibil = s.contests.find((c) => c.changes.length === 1 && c.changes[0].feature === 'cibil_score');
        const off = s.officer['c:' + cibil.cid] || {};
        report(!s.story.ran.officer && !!off.reassessId && !off.record && IDS[s.story.index] === 'officer' &&
          t.length === 1 && /^The re-assessment did not come back approved \(REJECTED\), so the story does not record an approval\./.test(t[0]) &&
          (await drive.phoneStatus(p)) !== 'officer_approve' && (await textOf(p, 'queue-open-count')) === '1',
          'step 8 with a re-assessment that is not approved: the story stops with one toast and records nothing', t.join(' | '));
        report(probs.length === 0, 'step 8 stop: no console error', probs.slice(0, 3).join(' | '));
      } catch (err) { report(false, 'step 8 with a re-assessment that is not approved', firstLine(err)); }
      await p.context().close();
    }

    // -------------------------------------------------------------- recovery
    console.log('\n--- recovery: a lost story; a server that does not answer ---');
    {
      const probs = [], p = await newPage(browser, probs);
      try {
        await drive.open(p, url.toString());
        for (const id of IDS.slice(0, 4)) await next(p, id);
        await p.request.post(origin + '/demo/api/reset');            // what a second tab on the same address does
        await next(p, 'contest');                                    // step 5 needs no server
        await p.click(tid('story-next'));                            // step 6 does: HTTP 404, unknown decision
        await settle(p);
        let s = await drive.state(p);
        const t = await toastsOf(p), phone = await p.textContent('#phone-screen');
        report(t.filter((x) => x === MSG_STORY_LOST).length === 1 && !t.some((x) => /Press Next to try it again/.test(x)) && phone.includes(MSG_STORY_LOST) &&
          !s.story.ran.redecide && s.contests.length === 0,
          'the server lost the story (second tab): one toast and the inline text say "Press R, then Enter"; no "Press Next to try it again"', t.join(' | '));
        await p.keyboard.press('r');
        await p.keyboard.press('Enter');
        await settle(p);
        s = await drive.state(p);
        const cleared = s.order.length === 0 && s.story.index === 0;
        for (const id of IDS.slice(0, 2)) await next(p, id);
        report(cleared && (await textOf(p, 'count-decision')) === '30', 'R, then Enter recovers: the story starts again and step 2 decides');
        const other = probs.filter((x) => !/404/.test(x));
        report(other.length === 0, 'lost story: nothing but the expected 404 in the console', other.slice(0, 3).join(' | '));
      } catch (err) { report(false, 'lost-story recovery', firstLine(err)); }
      await p.context().close();
    }
    {
      const probs = [], p = await newPage(browser, probs);
      try {
        await drive.open(p, url.toString());
        for (const id of IDS.slice(0, 2)) await next(p, id);
        const block = (route) => route.abort();
        await p.context().route('**/demo/api/**', block);            // the server stops answering
        await p.keyboard.press('r');
        await p.keyboard.press('Enter');
        await settle(p);
        let s = await drive.state(p), t = await toastsOf(p);
        const badgeDown = await textOf(p, 'mode-badge');
        report(t.includes(MSG_SERVER_DOWN) && badgeDown === 'SERVER NOT ANSWERING' && !!s.mainId && s.order.length === 1,
          'server not answering: R, then Enter says so (it does not fail silently) and the badge reads SERVER NOT ANSWERING', `badge "${badgeDown}"; ${t.join(' | ')}`);
        await p.context().unroute('**/demo/api/**', block);          // start_demo.bat is running again
        await p.keyboard.press('r');
        await p.keyboard.press('Enter');
        await settle(p);
        s = await drive.state(p);
        const badgeUp = await textOf(p, 'mode-badge');
        report(/^LIVE/.test(badgeUp) && s.order.length === 0 && s.story.index === 0, 'after the next successful call the badge is LIVE again and the story restarted', `badge "${badgeUp}"`);
        const errors = probs.filter((x) => /page error/.test(x));
        report(errors.length === 0, 'server not answering: no unhandled error in the page', errors.slice(0, 3).join(' | '));
      } catch (err) { report(false, 'server-down recovery', firstLine(err)); }
      await p.context().close();
    }

    // -------------------------------------------- refused applications, fresh
    if (wantExtras) {
      console.log('\n--- an application for which no artifact can be issued (fresh story) ---');
      const probs = [], p = await newPage(browser, probs);
      try {
        await drive.open(p, url.toString());
        await drive.applyAsSomeoneElse(p, drive.REFUSED_APPLICANT);
        let s = await drive.state(p);
        const title = await textOf(p, 'phone-status'), phone = await p.textContent('#phone-screen');
        const health = await (await p.request.get(origin + '/demo/api/health')).json();
        const decisionCalls = Number(await textOf(p, 'count-decision'));
        const items = await p.$$eval(tid('queue-item'), (els) => els.map((e) => e.textContent.replace(/\s+/g, ' ').trim()));
        await p.click('[data-act="bank-tab"][data-tab="queue"]');
        await drive.idle(p);
        const queue = await p.textContent('#bank-body');
        const itemsNow = await p.$$eval(tid('queue-item'), (els) => els.map((e) => e.textContent.replace(/\s+/g, ' ').trim()));
        report(title === 'No automatic decision' && (await drive.phoneStatus(p)) === 'refused' &&
          /could not verify any change that would reverse a rejection/.test(phone) && /A loan officer will review your application within 48 hours\./.test(phone) &&
          /No signed decision record was issued\./.test(phone) && !/[\[\]\xa7]/.test(phone) &&
          (await textOf(p, 'queue-open-count')) === '1' && itemsNow.length === 1 && /New application: no artifact could be issued/.test(itemsNow[0]) &&
          /no verified way to reverse the rejection exists, so no automatic rejection is allowed/.test(itemsNow[0]) && /Needs a human/.test(queue) &&
          decisionCalls > 0 && health.issued_artifacts === 0 && Object.keys(s.decisions).length === 0 && !!(await p.$(tid('no-artifact'))),
          '"Someone else", income 40,000 / EMIs 5,000 / requested 5,000 / CIBIL 560 / tenure 10: No automatic decision, one item under Needs a human',
          `phone "${title}"; at decision ${decisionCalls}; artifacts stored on the server ${health.issued_artifacts}; queue items before opening the tab ${items.length}`);
        await p.reload();                                            // an accidental refresh keeps the refused application
        await p.evaluate(() => window.RC.ready);
        s = await drive.state(p);
        report((await drive.phoneStatus(p)) === 'refused' && (await textOf(p, 'queue-open-count')) === '1' && Number(await textOf(p, 'count-decision')) === decisionCalls &&
          Object.keys(s.refusals).length === 1, 'after a page reload the refused application, its queue item and its model calls are still there');
        const mid = await p.textContent('#engine-body');
        report(/No artifact issued/.test(mid) && /REFUSED/.test(mid) && /Code: regcontest\/assembler\.py generate_artifact\(\), second gate/.test(mid) &&
          /No verified change that would reverse the rejection was found, so no automatic rejection is released; a loan officer must decide\./.test(mid),
          'middle pane: the stages that ran, the gate marked REFUSED, and "No artifact issued" with the reason and the code reference');

        await p.click('[data-act="bank-tab"][data-tab="audit"]');
        await drive.idle(p);
        const aud = await p.textContent('#bank-body');
        report(/No artifact has been issued yet/.test(aud), 'nothing about the refused application appears in the Auditor tab');

        await drive.phoneHome(p);
        const chip0 = ((await p.textContent(tid('app-row-refused'))) || '').replace(/\s+/g, ' ').trim();
        await p.click(tid('app-row-refused'));
        await drive.idle(p);
        report(/With an officer$/.test(chip0) && (await drive.phoneStatus(p)) === 'refused' && !!(await p.$(tid('no-artifact'))),
          'the phone\'s list "Applications in this session" shows it with the chip "With an officer", and opens it again', chip0);

        await p.click('[data-act="bank-tab"][data-tab="queue"]');
        await p.click(tid('queue-item'));
        await drive.idle(p);
        const file = await p.textContent('#bank-body');
        const picks = await p.$$eval('[data-act="officer-pick"]', (els) => els.map((e) => e.textContent.trim()).join(','));
        report(!!(await p.$(tid('case-refusal'))) && /No artifact issued/.test(file) && /Rs\. 40,000/.test(file) && /REJECTED, score/.test(file) &&
          picks === 'Approve,Decline,Ask for more evidence' && !!(await p.$('[data-input="officer-note"]')) && !(await p.$(tid('officer-reassess'))),
          'its case file shows the figures, the model\'s own outcome and score, the reason, the three officer buttons and the note field');
        await p.click('[data-act="officer-pick"][data-action="more_evidence"]');
        await p.fill('[data-input="officer-note"]', 'Asked for income documents.');
        await p.click(tid('officer-record'));
        await drive.idle(p);
        await drive.phoneHome(p);
        const chip = await p.textContent(tid('app-row-refused'));
        await p.click(tid('app-row-refused'));
        await drive.idle(p);
        report((await textOf(p, 'queue-open-count')) === '0' && /More evidence requested/.test(chip) && (await drive.phoneStatus(p)) === 'officer_more_evidence' &&
          /Asked for income documents\./.test(await p.textContent('#phone-screen')), 'the officer\'s recorded decision reaches the phone; the queue is empty again');

        // Priya's own figures with CIBIL 600: refused as well, and it is not "Priya's decision" of the story
        await drive.phoneHome(p);
        const rowChip = await p.$$eval(tid('app-row-refused'), (els) => els.length);
        await p.click('[data-act="pick-persona"][data-id="priya"]');
        await drive.idle(p);
        await p.fill('[data-input="form-field"][data-feature="cibil_score"]', '600');
        await p.click(tid('phone-submit'));
        await drive.idle(p);
        s = await drive.state(p);
        report((await textOf(p, 'phone-status')) === 'No automatic decision' && s.mainId === null && Object.keys(s.refusals).length === 2 && rowChip === 1 &&
          (await textOf(p, 'queue-open-count')) === '1', 'Priya\'s figures with CIBIL 600: No automatic decision as well');

        // an officer re-assessment that ends refused
        await drive.phoneHome(p);
        await p.click('[data-act="pick-persona"][data-id="priya"]');
        await drive.idle(p);
        await p.click(tid('phone-submit'));
        await drive.idle(p);
        await drive.contestByHand(p, { cibil_score: 600, existing_emi_monthly: 13000 });
        s = await drive.state(p);
        const esc = s.contests[s.contests.length - 1];
        await p.click('[data-act="bank-tab"][data-tab="queue"]');
        await p.click(`${tid('queue-item')}[data-key="c:${esc.cid}"]`);
        await drive.idle(p);
        await p.click(tid('officer-reassess'));
        await drive.idle(p);
        s = await drive.state(p);
        const box = (await p.$(tid('officer-no-artifact'))) ? (await p.textContent(tid('officer-no-artifact'))).replace(/\s+/g, ' ') : '';
        const off = s.officer['c:' + esc.cid] || {};
        report(esc.res.result === 'escalated' && /No artifact issued/.test(box) && /No verified change that would reverse the rejection was found/.test(box) &&
          !!off.reassessRefusalId && !off.reassessError && s.bank.recordAction === 'more_evidence' && !!(await p.$('.pick-more_evidence.is-on')) &&
          Number(await textOf(p, 'count-officer')) > 0 && !(await p.$('#bank-body .inline-err')),
          'an officer re-assessment that ends refused shows "No artifact issued" in the case file and preselects "Ask for more evidence"');
        report(probs.length === 0, 'refused applications: no console error, no HTTP error', probs.slice(0, 3).join(' | '));
      } catch (err) { report(false, 'refused-application checks', firstLine(err)); }
      await p.request.post(origin + '/demo/api/reset').catch(() => {});
      await p.context().close();
    }
  }

  await browser.close();
  console.log(failures === 0 ? '\nRESULT: PASS' : `\nRESULT: FAIL (${failures} failing check${failures === 1 ? '' : 's'})`);
  process.exit(failures === 0 ? 0 : 1);
})().catch((err) => {
  console.error('FAIL  the test could not run: ' + (err && err.message ? err.message : err));
  process.exit(1);
});
