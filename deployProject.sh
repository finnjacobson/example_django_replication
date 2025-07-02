#!/bin/bash

set -e  # остановить выполнение при ошибке

cd /home/ubuntu/Project/app
source /home/ubuntu/Project/venv/bin/activate

/home/ubuntu/Project/venv/bin/pip install -r requirements.txt
/home/ubuntu/Project/venv/bin/python manage.py migrate --noinput
/home/ubuntu/Project/venv/bin/python manage.py collectstatic --noinput

# Перезапуск Gunicorn
echo "Restarting gunicorn..."
sudo systemctl restart gunicorn
sudo systemctl status gunicorn --no-pager

# Перезапуск основного Celery
echo "Restarting celery..."
sudo systemctl restart celery --no-block || echo "Celery restart failed"

# Перезапуск throttled Celery
echo "Restarting celery-throttled..."
sudo systemctl restart celery-throttled --no-block || echo "celery-throttled restart failed"

# Перезапуск MQTT listener
echo "Restarting mqtt_listener..."
sudo systemctl restart mqtt_listener || echo "mqtt_listener restart failed"

echo "--=DONE=--"
