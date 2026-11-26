FROM python:3.12-slim-bookworm

ARG FASTAPI_COMMON_REF=develop

RUN apt-get update \
 && apt-get install -y --no-install-recommends git \
 && rm -rf /var/lib/apt/lists/* \
 && groupadd -g 1001 openg2p \
 && useradd -u 1001 -g openg2p -m openg2p

WORKDIR /app

# Framework (same pattern as consent-manager / partner-management).
RUN pip install --no-cache-dir \
    "git+https://github.com/openg2p/openg2p-fastapi-common@${FASTAPI_COMMON_REF}#subdirectory=openg2p-fastapi-common"

COPY backend /src/ibr
RUN pip install --no-cache-dir /src/ibr \
 && chown -R openg2p:openg2p /app /src/ibr

USER 1001

ENV PYTHONUNBUFFERED=1
ENV IBR_APP_HOST=0.0.0.0
ENV IBR_APP_PORT=8000
ENV IBR_NO_OF_WORKERS=2

# Migrate then serve. Failed migrate must crash the pod.
CMD python3 -m openg2p_ibr.main migrate && \
    gunicorn "openg2p_ibr.main:app" \
      --workers ${IBR_NO_OF_WORKERS} \
      --worker-class uvicorn.workers.UvicornWorker \
      --bind ${IBR_APP_HOST}:${IBR_APP_PORT} \
      --log-level info
