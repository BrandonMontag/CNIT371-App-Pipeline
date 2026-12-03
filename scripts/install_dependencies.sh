#!/bin/bash
mkdir -p /opt/soc-app
pkill -f "python3 /opt/soc-app/app.py" || true
