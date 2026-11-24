"""IEEE-track dataset loaders — German Credit (UCI Statlog) and FICO HELOC.

Each loader returns a DatasetSpec + numeric matrix. The framework's manifest
abstraction is reused unchanged: only the F_mu subset of features carries a
monotone constraint; the model may use the remaining features unconstrained,
because the re-decidable region test escalates any contestation touching a
non-F_mu feature. |F_mu| / |features| is therefore itself a measured coverage
result, not an assumption.

Data provenance (see ieee/data/DATA_CARD.md):
  german.data — UCI Statlog German Credit, 1000 rows, CC-BY-like UCI terms.
  heloc.csv   — FICO HELOC (xML Challenge) via the imodels-data mirror.
                FICO's license restricts redistribution; the repo ships a
                downloader, never the data. Special values (-7/-8/-9) are
                dropped ONLY where they fall inside a selected F_mu feature
                (counted and disclosed); elsewhere they pass through to the
                unconstrained part of the model.
"""

from __future__ import annotations
import csv
import os
from dataclasses import dataclass, field
from typing import Dict, List

import numpy as np


@dataclass
class DatasetSpec:
    name: str
    features: List[str]                 # numeric model features, in column order
    dirs: Dict[str, int]                # F_mu subset -> +1 / -1
    actionable: List[str]               # subset of F_mu a customer can act on
    n_raw_attributes: int               # attributes in the source data (coverage base)
    rows_dropped_specials: int = 0
    notes: str = ""

    @property
    def f_mu(self):
        return set(self.dirs)


# ---------------------------------------------------------------- German ----

_SAVINGS = {"A61": 1, "A62": 2, "A63": 3, "A64": 4, "A65": 0}   # A65 = none/unknown
_EMPLOY = {"A71": 0, "A72": 1, "A73": 2, "A74": 3, "A75": 4}
_CHECKING = {"A11": 1, "A12": 2, "A13": 3, "A14": 0}            # ordinal-coded, NOT monotone


def load_german(path: str):
    feats = ["duration_months", "credit_amount", "installment_rate_pct",
             "savings_level", "employment_level", "age_years",
             "residence_since", "existing_credits", "num_liable", "checking_level"]
    dirs = {"duration_months": -1, "credit_amount": -1, "installment_rate_pct": -1,
            "savings_level": +1, "employment_level": +1}
    X, y = [], []
    with open(path) as fh:
        for line in fh:
            t = line.split()
            if len(t) != 21:
                continue
            X.append([float(t[1]), float(t[4]), float(t[7]),
                      float(_SAVINGS[t[5]]), float(_EMPLOY[t[6]]), float(t[12]),
                      float(t[10]), float(t[15]), float(t[17]),
                      float(_CHECKING[t[0]])])
            y.append(1 if t[20] == "1" else 0)   # 1 = good credit -> approvable
    spec = DatasetSpec(
        name="german", features=feats, dirs=dirs,
        actionable=["credit_amount", "duration_months", "installment_rate_pct"],
        n_raw_attributes=20,
        notes="5 of 20 raw attributes are monotone-directional (F_mu); "
              "categoricals (purpose, housing, ...) are outside the region by construction.")
    return spec, np.array(X, dtype=float), np.array(y, dtype=int)


# ----------------------------------------------------------------- HELOC ----

_HELOC_DIRS = {
    "ExternalRiskEstimate": +1,
    "AverageMInFile": +1,
    "NumSatisfactoryTrades": +1,
    "PercentTradesNeverDelq": +1,
    "MSinceMostRecentInqexcl7days": +1,
    "NumInqLast6M": -1,
    "NumTradesOpeninLast12M": -1,
    "NetFractionRevolvingBurden": -1,
    "NumBank2NatlTradesWHighUtilization": -1,
    "PercentTradesWBalance": -1,
}


