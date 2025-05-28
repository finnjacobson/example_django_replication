#!/bin/bash

source /home/ubuntu/Project/venv/bin/activate
cd /home/ubuntu/Project/app
mysqldump -u root -p'dbfightfire213#__DbF!locK' dbfightfire | gzip > dbfightfire_$(TZ=America/Los_Angeles date +%Y_%m_%d_%H_%M).sql.gz
echo "--=DONE=--"
