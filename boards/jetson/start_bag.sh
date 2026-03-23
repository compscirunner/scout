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

# Check no bag already recording (use PID file or check for python ros2 bag process)
if docker exec oak-jazzy test -f /tmp/bag_recorder.pid 2>/dev/null; then
    BAG_PID=$(docker exec oak-jazzy cat /tmp/bag_recorder.pid)
    if docker exec oak-jazzy kill -0 "$BAG_PID" 2>/dev/null; then
        echo "ERROR: a bag recording is already running (pid $BAG_PID)"
        exit 1
    else
        # Stale PID file — clean it up
        docker exec oak-jazzy rm -f /tmp/bag_recorder.pid
    fi
fi

echo "==> Starting bag: $BAG_NAME"
echo "==> Saving to $HOST_BAG_DIR/$BAG_NAME"

# Start resources publisher if not already running (docker exec -d keeps it alive)
if ! docker exec oak-jazzy pgrep -f resources_publisher.py > /dev/null 2>&1; then
    echo "==> Starting resources publisher..."
    docker exec -d oak-jazzy bash -c "source \$ROS_ROOT/install/setup.bash && python3 /resources_publisher.py >> /rosbags/resources.log 2>&1"
    sleep 2
fi

# Use nohup inside a non-detached exec so we can capture the PID.
# The exec returns immediately after the background job is launched.
docker exec oak-jazzy bash -c "
    source \$ROS_ROOT/install/setup.bash
    mkdir -p $CONTAINER_BAG_DIR
    nohup ros2 bag record \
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
        /scout/jetson/resources/cpu_pct \
        /scout/jetson/resources/mem_pct \
        /scout/jetson/resources/temp_cpu \
        /scout/jetson/resources/gpu_util \
        /scout/jetson/resources/gpu_mem \
        /scout/pi/resources/cpu_pct \
        /scout/pi/resources/mem_pct \
        /scout/pi/resources/temp_cpu \
        /scout/pi/resources/throttle_bits \
        > $CONTAINER_BAG_DIR/${BAG_NAME}.log 2>&1 &
    echo \$! > /tmp/bag_recorder.pid
"

sleep 2

BAG_PID=$(docker exec oak-jazzy cat /tmp/bag_recorder.pid 2>/dev/null)
if [ -n "$BAG_PID" ] && docker exec oak-jazzy kill -0 "$BAG_PID" 2>/dev/null; then
    echo "==> Recording started: $BAG_NAME (pid $BAG_PID)"
    echo "$BAG_NAME" > "$HOST_BAG_DIR/.current_bag"
else
    echo "ERROR: recording failed to start — check $HOST_BAG_DIR/${BAG_NAME}.log"
    exit 1
fi
