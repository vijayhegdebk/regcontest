import React from "react";
import { PageHead, Badge } from "../lib/ui.jsx";

function Cmd({ children }) {
  return (
    <pre style={{
      background: "#0E1320", color: "#E6E9F2", padding: "14px 16px", borderRadius: 10,
      overflowX: "auto", margin: "10px 0 0", fontFamily: "var(--mono)", fontSize: 12.5, lineHeight: 1.6,
      boxShadow: "var(--shadow-md)", whiteSpace: "pre",
    }}>{children}</pre>
  );
}

function Step({ id, n, title, badge, children, cmd }) {
  return (
    <section id={id} style={{ scrollMarginTop: 80 }} className="card">
      <div className="card-head">
        <h3><span style={{ color: "var(--accent)", fontFamily: "var(--mono)", marginRight: 8 }}>{n}</span>{title}</h3>
        {badge}
      </div>
      <div className="card-pad">
        <div className="muted" style={{ fontSize: 14.5 }}>{children}</div>
        {cmd && <Cmd>{cmd}</Cmd>}
      </div>
    </section>
  );
}

export default function Execution() {
  return (
    <div>
      <PageHead eyebrow="Execution" title="Reproduce everything"
        lead="Every result in this portal is reproducible from the repo. Commands assume the repo root unless noted. The Python steps use the vertical-slice virtual environment." />

      <div className="grid" style={{ gap: 18 }}>
        <Step id="setup" n="01" title="Environment"
          badge={<Badge tone="info">Python · venv</Badge>}
          cmd={`# activate the vertical-slice venv (Windows PowerShell)
regcontest-vertical-slice\\.venv\\Scripts\\Activate.ps1
# or call its python directly:
regcontest-vertical-slice/.venv/Scripts/python.exe --version`}>
          The Python tooling (numpy, scipy, scikit-learn, xgboost) lives in the vertical-slice venv. The portal
          (Node) is separate — see <strong>This portal</strong> below.
        </Step>

        <Step id="data" n="02" title="Data pipeline"
          badge={<Badge tone="acc">data/</Badge>}
          cmd={`# 1. enhanced synthetic dataset (stdlib only)
python data/generate.py --n 8000 --seed 7

# 2. map the real Kaggle dataset onto our schema (enhances only 2 fields)
python data/external/adapter_kaggle_loan.py \\
  --in data/kaggle/loan_approval_dataset.csv \\
  --out data/external/applications_real_mapped.csv

# 3. statistical fidelity + recalibration (needs venv: numpy/scipy)
regcontest-vertical-slice/.venv/Scripts/python.exe data/validate_fidelity.py
regcontest-vertical-slice/.venv/Scripts/python.exe data/recalibrate.py

# 4. Axis-A model comparison on real and synthetic data (needs venv: sklearn/xgboost)
regcontest-vertical-slice/.venv/Scripts/python.exe data/model_comparison.py --csv data/external/applications_real_mapped.csv
regcontest-vertical-slice/.venv/Scripts/python.exe data/model_comparison.py --csv data/samples/applications_v2.csv`}>
          Produces <code>fidelity_results.json</code>, <code>recalibration_results.json</code>, and
          <code> model_comparison_real/synth.json</code> — the files the Results pages read.
        </Step>

        <Step id="eval" n="03" title="Evaluation harness (E1–E5)"
          badge={<Badge tone="acc">vertical slice</Badge>}
          cmd={`# from the vertical-slice folder
cd regcontest-vertical-slice
.venv/Scripts/python.exe scripts/eval.py        # writes eval_results.json
# optional: train the monotone XGBoost model first
.venv/Scripts/python.exe scripts/train_xgb.py`}>
          Emits the real overhead / soundness / escalation / §6-coverage numbers shown on the
          <strong> Evaluation</strong> results page. No numbers are hand-entered.
        </Step>

        <Step id="portal" n="04" title="This portal"
          badge={<Badge tone="info">Node · Vite</Badge>}
          cmd={`cd webapp
npm install
npm run dev      # http://localhost:5180  (auto-syncs repo docs + results first)
npm run build    # static bundle in webapp/dist`}>
          The portal mirrors every repo <code>.md</code> and the result JSON on each run, and re-syncs live
          when files change during <code>npm run dev</code>. Add a document anywhere in the repo and it appears
          in the Docs tree automatically.
        </Step>
      </div>
    </div>
  );
}
