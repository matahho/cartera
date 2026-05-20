FROM registry.ops.enigmainvesting.ir/dev/python/playwright-python314:latest

WORKDIR /app2

ENV LANG=C.UTF-8
ENV LC_ALL=C.UTF-8
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN export PIP_INDEX_URL=https://nexus.ops.enigmainvesting.ir/repository/pypi-hosted/simple/

RUN rm -f /etc/apt/sources.list /etc/apt/sources.list.d/* \
 && cat > /etc/apt/sources.list <<EOF
deb https://mirror.arvancloud.ir/ubuntu jammy main universe
deb https://mirror.arvancloud.ir/ubuntu jammy-updates main universe
deb https://mirror.arvancloud.ir/ubuntu jammy-security main universe
EOF
RUN apt-get update && apt-get install -y \
    libpq-dev \
    gcc \
    libffi-dev \
    python3.14-dev \
    build-essential \
    zlib1g-dev \
    libjpeg-dev \
    librdkafka-dev \
    gettext \
    wget \
    ca-certificates \
    fonts-liberation \
    libasound2 \
    libatk-bridge2.0-0 \
    libatk1.0-0 \
    libcups2 \
    libdbus-1-3 \
    libdrm2 \
    libgbm1 \
    libgtk-3-0 \
    libnspr4 \
    libnss3 \
    libxcomposite1 \
    libxdamage1 \
    libxrandr2 \
    xdg-utils \
    --no-install-recommends \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

ENV LIBRARY_PATH=/lib:/usr/lib

ENV PIP_INDEX_URL=https://nexus.ops.enigmainvesting.ir/repository/pypi-hosted/simple/
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -U pipenv
COPY Pipfile Pipfile.lock ./
RUN pipenv install --system --deploy --pypi-mirror https://nexus.ops.enigmainvesting.ir/repository/pypi-hosted/simple/

EXPOSE 8000

COPY . .

RUN chmod +x /app2/start.sh

CMD [ "/app2/start.sh", "server" ]
