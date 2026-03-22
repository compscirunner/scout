# Scout — Docker Containers

## Active Containers

### oak-jazzy

OAK-D camera driver + Foxglove bridge. Managed by systemd.

```bash
# Status
sudo systemctl status oak-jazzy

# Start / stop
sudo systemctl start oak-jazzy
sudo systemctl stop oak-jazzy

# Logs
sudo journalctl -u oak-jazzy -f
docker logs oak-jazzy
docker logs -f oak-jazzy
```

**Shell access:**
```bash
docker exec -it oak-jazzy bash
# Inside:
source $ROS_ROOT/install/setup.bash
ros2 topic list
ros2 topic echo /scout/jetson/oak/imu/data
```

**Recreate manually:**
```bash
~/code/scout/boards/jetson/start_oak.sh
```

## Pico W — micro-ROS Agent

The micro-ROS agent runs inside the oak-jazzy container or a dedicated container.

```bash
# Check if agent is bridging Pico topics
docker exec oak-jazzy bash -c "
  source \$ROS_ROOT/install/setup.bash &&
  ros2 topic list | grep pico"
```

## Firmware Build

Pico W firmware is built via script, inside a container with the micro-ROS SDK.

```bash
# Build
~/code/scout/firmware/pico/scripts/build_firmware.sh

# Flash (via BOOTSEL service if firmware already running)
~/code/scout/firmware/pico/scripts/pico_flash.sh \
  ~/code/scout/firmware/pico/build/pico_firmware_latest.uf2

# Manual flash (BOOTSEL button method)
# 1. Hold BOOTSEL, plug in USB
# 2. sudo cp firmware.uf2 /mnt/pico/
```

## Image Registry

All scout images stored at `192.168.0.156:5001`.

```bash
# List available images
curl -s http://192.168.0.156:5001/v2/_catalog

# Check tags
curl -s http://192.168.0.156:5001/v2/scout-jetson-ros2-jazzy/tags/list

# Pull
docker pull 192.168.0.156:5001/scout-jetson-ros2-jazzy:latest
```

Configure insecure registry if not already set:
```bash
# /etc/docker/daemon.json
{"insecure-registries": ["192.168.0.156:5001"]}
sudo systemctl restart docker
```

## Rebuilding the scout-jetson-ros2-jazzy Image

```bash
cd ~/code/scout
docker build -t scout-jetson-ros2-jazzy:latest boards/jetson/

# Tag and push to registry
docker tag scout-jetson-ros2-jazzy:latest \
  192.168.0.156:5001/scout-jetson-ros2-jazzy:latest
docker push 192.168.0.156:5001/scout-jetson-ros2-jazzy:latest
```

## Troubleshooting

**OAK-D not detected:**
```bash
lsusb | grep -i "luxonis\|movidius"
ls /dev/bus/usb/
docker restart oak-jazzy
```

**Foxglove not connecting:**
```bash
docker logs oak-jazzy | grep -i foxglove
# Should see: "Foxglove WebSocket server listening on port 8765"
ss -tlnp | grep 8765
```

**Pico W topics missing:**
```bash
ls /dev/ttyACM*
docker exec oak-jazzy bash -c "
  source \$ROS_ROOT/install/setup.bash && ros2 node list"
```

**ROS topics not visible from workstation:**
```bash
# Confirm ROS_DOMAIN_ID matches
docker exec oak-jazzy bash -c "echo \$ROS_DOMAIN_ID"
# Should be 42
```
