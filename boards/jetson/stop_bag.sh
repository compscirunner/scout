#!/bin/bash
# Stop the current ROSbag recording and optionally transfer to Proxmox.
set -e

HOST_BAG_DIR="/home/dave/rosbags"

# Stop the recorder via saved PID file
BAG_PID=$(docker exec oak-jazzy cat /tmp/bag_recorder.pid 2>/dev/null || true)
if [ -n "$BAG_PID" ] && docker exec oak-jazzy kill -0 "$BAG_PID" 2>/dev/null; then
    echo "==> Stopping bag recording (pid $BAG_PID)..."
    docker exec oak-jazzy kill -SIGINT "$BAG_PID"
    # Wait for clean shutdown (metadata.yaml written, up to 30s)
    for i in $(seq 1 30); do
        sleep 1
        if ! docker exec oak-jazzy kill -0 "$BAG_PID" 2>/dev/null; then
            break
        fi
    done
    docker exec oak-jazzy rm -f /tmp/bag_recorder.pid
    echo "==> Recording stopped."
elif docker exec oak-jazzy bash -c 'pgrep -f "ros2 bag record" > /dev/null 2>&1'; then
    # Fallback: no PID file but recorder is running
    echo "==> Stopping bag recording (no PID file, using pkill fallback)..."
    docker exec oak-jazzy bash -c 'pkill -SIGINT -f "ros2 bag record"'
    sleep 5
    echo "==> Recording stopped."
else
    echo "No active bag recording found."
fi

# Show what was recorded
if [ -f "$HOST_BAG_DIR/.current_bag" ]; then
    BAG_NAME=$(cat "$HOST_BAG_DIR/.current_bag")
    BAG_PATH="$HOST_BAG_DIR/$BAG_NAME"
    echo "==> Last bag: $BAG_NAME"
    du -sh "$BAG_PATH" 2>/dev/null || echo "(bag path not found on host)"
    rm -f "$HOST_BAG_DIR/.current_bag"
fi

# Optionally transfer to Proxmox archive
if [ "${1}" == "--transfer" ]; then
    echo "==> Transferring to Proxmox archive..."
    ~/code/scout/boards/jetson/transfer_bags.sh "$HOST_BAG_DIR"
fi
