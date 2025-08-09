# Phase 1 SSH banner honeypot
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1
WORKDIR /app
COPY ../../requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && rm /tmp/requirements.txt
COPY . /app/containers/ssh-banner
RUN useradd -r -u 1001 honeypot && chown -R honeypot /app
USER honeypot
EXPOSE 2222
CMD ["python", "containers/ssh-banner/server.py"]
