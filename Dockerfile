FROM python:3.10.13-alpine

WORKDIR /app

ENV LANG C.UTF-8
ENV LC_ALL C.UTF-8
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

RUN apk update \
    && apk add postgresql-dev gcc libffi-dev python3-dev musl-dev build-base py-pip zlib-dev jpeg-dev librdkafka-dev gettext
ENV LIBRARY_PATH=/lib:/usr/lib


RUN pip install --upgrade pip
RUN pip install --no-cache-dir -U pipenv
COPY Pipfile Pipfile.lock ./
RUN pipenv install --system --deploy

RUN apk add --no-cache bash

EXPOSE 8000

COPY . .
RUN chmod +x /app/start.sh

CMD [ "/app/start.sh", "server" ]


