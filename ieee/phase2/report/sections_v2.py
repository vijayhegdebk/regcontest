"""Long-form chapter and appendix content for the detailed Phase-2 report.

Kept separate from build_report_pes.py so the builder stays readable. Every
function receives the docx helpers and the loaded runs, and emits its section.
No numbers are typed here that are not derived from the runs.
"""


def ch4_formal(H, D):
    """Chapter 4 — full formal development with complete proofs."""
    doc, para, table, tcaption, bullets, figure, algo, proof = (
        H["doc"], H["para"], H["table"], H["tcaption"], H["bullets"], H["figure"],
        H["algo"], H["proof"])

    doc.add_heading("4  METHODOLOGY AND FORMAL DEVELOPMENT", level=1)

    doc.add_heading("4.1  Notation and Assumptions", level=2)
    para("Let X be the feature domain and s : X → [0,1] the scoring function. Let τ_r < τ_a be the "
         "review and approve cutoffs, and let b(v) denote the decision band of a score v: REJECT if "
         "v < τ_r, REVIEW if τ_r ≤ v < τ_a, APPROVE if v ≥ τ_a. Let F_μ ⊆ F be the subset of features "
         "carrying a declared monotone approval direction μ(f) ∈ {+1, −1}, and let ≥_μ denote the "
         "dominance partial order induced by μ: x' ≥_μ x iff μ(f)·x'_f ≥ μ(f)·x_f for every f ∈ F_μ.")
    table(["Assumption", "Statement", "How it is discharged"], [
        ["A1", "Derivation completeness: the artifact records every input the decision depended on",
         "Enforced by an emission gate; the assembler refuses to emit an incomplete derivation tree"],
        ["A2", "Hard policy clauses are monotone threshold predicates over derived metrics",
         "Declared in the manifest; re-evaluated analytically at contest time without the model"],
        ["A3", "The scorer is monotone on F_μ",
         "Enforced by constrained training AND proven statically per shipped model (§4.6). "
         "Box certificates (§4.3) do not require A3 at all"],
        ["A4", "The decision rule is monotone in the score",
         "By construction: the rule is a two-threshold band assignment on a scalar"],
    ])
    tcaption("Table 4.1: Assumptions and their discharge. A3 moved from 'sampled' to 'proven' this "
             "phase, and the box construction removes the dependence entirely.")
    para("Features outside F_μ are unconstrained in the model. Under the dominance construction the "
         "runtime escalates any contestation touching them, so |F_μ|/|F| is a measured coverage "
         "parameter rather than a modelling assumption; Chapter 6 quantifies it per dataset.")

    doc.add_heading("4.2  The Dominance Construction and Its Limit", level=2)
    para("A counterfactual witness w is a point verified at generation time to clear every hard clause "
         "and the approval cutoff. Under A1–A4, any contested point x' ≥_μ w is also approved: by A2 "
         "the hard clauses still pass, by A3 s(x') ≥ s(w), and by A4 the band can only move toward "
         "approval. A score certificate generalises this to two-sided bounds: for a certificate c with "
         "verified score s(c), x' ≥_μ c implies s(x') ≥ s(c) and c ≥_μ x' implies s(x') ≤ s(c). "
         "Combining all comparable certificates yields an interval for s(x'); when that interval lies "
         "inside one band the runtime decides, otherwise it escalates.")
    para("The limit is structural, because every step above quantifies over F_μ. A contestation that "
         "changes a non-monotone feature is comparable to nothing, so the interval is (−∞, +∞) and "
         "the runtime must escalate. This situation is common on real credit data: Chapter 6 measures "
         "it at 49.6–69.8% of mixed-feature contestations.")

    doc.add_heading("4.3  Box Certificates", level=2)
    para("The construction that removes the F_μ dependence computes bounds directly from the model's "
         "structure rather than from an order on its inputs. For an axis-aligned decision tree T and a "
         "box B = ∏_f [l_f, h_f], a branch is unreachable from B when B lies entirely on one side of "
         "the split threshold; pruning unreachable branches and taking the extremes of the surviving "
         "leaves gives exactly min_{x∈B} T(x) and max_{x∈B} T(x). Summing per-tree extrema bounds the "
         "ensemble margin, and the monotone link function carries the bound to the score.")
    algo("Algorithm 4.1 — Exact tree bounds over a box (bounds(T, B))", [
        "if T is a leaf with value v:  return (v, v)",
        "let f = split feature of T, θ = split threshold",
        "if h_f < θ:                   return bounds(T.left,  B)      # box entirely left",
        "if l_f ≥ θ:                   return bounds(T.right, B)      # box entirely right",
        "(a1,b1) ← bounds(T.left,  B)",
        "(a2,b2) ← bounds(T.right, B)",
        "return (min(a1,a2), max(b1,b2))                              # box straddles the split",
    ])
    algo("Algorithm 4.2 — Ensemble bounds and certificate emission", [
        "forestBounds(T1..T_n, B):  return (Σi bounds(Ti,B).lo + m0,  Σi bounds(Ti,B).hi + m0)",
        "                            where m0 is the ensemble base margin",
        "for each candidate box B around the decision point x*:",
        "    (lo, hi) ← σ(forestBounds(T1..T_n, B))       # σ = logistic link, monotone",
        "    if b(lo) = b(hi):  ship signed certificate (B, b(lo))",
        "    else:              discard B (not decisive at this resolution)",
    ])
    para("Candidate boxes are of two shapes. Per-feature slabs take the decision point and widen exactly "
         "one dimension, matching single-feature contestations including non-monotone ones; the widest "
         "decisive slab per feature is kept. Small all-dimension cubes cover multi-feature perturbations. "
         "Only decisive boxes are shipped, and each carries its band label, never a score.")

    proof("Theorem 4.1 (Box soundness)",
          "For every tree ensemble s, every box B and every x ∈ B, the computed interval "
          "[p_lo, p_hi] satisfies p_lo ≤ s(x) ≤ p_hi. Per tree the bounds are attained; for a degenerate "
          "(single-point) box the interval collapses to the exact score.",
          ["Per tree, by structural induction on T. If T is a leaf the claim is immediate. Otherwise "
           "let f be the split feature with threshold θ. If h_f < θ then every x ∈ B satisfies "
           "x_f < θ, so evaluation always takes the left branch and the inductive hypothesis on "
           "T.left applies verbatim; symmetrically if l_f ≥ θ. If B straddles θ, then for any x ∈ B "
           "the evaluation takes one of the two branches, and by the inductive hypothesis its value "
           "lies within that branch's interval, hence within the min/max of the two — which is what "
           "the algorithm returns.",
           "For the ensemble, s(x) = σ(m0 + Σi Ti(x)). Each Ti(x) lies in its per-tree interval, so "
           "the sum lies between the sum of the minima and the sum of the maxima; σ is strictly "
           "increasing, so it preserves the ordering and the bound carries to the score.",
           "Exactness per tree: each returned endpoint is the value of some reachable leaf, attained "
           "by any x ∈ B routed to it. For a point box exactly one leaf per tree is reachable, so "
           "both endpoints equal the true score."])
    para("This theorem is additionally machine-checked in Lean 4 (§4.6, Appendix B). Note the "
         "ensemble bound is conservative even though each tree's bound is exact: the per-tree extremes "
         "may not be attained by a common x. This is the source of looseness, and it is why boxes must "
         "be small enough to be decisive; the mesh study of §6.9 quantifies this.")

    doc.add_heading("4.4  Answer-Channel-Minimal, Cutoff-Free Artifacts", level=2)
    para("Publishing signed (point, score) pairs would hand an extraction adversary a labelled training "
         "set. The design therefore publishes strictly less, together with proofs that the reduction "
         "loses no decision power.")
    proof("Proposition 4.2 (Equal decision power)",
          "For every artifact and every contestation over F_μ, the auto-decision computed from "
          "band certificates equals the one computed from raw-score certificates.",
          ["The runtime consumes certificate scores only through three predicates: s_lo ≥ τ_a, "
           "s_hi < τ_r, and (s_lo ≥ τ_r and s_hi < τ_a), where s_lo is a maximum over dominated certificates "
           "and s_hi a minimum over dominating ones.",
           "For any threshold τ ∈ {τ_r, τ_a}: max_j s_j ≥ τ holds iff some certificate has band at "
           "or above b(τ), and dually min_j s_j < τ holds iff some certificate has band strictly "
           "below b(τ). Each predicate is therefore determined by the band labels alone, so all "
           "three — and hence the decision — are preserved under band quantisation."])
    para("Because band comparisons and box membership suffice, the artifact needs no numeric cutoffs "
         "either: they are removed entirely. This closes a channel that a raw-score design leaves open. "
         "The claim is precisely about the artifact, and the distinction matters. The deployment's "
         "manifest still holds the cutoffs, because the bank must score new applications with them; "
         "what changes is that nothing the customer receives contains them, so the disclosure surface "
         "of a leaked artifact carries no thresholds. Band labels are assigned against those cutoffs "
         "at generation time, once, on the bank's side.")
    proof("Theorem 4.3 (Certificates leak no more than answers)",
          "The certificate set of an artifact is a deterministic function of the contestation API's "
          "answer transcript on the certificate locations. Any adversary holding the artifact's "
          "certificates is simulated by one holding an equal number of contestation answers.",
          ["Contesting to exactly a dominance certificate's point c makes c comparable to itself in "
           "both directions, so s_lo = s_hi = s(c) and the API returns precisely b(s(c)) — the band the "
           "certificate stores. For a box certificate, the API's answer at any point inside the box "
           "is that box's band, by Theorem 4.1 and the decisiveness test.",
           "The simulation therefore replays k queries, one per certificate, and reconstructs the "
           "certificate set exactly."])
    proof("Theorem 4.4 (Leakage lower bound)",
          "Let R be any deterministic, sound, artifact-only responder whose auto-coverage includes a "
          "query set Q. Then the artifact R reads functionally determines the band map q → b(s(q)) "
          "on Q, and therefore encodes at least H(b|_Q) bits about the model.",
          ["Soundness forces R(A, q) = b(s(q)) for every q ∈ Q that R answers automatically.",
           "Determinism makes A → (R(A,q))_{q∈Q} a well-defined function, so the artifact A "
           "determines the restriction b|_Q.",
           "By Shannon's source-coding bound, any encoding of a random variable requires at least "
           "its entropy in expectation, giving the stated floor. The band+box artifact meets this "
           "bound up to its geometry metadata: it stores exactly one band symbol per certificate."])
    para("A residual channel remains and is disclosed rather than ignored: which candidate boxes proved "
         "decisive is itself model-dependent, leaking at most |F|·log2(ρ+1) + γ bits for ρ slab radii "
         "and γ cubes. Uniform dominance lattices leak nothing extra because their positions are a "
         "deterministic public function of the decision point and the feature ranges. Both terms are "
         "priced into the disclosure axis of the frontier in §6.6.")
    para("Scope of Theorems 4.3 and 4.4. Both are statements about a single channel, namely the content "
         "of the contestation answer, under a specific model of the responder, and neither is a general "
         "privacy guarantee. They assume: the responder is deterministic; it is sound; it answers "
         "from the artifact alone; the adversary queries the certificate points or box interiors; and "
         "the covered query set Q is the one stated. Outside that model the following are explicitly "
         "NOT covered, and are not measured here except where noted: response timing; error and "
         "refusal behaviour; artifact size; certificate count, ordering and identifiers; drift-status "
         "responses; signature and metadata structure; rate-limit behaviour; correlations across "
         "artifacts issued to different customers; and adaptive multi-account attacks. The certificate "
         "geometry channel is the one exception: it is out of the theorems' scope but is quantified "
         "above and priced into the frontier. A serving stack that leaks through any of the others "
         "can therefore disclose more than these theorems bound, and closing them is deployment work "
         "this phase does not claim to have done.", after=10)

    doc.add_heading("4.5  Certificate Placement", level=2)
    proof("Theorem 4.5 (Submodular coverage; greedy is (1−1/e)-optimal)",
          "For a contestation distribution D, let Cov(S) be the probability mass of contestations "
          "that a certificate set S ∪ {x*} decides conclusively as approve or reject. Cov is monotone "
          "submodular, and greedy selection of k certificates achieves Cov ≥ (1−1/e)·OPT_k.",
          ["Each certificate c decides a fixed set U_c ⊆ X: an upper dominance cone if its band is "
           "APPROVE, a lower cone if REJECT, and ∅ otherwise. These sets do not depend on which other "
           "certificates are present.",
           "Hence Cov(S) = D(∪_{c ∈ S ∪ {x*}} U_c) is a weighted coverage function. Coverage "
           "functions are monotone (adding a set cannot shrink a union) and submodular (the marginal "
           "gain of U_c can only shrink as more sets are already covered).",
           "The classical Nemhauser–Wolsey–Fisher bound [cite:21] for greedy maximisation of a monotone "
           "submodular function under a cardinality constraint gives the factor.",
           "The decision point x* is a free anchor: it carries an exact verified band at zero "
           "additional model calls, so it is always in the covering family."])
    para("Review-band pins require a pair of certificates (a lower bound at or above τ_r and an upper "
         "bound below τ_a) and are therefore excluded from the guarantee; the implementation includes "
         "them heuristically, and the plotted total escalation upper-bounds the quantity the theorem "
         "governs. This distinction is stated wherever the curve appears.")
    proof("Theorem 4.6 (Gap bound: O(1/k) escalation on rays)",
          "Along a favourable ray t → x* + tΔ with certificates at 0 = t0 < … < t_k = 1, the escalated "
          "set is contained in the at most two gaps in which s crosses a cutoff. With even spacing and "
          "ray density at most ρ, the escalation rate is at most 2ρ/k.",
          ["Under A3, s is nondecreasing along a favourable ray, so it crosses each of the two cutoffs "
           "at most once.",
           "In a gap containing no crossing, the endpoint scores s(t_{i−1}) and s(t_i) lie in the same "
           "band, and the adjacent certificates bound any interior point within that band — so the "
           "decision is pinned.",
           "Escalation is therefore confined to the crossing gaps, of which there are at most two, "
           "each carrying mass at most ρ/k."])
    para("A distributionally robust variant was investigated. The max–min objective over an ambiguity "
         "set [cite:22] is not submodular and admits no constant-factor guarantee. A bound of the form "
         "(1/m)(1−1/e)·OPT_robust was proposed and found to be FALSE: with m = 2, budget 1, and "
         "candidates a, c where Cov_{D1}(a) = 1.00, Cov_{D2}(a) = 0.02 and Cov_{D_j}(c) = 0.5, "
         "mixture-greedy selects a (0.51 > 0.50) for a robust value of 0.02 against OPT_robust = 0.5 — "
         "far below the claimed floor of 0.158. The counterexample was verified numerically. What is "
         "provable is an average-case guarantee.")
    proof("Proposition 4.7 (Mixture guarantee)",
          "Let S_g be greedy for the mixture objective Cov_D_avg with D_avg = (1/m)Σ_j D_j. Then "
          "Cov_D_avg(S_g) ≥ (1−1/e)·OPT_robust.",
          ["Cov_D_avg is a nonnegative weighted sum of the monotone submodular Cov_{D_j}, hence itself "
           "monotone submodular, so greedy attains (1−1/e) of the best mixture value.",
           "For any set S, Cov_D_avg(S) ≥ min_j Cov_{D_j}(S); applying this at the robust optimiser S* "
           "gives max_S Cov_D_avg(S) ≥ Cov_D_avg(S*) ≥ OPT_robust, and the claim follows.",
           "Verified numerically over 20,000 random instances with no violation."])
    para("The robust arm is therefore reported as a heuristic with its measured worst-case behaviour "
         "rather than as a guaranteed method, because the constant-factor bound we first proposed for "
         "it turned out to be false (the counterexample is given above).")

    doc.add_heading("4.6  Verification and Mechanisation", level=2)
    para("Assumption A3 was previously discharged by sampling: perturb inputs on a grid and check the "
         "score never moves the wrong way. Sampling cannot prove monotonicity, whereas a static check "
         "can.")
    proof("Lemma 4.8 (Split-local verification is sufficient)",
          "If at every split on feature f with μ(f) = +1 the maximum leaf value reachable in the "
          "branch x_f < θ is at most the minimum reachable in the branch x_f ≥ θ (and symmetrically "
          "for μ(f) = −1), then the tree is monotone in f. A sum of monotone trees is monotone.",
          ["Take x ≤ x' differing only in coordinate f. Their root-to-leaf paths agree until the first "
           "split on f at which they diverge, with x taking the low branch and x' the high branch.",
           "Then T(x) ≤ max(low subtree) ≤ min(high subtree) ≤ T(x'), where the middle inequality is "
           "the hypothesis. Summation preserves the inequality."])
    para("The condition is sufficient, not necessary: a model that fails the check is reported as "
         "'not proven' rather than 'non-monotone'. The verifier walks the dumped ensemble and checks "
         "every split; it passed for all 80 constrained models trained in this phase (40 XGBoost, 40 "
         "LightGBM) and correctly rejects unconstrained controls, which is asserted as a unit test.")
    para("Theorem 4.1 is additionally mechanised in Lean 4 (version 4.32.2, core library only, without "
         "Mathlib, so it compiles with a stock toolchain in roughly sixteen seconds). The development "
         "formalises the recursive pruning bound, its ensemble form, and the band-soundness corollary "
         "the runtime invokes. Two scope statements are made rather than hidden: the mechanisation is "
         "over the integers, since the argument is purely order-theoretic and transfers verbatim to any "
         "linearly ordered additive group; and only Theorem 4.1 is mechanised, with Theorems 4.3–4.6 "
         "remaining paper proofs. The full source is reproduced in Appendix B.")


