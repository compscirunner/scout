# Quick Reference — Iron Irwini

## OAK-D Camera

```bash
# Start (via systemd)
sudo systemctl start oak-jazzy

# Start manually
~/code/scout/boards/jetson/start_oak.sh

# Status
sudo systemctl status oak-jazzy
docker logs -f oak-jazzy

# Shell into container
docker exec -it oak-jazzy bash
source $ROS_ROOT/install/setup.bash
```

## ROS 2 Commands

```bash
# All via oak-jazzy container
EXEC="docker exec oak-jazzy bash -c 'source \$ROS_ROOT/install/setup.bash &&"

# Topics
docker exec oak-jazzy bash -c "source \$ROS_ROOT/install/setup.bash && ros2 topic list"

# Echo IMU
docker exec oak-jazzy bash -c "source \$ROS_ROOT/install/setup.bash && ros2 topic echo /scout/jetson/oak/imu/data"

# Headlight control
docker exec oak-jazzy bash -c "source \$ROS_ROOT/install/setup.bash && \
  ros2 topic pub --once /headlight_cmd std_msgs/msg/Int32 'data: 0'"
# 0=off  1=left  2=right  3=alternate

# BOOTSEL (remote Pico flash trigger)
docker exec oak-jazzy bash -c "source \$ROS_ROOT/install/setup.bash && \
  ros2 service call /pico/reboot_bootsel std_srvs/srv/Trigger"

# Stop scout motors
docker exec oak-jazzy bash -c "source \$ROS_ROOT/install/setup.bash && \
  ros2 topic pub --once /evalbot/cmd_vel geometry_msgs/msg/Twist \
  '{linear: {x: 0.0}, angular: {z: 0.0}}'"
```

## Foxglove

Connect from any browser or Foxglove Studio:
```
ws://<scout-ip>:8765
```

## Pico W Firmware

```bash
# Edit source
nano ~/code/scout/firmware/pico/src/pico_firmware_current.c

# Build
~/code/scout/firmware/pico/scripts/build_firmware.sh

# Flash
~/code/scout/firmware/pico/scripts/pico_flash.sh \
  ~/code/scout/firmware/pico/build/pico_firmware_latest.uf2

# Check device
ls /dev/ttyACM*
```

## Docker

```bash
docker ps
docker logs -f oak-jazzy
docker restart oak-jazzy
docker exec -it oak-jazzy bash
```

## Registry

```bash
# Check what's stored
curl -s http://192.168.0.156:5001/v2/_catalog

# Push current image to registry
docker tag scout-jetson-ros2-jazzy:latest \
  192.168.0.156:5001/scout-jetson-ros2-jazzy:latest
docker push 192.168.0.156:5001/scout-jetson-ros2-jazzy:latest
```

## File Locations

| Item | Path |
|------|------|
| Repo root | `~/code/scout/` |
| Start script | `~/code/scout/boards/jetson/start_oak.sh` |
| camera.yaml | `~/code/scout/boards/jetson/camera.yaml` |
| Dockerfile | `~/code/scout/boards/jetson/Dockerfile` |
| Pico source | `~/code/scout/firmware/pico/src/pico_firmware_current.c` |
| Pico build | `~/code/scout/firmware/pico/build/` |
| Systemd service | `/etc/systemd/system/oak-jazzy.service` |

## USB Checks

```bash
# OAK-D
lsusb | grep -i "luxonis\|movidius"

# Pico W
ls /dev/ttyACM*
udevadm info /dev/ttyACM0 | grep ID_MODEL

# All USB
lsusb
```
