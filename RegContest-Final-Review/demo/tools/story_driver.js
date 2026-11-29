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

/** A weak applicant for whom the assembler refuses to issue an artifact (the model
 *  rejects, and no single change that reverses the rejection exists). Entered through
 *  "Someone else", with the name left empty. */
const REFUSED_APPLICANT = {
  monthly_income: 40000, existing_emi_monthly: 5000, requested_emi: 5000, cibil_score: 560, employment_tenure_months: 10
};

/** Fill the blank application form ("Someone else") and submit it. */
async function applyAsSomeoneElse(page, application, name) {
  await phoneHome(page);
  await page.click('[data-act="blank-form"]');
  await idle(page);
  if (name) await page.fill('[data-input="form-name"]', name);
  for (const feature of Object.keys(application)) {
    await page.fill(`[data-input="form-field"][data-feature="${feature}"]`, String(application[feature]));
  }
  await page.click(tid('phone-submit'));
  await idle(page);
}

/** From Priya's decision screen: "Something else has changed", type the figures, submit.
 *  `changes` is {feature: value}. The phone must be showing a decision or a contest result. */
async function contestByHand(page, changes) {
  if (await page.$('[data-act="back-to-decision"]')) { await page.click('[data-act="back-to-decision"] >> nth=0'); await idle(page); }
  await page.click('[data-act="contest-free"]');
  await idle(page);
  for (const feature of Object.keys(changes)) {
    await page.fill(`[data-input="draft-field"][data-feature="${feature}"]`, String(changes[feature]));
  }
  await page.click(tid('contest-submit'));
  await idle(page);
}

/**
 * The explorations that follow the guided story, in a fixed order and through the UI:
 * the three other applicants, one applicant for whom no artifact can be issued, the
 * zero-knowledge proof in the auditor tab, and the credit-card-limit second use case.
 * The story state is kept (no restart). Returns [{name, ok, detail}].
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
      const before = await state(page);
      const callsBefore = Number((await page.textContent(tid('count-decision'))).trim());
      await applyAsSomeoneElse(page, REFUSED_APPLICANT);
      const title = ((await page.textContent(tid('phone-status'))) || '').trim();
      const s = await state(page);
      const r = Object.values(s.refusals).filter((x) => x.origin === 'apply').pop();
      const phoneText = await page.textContent('#phone-screen');
      const callsAfter = Number((await page.textContent(tid('count-decision'))).trim());
      await page.click('[data-act="bank-tab"][data-tab="queue"]');
      await idle(page);
      const queued = r ? await page.$$eval(`${tid('queue-item')}[data-key="r:${r.id}"]`, (els) => els.map((e) => e.textContent).join(' ')) : '';
      ok = (await phoneStatus(page)) === 'refused' && title === 'No automatic decision' && !!r && r.res.refused === true &&
        Object.keys(s.decisions).length === Object.keys(before.decisions).length &&          // no artifact, no decision
        !!(await page.$(tid('no-artifact'))) && !!(await page.$(tid('stage-refused'))) &&
        /New application: no artifact could be issued/.test(queued) &&
        callsAfter === callsBefore + r.res.pipeline.model_calls.total && r.res.pipeline.model_calls.total > 0 &&
        !/[\[\]\xa7]/.test(phoneText) && !/rbi\./i.test(phoneText);
      detail = r ? `no artifact (${r.res.gate} gate), model's own outcome ${r.res.model_decision}, score ${r.res.score}, model calls ${r.res.pipeline.model_calls.total}; in the queue under Needs a human`
        : `phone shows "${title}"`;
    } catch (err) { detail = String(err.message || err).split('\n')[0]; }
    out.push({ name: 'applicant with no possible artifact -> "No automatic decision", Needs a human', ok, detail });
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
      const z = (await state(page)).audit.zk || {};
      const pane = await page.textContent('#bank-body');
      ok = (await page.getAttribute(tid('audit-zk-result'), 'data-verified')) === 'true' && z.model_calls === 0 && z.model_invoked === false &&
        /it takes a second or two/.test(pane) && /Cost, (measured live|as recorded):/.test(pane);
      detail = `verified ${z.verified}, prove ${z.prove_ms} ms, verify ${z.verify_ms} ms, ${z.size_bytes} bytes, model calls counted ${z.model_calls}`;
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
      ok = /Credit-card limit/i.test(txt) && /Bank credit policy/.test(txt) && !/Master Direction/i.test(txt);
      detail = (await page.textContent('.modal .card-flow')).replace(/\s+/g, ' ').trim().slice(0, 110);
      await page.keyboard.press('Escape');
      await idle(page);
    } catch (err) { detail = String(err.message || err).split('\n')[0]; }
    out.push({ name: 'second use case: credit-card limit', ok, detail });
  }
  return out;
}

module.exports = { tid, idle, open, waitStep, state, phoneStatus, phoneHome, applyAsSomeoneElse, contestByHand, runExtras,
  OTHER_APPLICANTS, REFUSED_APPLICANT };
