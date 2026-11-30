#!/usr/bin/env node
/* Record one real run of the story demo for the offline replay.
 *
 *   node tools/record_session.js [baseUrl] [outFile]
 *        baseUrl  default http://127.0.0.1:8000/   (the live demo server must be running)
 *        outFile  default ../recordings/session.json
 *
 * Opens /?record=1&fast=1 (the page resets the server when it starts fresh), runs the
 * guided story with RC.story.next() twelve times, then drives the extra explorations
 * through the UI with real clicks (the three other applicants, one applicant for whom
 * no artifact can be issued, the zero-knowledge proof, the credit-card-limit use case),
 * and writes RC.api.exportRecording() to disk.
 * The file holds the server's responses exactly as returned; nothing is edited.
 *
 * Regeneration tooling only: needs Node and Playwright; the demo itself does not.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const drive = require('./story_driver.js');

const base = process.argv[2] || 'http://127.0.0.1:8000/';
const outFile = path.resolve(process.argv[3] || path.join(__dirname, '..', 'recordings', 'session.json'));

(async () => {
  const url = new URL(base);
  url.searchParams.set('record', '1');
  url.searchParams.set('fast', '1');

  const browser = await chromium.launch();
  const context = await browser.newContext({ viewport: { width: 1366, height: 768 } });
  const page = await context.newPage();
  const problems = [];
  page.on('console', (m) => { if (m.type() === 'error') problems.push('console error: ' + m.text()); });
  page.on('pageerror', (e) => problems.push('page error: ' + e.message));
  page.on('response', (r) => { if (r.status() >= 400) problems.push('HTTP ' + r.status() + ': ' + r.url()); });

  let failed = 0;
  const say = (ok, label, detail) => { if (!ok) failed += 1; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${label}${detail ? '  -- ' + detail : ''}`); };

  if (!(await drive.open(page, url.toString()))) throw new Error('the page did not start; is the demo server running at ' + base + ' ?');
  const mode = await page.evaluate(() => window.RC.api.mode + (window.RC.api.recording ? '+record' : ''));
  if (mode !== 'live+record') throw new Error('the page is not recording a live run (mode: ' + mode + ')');

  // A fresh page resets the server itself; make sure that exchange is in the recording.
  const hasReset = await page.evaluate(() => window.RC.api.exportRecording().exchanges.some((e) => e.method === 'POST' && e.path === '/demo/api/reset'));
  if (!hasReset) await page.evaluate(() => window.RC.story.restart());

  const steps = await page.evaluate(() => window.RC.story.steps.map((s) => s.id));
  for (const id of steps) {
    const ok = await page.evaluate(() => window.RC.story.next());
    say(ok === true, 'story step ' + id);
  }
  const s = await drive.state(page);
  const main = s.decisions[s.mainId];
  say(main && main.res.decision === 'rejected' && main.res.pipeline.model_calls.total === 30, 'main decision as in the storyline',
    main ? `${main.res.decision}, score ${main.res.score}, model calls ${main.res.pipeline.model_calls.total}` : 'missing');

  for (const r of await drive.runExtras(page)) say(r.ok, r.name, r.detail);
  say(problems.length === 0, 'no console or HTTP errors while recording', problems.slice(0, 4).join(' | '));

  const rec = await page.evaluate(() => window.RC.api.exportRecording());
  await browser.close();

  rec.meta.recorded_by = 'tools/record_session.js';
  rec.meta.story_steps = steps;
  rec.meta.also_recorded = ['apply as Arjun Mehta', 'apply as Farah Qureshi', 'apply as Vikram Rao',
    'apply as "Someone else", name left empty, income 40,000 / EMIs 5,000 / requested EMI 5,000 / CIBIL 560 / 10 months: no artifact is issued',
    'zero-knowledge proof (auditor tab)', 'second use case: credit-card limit'];
  rec.meta.exchange_count = rec.exchanges.length;
  rec.meta.complete = failed === 0;

  if (failed) {
    console.error(`\nNOT WRITTEN: ${failed} check(s) failed; ${outFile} was left untouched.`);
    process.exit(1);
  }
  fs.mkdirSync(path.dirname(outFile), { recursive: true });
  fs.writeFileSync(outFile, JSON.stringify(rec, null, 2).replace(/\r\n/g, '\n') + '\n', { encoding: 'utf8' });
  const counts = {};
  for (const e of rec.exchanges) { const k = e.method + ' ' + e.path.replace(/dec_[0-9a-f]+/g, '<id>'); counts[k] = (counts[k] || 0) + 1; }
  console.log(`\nWrote ${outFile}`);
  console.log(`  ${rec.exchanges.length} exchanges, ${(fs.statSync(outFile).size / 1024).toFixed(0)} KiB, recorded ${rec.meta.recorded_at}, commit ${rec.meta.commit}, model ${rec.meta.model_kind}, signatures ${rec.meta.signature_scheme}`);
  for (const k of Object.keys(counts)) console.log(`  ${String(counts[k]).padStart(2, ' ')} x ${k}`);
})().catch((err) => {
  console.error('FAIL  recording did not complete: ' + (err && err.message ? err.message : err));
  process.exit(1);
});
