# Docker Container Architecture

This document describes the Docker containers used in the robot system and how to work with them.

## Active Containers

### ros2-pico (micro-ROS Agent)

**Purpose:** Runs the micro-ROS agent that bridges the Pico to ROS 2

**Container Details:**
- **Name:** `ros2-pico`
- **Image:** ROS 2 Humble with micro-ROS agent
- **Serial Device:** `/dev/ttyACM3` (Pico USB serial)
- **Baud Rate:** 115200

**Running Agent:**
```bash
# Check if agent is running
docker ps | grep ros2-pico

# View agent logs
docker logs ros2-pico

# Connect to container shell
docker exec -it ros2-pico bash

# Inside container - list ROS topics
source /ros2_ws/install/setup.bash
ros2 topic list

# Call Pico services
ros2 service call /pico/reboot_bootsel std_srvs/srv/Trigger

# Publish to headlight control
ros2 topic pub /headlight_cmd std_msgs/msg/Int32 "data: 3" --once
```

**Start/Restart Agent:**
```bash
# If agent needs restart
docker restart ros2-pico

# Or run manually in background
docker exec ros2-pico bash -c "cd /ros2_ws && source install/setup.bash && ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyACM3 -b 115200" &
```

## Pico Firmware Build Process

The Pico firmware is built inside a Docker container with the complete micro-ROS SDK.

### Build Container Details

**Location of SDK:** `/tmp/micro_ros_raspberrypi_pico_sdk/`
**Pico SDK:** `/tmp/pico-sdk/`
**Container:** Typically `ros2-pico` or dedicated build container

### Building Firmware

**Method 1: Direct Docker Exec (Current Approach)**

```bash
# 1. Copy source code into container
docker cp /home/dave/robot/firmware/pico/src/pico_firmware_current.c \
  ros2-pico:/tmp/micro_ros_raspberrypi_pico_sdk/pico_micro_ros_example.c

# 2. Build inside container
docker exec ros2-pico bash -c "
  cd /tmp/micro_ros_raspberrypi_pico_sdk && \
  rm -rf build && \
  mkdir build && \
  cd build && \
  export PICO_SDK_PATH=/tmp/pico-sdk && \
  cmake .. && \
  make
"

# 3. Copy compiled firmware out
docker cp ros2-pico:/tmp/micro_ros_raspberrypi_pico_sdk/build/pico_micro_ros_example.uf2 \
  /home/dave/robot/firmware/pico/build/pico_firmware.uf2
```

**Method 2: Build Script (Recommended)**

Create `/home/dave/robot/firmware/pico/scripts/build_firmware.sh`:

```bash
#!/bin/bash
# Build Pico firmware inside Docker container

CONTAINER="ros2-pico"
SOURCE_FILE="/home/dave/robot/firmware/pico/src/pico_firmware_current.c"
OUTPUT_FILE="/home/dave/robot/firmware/pico/build/pico_firmware_$(date +%Y%m%d_%H%M%S).uf2"

echo "=== Pico Firmware Build Script ==="
echo "Source: $SOURCE_FILE"
echo "Output: $OUTPUT_FILE"
echo ""

# Copy source to container
echo "[1/4] Copying source to container..."
docker cp "$SOURCE_FILE" \
  ${CONTAINER}:/tmp/micro_ros_raspberrypi_pico_sdk/pico_micro_ros_example.c

# Clean and prepare build directory
echo "[2/4] Preparing build directory..."
docker exec ${CONTAINER} bash -c "
  cd /tmp/micro_ros_raspberrypi_pico_sdk && \
  rm -rf build && \
  mkdir build
"

# Build firmware
echo "[3/4] Building firmware..."
docker exec ${CONTAINER} bash -c "
  cd /tmp/micro_ros_raspberrypi_pico_sdk/build && \
  export PICO_SDK_PATH=/tmp/pico-sdk && \
  cmake .. && \
  make
"

if [ $? -ne 0 ]; then
    echo "Error: Build failed"
    exit 1
fi

# Copy firmware out
echo "[4/4] Copying firmware to host..."
docker cp ${CONTAINER}:/tmp/micro_ros_raspberrypi_pico_sdk/build/pico_micro_ros_example.uf2 \
  "$OUTPUT_FILE"

# Also copy to standard location
cp "$OUTPUT_FILE" /home/dave/robot/firmware/pico/build/pico_firmware_latest.uf2

echo ""
echo "=== Build Complete ==="
ls -lh "$OUTPUT_FILE"
echo ""
echo "To flash:"
echo "  /home/dave/robot/firmware/pico/scripts/pico_flash.sh $OUTPUT_FILE"
```