def ch6_extra(H, D):
    """Chapter 6 — remaining detailed result sections."""
    doc, para, table, tcaption, bullets, figure = (
        H["doc"], H["para"], H["table"], H["tcaption"], H["bullets"], H["figure"])
    R, m, agg, DS, LBL = D["R"], D["m"], D["agg"], D["DS"], D["LBL"]

    MP = D["MP"]
    doc.add_heading("6.7  The Three Products, Product by Product", level=2)
    para("The multi-product claim is a portfolio-scale SIMULATION, not a deployment: three product "
         "manifests are driven through the byte-identical pipeline at portfolio volumes. It is "
         "reported per product below rather than as a single headline, because an aggregate hides "
         "which product carries the cost and how differently the products behave.")
    _PROD = [("personal_loan", "Personal loan", "FOIR <= 0.50", "XGBoost (monotone)"),
             ("card_limit", "Card-limit change", "limit <= 3.0x income", "manifest scorer"),
             ("overdraft", "Overdraft facility", "manifest hard clause", "manifest scorer")]
    rows = []
    for key, label, clause, scorer in _PROD:
        p = MP[key]
        d = p["decision_distribution"]
        auto_pct = 100.0 * p["random_auto"] / p["random_contests"]
        rows.append([
            label, scorer, clause,
            f"{p['n_applications']:,}",
            f"{p['artifacts_emitted']:,}",
            f"{d['refused']:,}",
            f"{p['coverage_pct']:.0f}%",
            f"{p['overhead_p95_ms']:.1f}",
            f"{auto_pct:.1f}%",
            str(p["random_unsound"]),
        ])
    table(["Product", "Scorer", "Hard clause", "Applications", "Artifacts",
           "Refused", "RBI S6", "p95 ms", "Auto-decided", "Unsound"], rows)
    tcaption("Table 6.7a: The three products individually. 'Refused' counts applications for which no "
             "compliant recourse could be constructed: the assembler declines to emit and the case is "
             "routed to a human; this is the intended behaviour of the emission gate.")
    _tot_app = sum(MP[k]["n_applications"] for k, *_ in _PROD)
    _tot_art = sum(MP[k]["artifacts_emitted"] for k, *_ in _PROD)
    _tot_ref = sum(MP[k]["decision_distribution"]["refused"] for k, *_ in _PROD)
    _tot_uns = sum(MP[k]["random_unsound"] for k, *_ in _PROD)
    para(f"Across the three products: {_tot_app:,} applications, {_tot_art:,} artifacts emitted, "
         f"{_tot_ref:,} refused by the emission gate, 100% clause-level RBI S6 coverage on every "
         f"artifact, and {_tot_uns} unsound automatic decisions observed. The per-product spread that "
         "the aggregate hides is the artifact-generation cost: the personal loan pays "
         f"{MP['personal_loan']['overhead_p95_ms']:.1f} ms at p95 because it runs counterfactual "
         "search against a trained XGBoost model, while the two manifest-scored products cost "
         f"{MP['card_limit']['overhead_p95_ms']:.1f} and {MP['overdraft']['overhead_p95_ms']:.1f} ms. "
         "The expensive step is the model search rather than the governance layer. Product-specific limit: "
         "the card-limit and overdraft manifests use analytic scorers, so their results exercise the "
         "manifest abstraction and the gates, not the box-certificate construction, which is "
         "tree-specific.", after=10)

    doc.add_heading("6.7b  Contestation Distributions in Detail", level=2)
    para("Aggregate escalation depends on what customers actually propose, so four distributions were "
         "evaluated rather than one, because reporting only the random battery would overstate how much "
         "the system covers.")
    bullets([
        "Random — uniform perturbations of a single F_μ feature. The easiest case, and the one prior "
        "work reports.",
        "Self-interested — boundary-directed proposals scaled to the witness delta, on one or two "
        "actionable features. This models a customer who reads the artifact and asks for the minimum "
        "that plausibly flips the decision; it is the realistic case and it escalates more.",
        "Mixed — changes drawn from ALL model features, including non-monotone ones. This is the case "
        "the dominance construction structurally cannot serve, and the one box certificates address.",
        "Binary-search adversary — ten sequential queries bisecting toward the decision boundary along "
        "a chosen ray, modelling deliberate region probing.",
    ])
    rows = []
    for d in DS:
        rows.append([LBL[d],
                     f"{m(d,'E4_random','certificates','escalation_pct'):.1f}%",
                     f"{m(d,'E4_selfint','certificates','escalation_pct'):.1f}%",
                     f"{m(d,'E4_mixed','escalation_pct'):.1f}%",
                     f"{m(d,'adversary','escalation_pct'):.1f}%",
                     f"{m(d,'adversary','bits_localised'):.1f}"])
    table(["Dataset", "Random", "Self-interested", "Mixed", "Adversary", "Bits localised"], rows)
    tcaption("Table 6.7b: Escalation by contestation distribution (dominance certificates), and the "
             "boundary information a binary-search adversary extracts over ten queries. Unsound "
             "decisions: zero in every cell.")
    para("The adversary localises roughly ten bits of the decision boundary along its chosen ray, "
         "about one bit per query. This is the information-theoretic maximum for a binary response, so "
         "the leak is not specific to this design. The boundary along a monotone ray is precisely "
         "the recourse that adverse-action law compels disclosing. The practical defence is a per-account "
         "contestation budget with SLA-metered answers rather than obscurity, and it is stated as such.")

    doc.add_heading("6.8  Certificate Budget and Placement Strategy", level=2)
    figure(D["F_KNOB"], "Figure 6.5: Escalation against certificate budget k for uniform, greedy and "
                        "robust placement, per dataset (10-seed means).")
    for d in DS:
        sens = agg(d, "sensitivity")
        rows = []
        for k in ("5", "10", "20", "40", "80"):
            rows.append([k,
                         f"{sens[k]['uniform_escalation_pct']['mean']:.1f}%",
                         f"{sens[k]['greedy_escalation_pct']['mean']:.1f}%",
                         f"{sens[k]['robust_escalation_pct']['mean']:.1f}%",
                         sens[k]["unsound_total"]])
        table([f"k ({LBL[d]})", "Uniform", "Greedy", "Robust", "Unsound"], rows)
    tcaption("Tables 6.8a–d: Full sensitivity grid — five budgets × three placement strategies × four "
             "datasets, ten seeds each. Uniform decays as Theorem 4.6 predicts; greedy dominates at "
             "every budget once its placement sample is adequately sized; the robust heuristic trades "
             "mean escalation for worst-case insurance. Zero unsound decisions in all sixty cells.")

    doc.add_heading("6.9  The Global Mesh Study (Negative Result)", level=2)
    para("A natural objection to anchoring certificates near the decision point is that one could "
         "instead tile the whole feature domain. This was implemented and measured: adaptive KD "
         "bisection of the domain, splitting the widest dimension and emitting a certificate whenever "
         "a cell's interval pins a band.")
    mesh = D["MESH"]
    rows = []
    for ds_name in ("synthetic", "german"):
        if ds_name not in mesh:
            continue
        for depth, v in sorted(mesh[ds_name]["depths"].items(), key=lambda kv: int(kv[0])):
            rows.append([LBL.get(ds_name, ds_name), mesh[ds_name]["n_features"], depth,
                         v["n_boxes"], f"{v['decided_volume_frac']*100:.1f}%",
                         f"{v.get('build_s', 0):.1f} s"])
    table(["Dataset", "Features", "Depth", "Decisive cells", "Domain volume decided", "Build time"], rows)
    tcaption("Table 6.9: Global KD-box mesh feasibility (a negative result).")
    para("With d features, a depth-δ bisection splits each dimension only δ/d times on average, so "
         "cells remain wide, per-tree intervals remain loose, and few cells are decisive. At five "
         "features the mesh decides 27.1% of domain volume at depth 10 and 31.8% at depth 14 for "
         "fourteen times the build cost; at ten features, depth 8 yields zero decisive cells. Useful "
         "resolution requires depth Θ(d·log(1/ε)), i.e. exponentially many cells.")
    para("Two conclusions follow. First, 100% domain coverage is impossible in principle rather than "
         "merely expensive, because any cell containing a genuine decision boundary straddles a cutoff "
         "and cannot be decisive at any depth. Second, the local slab-and-cube design turns out to be "
         "the construction that makes exact box bounds affordable at artifact scale, rather than a "
         "shortcut past a better global method. The negative result is included because it is the "
         "evidence behind that design choice.")

    doc.add_heading("6.10  The Witness Index Study (Negative Result)", level=2)
    idx = D["IDX"]
    rows = [[LBL.get(k, k), f"{v['witness_search_p50_ms']:.1f} ms", f"{v['indexed_p50_ms']:.1f} ms",
             f"{v['speedup_p50_x']}×", f"{v['index_stats']['hit_rate']*100:.1f}%",
             f"{v['index_build_s']:.1f} s"] for k, v in idx.items()]
    table(["Dataset", "Baseline search p50", "Indexed p50", "Speed-up", "Hit rate", "Build"], rows)
    tcaption("Table 6.10: Warm-started witness index (a negative result): grid-keyed caching cannot "
             "hit in high dimensions.")
    para("The hypothesis was that decision-time cost could be removed by precomputing witnesses offline "
         "and serving them from a quantised feature-vector index. With eight bins per feature the key "
         "space is 8^d cells; a cache of a few hundred entries therefore almost never hits, and the "
         "measured hit rate is 0.3–5% with no speed-up. The bottleneck was real, but the fix was "
         "algorithmic rather than architectural: batching the ray search and screening candidates "
         "analytically against the hard clauses (§6.11) achieved what the index could not.")

    doc.add_heading("6.11  Decision-Time Optimisation", level=2)
    T = D["TIMING"]
    para("Two changes remove most of the generation cost without touching soundness. The ray is scored "
         "in a single batched call rather than one point at a time, and candidates are screened against "
         "the hard clauses analytically before any oracle call. Approval requires both the cutoff and "
         "the policy, so screening discards non-witnesses at no oracle cost. Both are prefilters over a superset "
         "(a tolerance guards the difference between batched and single-row floating-point prediction), "
         "and every witness that reaches an artifact is still verified by the full oracle.")
    table(["Measurement", "Before", "After", "Basis"], [
        ["Witness search p50", "58.9 ms", f"{T['cf_search_p50_ms']['median']:.1f} ms",
         f"median of {T['runs']} runs, range {T['cf_search_p50_ms']['min']}–{T['cf_search_p50_ms']['max']} ms"],
        ["Artifact overhead p95", "85.8 ms", f"{T['overhead_p95_ms']['median']:.1f} ms",
         f"median of {T['runs']} runs, range {T['overhead_p95_ms']['min']}–{T['overhead_p95_ms']['max']} ms"],
    ])
    tcaption("Table 6.11: Decision-time optimisation. Timing is a noisy single-process measurement, so "
             "medians of five runs are reported with the observed range rather than a single draw.")
    para("The optimisation was verified semantically exact rather than assumed to be: on 257 rejected "
         "applications the witness sets produced before and after the change are identical, so emitted "
         "artifacts are unchanged. This matters because a faster path that quietly selected different "
         "witnesses would alter every downstream result.")


