#!/usr/bin/env node
/* Capture the backup screencast and one screenshot per story step.
 *
 *   node tools/capture.js [baseUrl] [--out=DIR] [--no-video] [--wpm=140] [--min-hold=2000]
 *        baseUrl        default http://127.0.0.1:8000/  (the live demo server must be running)
 *        --out=DIR      write into DIR instead of ../backup (DIR/screenshots/step-NN-<id>.png and
 *                       DIR/RegContest_Final_Demo_Screencast.mp4); use it to try the tool without
 *                       touching the committed backup
 *        --no-video     screenshots only
 *        --wpm=N        speaking rate the holds are sized for (default 140 words a minute)
 *        --min-hold=ms  shortest hold on a finished step (default 2000)
 *
 * Runs the guided story at 1600x900 (device scale 1), normal animation speed, with the
 * presenter cue visible, pressing the real Next button. After each step's animation has
 * finished it saves the screenshot, then HOLDS the finished state long enough for the
 * step's cue line to be said aloud: (words in the cue line / wpm) minutes, minus the time
 * the step itself took, and never less than --min-hold. The video can therefore be played
 * and narrated from the cue lines without pausing. The times at which each step starts in
 * the video are printed at the end.
 *
 * The recorded video is converted to RegContest_Final_Demo_Screencast.mp4 with ffmpeg
 * (H.264, yuv420p, no audio, under 12 MB); the intermediate .webm is written to the
 * system temp folder and deleted.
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
const opt = (name, fallback) => { const a = args.find((x) => x.startsWith('--' + name + '=')); return a ? a.slice(name.length + 3) : fallback; };
const base = args.find((a) => !a.startsWith('--')) || 'http://127.0.0.1:8000/';
const wantVideo = !args.includes('--no-video');
const WPM = Number(opt('wpm', 140));                               // the script's speaking rate
const MIN_HOLD_MS = Number(opt('min-hold', 2000));                 // shortest hold on a finished step
const SIZE = { width: 1600, height: 900 };
const MAX_PNG = 350 * 1024, MAX_MP4 = 12 * 1000 * 1000;     // the screencast stays under 12 MB

const backup = path.resolve(opt('out', path.join(__dirname, '..', 'backup')));
const shots = path.join(backup, 'screenshots');
const mp4 = path.join(backup, 'RegContest_Final_Demo_Screencast.mp4');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const has = (cmd) => { const r = spawnSync(cmd, ['-version'], { stdio: 'ignore' }); return !r.error && r.status === 0; };
const kib = (f) => (fs.statSync(f).size / 1024).toFixed(0) + ' KiB';
const clock = (ms) => { const s = Math.round(ms / 1000); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };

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
  if (!(WPM > 0) || !(MIN_HOLD_MS >= 0)) throw new Error('--wpm must be a positive number and --min-hold must not be negative');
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

  // The cue line of each step, as the rail shows it in this mode, and its length in words.
  const steps = await page.evaluate(() => window.RC.story.steps.map((s) => ({ id: s.id, say: window.RC.story.cue(s).say })));
  const written = [], timeline = [];
  let words = 0;
  for (let i = 0; i < steps.length; i++) {
    const id = steps[i].id, t0 = Date.now();
    const n = steps[i].say.trim().split(/\s+/).length, sayMs = (n / WPM) * 60000;
    words += n;
    await page.click(drive.tid('story-next'));
    await drive.waitStep(page, id, 90000);
    await sleep(700);                                                // let the last transition settle
    const file = path.join(shots, `step-${String(i + 1).padStart(2, '0')}-${id}.png`);
    await page.screenshot({ path: file });
    written.push(file);
    const spent = Date.now() - t0;
    const hold = Math.max(MIN_HOLD_MS, sayMs - spent);               // long enough to say the cue line
    await sleep(hold);
    timeline.push({ n: i + 1, id: id, at: t0 - started, words: n, say: sayMs, action: spent, hold: hold, total: Date.now() - t0 });
  }
  await sleep(2500);                                                 // rest on the scoreboard
  const total = (Date.now() - started) / 1000;
  const video = wantVideo ? page.video() : null;
  await context.close();                                             // the video is complete only now
  const webm = video ? await video.path() : null;
  await browser.close();

  console.log(`Holds sized for ${WPM} words a minute (${words} words in the twelve cue lines), at least ${(MIN_HOLD_MS / 1000).toFixed(1)} s each.`);
  console.log('step  starts at  cue words  time to say  the step took  held for  on screen');
  for (const t of timeline) {
    console.log(`${String(t.n).padStart(2, ' ')} ${t.id.padEnd(9, ' ')} ${clock(t.at).padStart(5, ' ')}   ${String(t.words).padStart(8, ' ')}   ${(t.say / 1000).toFixed(1).padStart(8, ' ')} s  ${(t.action / 1000).toFixed(1).padStart(10, ' ')} s  ${(t.hold / 1000).toFixed(1).padStart(6, ' ')} s  ${(t.total / 1000).toFixed(1).padStart(7, ' ')} s`);
  }

  for (const f of written) optimise(f);
  console.log(`\n${written.length} screenshots in ${shots}`);
  for (const f of written) console.log(`  ${path.basename(f).padEnd(26, ' ')} ${kib(f)}${fs.statSync(f).size > MAX_PNG ? '   (over the 350 KiB target)' : ''}`);

  if (webm) {
    if (!has('ffmpeg')) throw new Error('ffmpeg is not installed; the video stays at ' + webm);
    // Preferred: crf 26 at the recorded frame rate. If that is over 12 MB: 15 frames a second
    // (plenty for a screen recording), then a higher crf, then 10 frames a second.
    const encode = (crf, fps) => spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', webm, '-an'].concat(fps ? ['-r', String(fps)] : [],
      ['-c:v', 'libx264', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-crf', String(crf), '-movflags', '+faststart', mp4]), { stdio: 'inherit' });
    let used = '', r = null;
    for (const [crf, fps] of [[26, 0], [26, 15], [28, 15], [30, 15], [30, 10], [33, 10]]) {
      r = encode(crf, fps);
      used = 'libx264 crf ' + crf + (fps ? ', ' + fps + ' fps' : '');
      if (r.status !== 0 || fs.statSync(mp4).size <= MAX_MP4) break;
    }
    if (r.status !== 0) throw new Error('ffmpeg failed; the video stays at ' + webm);
    const size = fs.statSync(mp4).size;
    console.log(`\nScreencast ${mp4}\n  ${(size / 1048576).toFixed(2)} MiB, about ${total.toFixed(0)} s (${clock(total * 1000)}), ${SIZE.width}x${SIZE.height}, ${used}`);
    if (size > MAX_MP4) problems.push('the screencast is over 12 MB even at the lowest quality setting');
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
