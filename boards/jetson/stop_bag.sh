#!/bin/bash
# Stop the current ROSbag recording and optionally transfer to Mac mini.
set -e

HOST_BAG_DIR="/home/dave/rosbags"
MINI=dave@192.168.0.66
DEST=/Volumes/rosbags/incoming

# Stop the recorder
if docker exec oak-jazzy bash -c 'ps aux | grep -v grep | grep -q "rosbag2_transport"'; then
    echo "==> Stopping bag recording..."
    docker exec oak-jazzy bash -c 'pkill -SIGINT -f "rosbag2_transport"'
    # Wait for clean shutdown (metadata.yaml written)
    for i in $(seq 1 15); do
        sleep 1
        if ! docker exec oak-jazzy bash -c 'ps aux | grep -v grep | grep -q "rosbag2_transport"' 2>/dev/null; then
            break
        fi
    done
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

# Optionally transfer to Mac mini
if [ "${1}" == "--transfer" ]; then
    echo "==> Transferring to Mac mini..."
    ~/code/scout/boards/jetson/transfer_bags.sh "$HOST_BAG_DIR"
fi