def _load_heloc_retained(header, body):
    """HELOC with every row kept and missingness made explicit. See load_heloc."""
    feats = header[:-1]
    fidx = {f: i for i, f in enumerate(feats)}

    raw, y = [], []
    for r in body:
        vals = [float(v) for v in r[:-1]]
        if all(v == -9 for v in vals):
            # No bureau record on ANY attribute: there is nothing to model and
            # nothing to contest. Still excluded, and counted separately.
            continue
        raw.append(vals)
        y.append(0 if r[-1].strip() == "1" else 1)
    raw = np.array(raw, dtype=float)
    y = np.array(y, dtype=int)

    # Median of observed (non-special) values, per monotone feature.
    mu_feats = [f for f in _HELOC_DIRS if f in fidx]
    cols, dirs = [], {}
    for f in feats:
        j = fidx[f]
        col = raw[:, j].copy()
        if f in _HELOC_DIRS:
            miss = col < 0
            if miss.any():
                observed = col[~miss]
                col[miss] = float(np.median(observed)) if observed.size else 0.0
            cols.append((f, col, miss))
            dirs[f] = _HELOC_DIRS[f]
        else:
            cols.append((f, col, None))

    out_feats, out_cols = [], []
    for f, col, miss in cols:
        out_feats.append(f)
        out_cols.append(col)
    for f, col, miss in cols:
        if miss is not None and miss.any():
            out_feats.append(f + "__missing")
            out_cols.append(miss.astype(float))

    X = np.column_stack(out_cols)
    n_ind = len(out_feats) - len(feats)

    good = X[y == 1, fidx["ExternalRiskEstimate"]].mean()
    bad = X[y == 0, fidx["ExternalRiskEstimate"]].mean()
    assert good > bad, "HELOC label orientation check failed (retained variant)"

    spec = DatasetSpec(
        name="heloc_retained", features=out_feats, dirs=dirs,
        actionable=["NetFractionRevolvingBurden", "NumInqLast6M", "PercentTradesWBalance"],
        n_raw_attributes=23, rows_dropped_specials=len(body) - len(raw),
        notes=(f"All rows retained except {len(body) - len(raw)} with no bureau record at "
               f"all. Special codes inside F_mu are median-imputed and flagged by "
               f"{n_ind} '__missing' indicators, which are NON-monotone by design: "
               "dominance certificates cannot serve them, box certificates can."))
    return spec, X, y


def load_heloc(path: str, retain_specials: bool = False):
    """FICO HELOC.

    `retain_specials=False` (default, and what the headline results use) drops
    rows carrying a special code (-7/-8/-9) inside a monotone feature. That is
    32.2% of the dataset and the excluded group is predominantly thin-file, so
    the retained population is not the portfolio.

    `retain_specials=True` keeps every row instead, by making missingness
    explicit rather than pretending it is a small negative number:

      * each affected monotone feature has its special codes replaced by the
        median of its observed values, so the monotone direction still means
        what it says (a special code is NOT "a very bad score");
      * a companion `<feature>__missing` indicator carries the fact that the
        value was absent.

    The indicators are deliberately left OUT of F_mu. Missingness has no
    monotone approval direction, and inventing one would be exactly the kind of
    unjustified assumption the box construction exists to avoid. Dominance
    certificates therefore cannot serve these rows at all -- but box
    certificates can, because they need no monotonicity. This variant is how
    that claim gets tested on the population it matters for.
    """
    with open(path) as fh:
        rows = list(csv.reader(fh))
    header, body = rows[0], rows[1:]
    if retain_specials:
        return _load_heloc_retained(header, body)
    feats = header[:-1]
    fidx = {f: i for i, f in enumerate(feats)}
    mu_idx = [fidx[f] for f in _HELOC_DIRS]

    X, y, dropped = [], [], 0
    for r in body:
        vals = [float(v) for v in r[:-1]]
        if all(v == -9 for v in vals):          # no bureau record at all
            dropped += 1
            continue
        if any(vals[i] < 0 for i in mu_idx):    # special code inside F_mu
            dropped += 1
            continue
        X.append(vals)
        # imodels encoding: RiskPerformance 1 == "Bad" (5459 of 10459, matching
        # FICO's published class counts) -> approvable label is the complement.
        y.append(0 if r[-1].strip() == "1" else 1)
    X = np.array(X, dtype=float)
    y = np.array(y, dtype=int)

    # Direction sanity check: ExternalRiskEstimate must be higher for goods.
    good_mean = X[y == 1, fidx["ExternalRiskEstimate"]].mean()
    bad_mean = X[y == 0, fidx["ExternalRiskEstimate"]].mean()
    assert good_mean > bad_mean, "HELOC label orientation check failed"

    spec = DatasetSpec(
        name="heloc", features=feats, dirs=dict(_HELOC_DIRS),
        actionable=["NetFractionRevolvingBurden", "NumInqLast6M", "PercentTradesWBalance"],
        n_raw_attributes=23, rows_dropped_specials=dropped,
        notes="10 of 23 features monotone-directional; rows with special codes "
              "(-7/-8/-9) inside F_mu dropped and counted.")
    return spec, X, y


