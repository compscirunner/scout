#!/bin/bash
# This script sets up ROS environment variables for cross-machine communication
# and launches the camera node

# Set ROS domain ID (should be same on laptop and container)
# Choose any number from 0-232 that's unlikely to conflict with other ROS systems
export ROS_DOMAIN_ID=42

# Optional: Set ROS localhost only to false to allow network communication
export ROS_LOCALHOST_ONLY=0

# Source ROS setup files
source /opt/ros/humble/setup.bash
if [ -f /ros2_ws/install/setup.bash ]; then
    source /ros2_ws/install/setup.bash
fi

# Print network information for debugging
echo "Network configuration:"
echo "ROS_DOMAIN_ID=$ROS_DOMAIN_ID"
echo "ROS_LOCALHOST_ONLY=$ROS_LOCALHOST_ONLY"
echo "IP addresses:"
hostname -I

# Check if camera is connected
echo "Checking for OAK-D camera:"
lsusb | grep -i "Movidius\|Intel"

# Launch the camera node with compressed image transport
# Disable depth compression to avoid errors
echo "Launching camera node..."
ros2 launch depthai_ros_driver camera.launch.py \
    use_compressed_transport:=true \
    use_depth_compressed_transport:=false
