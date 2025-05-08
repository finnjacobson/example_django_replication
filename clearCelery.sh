#!/bin/bash
source /home/ubuntu/Project/venv/bin/activate
cd /home/ubuntu/Project/app

# Убедись, что все воркеры остановлены
# pkill -f 'celery worker'
pkill -f 'celery -A core worker'
celery -A core control shutdown
sleep 2

# Полная очистка очередей
echo "y" | celery -A core purge
redis-cli FLUSHALL

# Перезапуск Celery
sudo systemctl restart celery --no-block

# Проверка состояния
sleep 2
systemctl is-active --quiet celery
if [ $? -eq 0 ]; then
  echo "Celery restarted successfully and queues cleared."
else
  echo "Failed to restart Celery or clear queues."
fi

echo "--=DONE=--"
