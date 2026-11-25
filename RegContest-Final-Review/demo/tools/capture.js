#!/usr/bin/env node
/* Capture the backup screencast and one screenshot per story step.
 *
 *   node tools/capture.js [baseUrl] [--no-video] [--hold=6500]
 *        baseUrl     default http://127.0.0.1:8000/  (the live demo server must be running)
 *        --no-video  screenshots only
 *        --hold=ms   minimum time spent on a step, so a viewer can read the cue (default 6500)
 *
 * Runs the guided story at 1600x900 (device scale 1), normal animation speed, with the
 * presenter cue visible, pressing the real Next button. After each step's animation has
 * finished it saves backup/screenshots/step-NN-<id>.png, then holds. The recorded video is
 * converted to backup/RegContest_Final_Demo_Screencast.mp4 with ffmpeg; the intermediate
 * .webm is written to the system temp folder and deleted.
 *
 * Regeneration tooling only: needs Node, Playwright, ffmpeg and (optionally) ImageMagick.
 */
'use strict';
const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawnSync } = require('child_process');
const { chromium } = require('playwright');
const drive = require('./story_driver.js');

const args = process.argv.slice(2);
const base = args.find((a) => !a.startsWith('--')) || 'http://127.0.0.1:8000/';
const wantVideo = !args.includes('--no-video');
const holdArg = args.find((a) => a.startsWith('--hold='));
const HOLD_MS = holdArg ? Number(holdArg.split('=')[1]) : 6500;   // minimum time per step
const READ_MS = 2600;                                              // minimum time on the finished state
const SIZE = { width: 1600, height: 900 };
const MAX_PNG = 350 * 1024, MAX_MP4 = 8 * 1024 * 1024;

const backup = path.resolve(__dirname, '..', 'backup');
const shots = path.join(backup, 'screenshots');
const mp4 = path.join(backup, 'RegContest_Final_Demo_Screencast.mp4');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const has = (cmd) => { const r = spawnSync(cmd, ['-version'], { stdio: 'ignore' }); return !r.error && r.status === 0; };
const kib = (f) => (fs.statSync(f).size / 1024).toFixed(0) + ' KiB';

/** Strip metadata and recompress; only if still too large, reduce to a 256-colour palette. */
function optimise(file) {
  if (!has('convert')) return;
  const tmp = file + '.tmp.png';
  let r = spawnSync('convert', [file, '-strip', '-define', 'png:compression-level=9', tmp]);
  if (r.status === 0 && fs.statSync(tmp).size < fs.statSync(file).size) fs.renameSync(tmp, file); else fs.rmSync(tmp, { force: true });
  if (fs.statSync(file).size > MAX_PNG) {
    r = spawnSync('convert', [file, '-strip', '+dither', '-colors', '256', '-define', 'png:compression-level=9', 'PNG8:' + tmp]);
    if (r.status === 0 && fs.statSync(tmp).size < fs.statSync(file).size) fs.renameSync(tmp, file); else fs.rmSync(tmp, { force: true });
  }
}

(async () => {
  fs.mkdirSync(shots, { recursive: true });
  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'rc-capture-'));
  const browser = await chromium.launch();
  const context = await browser.newContext(Object.assign({ viewport: SIZE, deviceScaleFactor: 1 },
    wantVideo ? { recordVideo: { dir: tmpDir, size: SIZE } } : {}));
  const page = await context.newPage();
  const problems = [];
  page.on('console', (m) => { if (m.type() === 'error') problems.push('console error: ' + m.text()); });
  page.on('pageerror', (e) => problems.push('page error: ' + e.message));
  page.on('response', (r) => { if (r.status() >= 400) problems.push('HTTP ' + r.status() + ': ' + r.url()); });

  const started = Date.now();
  if (!(await drive.open(page, base))) throw new Error('the page did not start; is the demo server running at ' + base + ' ?');
  const mode = await page.evaluate(() => window.RC.api.mode);
  if (mode !== 'live') console.log('NOTE: the page is in ' + mode + ' mode; the screencast is meant to be captured from the live server.');
  await page.evaluate(() => window.RC.state.update((x) => { x.ui.cue = true; x.ui.railCollapsed = false; }));
  await sleep(2500);                                                 // the opening screen

  const steps = await page.evaluate(() => window.RC.story.steps.map((s) => s.id));
  const written = [];
  for (let i = 0; i < steps.length; i++) {
    const id = steps[i], t0 = Date.now();
    await page.click(drive.tid('story-next'));
    await drive.waitStep(page, id, 90000);
    await sleep(700);                                                // let the last transition settle
    const file = path.join(shots, `step-${String(i + 1).padStart(2, '0')}-${id}.png`);
    await page.screenshot({ path: file });
    written.push(file);
    const spent = Date.now() - t0;
    await sleep(Math.max(READ_MS, HOLD_MS - spent));
    console.log(`step ${String(i + 1).padStart(2, ' ')} ${id.padEnd(9, ' ')} action ${(spent / 1000).toFixed(1)} s, on screen ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  }
  await sleep(2500);                                                 // rest on the scoreboard
  const total = (Date.now() - started) / 1000;
  const video = wantVideo ? page.video() : null;
  await context.close();                                             // the video is complete only now
  const webm = video ? await video.path() : null;
  await browser.close();

  for (const f of written) optimise(f);
  console.log(`\n${written.length} screenshots in ${shots}`);
  for (const f of written) console.log(`  ${path.basename(f).padEnd(26, ' ')} ${kib(f)}${fs.statSync(f).size > MAX_PNG ? '   (over the 350 KiB target)' : ''}`);

  if (webm) {
    if (!has('ffmpeg')) throw new Error('ffmpeg is not installed; the video stays at ' + webm);
    // Preferred: crf 26 at the recorded frame rate. If that is over about 8 MiB, 15 frames a
    // second (plenty for a screen recording), and only then a higher crf.
    const encode = (crf, fps) => spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', webm, '-an'].concat(fps ? ['-r', String(fps)] : [],
      ['-c:v', 'libx264', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-crf', String(crf), '-movflags', '+faststart', mp4]), { stdio: 'inherit' });
    let used = '', r = null;
    for (const [crf, fps] of [[26, 0], [26, 15], [30, 15]]) {
      r = encode(crf, fps);
      used = 'libx264 crf ' + crf + (fps ? ', ' + fps + ' fps' : '');
      if (r.status !== 0 || fs.statSync(mp4).size <= MAX_MP4) break;
    }
    if (r.status !== 0) throw new Error('ffmpeg failed; the video stays at ' + webm);
    console.log(`\nScreencast ${mp4}\n  ${(fs.statSync(mp4).size / 1048576).toFixed(2)} MiB, about ${total.toFixed(0)} s, ${SIZE.width}x${SIZE.height}, ${used}`);
  }
  fs.rmSync(tmpDir, { recursive: true, force: true });

  if (problems.length) {
    console.error('\nFAIL  problems while capturing:\n  ' + problems.slice(0, 8).join('\n  '));
    process.exit(1);
  }
  console.log('\nCapture complete, no console or HTTP errors.');
})().catch((err) => {
  console.error('FAIL  capture did not complete: ' + (err && err.message ? err.message : err));
  process.exit(1);
});
