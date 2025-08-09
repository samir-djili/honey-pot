# Phase 1 HTTP facade honeypot
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1
WORKDIR /app
COPY ../../requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && rm /tmp/requirements.txt
COPY . /app/containers/http-facade
# Minimal user
RUN useradd -r -u 1001 honeypot && chown -R honeypot /app
USER honeypot
EXPOSE 8000
CMD ["python", "containers/http-facade/main.py"]
