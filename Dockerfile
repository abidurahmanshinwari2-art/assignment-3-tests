FROM python:3.11-slim-bookworm

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
        chromium \
        chromium-driver \
        fonts-liberation \
        ca-certificates \
    && ln -sf "$(command -v chromium || command -v chromium-browser)" /usr/local/bin/chrome \
    && ln -sf "$(command -v chromedriver)" /usr/local/bin/chromedriver \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /tests
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY test_notes.py .

CMD ["pytest", "-v", "--junitxml=/results/junit.xml", "test_notes.py"]
