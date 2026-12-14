# Python 3.12 from Docker Hub, with Chromium installed by Playwright itself (2026-12-14).
# The image used to be mcr.microsoft.com/playwright/python:v1.60.0-noble, but Railway's builders
# could not reach mcr.microsoft.com (connection reset, three builds in a row) while every other
# registry worked. The Chromium build is the one pinned by playwright==1.60.0 in requirements.txt.
FROM python:3.12-slim-bookworm

# FFmpeg + build tools (PyAV / faster-whisper for YouTube ingestion)
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg gcc g++ && rm -rf /var/lib/apt/lists/*

WORKDIR /app
ENV PYTHONUNBUFFERED=1 PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

# requirements.lock.txt is the fully pinned resolution of requirements.txt (uv pip compile, Linux
# x86_64, Python 3.12). Installing the lock keeps a new transitive release from breaking the
# build. The 2026-09-28 failures were PyPI read timeouts on the builder (pip then reports "no versions"),
# hence the long timeout and retries.
# Regenerate after editing requirements.txt:
#   uv pip compile requirements.txt --python-version 3.12 --python-platform x86_64-manylinux_2_28 --no-header -o requirements.lock.txt
COPY requirements.txt requirements.lock.txt ./
RUN pip install --no-cache-dir --timeout 60 --retries 10 -r requirements.lock.txt

# Chromium (and its headless shell) plus the system libraries it needs, for page reading and Reddit.
RUN python -m playwright install --with-deps chromium && rm -rf /var/lib/apt/lists/*

COPY . .

EXPOSE 8000
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
