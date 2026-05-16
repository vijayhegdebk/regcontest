# `code/`

The reference implementation of RegContest.

## Status

🚧 Not yet started. Will be built in Phase 2 of the 24-week plan (weeks 5–12).

## Planned structure

```
code/
├── regcontest/             # The library
│   ├── __init__.py
│   ├── schema/             # Pydantic models for the artifact
│   ├── manifest/           # Use-case manifest loader and validator
│   ├── policy/             # OPA/Rego policy engine wrapper
│   ├── counterfactual/     # CF generation (DiCE adapter for XGBoost)
│   ├── causal/             # Causal derivation tree builder
│   ├── appeal/             # Appeal path composer
│   ├── runtime/            # Decisioning orchestrator + assembler + signer
│   ├── redecisioning/      # The runtime that processes contestations
│   └── api/                # FastAPI app exposing /decisions and /contestations
├── tests/                  # pytest tests
└── datasets/               # Dataset generation scripts (data itself is gitignored)
```

## Planned stack

- Python 3.11+
- FastAPI for the HTTP layer
- Pydantic for the schema models
- XGBoost for the underlying credit model
- DiCE-ML for counterfactual generation
- Open Policy Agent (Rego) for the policy engine
- Ed25519 (via cryptography library) for signing
- PostgreSQL for the decision index; local filesystem for the artifact store in dev
- pytest for tests

## When this is built

Phase 2, weeks 5–12. The acceptance criterion is: a stranger clones the repo, runs `make demo`, and sees an end-to-end decision → artifact → contestation → re-decision flow within 5 minutes.

## What NOT to build here

- A UI. The UI lives in `ui/`.
- A bank integration. The reference implementation talks to mocks for the model registry, audit log, and customer notification.
- A drift detection pipeline. That is v2.
