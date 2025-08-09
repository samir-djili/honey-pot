FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app

# Copy common logging module and specs for potential future validation
COPY ../../common /app/common
COPY server.py /app/server.py

# Copy requirements root (installed minimal subset)
COPY ../../requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

EXPOSE 3306 5432

USER nobody
CMD ["python", "server.py"]
