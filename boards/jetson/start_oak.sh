#!/bin/bash
# Start OAK-D camera and Foxglove bridge

set -e

IMAGE=scout-jetson-ros2-jazzy:latest
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
FASTDDS_XML="$SCRIPT_DIR/fastdds_lan.xml"
CAMERA_YAML="$SCRIPT_DIR/camera.yaml"
H264_BRIDGE="$SCRIPT_DIR/h264_bridge.py"
RESOURCES_PUB="$SCRIPT_DIR/resources_publisher.py"

# Get all LAN IPs for the whitelist
LAN_IPS=$(ip addr | grep 'inet 192\.168\.' | awk '{print $2}' | cut -d/ -f1)
echo "LAN IPs: $LAN_IPS"

# Build address entries
ADDRESS_ENTRIES=""
for ip in $LAN_IPS; do
    ADDRESS_ENTRIES="${ADDRESS_ENTRIES}                <address>${ip}</address>\n"
done

# Generate FastDDS XML — UDP restricted to LAN interfaces only (no flooding)
cat > "$FASTDDS_XML" << XMLEOF
<?xml version="1.0" encoding="UTF-8" ?>
<profiles xmlns="http://www.eprosima.com/XMLSchemas/fastRTPS_Profiles">
    <transport_descriptors>
        <transport_descriptor>
            <transport_id>LAN_UDP</transport_id>
            <type>UDPv4</type>
            <interfaceWhiteList>
$(printf "$ADDRESS_ENTRIES")
            </interfaceWhiteList>
        </transport_descriptor>
    </transport_descriptors>
    <participant profile_name="default_participant" is_default_profile="true">
        <rtps>
            <userTransports>
                <transport_id>LAN_UDP</transport_id>
            </userTransports>
            <useBuiltinTransports>false</useBuiltinTransports>
        </rtps>
    </participant>
</profiles>
XMLEOF

echo "FastDDS XML:"
cat "$FASTDDS_XML"

echo "Stopping existing containers..."
docker rm -f oak-jazzy 2>/dev/null || true

echo "Starting OAK-D camera + Foxglove bridge..."
docker run -d --name oak-jazzy \
  --runtime nvidia \
  --network host \
  --privileged \
  -v /dev/bus/usb:/dev/bus/usb \
  -v "$FASTDDS_XML:/etc/fastdds_lan.xml:ro" \
  -v "$CAMERA_YAML:/ros2_ws/install/depthai_ros_driver/share/depthai_ros_driver/config/camera.yaml:ro" \
  -v "$H264_BRIDGE:/tmp/h264_bridge.py:ro" \
  -v "$RESOURCES_PUB:/resources_publisher.py:ro" \
  -v /home/dave/rosbags:/rosbags \
  -e ROS_DOMAIN_ID=42 \
  -e FASTRTPS_DEFAULT_PROFILES_FILE=/etc/fastdds_lan.xml \
  $IMAGE \
  bash -c '
    source $ROS_ROOT/install/setup.bash

    # Start camera, tee logs so we can detect ready state
    ros2 launch depthai_ros_driver camera.launch.py namespace:=scout/jetson name:=oak 2>&1 | tee /tmp/camera.log &
    CAM_PID=$!

    # Wait up to 30s for camera ready
    echo "Waiting for camera..."
    for i in $(seq 1 30); do
      grep -q "Camera ready" /tmp/camera.log 2>/dev/null && break
      sleep 1
    done
    echo "Camera ready, starting Foxglove bridge and H.264 bridge..."

    # Start H.264 bridge: FFMPEGPacket → foxglove_msgs/CompressedVideo
    # H.264 bridge disabled — triggers libx264 software encoding

    # Start foxglove bridge in background
    ros2 launch foxglove_bridge foxglove_bridge_launch.xml 2>&1 | tee /tmp/foxglove.log &

    # Keep container alive as long as camera runs
    wait $CAM_PID
  '

PRIMARY_IP=$(echo "$LAN_IPS" | head -1)
echo "Done. Foxglove bridge at ws://${PRIMARY_IP}:8765"
