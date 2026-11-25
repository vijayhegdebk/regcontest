#!/usr/bin/env node
/* End-to-end check of the guided story demo (no test framework).
 *
 *   node tests/e2e_story.js [target] [--extras]
 *
 *   target   the live server (default http://127.0.0.1:8000/), or the offline replay file
 *            (a path or a file:// URL, e.g. offline/RegContest_Final_Demo_Offline.html).
 *   --extras after the story also drive the explorations that the recording contains
 *            (three other applicants, zero-knowledge proof, second use case).
 *            Always on for the offline file.
 *
 * Live: start the demo server first (run_demo.py --no-browser --port 8000).
 * The script opens the page with ?fast=1, presses the real Next button twelve times and
 * asserts the outcome of every step through the page's data-testid hooks. It fails on any
 * console error, page error, failed request, HTTP error status or request to another origin.
 *
 * Offline file: the SAME assertions run with the network switched off, and any request at
 * all (other than loading the file itself) is a failure. In addition: the REPLAY badge is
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
let failures = 0;

function report(ok, label, detail) {
  if (!ok) failures += 1;
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${label}${detail ? '  -- ' + detail : ''}`);
}

/** Is this request one the page is allowed to make? */
function isOwn(u) {
  if (u.startsWith('data:') || u.startsWith('about:') || u.startsWith('blob:')) return true;
  if (offline) return u.split('?')[0].split('#')[0] === url.href.split('?')[0].split('#')[0];   // the file itself, nothing else
  return u.startsWith(origin + '/');
}

/** A page with every problem collected in `problems`. */
async function newPage(browser, problems) {
  const context = await browser.newContext({ viewport: { width: 1366, height: 768 } });
  if (offline) {
    await context.setOffline(true);
    await context.route(/^https?:/i, (route) => route.abort());
  }
  const page = await context.newPage();
  page.on('console', (m) => { if (m.type() === 'error') problems.push('console error: ' + m.text()); });
  page.on('pageerror', (e) => problems.push('page error: ' + e.message));
  page.on('requestfailed', (r) => problems.push('request failed: ' + r.method() + ' ' + r.url()));
  page.on('request', (r) => { if (!isOwn(r.url())) problems.push((offline ? 'request made by the offline file: ' : 'request to another origin: ') + r.url()); });
  page.on('response', (r) => { if (r.status() >= 400) problems.push('HTTP ' + r.status() + ': ' + r.url()); });
  return page;
}

