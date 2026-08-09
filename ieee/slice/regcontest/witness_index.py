"""Warm-started witness index (Phase 7H+, decision-time latency).

The measured saturation point of the reference implementation is artifact
*generation*: counterfactual search walks a ray per actionable feature,
scoring the model at each step (E1: ~48 ms median of the ~85 ms overhead).
That cost is paid per decision, on the request path.

The index moves it offline. Built once per (model, manifest, cutoffs), it
stores, for a grid of quantised feature vectors, the minimal favourable step
along each actionable feature that reaches the approve cutoff. At decision
time a lookup returns a *candidate* witness; the assembler then verifies it
with a single model call before it may enter an artifact.

Soundness is unchanged and non-negotiable: a cached candidate is only ever a
hint. Every witness that reaches an artifact is verified at emission exactly
as before, so a stale or wrong index costs a fallback to full search, never a
false promise. This is a latency optimisation, not a new trust assumption.
"""

from __future__ import annotations
from typing import Dict, List, Optional, Tuple

import numpy as np


class WitnessIndex:
    def __init__(self, features: List[str], actionable: List[str],
                 dirs: Dict[str, int], bins: int = 8):
        self.features = list(features)
        self.actionable = list(actionable)
        self.dirs = dict(dirs)
        self.bins = bins
        self._edges: Dict[str, np.ndarray] = {}
        self._table: Dict[Tuple[int, ...], Dict[str, float]] = {}
        self.hits = 0
        self.misses = 0

    # ---------------------------------------------------------------- build
    def fit(self, X: np.ndarray, model, cutoffs: Dict[str, float],
            n_cells: int = 400, steps: int = 25, rng=None) -> "WitnessIndex":
        rng = rng or np.random.default_rng(0)
        fidx = {f: i for i, f in enumerate(self.features)}
        for f in self.features:
            qs = np.linspace(0, 1, self.bins + 1)[1:-1]
            self._edges[f] = np.quantile(X[:, fidx[f]], qs)
        ranges = {f: (float(np.quantile(X[:, fidx[f]], 0.02)),
                      float(np.quantile(X[:, fidx[f]], 0.98)))
                  for f in self.features}

        # representative point per sampled cell -> witness per actionable feature
        order = rng.permutation(len(X))[: n_cells * 4]
        seen = set()
        for ridx in order:
            row = X[ridx]
            key = self._key_row(row, fidx)
            if key in seen:
                continue
            seen.add(key)
            entry: Dict[str, float] = {}
            for f in self.actionable:
                lo_r, hi_r = ranges[f]
                target = hi_r if self.dirs[f] > 0 else lo_r
                grid = np.linspace(row[fidx[f]], target, steps)[1:]
                trial = np.tile(row, (len(grid), 1))
                trial[:, fidx[f]] = grid
                sc = model.batch(trial)
                ok = np.nonzero(sc >= cutoffs["approve"])[0]
                if len(ok):
                    entry[f] = float(grid[ok[0]])
            if entry:
                self._table[key] = entry
            if len(self._table) >= n_cells:
                break
        return self

    # --------------------------------------------------------------- lookup
    def _key_row(self, row: np.ndarray, fidx) -> Tuple[int, ...]:
        return tuple(int(np.searchsorted(self._edges[f], row[fidx[f]]))
                     for f in self.features)

    def key(self, x: Dict[str, float]) -> Tuple[int, ...]:
        return tuple(int(np.searchsorted(self._edges[f], float(x[f])))
                     for f in self.features)

    def candidates(self, x: Dict[str, float]) -> Optional[Dict[str, float]]:
        """O(1) lookup of candidate witness targets. None => index miss."""
        e = self._table.get(self.key(x))
        if e is None:
            self.misses += 1
            return None
        self.hits += 1
        return dict(e)

    @property
    def hit_rate(self) -> float:
        n = self.hits + self.misses
        return self.hits / n if n else 0.0

    def stats(self) -> Dict:
        return {"cells": len(self._table), "bins_per_feature": self.bins,
                "hits": self.hits, "misses": self.misses,
                "hit_rate": round(self.hit_rate, 4)}
