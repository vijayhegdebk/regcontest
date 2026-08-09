"""Certificate placement (C2) and decision-bound certificates (C1) — IEEE track.

C2 — anchored-coverage placement. The decision-time point x* carries an exact
score, so it is a free anchor certificate: every certificate c added to the
artifact contributes the whole order-interval between c and x* to the
re-decidable region. Coverage of a set S is the union of per-certificate sets,
hence monotone submodular, and greedy selection is (1 - 1/e)-optimal for any
contestation distribution. `greedy_select` implements it against an observed
contestation sample; `uniform_lattice` is the unoptimised baseline.

C1 — decision-bound (band) certificates. A certificate needs to disclose only
which decision band its verified score falls in (reject / review / approve),
not the raw score: the re-decision rule compares bounds to the two cutoffs, and
quantising scores to band labels preserves every such comparison exactly
(Proposition B in the paper — checked empirically by `band_decide` agreement).
Band certificates therefore leak no more than the answers themselves.
"""

from __future__ import annotations
from typing import Dict, List, Optional, Sequence

import numpy as np

BAND_REJECT, BAND_REVIEW, BAND_APPROVE = 0, 1, 2


def band_of(score: float, cutoffs: Dict[str, float]) -> int:
    if score >= cutoffs["approve"]:
        return BAND_APPROVE
    if score >= cutoffs["review"]:
        return BAND_REVIEW
    return BAND_REJECT


def to_band_certs(certs: List[Dict], cutoffs: Dict[str, float]) -> List[Dict]:
    """Strip raw scores; keep only the band label (C1)."""
    return [{"cert_id": c["cert_id"], "point": dict(c["point"]),
             "band": band_of(c["score"], cutoffs)} for c in certs]


def _dominates(p: Dict[str, float], q: Dict[str, float], dirs: Dict[str, int]) -> bool:
    return all(p[f] * d >= q[f] * d - 1e-9 for f, d in dirs.items())


def band_decide(x_prime: Dict[str, float], band_certs: List[Dict],
                dirs: Dict[str, int]) -> Optional[str]:
    """Auto-decision from band certificates alone; None = escalate."""
    lower_rank, upper_rank = -1, 3
    for c in band_certs:
        if _dominates(x_prime, c["point"], dirs):
            lower_rank = max(lower_rank, c["band"])
        if _dominates(c["point"], x_prime, dirs):
            upper_rank = min(upper_rank, c["band"])
    if lower_rank == BAND_APPROVE:
        return "approved"
    if upper_rank == BAND_REJECT:
        return "rejected"
    if lower_rank >= BAND_REVIEW and upper_rank <= BAND_REVIEW:
        return "manual_review"
    return None


# ------------------------------------------------------------ candidates ----

def make_candidates(base: Dict[str, float], spec, ranges: Dict[str, tuple],
                    fracs: Sequence[float] = (0.15, 0.3, 0.5, 0.75, 1.0)) -> List[Dict]:
    """Candidate lattice points: favourable AND adverse moves on 1-2 actionable
    features (adverse-side certificates are what make rejections provable)."""
    dirs = spec.dirs
    cands = []

    def moved(f: str, frac: float) -> float:
        lo, hi = ranges[f]
        target = hi if dirs[f] > 0 else lo
        return round(base[f] + frac * (target - base[f]), 6)

    def moved_adverse(f: str, frac: float) -> float:
        lo, hi = ranges[f]
        target = lo if dirs[f] > 0 else hi
        return round(base[f] + frac * (target - base[f]), 6)

    acts = spec.actionable
    for f in acts:
        for frac in fracs:
            for mover in (moved, moved_adverse):
                p = {k: base[k] for k in dirs}
                p[f] = mover(f, frac)
                if p not in [c for c in cands]:
                    cands.append(p)
    for i, fa in enumerate(acts):
        for fb in acts[i + 1:]:
            for frac in fracs:
                p = {k: base[k] for k in dirs}
                p[fa], p[fb] = moved(fa, frac), moved(fb, frac)
                cands.append(p)
                q = {k: base[k] for k in dirs}
                q[fa], q[fb] = moved_adverse(fa, frac), moved_adverse(fb, frac)
                cands.append(q)
    # dedupe
    seen, out = set(), []
    for p in cands:
        key = tuple(sorted(p.items()))
        if key not in seen:
            seen.add(key)
            out.append(p)
    return out


def uniform_lattice(base: Dict[str, float], spec, ranges: Dict[str, tuple],
                    k: int) -> List[Dict]:
    """Deterministic evenly-spread lattice of k points (baseline placement):
    round-robin over single-feature and joint rays, alternating favourable and
    adverse, at evenly spaced fractions."""
    dirs = spec.dirs
    acts = spec.actionable
    rays = []
    for f in acts:
        rays.append(((f,), +1))
        rays.append(((f,), -1))
    rays.append((tuple(acts), +1))
    rays.append((tuple(acts), -1))
    pts, i = [], 0
    while len(pts) < k:
        ray, sign = rays[i % len(rays)]
        frac = (i // len(rays) + 1) / (k // len(rays) + 2)
        p = {kk: base[kk] for kk in dirs}
        for f in ray:
            lo, hi = ranges[f]
            fav = hi if dirs[f] > 0 else lo
            adv = lo if dirs[f] > 0 else hi
            target = fav if sign > 0 else adv
            p[f] = round(base[f] + frac * (target - base[f]), 6)
        if p not in pts:
            pts.append(p)
        i += 1
        if i > 20 * k:
            break
    return pts[:k]


def greedy_select(base: Dict[str, float], base_score: float,
                  cand_points: List[Dict], cand_scores: np.ndarray,
                  contest_sample: List[Dict], cutoffs: Dict[str, float],
                  dirs: Dict[str, int], k: int) -> List[Dict]:
    """Greedy (1-1/e) placement: maximise auto-decision coverage of the
    contestation sample. cert_base (the anchor x*) is always present."""
    chosen = [{"cert_id": "cert_base", "point": {f: base[f] for f in dirs},
               "score": round(float(base_score), 6)}]

    def coverage(certset: List[Dict]) -> int:
        from .certificates import score_bounds
        n = 0
        for xp in contest_sample:
            lo, up = score_bounds(xp, certset, dirs)
            if lo is not None and lo >= cutoffs["approve"]:
                n += 1
            elif up is not None and up < cutoffs["review"]:
                n += 1
            elif (lo is not None and up is not None
                  and lo >= cutoffs["review"] and up < cutoffs["approve"]):
                n += 1
        return n

    remaining = list(range(len(cand_points)))
    cur = coverage(chosen)
    for _ in range(k):
        best_gain, best_j = 0, None
        for j in remaining:
            trial = chosen + [{"cert_id": f"cert_g{j}", "point": cand_points[j],
                               "score": round(float(cand_scores[j]), 6)}]
            gain = coverage(trial) - cur
            if gain > best_gain:
                best_gain, best_j = gain, j
        if best_j is None:      # no marginal gain anywhere -> stop early
            break
        chosen.append({"cert_id": f"cert_g{best_j}", "point": cand_points[best_j],
                       "score": round(float(cand_scores[best_j]), 6)})
        remaining.remove(best_j)
        cur += best_gain
    return chosen
