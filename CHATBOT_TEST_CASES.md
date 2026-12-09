# NOTE: written for production use; not built in the authoring sandbox (no Docker there), so build it once to verify.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 GLUCOCARE_ENV=production PORT=8000

# xgboost needs the OpenMP runtime, which the slim image does not ship
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
RUN useradd --create-home --uid 10001 app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=app:app glucocare ./glucocare
COPY --chown=app:app models ./models
COPY --chown=app:app wsgi.py .

USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4).status == 200 else 1)"

# Sessions are stateless encrypted cookies, so several workers are safe. No access log: keeps IPs out of logs.
CMD ["gunicorn", "--workers", "2", "--threads", "4", "--bind", "0.0.0.0:8000", "--timeout", "30", "wsgi:app"]
