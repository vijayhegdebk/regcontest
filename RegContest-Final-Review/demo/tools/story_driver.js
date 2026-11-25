/* Shared Playwright helpers for the demo tooling and the end-to-end tests.
 *
 * Everything here drives the page the way a presenter would: real clicks on the
 * real controls. Nothing calls the demo API directly, so whatever these helpers
 * do is also what ends up in a recording and can be replayed offline.
 *
 * Regeneration tooling only: the demo itself needs neither Node nor Playwright.
 */
'use strict';

const tid = (name) => `[data-testid="${name}"]`;

/** Wait until the page has no action or animation in flight. */
async function idle(page) {
  await page.evaluate(() => window.RC.idle().then(() => new Promise((r) => setTimeout(r, 40))));
}

/** Open the page and wait for RC.ready. Returns true when the app is interactive. */
async function open(page, url) {
  await page.goto(url);
  return (await page.evaluate(() => (window.RC && window.RC.ready) || false)) === true;
}

/** Wait until story step `id` has run to the end (action and animation). */
async function waitStep(page, id, timeout) {
  await page.waitForFunction((stepId) => {
    const RC = window.RC, s = RC.state.get();
    return !RC.story.busy && !RC.isBusy() && RC.story.steps[s.story.index].id === stepId && !!s.story.ran[stepId];
  }, id, { timeout: timeout || 60000 });
}

const state = (page) => page.evaluate(() => JSON.parse(JSON.stringify(window.RC.state.get())));

async function phoneStatus(page) {
  const el = await page.$(tid('phone-status'));
  return el ? el.getAttribute('data-status') : null;
}

/** Bring the phone back to the home screen with the app's own back buttons. */
async function phoneHome(page) {
  for (let i = 0; i < 3; i++) {
    if (await page.$('[data-act="pick-persona"]')) return;
    if (await page.$('[data-act="phone-home"]')) await page.click('[data-act="phone-home"]');
    else if (await page.$('[data-act="back-to-decision"]')) await page.click('[data-act="back-to-decision"] >> nth=0');
    await idle(page);
  }
}

/** The quick-pick applicants other than the main character, with the outcome COMMON.md states. */
const OTHER_APPLICANTS = [
  { id: 'arjun', name: 'Arjun Mehta', expect: 'approved' },
  { id: 'farah', name: 'Farah Qureshi', expect: 'manual_review' },
  { id: 'vikram', name: 'Vikram Rao', expect: 'rejected' }
];

/**
 * The explorations that follow the guided story, in a fixed order and through the UI:
 * the three other applicants, the zero-knowledge proof in the auditor tab, and the
 * credit-card-limit second use case. The story state is kept (no restart).
 * Returns [{name, ok, detail}].
 */
async function runExtras(page) {
  const out = [];
  await page.keyboard.press('Escape');                       // close the closing scoreboard
  await idle(page);
  const mainId = (await state(page)).mainId;

  for (const p of OTHER_APPLICANTS) {
    let ok = false, detail = '';
    try {
      await phoneHome(page);
      await page.click(`[data-act="pick-persona"][data-id="${p.id}"]`);
      await idle(page);
      await page.click(tid('phone-submit'));
      await idle(page);
      const got = await phoneStatus(page);
      const s = await state(page);
      const d = Object.values(s.decisions).filter((x) => x.applicant && x.applicant.persona_id === p.id).pop();
      ok = got === p.expect && !!d && d.res.decision === p.expect;
      detail = d ? `${d.res.decision}, score ${d.res.score}, model calls ${d.res.pipeline.model_calls.total}` : `phone shows ${got}`;
    } catch (err) { detail = String(err.message || err).split('\n')[0]; }
    out.push({ name: `applicant ${p.name} -> ${p.expect}`, ok, detail });
  }

  {
    let ok = false, detail = '';
    try {
      await page.click('[data-act="bank-tab"][data-tab="audit"]');
      await idle(page);
      if ((await page.inputValue('[data-input="audit-pick"]')) !== mainId) {
        await page.selectOption('[data-input="audit-pick"]', mainId);
        await idle(page);
      }
      if (!(await page.$(tid('audit-zk'))) && !(await page.$(tid('audit-zk-result')))) await page.click('[data-act="audit-open"][data-sec="zk"]');
      await page.click(tid('audit-zk'));
      await page.waitForSelector(tid('audit-zk-result'), { timeout: 60000 });
      await idle(page);
      ok = (await page.getAttribute(tid('audit-zk-result'), 'data-verified')) === 'true';
      const z = (await state(page)).audit.zk || {};
      detail = `verified ${z.verified}, prove ${z.prove_ms} ms, verify ${z.verify_ms} ms, ${z.size_bytes} bytes`;
    } catch (err) { detail = String(err.message || err).split('\n')[0]; }
    out.push({ name: 'zero-knowledge proof built and verified (auditor tab)', ok, detail });
  }

  {
    let ok = false, detail = '';
    try {
      await page.click('[data-act="menu-toggle"]');
      await page.click('[data-act="menu-card"]');
      await page.waitForSelector('.modal .card-flow', { timeout: 30000 });
      await idle(page);
      const txt = await page.textContent('.modal');
      ok = /Credit-card limit/i.test(txt);
      detail = (await page.textContent('.modal .card-flow')).replace(/\s+/g, ' ').trim().slice(0, 110);
      await page.keyboard.press('Escape');
      await idle(page);
    } catch (err) { detail = String(err.message || err).split('\n')[0]; }
    out.push({ name: 'second use case: credit-card limit', ok, detail });
  }
  return out;
}

module.exports = { tid, idle, open, waitStep, state, phoneStatus, phoneHome, runExtras, OTHER_APPLICANTS };
