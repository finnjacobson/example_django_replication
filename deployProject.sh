#!/bin/bash

set -e  # вывалиться при любой ошибке

cd /home/ubuntu/Project/app
source /home/ubuntu/Project/venv/bin/activate

/home/ubuntu/Project/venv/bin/pip install -r requirements.txt
/home/ubuntu/Project/venv/bin/python manage.py migrate --noinput
/home/ubuntu/Project/venv/bin/python manage.py collectstatic --noinput

# Перезапуск Gunicorn через systemd
echo "Restarting gunicorn..."
sudo systemctl restart gunicorn
sudo systemctl status gunicorn --no-pager

# Перезапуск Celery
echo "Restarting celery..."
sudo systemctl restart celery --no-block || echo "Celery restart failed"

# Перезапуск mqtt_listener
echo "Restarting mqtt_listener..."
sudo systemctl restart mqtt_listener || echo "mqtt_listener restart failed"

echo "--=DONE=--"