(async () => {
  if (offline && !fs.existsSync(decodeURIComponent(url.pathname.replace(/^\/([A-Za-z]:)/, '$1')))) {
    console.error('FAIL  the offline file does not exist: ' + selfUrl + '  (build it with: python tools/build_offline.py)');
    process.exit(1);
  }
  console.log(`Target: ${offline ? 'OFFLINE REPLAY FILE, network off' : 'LIVE SERVER'}  ${url.href}`);

  const browser = await chromium.launch();
  const problems = [];
  const page = await newPage(browser, problems);

  const text = async (name) => {
    const el = await page.$(tid(name));
    return el ? (await el.textContent()).trim() : null;
  };
  const attr = async (name, a) => {
    const el = await page.$(tid(name));
    return el ? el.getAttribute(a) : null;
  };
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
  const steps = await page.evaluate(() => window.RC.story.steps.map((s) => ({ id: s.id, title: s.title, say: s.say, watch: s.watch, actor: s.actor })));
  report(steps.length === 12 && steps.every((s) => s.id && s.title && s.say && s.watch && s.actor), 'RC.story.steps has twelve complete steps');

  /** Press the real Next button and wait until that step has finished. */
  async function next(id) {
    await page.click(tid('story-next'));
    await drive.waitStep(page, id, 30000);
  }

  const checks = {
    meet: async () => {
      const income = await page.inputValue('[data-input="form-field"][data-feature="monthly_income"]');
      const say = await text('cue-say');
      return [income === '62,000' && !!(await page.$(tid('phone-submit'))) && !!say && (await focused('customer')), `income field "${income}"`];
    },
    apply: async () => {
      const s = await state(), d = s.decisions[s.mainId];
      const ok = (await attr('phone-status', 'data-status')) === 'rejected' && (await text('count-decision')) === '30' && (await text('count-contest')) === '0' &&
        d.res.validation.valid === true && d.res.pipeline.stages.length === 14;
      return [ok, `decision ${d.res.decision}, score ${d.res.score}, model calls at decision ${await text('count-decision')}`];
    },
    notice: async () => {
      const n = await page.$$eval('[data-act="contest-cf"]', (els) => els.length);
      return [n === 3 && (await focused('customer')), `${n} verified changes offered`];
    },
    bankview: async () => {
      const open = await text('queue-open-count');
      return [open === '0' && !!(await page.$('.case')) && (await focused('bank')), `open queue ${open}, case file shown`];
    },
    contest: async () => {
      const chip = await page.textContent('.evidence-chip');
      return [!!(await page.$(tid('contest-submit'))) && /bike_loan_closure_letter\.pdf/.test(chip) && /declared, not verified/.test(chip), 'contest form with declared evidence'];
    },
    redecide: async () => {
      const v = await text('engine-verdict'), mc = await text('engine-model-calls');
      const ok = v === 'APPROVED' && mc === '0' && (await text('count-contest')) === '0' && (await attr('phone-status', 'data-status')) === 'approved';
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
      const ok = !!re && re.res.decision === 'approved' && re.res.supersedes === s.mainId && re.res.pipeline.model_calls.total >= 1 &&
        (await text('count-officer')) === String(re.res.pipeline.model_calls.total) && (await text('count-contest')) === '0' &&
        (await text('queue-open-count')) === '0' && (await attr('phone-status', 'data-status')) === 'officer_approve';
      return [ok, re ? `re-assessment ${re.res.decision} (score ${re.res.score}), ${re.id} supersedes ${re.res.supersedes}` : 'no re-assessment'];
    },
    drift: async () => {
      const s = await state();
      const c = s.contests.find((x) => x.origin === 'replay');
      const kinds = c && c.res.drift ? c.res.drift.findings.map((f) => f.kind).sort().join(',') : '';
      const chip = await text('policy-chip');
      const ok = !!c && c.res.result === 'escalated' && c.res.model_calls === 0 && kinds === 'clause_threshold_drift,policy_bundle_drift' &&
        s.policy.is_shipped_policy === false && /0\.40/.test(chip) && /changed/.test(chip) && (await text('count-contest')) === '0';
      return [ok, `replay ${c ? c.res.result : 'missing'} [${kinds}], policy chip "${chip}"`];
    },
    audit: async () => {
      const valid = await attr('audit-result', 'data-valid');
      const rows = await page.$$eval('.rbi tbody tr td.is-ok', (els) => els.length);
      const s = await state(), chip = await text('policy-chip');
      const restored = s.policy.is_shipped_policy === true && /0\.50/.test(chip) && !/changed/.test(chip);
      return [valid === 'true' && rows === 5 && restored, `artifact valid ${valid}, RBI section 6 rows satisfied ${rows}/5, policy chip back to "${chip}"`];
    },
    tamper: async () => {
      const s = await state(), t = s.audit.tamperRes && s.audit.tamperRes.res;
      const dv = await attr('audit-disclosure-result', 'data-valid'), fv = await attr('audit-disclosure-result', 'data-forged-valid');
      const ok = !!t && t.valid === false && t.signature_valid === false && t.merkle_root_valid === false && dv === 'true' && fv === 'false';
      return [ok, `altered copy valid ${t && t.valid}, disclosure valid ${dv}, forged valid ${fv}`];
    },
    close: async () => {
      const board = await page.$(tid('scoreboard'));
      const txt = board ? await board.textContent() : '';
      const ok = !!board && /453 \/ 453/.test(txt) && /72\.94%/.test(txt) && /17\.89%/.test(txt) && /User study/.test(txt) &&
        (await text('count-decision')) === '30' && (await text('count-contest')) === '0';
      return [ok, 'scoreboard with live counters, committed evaluation numbers and the not-done list'];
    }
  };

  for (let i = 0; i < steps.length; i++) {
    const s = steps[i];
    const label = `step ${String(i + 1).padStart(2, ' ')} ${s.id.padEnd(9, ' ')} ${s.title}`;
    try {
      await next(s.id);
      const [ok, detail] = await checks[s.id]();
      report(!!ok, label, detail);
    } catch (err) {
      report(false, label, String(err && err.message ? err.message.split('\n')[0] : err));
    }
  }

  const toasts = await page.$$eval(tid('toast'), (els) => els.map((e) => e.textContent.trim()));
  report(toasts.length === 0, 'no warning toast during the story', toasts.join(' | '));

  if (offline || wantExtras) {
    for (const r of await drive.runExtras(page)) report(r.ok, 'after the story: ' + r.name, r.detail);
    report((await text('count-contest')) === '0', 'contest model-call counter is still 0 after the explorations');
  }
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
      const toast = (await p2.$$eval(tid('toast'), (els) => els.map((e) => e.textContent.trim()))).join(' | ');
      const s2 = await drive.state(p2);
      const alive = !!(await p2.$(tid('contest-submit'))) && (await p2.evaluate(() => document.getElementById('fatal').hidden === true)) && s2.contests.length === 0;
      ok = alive && /Start the live demo to explore freely/.test(toast);
      detail = `toast "${toast}"; the contest form is still usable, no contest was invented`;
    } catch (err) { detail = String(err && err.message ? err.message.split('\n')[0] : err); }
    report(ok, 'an action that is not in the recording gives the calm toast', detail);
    report(problems2.length === 0, 'the unrecorded action causes no console error and no request', problems2.slice(0, 5).join(' | '));
  }

  await browser.close();
  console.log(failures === 0 ? '\nRESULT: PASS' : `\nRESULT: FAIL (${failures} failing check${failures === 1 ? '' : 's'})`);
  process.exit(failures === 0 ? 0 : 1);
})().catch((err) => {
  console.error('FAIL  the test could not run: ' + (err && err.message ? err.message : err));
  process.exit(1);
});
