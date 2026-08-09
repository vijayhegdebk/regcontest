# Second Review — Speaker Notes

Per-slide talking points, timing, and the one sentence that must land on each slide. Target: ~12 minutes presentation + Q&A. Pair with `second-review-ppt.md`.

> Golden rule for this review: **lead with the corrected soundness story** (Slide 4) — it is the difference between "good engineering" and "research." If the panel only remembers one thing, it must be the region-based theorem.

---

**Slide 1 — Title (20s).** "This review moves from substrate to detailed design, first code, and first results." Don't dwell.

**Slide 2 — Abstract (40s).** One breath: decision co-emits an artifact; runtime re-decides from the artifact without re-running the model; we now prove *when* that's sound. *Land:* "the 'when' is the new part."

**Slide 3 — Since First Review (60s).** Show you closed the loop. *Land:* "The biggest change is that we replaced an informal soundness claim with a precise one." This pre-empts the circularity attack by raising it yourself.

**Slide 4 — Corrected soundness (120s, the crux).** Walk it slowly. Say explicitly: "At the First Review our soundness statement was, frankly, close to circular — if the counterfactual was computed by querying the model, replaying it proves nothing. So we reformulated." Then: monotone policy thresholds + monotone-constrained model ⇒ the outcome over a whole *region* is analytically known; outside the region we escalate. *Land:* "Soundness is now a theorem about a region, plus a guarantee that we never auto-decide outside it." This single move neutralises the examiner's strongest question.

**Slide 5 — Algorithm overview (60s).** Orient; don't read every box. Point to the two gates (completeness, RBI §6) as where correctness is enforced.

**Slide 6 — Algorithm 6 (90s).** Read the three checks aloud: region membership → monotone policy → monotone model-cutoff. *Land:* "Every auto-decision sits in a region where monotonicity fixes the answer; everything else escalates."

**Slide 7 — Contribution (90s).** Be scrupulously honest about reuse. *Land:* "The novelty is the artifact-as-mechanism and the region theorem; the components are deliberately boring." Mention CAS/Sudjianto as designated base papers — this answers the GL "base paper?" question before it's asked.

**Slide 8–9 — Results (120s).** If you have numbers: report distributions, state hardware, say PASS/FAIL vs target. If a result isn't ready, say so plainly and show the template + `make eval`. *Never* present a target as if measured. *Land:* "These are reproducible from a fresh clone."

**Slide 10 — Honest split (40s).** Reuse the First-Review honesty discipline; panels rewarded it once. *Land:* "Here's exactly what's done and what's left."

**Slide 11 — Risks (40s).** Show the premortem is live. *Land:* "We track failure modes weekly."

**Slide 12–13 — References + ask (40s).** State the ask crisply: endorse the soundness reformulation; confirm results on track.

---

## Anticipated interjections (handle inline, don't defer)
- *"Isn't your soundness trivial?"* → "It was; Slide 4 is exactly our fix." (You already raised it — disarmed.)
- *"Where's your base paper?"* → Slide 7: CAS + Sudjianto 2026.
- *"Is that UI real?"* → "It's a demonstration mock; the `/decide` path behind it is ‹status›."
- *"Where's the agent?"* → "v1 governs a single model; this is the contestability infrastructure agentic systems will need — agentic flows are Phase-2/v2."

## Failure-mode etiquette
If a result contradicts a target, say: "That's a finding — here's the cause and the fix." Examiners trust candidates who report disagreements over candidates with suspiciously perfect numbers.
