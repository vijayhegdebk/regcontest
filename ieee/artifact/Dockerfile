FROM python:3.10-slim

WORKDIR /work
COPY slice/ ./slice/
COPY data/download.sh ./data/download.sh
COPY artifact/reproduce.sh ./reproduce.sh

# pytest-cov added: reproduce.sh reports statement coverage. It was previously
# absent, so that step could only ever have failed inside the image.
RUN pip install --no-cache-dir pydantic cryptography fastapi uvicorn numpy \
    xgboost scikit-learn pytest pytest-cov pandas scipy lightgbm dice-ml requests

# Fetch public datasets (German Credit; HELOC via research mirror — see
# data/DATA_CARD.md for license terms; register with FICO for canonical access)
RUN bash ./data/download.sh ./data

CMD ["bash", "./reproduce.sh"]
