# Quick Reference - Common Commands

## Pico Firmware Development

### Build Firmware
```bash
# Build from source
/home/dave/robot/firmware/pico/scripts/build_firmware.sh

# Output: pico_firmware_YYYYMMDD_HHMMSS.uf2 (timestamped)
#         pico_firmware_latest.uf2 (always latest)
```

### Flash Firmware
```bash
# Automated flash (after first firmware update with BOOTSEL service)
/home/dave/robot/firmware/pico/scripts/pico_flash.sh \
  /home/dave/robot/firmware/pico/build/pico_firmware_latest.uf2

# Manual flash (if BOOTSEL service not available)
# 1. Unplug Pico
# 2. Hold BOOTSEL button
# 3. Plug in USB while holding
# 4. Wait for mount, then:
sudo cp firmware.uf2 /mnt/pico/
```

### Edit Source
```bash
# Main firmware source
nano /home/dave/robot/firmware/pico/src/pico_firmware_current.c

# Or with your preferred editor
code /home/dave/robot/firmware/pico/src/pico_firmware_current.c
```

## ROS 2 Commands (via Docker)

### Check Topics
```bash
# List all topics
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && ros2 topic list"

# Echo a topic
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && ros2 topic echo /headlight_cmd"

# Show topic info
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && ros2 topic info /headlight_cmd"
```

### Publish Commands
```bash
# Headlight off
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && \
  ros2 topic pub /headlight_cmd std_msgs/msg/Int32 'data: 0' --once"

# Headlight left on
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && \
  ros2 topic pub /headlight_cmd std_msgs/msg/Int32 'data: 1' --once"

# Headlight right on
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && \
  ros2 topic pub /headlight_cmd std_msgs/msg/Int32 'data: 2' --once"

# Headlight alternate
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && \
  ros2 topic pub /headlight_cmd std_msgs/msg/Int32 'data: 3' --once"
```

### Call Services
```bash
# Trigger BOOTSEL mode (for remote flashing)
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && \
  ros2 service call /pico/reboot_bootsel std_srvs/srv/Trigger"

# List all services
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && ros2 service list"
```

### Nodes
```bash
# List nodes
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && ros2 node list"

# Show node info
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && ros2 node info /pico_node"
```

## Docker Management

### Container Status
```bash
# List running containers
docker ps

# Show container logs
docker logs ros2-pico

# Follow logs (Ctrl+C to exit)
docker logs -f ros2-pico
```

### Container Control
```bash
# Restart container
docker restart ros2-pico

# Stop container
docker stop ros2-pico

# Start container
docker start ros2-pico

# Shell access
docker exec -it ros2-pico bash
```

## USB Device Checks

### Check Pico Connection
```bash
# List USB serial devices
ls -l /dev/ttyACM*

# Check if Pico is mounted (BOOTSEL mode)
lsblk | grep "128M"

# Get device details
udevadm info /dev/ttyACM3 | grep -E "(ID_MODEL|ID_SERIAL)"
```

### Monitor Serial Output
```bash
# View raw serial data (not recommended while micro-ROS agent running)
screen /dev/ttyACM3 115200

# Or with minicom
minicom -D /dev/ttyACM3 -b 115200
```

## System Diagnostics

### Check micro-ROS Agent
```bash
# Is agent running?
docker exec ros2-pico bash -c "ps aux | grep micro_ros_agent"

# Agent logs
docker logs --tail 50 ros2-pico
```

### Network Check
```bash
# Check ROS_DOMAIN_ID
docker exec ros2-pico bash -c "echo \$ROS_DOMAIN_ID"

# Check container network
docker inspect ros2-pico | grep -A 10 NetworkSettings
```

## Aliases (Add to ~/.bashrc)