# ----------------------------------------------------------------- Taiwan ----

_TAIWAN_DIRS = {
    "LIMIT_BAL": +1,        # granted limit reflects assessed creditworthiness
    "PAY_0": -1,            # repayment status: higher = more months delayed
    "PAY_2": -1,
    "PAY_3": -1,
    "PAY_AMT1": +1,         # recent repayment amounts
    "PAY_AMT2": +1,
    "PAY_AMT3": +1,
}


def load_taiwan(path: str):
    import csv as _csv
    with open(path) as fh:
        rows = list(_csv.reader(fh))
    header, body = rows[0], rows[1:]
    label_col = header.index("default payment next month")
    feats = [h for i, h in enumerate(header) if i != label_col]
    fidx = [i for i in range(len(header)) if i != label_col]
    X = np.array([[float(r[i]) for i in fidx] for r in body], dtype=float)
    y = np.array([1 - int(r[label_col]) for r in body], dtype=int)   # approvable = no default
    spec = DatasetSpec(
        name="taiwan", features=feats, dirs=dict(_TAIWAN_DIRS),
        actionable=["PAY_AMT1", "PAY_AMT2", "PAY_AMT3"],
        n_raw_attributes=23,
        notes="UCI default-of-credit-card-clients (Taiwan, 30k). 7 of 23 features "
              "monotone-directional; demographics (SEX/EDUCATION/MARRIAGE/AGE) are "
              "never in F_mu by design.")
    return spec, X, y


# ------------------------------------------------------------- synthetic ----

def load_synthetic(n: int = 4000, seed: int = 7):
    from .config import FEATURES, MONOTONE_DIRECTIONS, ACTIONABLE_FEATURES
    from .features import derive_features, foir
    from .synthetic import generate

    apps = generate(n=n, seed=seed)
    X, y = [], []
    for a in apps:
        x = derive_features(a)
        latent = (1.2 * (x["monthly_income"] - 60000) / 40000
                  - 1.0 * (x["existing_emi_monthly"] - 15000) / 10000
                  - 0.8 * (x["requested_emi"] - 12000) / 8000
                  + 1.5 * (x["cibil_score"] - 720) / 60
                  + 0.6 * (x["employment_tenure_months"] - 36) / 24)
        X.append([float(x[f]) for f in FEATURES])
        y.append(int(foir(x) <= 0.50 and latent > 0.0))
    spec = DatasetSpec(
        name="synthetic", features=list(FEATURES), dirs=dict(MONOTONE_DIRECTIONS),
        actionable=list(ACTIONABLE_FEATURES), n_raw_attributes=len(FEATURES),
        notes="disclosed synthetic generator (controlled condition); all features monotone.")
    return spec, np.array(X, dtype=float), np.array(y, dtype=int)


def load_all(data_dir: str):
    out = {}
    out["synthetic"] = load_synthetic()
    g = os.path.join(data_dir, "german.data")
    h = os.path.join(data_dir, "heloc.csv")
    t = os.path.join(data_dir, "taiwan.csv")
    if os.path.exists(g):
        out["german"] = load_german(g)
    if os.path.exists(h):
        out["heloc"] = load_heloc(h)
        # Same source file, every row retained, missingness explicit. Selected
        # with --datasets heloc_retained; not in the default set, so the
        # headline run is unchanged.
        out["heloc_retained"] = load_heloc(h, retain_specials=True)
    if os.path.exists(t):
        out["taiwan"] = load_taiwan(t)
    return out