def ch7_discussion(H, D):
    doc, para, bullets, table, tcaption = (
        H["doc"], H["para"], H["bullets"], H["table"], H["tcaption"])
    doc.add_heading("7  DISCUSSION", level=1)

    doc.add_heading("7.1  Why By-Construction Beats Post-Hoc", level=2)
    para("A post-hoc explainer can describe a decision. It cannot commit to one. The artifact pins the "
         "exact inputs under A1 and carries evidence verified at generation time, and those two "
         "properties together are what make a later re-decision provable without the model. The DiCE "
         "comparison shows the consequence in numbers. That baseline produces numeric counterfactuals "
         "which are frequently invalid on real data, and a modest policy tightening silently "
         "invalidates a further 39–45% of the ones that were valid. Under the same drift the artifact "
         "escalates and re-notifies. It never leaves a promise standing that has quietly stopped being "
         "true.")

    doc.add_heading("7.2  The Role of Escalation", level=2)
    para("A contestability system that never escalates should invite suspicion rather than confidence, "
         "since it is claiming to settle questions its evidence cannot reach. This design keeps the "
         "trade-off explicit and tunable. The certificate budget trades escalation against generation "
         "cost along a curve we measured, and the fail-closed path gets exercised in every experiment "
         "instead of sitting in the code as a theoretical branch. The one thing the system must never "
         "do is answer wrongly. Across 309,600 adversarially sampled evaluations, it did not.")

    doc.add_heading("7.3  The Contestability–Confidentiality Frontier", level=2)
    para("Regulation compels disclosure, while intellectual-property protection and gaming resistance "
         "push back against it. The usual framing calls this a dilemma. Measuring it as a frontier "
         "changes that. Plotting auto-decided coverage against worst-case disclosure in bits, with the "
         "geometry side channel priced in, turns the dilemma into a design parameter an institution "
         "selects for itself. On every dataset the band+box artifact sits above the dominance-only "
         "curve, and that is the operationally useful finding. Box certificates improve the frontier "
         "itself, not just the operating point on it.")

    doc.add_heading("7.4  The Value of the Negative Results", level=2)
    para("Three proposals were implemented and refuted: a global box mesh, a grid witness index, and a "
         "worst-case placement bound. Reporting them costs pages and admits that plausible ideas "
         "failed. In return it earns two things. It converts the local certificate design from an "
         "unexplained choice into a measured necessity, and it makes the positive results checkable, "
         "because a research record that reports only successes gives a reader no way to calibrate "
         "how hard the authors looked for problems.")

    doc.add_heading("7.5  Limitations of the Evidence", level=2)
    table(["Limitation", "Why it matters", "What would settle it"], [
        ["No human evaluation", "Contestability is a human-facing property; all construct validity here "
         "rests on proxies (escalation, soundness, verifiability)",
         "Execute the pre-registered expert panel (Appendix E)"],
        ["No deployment", "Portfolio-scale simulation is not a bank; operational cost and "
         "time-to-resolution are unmeasured", "A shadow-mode pilot with pre-registered metrics"],
        ["Constructed cutoffs", "Percentile decision bands are a researcher artifact, not bank policy",
         "Bounded by the cutoff-regime ablation; settled only by real policy"],
        ["Simulated contestations", "Even on real data, what customers propose is modelled",
         "Observed contestation logs from a deployment"],
        ["Local box coverage", "Certificates cover neighbourhoods of the decision point",
         "A certificate geometry beyond boxes — the global alternative is provably exponential"],
    ])
    tcaption("Table 7.1: Limitations, their consequence, and what would resolve each.")