```bash
# Add these to your ~/.bashrc for convenience:

# ROS shortcuts
alias ros2topics='docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && ros2 topic list"'
alias ros2nodes='docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && ros2 node list"'
alias ros2shell='docker exec -it ros2-pico bash'

# Pico shortcuts
alias picobuild='/home/dave/robot/firmware/pico/scripts/build_firmware.sh'
alias picoflash='/home/dave/robot/firmware/pico/scripts/pico_flash.sh /home/dave/robot/firmware/pico/build/pico_firmware_latest.uf2'
alias picoedit='nano /home/dave/robot/firmware/pico/src/pico_firmware_current.c'

# Docker shortcuts
alias dps='docker ps'
alias dlogs='docker logs -f ros2-pico'

# Then reload: source ~/.bashrc
```

## Typical Workflow

### Making Firmware Changes

1. **Edit source:**
   ```bash
   nano /home/dave/robot/firmware/pico/src/pico_firmware_current.c
   ```

2. **Build:**
   ```bash
   /home/dave/robot/firmware/pico/scripts/build_firmware.sh
   ```

3. **Flash:**
   ```bash
   /home/dave/robot/firmware/pico/scripts/pico_flash.sh \
     /home/dave/robot/firmware/pico/build/pico_firmware_latest.uf2
   ```

4. **Test:**
   ```bash
   docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && \
     ros2 topic list"
   ```

### Testing Headlight Control

```bash
# Turn off
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && \
  ros2 topic pub /headlight_cmd std_msgs/msg/Int32 'data: 0' --once"

# Wait and observe...

# Turn left on
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && \
  ros2 topic pub /headlight_cmd std_msgs/msg/Int32 'data: 1' --once"

# Wait and observe...

# Alternate pattern
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && \
  ros2 topic pub /headlight_cmd std_msgs/msg/Int32 'data: 3' --once"
```

## Troubleshooting

### Pico Not Showing Up

```bash
# Check USB devices
lsusb | grep -i "raspberry\|pico"

# Check serial ports
ls -l /dev/ttyACM*

# Check dmesg for USB events
dmesg | tail -20

# Replug Pico
# (unplug, wait 2 seconds, replug)
```

### ROS Topics Not Showing

```bash
# Check agent is running
docker ps | grep ros2-pico

# Check agent logs for errors
docker logs --tail 50 ros2-pico

# Restart agent
docker restart ros2-pico

# Wait 10 seconds, then check
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && \
  ros2 topic list"
```

### Build Failures

```bash
# Check source for syntax errors
gcc -fsyntax-only /home/dave/robot/firmware/pico/src/pico_firmware_current.c

# Check inside container
docker exec -it ros2-pico bash
cd /tmp/micro_ros_raspberrypi_pico_sdk
cat /tmp/micro_ros_raspberrypi_pico_sdk/build/CMakeFiles/CMakeError.log
```

## Directory Navigation

```bash
# Project root
cd /home/dave/robot

# Firmware source
cd /home/dave/robot/firmware/pico/src

# Build outputs
cd /home/dave/robot/firmware/pico/build

# Documentation
cd /home/dave/robot/docs

# Config files
cd /home/dave/robot/config
```

## File Locations Quick Reference

| Item | Path |
|------|------|
| Project Root | `/home/dave/robot/` |
| Pico Source | `/home/dave/robot/firmware/pico/src/pico_firmware_current.c` |
| Latest Firmware | `/home/dave/robot/firmware/pico/build/pico_firmware_latest.uf2` |
| Build Script | `/home/dave/robot/firmware/pico/scripts/build_firmware.sh` |
| Flash Script | `/home/dave/robot/firmware/pico/scripts/pico_flash.sh` |
| System Docs | `/home/dave/robot/docs/architecture/system_overview.md` |
| Docker Docs | `/home/dave/robot/docs/architecture/docker_containers.md` |
| README | `/home/dave/robot/README.md` |
| Pico Device | `/dev/ttyACM3` |
| Container SDK | `/tmp/micro_ros_raspberrypi_pico_sdk/` (inside container) |
