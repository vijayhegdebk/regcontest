# Data card — IEEE-track datasets

| Dataset | Rows | Source | License / terms | Redistribution |
|---|---|---|---|---|
| synthetic | generated | `regcontest/synthetic.py` (disclosed generator, seeded) | n/a | generator ships with the artifact |
| german.data | 1,000 | UCI Statlog (German Credit), archive.ics.uci.edu | UCI citation terms (CC BY 4.0) | file may ship; downloader included |
| heloc.csv | 10,459 | FICO HELOC (Explainable ML Challenge), obtained via the `csinva/imodels-data` research mirror | FICO data-usage agreement restricts redistribution | **not shipped** — `download.sh` fetches it; users should also register with FICO |
| taiwan.csv | 30,000 | UCI "default of credit card clients" (Yeh & Lien 2009), converted from the UCI xls | UCI citation terms (CC BY 4.0) | downloader included; demographics (SEX/EDUCATION/MARRIAGE/AGE) are never monotone-directional by design |

## Preprocessing (exactly what the loaders do)

- **German:** 21 whitespace-separated fields; ordinal encodings for savings
  (A61–A65 → 1,2,3,4,0), employment (A71–A75 → 0–4), checking (A11–A14 →
  1,2,3,0; NOT monotone). Label: 1 = good → approvable. 10 numeric model
  features of 20 raw attributes; F_mu = {duration −, amount −, installment
  rate −, savings +, employment +} (5/20 raw, 5/10 modeled).
- **HELOC:** all 23 features numeric. Rows that are all −9 (no bureau record)
  dropped; rows with any special value (−7/−8/−9) inside the 10 selected F_mu
  features dropped and **counted** (reported in results.json); specials in
  non-F_mu features pass through to the unconstrained part of the model.
  Label: RiskPerformance 1 = "Bad" (imodels encoding; matches FICO's published
  5,459/5,000 class split) → approvable = complement. Direction sanity check
  asserted in the loader (goods have higher ExternalRiskEstimate).
- **Cutoffs:** per seed, approve = 55th / review = 40th percentile of train
  scores (decision-band construction disclosed; no tuning against results).

## Known limitations

- Kaggle-gated datasets (Give Me Some Credit, Lending Club) are NOT included:
  they require authenticated download; the harness has no Kaggle credentials.
  This is a disclosed gap, not an oversight.
- The HELOC mirror is a research copy; the canonical source is FICO's portal.
