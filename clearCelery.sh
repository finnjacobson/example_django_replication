#!/bin/bash
source /home/ubuntu/Project/venv/bin/activate
cd /home/ubuntu/Project/app

pkill -f 'celery worker'
celery -A core control shutdown

echo "y" | celery -A core purge
redis-cli FLUSHALL
