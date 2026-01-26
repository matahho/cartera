FROM registry.ops.enigmainvesting.ir/cartera-core-dev/boursetech/cartera-core/cartera-develop:496df3a7

WORKDIR /app2

ENV LANG=C.UTF-8
ENV LC_ALL=C.UTF-8
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

#ENV PIP_INDEX_URL=https://nexus.ops.enigmainvesting.ir/repository/pypi-proxy/simple/

#RUN apt update && apt install -y \
#    libpq-dev \
#    gcc \
#    libffi-dev \
#    python3-dev \
#    build-essential \
#    zlib1g-dev \
#    libjpeg-dev \
#    librdkafka-dev \
#    gettext \
#    wget \
#    ca-certificates \
#    fonts-liberation \
#    libasound2 \
#    libatk-bridge2.0-0 \
#    libatk1.0-0 \
#    libcups2 \
#    libdbus-1-3 \
#    libdrm2 \
#    libgbm1 \
#    libgtk-3-0 \
#    libnspr4 \
#    libnss3 \
#    libxcomposite1 \
#    libxdamage1 \
#    libxrandr2 \
#    xdg-utils \
#    --no-install-recommends \
#    && apt-get clean

ENV LIBRARY_PATH=/lib:/usr/lib

#RUN pip install --upgrade pip
#RUN pip install --no-cache-dir -U pipenv

#COPY Pipfile Pipfile.lock ./
#RUN pipenv install --system --deploy

EXPOSE 8000

COPY . .

# Install Playwright dependencies for pdf generation
#RUN playwright install --with-deps --only-shell

RUN chmod +x /app2/start.sh

CMD [ "/app2/start.sh", "server" ]
