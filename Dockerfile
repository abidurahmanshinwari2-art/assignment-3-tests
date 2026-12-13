FROM python:3.11-slim-bookworm

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    CHROME_VERSION=131.0.6778.85

RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates curl unzip \
        fonts-liberation \
        libasound2 libatk-bridge2.0-0 libatk1.0-0 libatspi2.0-0 \
        libcups2 libdbus-1-3 libdrm2 libgbm1 \
        libnspr4 libnss3 libpango-1.0-0 libcairo2 \
        libxcomposite1 libxdamage1 libxext6 libxfixes3 libxkbcommon0 \
        libxrandr2 libxshmfence1 libxss1 \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL -o /tmp/chrome.zip \
        "https://storage.googleapis.com/chrome-for-testing-public/${CHROME_VERSION}/linux64/chrome-linux64.zip" \
    && unzip -q /tmp/chrome.zip -d /opt \
    && rm -f /tmp/chrome.zip \
    && find /opt/chrome-linux64/locales -type f ! -name 'en-US.pak' -delete \
    && ln -sf /opt/chrome-linux64/chrome /usr/local/bin/chrome \
    && curl -fsSL -o /tmp/chromedriver.zip \
        "https://storage.googleapis.com/chrome-for-testing-public/${CHROME_VERSION}/linux64/chromedriver-linux64.zip" \
    && unzip -q /tmp/chromedriver.zip -d /opt \
    && ln -sf /opt/chromedriver-linux64/chromedriver /usr/local/bin/chromedriver \
    && chmod +x /opt/chrome-linux64/chrome /opt/chromedriver-linux64/chromedriver \
    && rm -f /tmp/chrome.zip /tmp/chromedriver.zip

WORKDIR /tests
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY test_notes.py .

CMD ["pytest", "-v", "--junitxml=/results/junit.xml", "test_notes.py"]
