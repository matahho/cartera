#!/bin/bash

cd /app

if [[ $# -eq 0 ]]; then
    echo "Usage: start.sh [PROCESS_TYPE](server/beat/worker)"
    exit 1
fi

PROCESS_TYPE=$1

if [[ "$PROCESS_TYPE" = "server" ]]; then
    cd /app/src
    python manage.py migrate && echo "Starting web" && gunicorn  core.wsgi:application --workers 3 --bind 0.0.0.0:8000 --log-file "-" --access-logfile "-"
elif [[ "$PROCESS_TYPE" = "beat" ]]; then
  cd /app/src
    celery \
        -A core \
        beat \
        --loglevel INFO \
        --scheduler django_celery_beat.schedulers:DatabaseScheduler
elif [[ "$PROCESS_TYPE" = "worker" ]]; then
    cd /app/src
    echo "starting celery worker"
    celery \
        -A core \
        worker \
        --loglevel INFO
fi
