#!/bin/bash

cd /app2/src
export PYTHONPATH="/app2/src"

if [[ $# -eq 0 ]]; then
    echo "Usage: start.sh [PROCESS_TYPE](server/beat/worker)"
    exit 1
fi

PROCESS_TYPE=$1

if [[ "$PROCESS_TYPE" = "server" ]]; then
    /app2/src/manage.py migrate && /app2/src/manage.py collectstatic --noinput && /app2/src/manage.py compilemessages && echo "Starting web" && gunicorn  core.wsgi:application --workers 3 --bind 0.0.0.0:8000 --log-file "-" --access-logfile "-" --timeout 90
elif [[ "$PROCESS_TYPE" = "beat" ]]; then
    cd /app2/src && celery \
        -A core \
        beat \
        --loglevel INFO \
        --scheduler django_celery_beat.schedulers:DatabaseScheduler
elif [[ "$PROCESS_TYPE" = "worker" ]]; then
    cd /app2/src && /app2/src/manage.py compilemessages && celery -A core worker -Q default --loglevel INFO --events
elif [[ "$PROCESS_TYPE" = "flower" ]]; then
    cd /app2/src && /app2/src/manage.py compilemessages
    exec celery -A core flower --loglevel INFO --enable-events --basic_auth="${FLOWER_USER}:${FLOWER_PASSWORD}" --url_prefix=flower
elif [[ "$PROCESS_TYPE" = "importers_worker" ]]; then
    cd /app2/src && /app2/src/manage.py compilemessages && celery -A core worker -Q importers --loglevel INFO --events
elif [[ "$PROCESS_TYPE" = "portfolio_worker" ]]; then
    cd /app2/src && /app2/src/manage.py compilemessages && celery -A core worker -Q portfolio --loglevel INFO --events
elif [[ "$PROCESS_TYPE" = "accounts_worker" ]]; then
    cd /app2/src && /app2/src/manage.py compilemessages && celery -A core worker -Q accounts --loglevel INFO --events
elif [[ "$PROCESS_TYPE" = "securities_worker" ]]; then
    cd /app2/src && /app2/src/manage.py compilemessages && celery -A core worker -Q securities --loglevel INFO --events
elif [ "$PROCESS_TYPE" = "dps_consumer" ]; then
    cd /app2/src && /app2/src/manage.py compilemessages && python manage.py consume_dps
elif [ "$PROCESS_TYPE" = "capital_raise_consumer" ]; then
    cd /app2/src && /app2/src/manage.py compilemessages && python manage.py consume_capital_raise
elif [ "$PROCESS_TYPE" = "capital_raise_registration_consumer" ]; then
    cd /app2/src && /app2/src/manage.py compilemessages && python manage.py consume_capital_raise_registrations
fi