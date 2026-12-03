#!/bin/bash
set -e
RESPONSE=$(curl -s http://localhost/health)
echo "Health check response: $RESPONSE"
echo "$RESPONSE" | grep -q '"status": "healthy"'
