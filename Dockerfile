FROM registry.ops.enigmainvesting.ir/dev/python:v1.52.0-jammy

WORKDIR /app2

ENV LANG=C.UTF-8
ENV LC_ALL=C.UTF-8
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN export PIP_INDEX_URL=https://nexus.ops.enigmainvesting.ir/repository/pypi-proxy/simple/


RUN rm -f /etc/apt/sources.list /etc/apt/sources.list.d/* \
 && cat > /etc/apt/sources.list <<EOF \
deb http://mirror.arvancloud.ir/ubuntu jammy main universe \
deb http://mirror.arvancloud.ir/ubuntu jammy-updates main universe \
deb http://mirror.arvancloud.ir/ubuntu jammy-security main universe \
EOF
RUN apt update && apt install -y \
    libpq-dev \
    gcc \
    libffi-dev \
    python3-dev \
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
    && apt-get clean

ENV LIBRARY_PATH=/lib:/usr/lib

ENV PIP_INDEX_URL=https://nexus.ops.enigmainvesting.ir/repository/pypi-proxy/simple/
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -U pipenv
COPY Pipfile Pipfile.lock ./
RUN pipenv install --system --deploy

EXPOSE 8000

COPY . .

RUN chmod +x /app2/start.sh

CMD [ "/app2/start.sh", "server" ]
