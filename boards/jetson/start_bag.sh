#!/bin/bash
# Start ROSbag recording inside oak-jazzy container.
# Bags saved to /rosbags/<timestamp>/ on Jetson NVMe.
set -e

TIMESTAMP=$(date +%Y-%m-%d_%H-%M-%S)
BAG_NAME="scout_${TIMESTAMP}"
HOST_BAG_DIR="/home/dave/rosbags"
CONTAINER_BAG_DIR="/rosbags"

mkdir -p "$HOST_BAG_DIR"

# Check container is running
if ! docker ps --format '{{.Names}}' | grep -q '^oak-jazzy$'; then
    echo "ERROR: oak-jazzy container is not running"
    exit 1
fi

# Check no bag already recording (look for the ros2 bag writer process directly)
if docker exec oak-jazzy bash -c 'ps aux | grep -v grep | grep -q "rosbag2_transport"'; then
    echo "ERROR: a bag recording is already running"
    exit 1
fi

echo "==> Starting bag: $BAG_NAME"
echo "==> Saving to $HOST_BAG_DIR/$BAG_NAME"

docker exec -d oak-jazzy bash -c "
    source \$ROS_ROOT/install/setup.bash
    mkdir -p $CONTAINER_BAG_DIR
    ros2 bag record \
        --output $CONTAINER_BAG_DIR/$BAG_NAME \
        /scout/jetson/oak/rgb/image_raw/compressed \
        /scout/jetson/oak/stereo/image_raw/compressed \
        /scout/jetson/oak/imu/data \
        /scout/jetson/oak/rgb/camera_info \
        /scout/jetson/oak/stereo/camera_info \
        /scout/camera/hazcam0/compressed \
        /scout/camera/hazcam1/compressed \
        /scout/camera/hazcam2/compressed \
        /scout/camera/vaddio/compressed \
        /headlight_cmd \
        /tf \
        /tf_static \
        > $CONTAINER_BAG_DIR/${BAG_NAME}.log 2>&1
"

sleep 2

if docker exec oak-jazzy bash -c 'pgrep -f "ros2 bag record" > /dev/null 2>&1'; then
    echo "==> Recording started: $BAG_NAME"
    echo "$BAG_NAME" > "$HOST_BAG_DIR/.current_bag"
else
    echo "ERROR: recording failed to start — check $HOST_BAG_DIR/${BAG_NAME}.log"
    exit 1
fi
