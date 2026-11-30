#!/usr/bin/env node
/* End-to-end check of the OFFLINE replay file (no server, network off).
 *
 *   node tests/e2e_offline.js [offlineFile]
 *        default ../offline/RegContest_Final_Demo_Offline.html
 *
 * Part A  runs tests/e2e_story.js against the file: the same twelve story assertions as
 *         the live test, the REPLAY badge, the recorded explorations, and the calm toast
 *         for an action that is not in the recording.
 * Part B  uses the file the way a presenter would: the Right-arrow key (not RC.story.next()),
 *         at the normal animation speed for the first steps, a reload in the middle, the
 *         rest of the story, then Restart and the story again. Nothing may crash and the
 *         file may not make a single request. A replay must not claim to be live: at
 *         steps 6 and 12 and in the About box the visible text may not say "measured
 *         live", "on this machine", "Live, this session" or "in front of you".
 *
 * Exit code 1 on failure. Needs Node and Playwright; the offline file itself needs nothing.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');
const { pathToFileURL } = require('url');
const { chromium } = require('playwright');
const drive = require('../tools/story_driver.js');

const file = path.resolve(process.argv[2] || path.join(__dirname, '..', 'offline', 'RegContest_Final_Demo_Offline.html'));
if (!fs.existsSync(file)) {
  console.error('FAIL  the offline file does not exist: ' + file + '  (build it with: python tools/build_offline.py)');
  process.exit(1);
}
const fileUrl = pathToFileURL(file).href;
let failures = 0;
const report = (ok, label, detail) => { if (!ok) failures += 1; console.log(`${ok ? 'PASS' : 'FAIL'}  ${label}${detail ? '  -- ' + detail : ''}`); };

console.log('--- Part A: story assertions against the offline file ---');
const a = spawnSync(process.execPath, [path.join(__dirname, 'e2e_story.js'), file], { stdio: 'inherit' });
report(a.status === 0, 'Part A (tests/e2e_story.js against the offline file)');

(async () => {
  console.log('\n--- Part B: keyboard walk, reload in the middle, restart ---');
  const browser = await chromium.launch();
  const context = await browser.newContext({ viewport: { width: 1366, height: 768 } });
  await context.setOffline(true);
  await context.route(/^https?:/i, (route) => route.abort());
  const page = await context.newPage();
  const problems = [];
  page.on('console', (m) => {
    if (m.type() === 'error') problems.push('console error: ' + m.text());
    else if (m.type() === 'warning' && /^\[RC\]/.test(m.text())) problems.push('page problem: ' + m.text().split('\n')[0]);   // "Unexpected problem in the page"
  });
  page.on('pageerror', (e) => problems.push('page error: ' + e.message));
  page.on('request', (r) => { const u = r.url(); if (u.split('?')[0] !== fileUrl && !/^(data|about|blob):/.test(u)) problems.push('request: ' + u); });

  const ids = ['meet', 'apply', 'notice', 'bankview', 'contest', 'redecide', 'escalate', 'officer', 'drift', 'audit', 'tamper', 'close'];
  const key = async (id) => { await page.keyboard.press('ArrowRight'); await drive.waitStep(page, id, 60000); };
  const text = async (name) => { const el = await page.$(drive.tid(name)); return el ? (await el.textContent()).trim() : null; };
  // Statements that are true only of a live run. Checked against the VISIBLE text.
  const LIVE_ONLY = ['measured live', 'on this machine', 'Live, this session', 'in front of you'];
  const visible = () => page.evaluate(() => document.body.innerText);
  const liveClaims = (t) => LIVE_ONLY.filter((w) => t.toLowerCase().includes(w.toLowerCase()));

  // Normal animation speed for the first six steps: this is what the presenter will see.
  report(await drive.open(page, fileUrl), 'offline file opens at normal speed (no ?fast=1)');
  for (const id of ids.slice(0, 6)) await key(id);
  let s = await drive.state(page);
  report((await text('engine-verdict')) === 'APPROVED' && (await text('engine-model-calls')) === '0' && s.contests.length === 1,
    'Right arrow six times: rejected, contested, APPROVED with model calls 0', `verdict ${await text('engine-verdict')}`);
  let seen = await visible();
  report(liveClaims(seen).length === 0 && /as recorded/.test(seen) && /Timings were measured when this run was recorded\./.test(seen),
    'step 6 in replay: the re-decision time is "as recorded"; nothing on screen claims to be live', liveClaims(seen).join(', '));

  await page.reload();
  const again = await page.evaluate(() => (window.RC && window.RC.ready) || false);
  s = await drive.state(page);
  report(again === true && s.contests.length === 1 && s.story.ran.redecide === true && /^REPLAY/.test((await text('mode-badge')) || ''),
    'reload in the middle: the story is restored where it was', `step index ${s.story.index}, ${s.contests.length} contest`);

  await page.goto(fileUrl + '?fast=1');                       // same tab, same session; the remaining steps without waiting
  await page.evaluate(() => window.RC.ready);
  for (const id of ids.slice(6)) await key(id);
  s = await drive.state(page);
  report(!!(await page.$(drive.tid('scoreboard'))) && s.contests.length === 3 && (await text('count-contest')) === '0',
    'Right arrow to the end after the reload: scoreboard, three contests, contest counter 0');
  seen = await visible();
  report(liveClaims(seen).length === 0 && /Recorded run/.test(seen) && /Counted and timed by the real system when this run was recorded\./.test(seen) &&
    /measured when recorded, single process/.test(seen) && /Everything on the left came from the recorded run of the real system\./.test(seen) &&
    /Scoreboard: the recorded run;/.test(seen),
    'step 12 in replay: "Recorded run", the replay cue line; nothing on screen claims to be live', liveClaims(seen).join(', '));
  await page.click('[data-act="menu-toggle"]');
  await page.click('[data-act="menu-about"]');
  const about = await page.evaluate(() => { const m = document.querySelector('.modal'); return m ? m.innerText : ''; });
  report(liveClaims(about).length === 0 && /Timings were measured when this run was recorded, in a single process\./.test(about) && /replay of a recorded run/.test(about),
    'About box in replay: timings "were measured when this run was recorded"', liveClaims(about).join(', '));
  await page.keyboard.press('Escape');

  await page.keyboard.press('Escape');
  await page.keyboard.press('r');
  await page.click(drive.tid('restart-confirm'));
  await drive.idle(page);
  s = await drive.state(page);
  report(s.order.length === 0 && s.story.index === 0 && s.contests.length === 0, 'Restart story clears the state');
  for (const id of ids) await key(id);
  s = await drive.state(page);
  report(!!(await page.$(drive.tid('scoreboard'))) && s.contests.length === 3 && Object.keys(s.story.ran).length === 12,
    'after Restart the whole recorded story plays again (twelve steps, by keyboard)');

  const toasts = await page.$$eval('.toast-warn', (els) => els.map((e) => e.textContent.trim()));
  report(toasts.length === 0, 'no warning toast in the keyboard walk', toasts.join(' | '));

  // Clicking ahead in the rail must not use up a recorded answer: nothing is pressed,
  // the highlight goes back, and the whole story still plays afterwards.
  await page.keyboard.press('Escape');
  await page.keyboard.press('r');
  await page.click(drive.tid('restart-confirm'));
  await drive.idle(page);
  await page.click(drive.tid('story-step-drift'));
  await page.keyboard.press('ArrowRight');
  await drive.idle(page);
  s = await drive.state(page);
  const back = await page.$$eval('.toast-warn', (els) => els.map((e) => e.textContent.trim()));
  report(s.story.index === 0 && s.order.length === 0 && back.join('|') === 'That step needs the earlier steps first. The highlight is back on step 1: press Next.',
    'step 9 picked in the rail on a fresh replay: nothing is played, the highlight goes back to step 1', back.join(' | '));
  for (const id of ids) await key(id);
  s = await drive.state(page);
  report(Object.keys(s.story.ran).length === 12 && s.contests.length === 3, 'and the recorded story still plays to the end afterwards');
  report(problems.length === 0, 'no console error and no request of any kind', problems.slice(0, 5).join(' | '));

  await browser.close();
  console.log(failures === 0 ? '\nRESULT: PASS' : `\nRESULT: FAIL (${failures} failing check${failures === 1 ? '' : 's'})`);
  process.exit(failures === 0 ? 0 : 1);
})().catch((err) => {
  console.error('FAIL  the test could not run: ' + (err && err.message ? err.message : err));
  process.exit(1);
});
