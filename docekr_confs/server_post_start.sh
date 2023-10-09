#!/bin/bash
MANAGE_PATH=/usr/src/app/src/manage.py
python $MANAGE_PATH compilemessages
python $MANAGE_PATH  collectstatic --noinput
python $MANAGE_PATH  migrate --noinput
