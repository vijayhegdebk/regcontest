# RegContest vertical slice — the commands the decks promise.
# On Windows without make: run the python commands directly.

PY ?= python

.PHONY: demo eval eval-recourse test train serve load

demo:
	$(PY) scripts/demo.py

eval:
	$(PY) scripts/eval.py

eval-recourse:
	$(PY) scripts/eval_recourse.py

test:
	$(PY) -m pytest -q

train:
	$(PY) scripts/train_xgb.py

serve:
	$(PY) -m uvicorn regcontest.service:app --host 127.0.0.1 --port 8000

# Requires `pip install locust` and a running server (make serve).
load:
	locust -f scripts/locustfile.py --host http://127.0.0.1:8000 \
	  --headless -u 100 -r 10 -t 30m
