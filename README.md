# Scout — Iron Irwini

Sensor platform for the WANDER lab. Observes a specific environment without being told what to find.

**Part of:** [WANDER](https://github.com/compscirunner/wander) — a home-scale AI laboratory

## Hardware

```
Chassis:          Power Wheels platform
Safety arbiter:   Pico W        — motor control, e-stop, boundary enforcement
Sensor processor: Orin Nano     — ROS 2 Jazzy, NanoSAM, perception
Camera (depth):   OAK-D         — RGB + stereo depth + BNO085 IMU
Camera (wide):    scout-pi      — PS3 Eye array (Raspberry Pi)
Navigation:       IMU, GPS
Audio:            Microphone array
Environment:      Temperature, humidity, barometric
Power:            12.8V 100Ah LiFePO4, solar charging
Dock:             Magnetic contacts
```

## Network

```
ROS_DOMAIN_ID=42
Registry:    192.168.0.156:5001
scout-pi     — PS3 Eye camera server
```

## Containers

| Container | Image | Purpose |
|---|---|---|
| `oak-jazzy` | `scout-jetson-ros2-jazzy:latest` | OAK-D camera + Foxglove bridge |

Foxglove bridge at `ws://<scout-ip>:8765`

## Quick Start

### OAK-D camera + Foxglove bridge

```bash
sudo systemctl start oak-jazzy
# or manually:
~/code/scout/boards/jetson/start_oak.sh
```

### Check topics

```bash
docker exec oak-jazzy bash -c "source \$ROS_ROOT/install/setup.bash && ros2 topic list"
```

### Pico W firmware

```bash
# Build
~/code/scout/firmware/pico/scripts/build_firmware.sh

# Flash
~/code/scout/firmware/pico/scripts/pico_flash.sh \
  ~/code/scout/firmware/pico/build/pico_firmware_latest.uf2
```

## Directory Structure

```
scout/
├── boards/
│   └── jetson/
│       ├── Dockerfile          — scout-jetson-ros2-jazzy image
│       ├── entrypoint.sh
│       ├── start_oak.sh        — OAK-D + Foxglove launch script
│       ├── camera.yaml         — depthai_ros_driver config
│       ├── fastdds_lan.xml     — FastDDS LAN-only transport (generated at runtime)
│       └── h264_bridge.py      — H.264 bridge (currently disabled)
├── firmware/
│   └── pico/
│       ├── src/                — Pico W micro-ROS source
│       └── scripts/            — build + flash scripts
├── docs/
│   ├── architecture/
│   └── QUICK_REFERENCE.md
├── launch/
└── scripts/
```

## Systemd Service

```bash
sudo systemctl status oak-jazzy
sudo systemctl start oak-jazzy
sudo systemctl stop oak-jazzy
sudo journalctl -u oak-jazzy -f
```

## Registry

Image backed up to homelab registry:
```
192.168.0.156:5001/scout-jetson-ros2-jazzy:latest
```
