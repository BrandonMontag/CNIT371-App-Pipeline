#!/bin/bash
nohup python3 /opt/soc-app/app.py > /var/log/soc-app.log 2>&1 &
sleep 2
