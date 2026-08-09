#!/usr/bin/env bash
# Dataset downloader — the artifact never redistributes licensed data.
set -e
DIR="${1:-.}"
mkdir -p "$DIR"
echo "-> German Credit (UCI Statlog)"
curl -sL -o "$DIR/german.data" \
  "https://archive.ics.uci.edu/ml/machine-learning-databases/statlog/german/german.data"
echo "-> FICO HELOC (research mirror; see DATA_CARD.md for license terms)"
curl -sL -o "$DIR/heloc.csv" \
  "https://raw.githubusercontent.com/csinva/imodels-data/master/data_cleaned/fico.csv"
echo "-> UCI Taiwan default of credit card clients"
curl -sL -o "$DIR/taiwan.xls" \
  "https://archive.ics.uci.edu/ml/machine-learning-databases/00350/default%20of%20credit%20card%20clients.xls"
python - "$DIR" <<'PYEOF'
import sys, pandas as pd
d = sys.argv[1]
pd.read_excel(f"{d}/taiwan.xls", header=1).drop(columns=["ID"]).to_csv(f"{d}/taiwan.csv", index=False)
PYEOF
wc -l "$DIR/german.data" "$DIR/heloc.csv" "$DIR/taiwan.csv"
