#!/bin/sh

set -e

uvicorn main:app --host 0.0.0.0 --port 8000 &
APP_PID=$!

trap 'kill "$APP_PID" 2>/dev/null || true' EXIT

i=0
while [ "$i" -lt 30 ]; do
    if curl -fsS http://localhost:8000/health > /dev/null; then
        echo "Healthcheck успешно пройден!"
        wait "$APP_PID"
        exit 0
    fi

    i=$((i + 1))
    sleep 2
done

echo "Healthcheck провален!"
exit 1