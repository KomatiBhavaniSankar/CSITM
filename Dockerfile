FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    DATA_DIR=/data \
    TZ=Asia/Kolkata \
    PORT=8007 \
    WEB_CONCURRENCY=1

WORKDIR /srv
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app ./app

# The app runs as a non-root user (uid 10001). /data holds content.json, admins.json and
# (local mode) uploads/. The start script fixes ownership of /data first, so volumes created
# by an older root-run version of the site keep working, then drops to that user.
RUN useradd --system --uid 10001 --home /srv csitm \
 && mkdir -p /data/uploads && chown -R csitm:csitm /data \
 && printf '%s\n' \
    '#!/bin/sh' \
    'set -e' \
    'if [ "$(id -u)" = "0" ]; then' \
    '  mkdir -p /data/uploads' \
    '  chown -R 10001:10001 /data' \
    '  exec setpriv --reuid=10001 --regid=10001 --init-groups "$@"' \
    'fi' \
    'exec "$@"' > /usr/local/bin/start.sh \
 && chmod 755 /usr/local/bin/start.sh \
 && command -v setpriv
VOLUME /data
EXPOSE 8007

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import os,urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ.get(\"PORT\",\"8007\")}/healthz', timeout=4)" || exit 1

# Keep WEB_CONCURRENCY=1: admin sign-in codes are held in memory by one process.
ENTRYPOINT ["/usr/local/bin/start.sh"]
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT} --workers ${WEB_CONCURRENCY} --proxy-headers --forwarded-allow-ips='*'"]