### Dependencies Inside Container

The build container must have:
- **micro-ROS SDK** for Raspberry Pi Pico
- **Pico SDK** (official Raspberry Pi SDK)
- **CMake** toolchain configured
- **ARM GCC** cross-compiler for RP2040

### Container Build Environment Variables

```bash
PICO_SDK_PATH=/tmp/pico-sdk
PICO_BOARD=pico  # or pico_w for Pico W
```

## Container Management

### Listing Containers

```bash
# Show all running containers
docker ps

# Show all containers (including stopped)
docker ps -a

# Filter for robot-related containers
docker ps | grep -E "(ros2|pico|robot)"
```

### Container Shell Access

```bash
# Interactive bash shell in container
docker exec -it ros2-pico bash

# One-off command execution
docker exec ros2-pico ls /tmp

# Execute ROS command
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && ros2 topic list"
```

### Container Logs

```bash
# Follow logs in real-time
docker logs -f ros2-pico

# Last 100 lines
docker logs --tail 100 ros2-pico

# Logs since timestamp
docker logs --since 2025-12-04T00:00:00 ros2-pico
```

### Stopping/Starting Containers

```bash
# Stop container gracefully
docker stop ros2-pico

# Start stopped container
docker start ros2-pico

# Restart container
docker restart ros2-pico

# Remove container (be careful!)
docker rm -f ros2-pico
```

## Volume Mounts

Containers may have host directories mounted for persistent data:

```bash
# Check volume mounts for a container
docker inspect ros2-pico | grep -A 10 Mounts

# Common mounts:
# /dev/ttyACM3 → Pico serial device
# /home/dave/robot/config → ROS config files (if configured)
```

## Network Configuration

```bash
# Check container network
docker inspect ros2-pico | grep -A 10 NetworkSettings

# If using host network (typical for ROS)
docker run --network=host ...
```

## Troubleshooting

### Pico Not Connecting

```bash
# Check if device exists
ls -l /dev/ttyACM*

# Check if container can see device
docker exec ros2-pico ls -l /dev/ttyACM3

# Restart agent
docker restart ros2-pico
```

### Build Failures

```bash
# Check SDK paths
docker exec ros2-pico bash -c "ls -l /tmp/micro_ros_raspberrypi_pico_sdk"
docker exec ros2-pico bash -c "ls -l /tmp/pico-sdk"

# Check CMake cache
docker exec ros2-pico bash -c "cat /tmp/micro_ros_raspberrypi_pico_sdk/build/CMakeCache.txt"

# Clean rebuild
docker exec ros2-pico bash -c "cd /tmp/micro_ros_raspberrypi_pico_sdk && rm -rf build"
```

### Container Won't Start

```bash
# Check Docker daemon
sudo systemctl status docker

# Check container logs for errors
docker logs ros2-pico

# Remove and recreate container
docker rm -f ros2-pico
# (then recreate with proper docker run command)
```

## Container Creation

If you need to recreate the `ros2-pico` container:

```bash
# Example docker run command (adjust as needed)
docker run -d \
  --name ros2-pico \
  --device=/dev/ttyACM3 \
  --network=host \
  -v /home/dave/robot/config:/config:ro \
  ros:humble-ros-base \
  bash -c "source /ros2_ws/install/setup.bash && \
    ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyACM3 -b 115200"
```

## Best Practices

1. **Always source ROS setup** before running ROS commands in container:
   ```bash
   source /ros2_ws/install/setup.bash
   ```

2. **Use exec for temporary commands**, not `docker run` for new containers

3. **Check container logs** if something isn't working

4. **Clean builds** when making major firmware changes:
   ```bash
   rm -rf build && mkdir build
   ```

5. **Keep source files on host**, only copy into container for builds

6. **Use the flash script** instead of manual BOOTSEL for updates

## Quick Reference

```bash
# Build firmware
/home/dave/robot/firmware/pico/scripts/build_firmware.sh

# Flash firmware
/home/dave/robot/firmware/pico/scripts/pico_flash.sh <firmware.uf2>

# Check ROS topics
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && ros2 topic list"

# Test headlights
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && ros2 topic pub /headlight_cmd std_msgs/msg/Int32 'data: 3' --once"

# Trigger BOOTSEL
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && ros2 service call /pico/reboot_bootsel std_srvs/srv/Trigger"
```
