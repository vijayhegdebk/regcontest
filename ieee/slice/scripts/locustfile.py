"""Locust load profile for the sustained-load claim (claims audit item #5/#18).

Run (server first):
    python -m uvicorn regcontest.service:app --port 8000
    locust -f scripts/locustfile.py --host http://127.0.0.1:8000 \
        --headless -u 100 -r 10 -t 30m --csv load_results

Until this has actually been run for the stated duration, decks must say
"single-process eval" — never "validated under load".
"""

from __future__ import annotations
import random

from locust import HttpUser, between, task


def _application(rng: random.Random) -> dict:
    income = rng.uniform(25000, 225000)
    return {
        "monthly_income": round(income, 2),
        "existing_emi_monthly": round(max(0, rng.gauss(0.22, 0.12)) * income, 2),
        "requested_emi": round(rng.uniform(0.10, 0.35) * income, 2),
        "cibil_score": min(900, max(300, rng.gauss(720, 60))),
        "employment_tenure_months": max(0, rng.gauss(36, 24)),
        "subject_ref": f"load_{rng.randrange(10**9)}",
    }


class Customer(HttpUser):
    wait_time = between(0.1, 1.0)

    def on_start(self):
        self.rng = random.Random()
        self.decisions = []  # (decision_id, inputs) of rejections to contest

    @task(5)
    def decide(self):
        r = self.client.post("/v1/decide", json=_application(self.rng))
        if r.status_code == 200:
            body = r.json()
            if body["decision"] == "rejected" and len(self.decisions) < 50:
                art = body["artifact"]
                self.decisions.append((art["decision_id"], art["inputs"]))

    @task(2)
    def contest(self):
        if not self.decisions:
            return
        decision_id, inputs = self.rng.choice(self.decisions)
        self.client.post("/v1/contest", json={
            "decision_id": decision_id,
            "proposed_changes": [{
                "feature": "existing_emi_monthly",
                "to": round(inputs["existing_emi_monthly"] * self.rng.uniform(0.3, 0.9), 2),
            }],
        })

    @task(1)
    def verify(self):
        if not self.decisions:
            return
        decision_id, _ = self.rng.choice(self.decisions)
        self.client.post(f"/v1/artifacts/{decision_id}/verify")