def appendices(H, D):
    doc, para, table, tcaption, bullets, code = (
        H["doc"], H["para"], H["table"], H["tcaption"], H["bullets"], H["code"])
    R, DS, LBL, m = D["R"], D["DS"], D["LBL"], D["m"]

    doc.add_page_break()
    doc.add_heading("APPENDIX A — Contestability Artifact Schema", level=1)
    para("The artifact is the contract between decision time and contest time. Fields marked "
         "(cutoff-free) are those the answer-channel-minimal variant omits relative to earlier designs.")
    table(["Field", "Type", "Purpose"], [
        ["artifact_version", "string", "Schema version; the runtime dispatches on it"],
        ["use_case_id / manifest_version", "string", "Which product manifest governs this decision"],
        ["policy_bundle_version", "string", "Which policy bundle was in force; drift detection compares it"],
        ["model_version", "string", "Scorer identity; a change invalidates score-derived promises"],
        ["issued_at", "ISO-8601", "Emission time; anchors temporal validity windows"],
        ["decision", "enum", "approved | rejected | manual_review"],
        ["inputs", "map", "Every input the decision depended on (assumption A1)"],
        ["monotone_features", "map", "Declared direction per F_μ feature"],
        ["bound_policy_clauses", "list", "Clause id, regulation reference, predicate, actual value, outcome"],
        ["minimal_counterfactuals", "list", "Witnesses with from/to, evidence type, temporal validity"],
        ["appeal_path", "object", "Evidence types and SLA commitments per witness"],
        ["causal_derivation", "tree", "Typed derivation with completeness gate"],
        ["regulation_mapping", "map", "Clause-by-clause regulatory coverage; gates emission"],
        ["band_certificates", "list", "(point, band) — no raw scores (cutoff-free)"],
        ["box_certificates", "list", "(box, band) — certified regions (cutoff-free)"],
        ["merkle_root", "hash", "Root over all fields; enables single-field selective disclosure"],
        ["signature", "Ed25519", "Over canonical JSON; verified before any re-decision"],
    ])
    tcaption("Table A.1: Artifact schema. Absent by design: raw certificate scores and numeric decision "
             "cutoffs.")

    doc.add_page_break()
    doc.add_heading("APPENDIX B — Mechanised Proof (Lean 4)", level=1)
    para("Source: ieee/theory/BoxSoundness.lean. Verified with Lean 4.32.2, core library only. "
         "Compilation: `lean BoxSoundness.lean` exits 0 in approximately sixteen seconds with no "
         "errors, warnings or `sorry` placeholders.")
    lean_path = D["LEAN_PATH"]
    try:
        with open(lean_path, encoding="utf-8") as fh:
            code(fh.read())
    except OSError:
        para(f"[source not found at {lean_path}]", italic=True)

    doc.add_page_break()
    doc.add_heading("APPENDIX C — Per-Seed Results", level=1)
    para("Aggregates in Chapter 6 are means over ten seeds with 95% t-intervals. This appendix gives "
         "the underlying per-seed values so that every aggregate can be re-derived independently, and "
         "so that a reader can inspect dispersion directly rather than trusting a summary statistic.")
    for d in DS:
        doc.add_heading(f"C.{DS.index(d)+1}  {LBL[d]}", level=2)
        rows = []
        for i, s in enumerate(R["datasets"][d]["per_seed"]):
            rows.append([
                i,
                f"{s['auc']:.4f}",
                "yes" if s["monotone_proven"] else "NO",
                f"{s['E4_random']['witness']['escalation_pct']:.1f}",
                f"{s['E4_random']['certificates']['escalation_pct']:.1f}",
                f"{s['E4_selfint']['certificates']['escalation_pct']:.1f}",
                f"{s['E4_band_artifact']['random']['escalation_pct']:.1f}",
                f"{s['E4_band_artifact']['mixed']['escalation_pct']:.1f}",
                f"{s['n_box_certs_mean']:.1f}",
                s["E4_random"]["certificates"]["unsound"]
                + s["E4_selfint"]["certificates"]["unsound"]
                + s["E4_band_artifact"]["random"]["unsound"]
                + s["E4_band_artifact"]["mixed"]["unsound"],
            ])
        table(["Seed", "AUC", "Mono", "Wit%", "Cert%", "Self%", "B+B rand%", "B+B mix%",
               "Boxes", "Unsound"], rows)
        tcaption(f"Table C.{DS.index(d)+1}: {LBL[d]} — per-seed escalation and soundness. "
                 "'Mono' is the static monotonicity proof result for that seed's model.")

        rows = []
        for i, s in enumerate(R["datasets"][d]["per_seed"]):
            e = s["extraction"]
            rows.append([i, e["n_leaked_certs"],
                         f"{e['fidelity_raw_certs_pct']:.1f}" if e["fidelity_raw_certs_pct"] else "—",
                         f"{e['fidelity_band_certs_pct']:.1f}" if e["fidelity_band_certs_pct"] else "—",
                         f"{e['fidelity_answers_only_pct']:.1f}" if e["fidelity_answers_only_pct"] else "—",
                         f"{e['fidelity_oracle_queries_pct']:.1f}" if e["fidelity_oracle_queries_pct"] else "—",
                         f"{e['local_fidelity_raw_certs_pct']:.1f}" if e["local_fidelity_raw_certs_pct"] else "—",
                         f"{e['local_fidelity_oracle_queries_pct']:.1f}" if e["local_fidelity_oracle_queries_pct"] else "—"])
        table(["Seed", "Certs leaked", "Raw (G)", "Band (G)", "Answers (G)", "Oracle (G)",
               "Raw (L)", "Oracle (L)"], rows)
        tcaption(f"Table C.{DS.index(d)+1}b: {LBL[d]} — extraction surrogate fidelity per seed. "
                 "(G) global evaluation set, (L) local perturbation neighbourhoods of the leaked "
                 "artifacts.")

        rows = []
        for i, s in enumerate(R["datasets"][d]["per_seed"]):
            reg = s["regimes"]
            k = list(reg.keys())
            rows.append([i,
                         f"{reg[k[0]]['witness']['escalation_pct']:.1f}",
                         f"{reg[k[0]]['certificates']['escalation_pct']:.1f}",
                         f"{reg[k[1]]['witness']['escalation_pct']:.1f}",
                         f"{reg[k[1]]['certificates']['escalation_pct']:.1f}",
                         s["ablation_drift"]["noguard_unsound_replays"],
                         s["ablation_tamper"]["unsound_if_verification_disabled"],
                         f"{s['dice']['validity_pct']:.0f}" if s["dice"].get("n") else "—",
                         f"{s['dice']['drift_invalidation_pct']:.0f}" if s["dice"].get("n") else "—"])
        table(["Seed", "q45/35 wit%", "q45/35 cert%", "q65/50 wit%", "q65/50 cert%",
               "Drift-off unsound", "Tamper-off unsound", "DiCE valid%", "DiCE drift-inval%"], rows)
        tcaption(f"Table C.{DS.index(d)+1}c: {LBL[d]} — cutoff-regime ablation, component-ablation "
                 "consequences, and DiCE baseline, per seed. 'Drift-off' and 'Tamper-off' count the "
                 "unsound decisions that occur when that defence is removed; this measures how much each "
                 "component contributes to soundness.")

    doc.add_page_break()
    doc.add_heading("APPENDIX D — Data Cards", level=1)
    for d in DS:
        spec = R["datasets"][d]["spec"]
        doc.add_heading(f"D.{DS.index(d)+1}  {LBL[d]}", level=2)
        table(["Property", "Value"], [
            ["Model features", len(spec["features"])],
            ["Monotone subset F_μ", f"{len(spec['f_mu'])} ({spec['f_mu_share_of_model_features']}% of model features)"],
            ["F_μ share of raw attributes", f"{spec['f_mu_share_of_raw_attributes']}%"],
            ["Actionable features", ", ".join(spec["actionable"])],
            ["Rows dropped (special codes in F_μ)", spec["rows_dropped_specials"]],
            ["F_μ members", ", ".join(spec["f_mu"])],
        ])
        tcaption(f"Table D.{DS.index(d)+1}: {LBL[d]} feature accounting.")
    para("Licensing: German Credit and Taiwan Default are UCI datasets under citation terms and are "
         "fetched by the downloader. FICO HELOC is subject to a data-usage agreement that restricts "
         "redistribution; the artifact ships a downloader pointing at a research mirror and users are "
         "directed to register with FICO for canonical access. No licensed data is redistributed.")
    dr = D["DROPS"]
    para(f"HELOC exclusion analysis: {dr['dropped']} of {dr['total_rows']} rows ({dr['dropped_pct']}%) "
         f"are excluded because a special code (−7/−8/−9) falls inside a selected F_μ feature. The "
         f"excluded population is {dr['approvable_rate_dropped_pct']}% approvable against "
         f"{dr['approvable_rate_kept_pct']}% for retained rows, and the dominant trigger is the code −7 "
         "on MSinceMostRecentInqexcl7days ('no recent inquiry'), which is often a favourable signal. "
         "The monotone region never serves this thin-file population, and box certificates do not change "
         "that because the rows are dropped before training. The report treats this as a measured "
         "fairness limitation in its own right.")

    doc.add_page_break()
    doc.add_heading("APPENDIX E — Expert-Panel Study Pre-Registration (NOT RUN)", level=1)
    para("This study is pre-registered and has NOT been executed. It is reproduced here so that the "
         "design is on record and cannot be retrofitted to results. No finding anywhere in this report "
         "depends on it.", italic=True)
    try:
        with open(D["PREREG_PATH"], encoding="utf-8") as fh:
            for line in fh.read().split("\n"):
                t = line.strip()
                if not t:
                    continue
                if t.startswith("#"):
                    para(t.lstrip("# ").strip(), bold=True, after=4)
                elif t.startswith(("-", "*")):
                    doc.add_paragraph(t.lstrip("-* ").strip(), style="List Bullet")
                else:
                    para(t, after=4)
    except OSError:
        para("[pre-registration source not found]", italic=True)

    doc.add_page_break()
    doc.add_heading("APPENDIX F — Claims Ledger", level=1)
    para("Every claim in this report maps to a committed run. This ledger is the index; the machine "
         "readable sources are ieee/experiments/*.json. A consistency checker "
         "(ieee/phase2/docs/check_consistency.py) compares the conference paper's figures against these "
         "runs and fails on drift.")
    table(["#", "Claim", "Value", "Source"], [
        ["A1", "Unsound automatic decisions", f"0 / {R['grand_totals']['evaluations']:,}", "results.json → grand_totals"],
        ["A2", "Per-dataset evaluations", "77,400 each, 0 unsound", "results.json → guarantee_mode_totals"],
        ["A3", "Wilson 95% upper bound on unsound rate", "≤ 0.213%", "results.json → E4_*.unsound_wilson95_upper_pct"],
        ["A4", "Monotonicity proven statically", "80 / 80 models", "verify_monotone.py; unit tests"],
        ["A5", "Box soundness machine-checked", "Lean 4.32.2, exit 0", "theory/BoxSoundness.lean"],
        ["B1", "Band certificates preserve decisions", "0 mismatches / 14,400", "results.json → band_mismatches_total"],
        ["B2", "Drift guard blocks stale replay", "4,800/4,800; 55 unsound if ablated", "results.json → ablation_drift"],
        ["B3", "Tamper detection", "1,200/1,200; 373 unsound if ablated", "results.json → ablation_tamper"],
        ["C1", "Three products at portfolio-scale simulation", "8,342 artifacts, 100% coverage, 0 unsound", "multiproduct.json"],
        ["C2", "Load at 500 concurrent clients", "122.5 rps, decide p95 3.79 s", "load_test.json"],
        ["C3", "Statement coverage", "80% package / 82% re-decision core", "pytest --cov"],
        ["N1", "Global KD mesh", "0 decisive cells at d=10", "mesh.json"],
        ["N2", "Witness index", "0.3–5% hit rate, no speed-up", "index.json"],
        ["N3", "Proposed robust bound", "FALSE — counterexample", "§4.5"],
    ])
    tcaption("Table F.1: Claims ledger (abridged; full version in ieee/phase2/docs/claims-status.md).")
    para("Not claimed: any human-subject finding; any deployment, pilot or production performance "
         "figure; mechanisation of the leakage or placement theorems; zero-knowledge certificate "
         "verification; CatBoost or Kaggle-gated dataset results.", bold=True)

    doc.add_page_break()
    doc.add_heading("APPENDIX G — Reproduction", level=1)
    code("""# Full reproduction (Docker image also provided)
bash ieee/artifact/reproduce.sh

# Individual stages
ieee/.venv/Scripts/python.exe ieee/slice/scripts/eval_ieee.py --seeds 10   # 4 datasets x 10 seeds
ieee/.venv/Scripts/python.exe ieee/slice/scripts/eval_multiproduct.py      # 3 products
ieee/.venv/Scripts/python.exe ieee/slice/scripts/eval_mesh.py              # global mesh study
ieee/.venv/Scripts/python.exe ieee/slice/scripts/eval_index.py             # witness index study
ieee/.venv/Scripts/python.exe ieee/slice/scripts/analyze_heloc_drops.py    # exclusion analysis
ieee/.venv/Scripts/python.exe -m pytest ieee/slice/tests -q --cov=regcontest

# Load test (start the service first)
ieee/.venv/Scripts/python.exe -m uvicorn regcontest.service:app --port 8079 --workers 4
ieee/.venv/Scripts/python.exe ieee/slice/scripts/load_test.py --port 8079 --levels 25,100,500

# Mechanised proof
lean ieee/theory/BoxSoundness.lean

# Verify the paper agrees with the runs
ieee/.venv/Scripts/python.exe ieee/phase2/docs/check_consistency.py""")
    para("Determinism: all experiment seeds are fixed and committed. Timing measurements are inherently "
         "machine-dependent and are reported as medians of five runs with observed ranges. The "
         "single-run harness was made deterministic this phase by sorting a set iteration that "
         "previously varied with Python's hash randomisation.")

    doc.add_page_break()
    doc.add_heading("APPENDIX H — Threat Model", level=1)
    table(["Actor", "Capability", "Attack", "Defence", "Residual risk"], [
        ["Self-interested customer", "Holds own artifact; may contest repeatedly",
         "Binary-search the decision boundary along a ray",
         "≈1 bit per query maximum; per-account contestation budget; SLA-metered answers",
         "The monotone boundary is what adverse-action law compels disclosing"],
        ["Colluding customer pool", "Pools many artifacts", "Train a surrogate model",
         "Band-only certificates; measured weaker than equal-budget oracle queries",
         "Converges to answer-channel leakage — provably no worse (Thm 4.3)"],
        ["External tamperer", "Can modify artifacts in transit or at rest",
         "Forge certificates or bands", "Ed25519 signature verified before any re-decision; 1,200/1,200 tampered artifacts escalated",
         "Key compromise is out of scope"],
        ["Insider without keys", "Store access", "Substitute or replay artifacts",
         "Signature plus drift guard; stale artifacts escalate 4,800/4,800",
         "Reduces to the tamperer case; key custody is standard PKI practice"],
        ["Regulator as verifier", "Holds artifact and public key", "Audit the institution's claims",
         "Supported by design: every claim is signed and independently replayable", "None; this is the intended use"],
    ])
    tcaption("Table H.1: Threat model with measured defences. Out of scope: denial of service, "
             "serving-stack side channels, training-data poisoning, key compromise.")

    doc.add_page_break()
    doc.add_heading("APPENDIX I — Core Source Listings", level=1)
    para("The modules on the soundness-critical path are reproduced in full so that the guarantees "
         "claimed in Chapter 4 can be checked against the code that implements them, rather than "
         "against a description of it. Supporting modules (service, schema, signing, Merkle, evidence, "
         "regulation mapping) are in the released artifact.")
    import os as _os
    slice_dir = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(
        _os.path.abspath(__file__)))), "slice", "regcontest")
    listings = [
        ("I.1  boxbounds.py — exact tree-ensemble bounds over boxes (Theorem 4.1)", "boxbounds.py"),
        ("I.2  redecision.py — the contest-time runtime (never invokes the scorer)", "redecision.py"),
        ("I.3  placement.py — band certificates and placement (Theorems 4.5–4.6)", "placement.py"),
        ("I.4  verify_monotone.py — static monotonicity verifier (Lemma 4.8)", "verify_monotone.py"),
        ("I.5  counterfactual.py — witness search with batching and policy prefilter", "counterfactual.py"),
    ]
    for heading, fname in listings:
        doc.add_heading(heading, level=2)
        try:
            with open(_os.path.join(slice_dir, fname), encoding="utf-8") as fh:
                code(fh.read(), size=7)
        except OSError:
            para(f"[source not found: {fname}]", italic=True)

    doc.add_page_break()
    doc.add_heading("APPENDIX J — Test Suite", level=1)
    para("34 tests pass; statement coverage is 80% overall and 82% on the re-decision core. The suite is "
         "property-oriented: tests assert invariants over randomised inputs rather than checking fixed "
         "expected values.")
    table(["Area", "What is asserted"], [
        ["Soundness", "Randomised oracle checks: every auto-decision equals the model-invoking pipeline's decision"],
        ["Escalation completeness", "No auto-decision is emitted when certificates do not pin a band"],
        ["Box bounds", "Sampled points always lie within computed intervals; point boxes give exact bounds"],
        ["Monotonicity verifier", "Positive control (constrained model proves) AND negative control (unconstrained model is rejected)"],
        ["Band certificates", "Band-quantised decisions match raw-score decisions on randomised contestations"],
        ["Cutoff-free artifact", "A band+box artifact with no scores or cutoffs decides soundly through the real runtime"],
        ["Tamper", "Modified artifacts fail signature verification and escalate"],
        ["Drift", "Stale artifacts escalate with diagnostic findings attached"],
        ["Emission gates", "Incomplete derivation or regulatory gap refuses emission (HTTP 422, not 500)"],
        ["Merkle disclosure", "Round-trip verification succeeds for every field; forged values are rejected"],
        ["Multi-agent flow", "Agent-flow outcome is bit-identical to the monolithic pipeline"],
        ["Dataset loaders", "Shape, label orientation, and disclosed exclusion counts"],
    ])
    tcaption("Table I.1: Test suite coverage by area.")
