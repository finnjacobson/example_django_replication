#!/bin/bash

pids=$(sudo lsof -t -i :8000)

if [ -n "$pids" ]; then
  echo "Killing processes on port 8000: $pids"
  sudo kill -9 $pids
else
  echo "No processes found on port 8000."
fi

source /home/ubuntu/Project/venv/bin/activate
cd /home/ubuntu/Project/app
/home/ubuntu/Project/venv/bin/pip install -r /home/ubuntu/Project/app/requirements.txt
#/home/ubuntu/Project/venv/bin/python /home/ubuntu/Project/app/manage.py makemigrations
echo "y" | /home/ubuntu/Project/venv/bin/python /home/ubuntu/Project/app/manage.py migrate
echo "yes" | /home/ubuntu/Project/venv/bin/python /home/ubuntu/Project/app/manage.py collectstatic
nohup gunicorn --workers 3 dbfightfire.wsgi:application &