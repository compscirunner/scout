# Scout — System Architecture

Iron Irwini is a sensory organ, not a mind. Intelligence lives on the workstation.

## Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    WORKSTATION (Main Brain)                  │
│  - Observer model, world model maintenance                  │
│  - Scout attention direction                                │
│  - Visual processing (RTX 5060 + RTX 3060)                 │
│  - Model fine-tuning, synthetic data generation             │
└──────────────────────────┬──────────────────────────────────┘
                           │ ~100-250ms
┌──────────────────────────▼──────────────────────────────────┐
│                  ORIN NANO (Scout Brain)                     │
│  - ROS 2 Jazzy                                              │
│  - NanoSAM on flagged regions                               │
│  - Sensor fusion + ROSbag recording                        │
│  - Streams structured data to workstation                   │
│                                                              │
│  Connected:                                                 │
│  USB → OAK-D  |  Network → scout-pi  |  Serial → Pico W   │
└──────┬──────────────────────┬────────────────┬──────────────┘
       │                      │                │
┌──────▼──────┐   ┌───────────▼────────┐  ┌───▼──────────────┐
│  OAK-D      │   │  SCOUT-PI          │  │  PICO W          │
│  RGB + depth│   │  PS3 Eye array     │  │  Safety arbiter  │
│  BNO085 IMU │   │  Wide field view   │  │  Motor control   │
│             │   │  /scout/pi/camera/ │  │  E-stop <100ms   │
│  /scout/    │   └────────────────────┘  │  Dock detection  │
│  jetson/oak/│                           └──────────────────┘
└─────────────┘
```

## Loop Hierarchy

```
Fast loop — Pico W
Every 100ms
Motor safety, boundary enforcement, e-stop
Unconditional — no intelligence required

Medium loop — Orin Nano
Every few seconds
What am I looking at
Is this different from baseline
Should I move or stay

Slow loop — cloud consultation
When local confidence drops
When anomaly exceeds threshold
Package context, ask workstation or cloud
```

## Latency Profile

```
<1ms          — Pico W safety reflexes
~100-250ms    — workstation intelligence
seconds-min   — cloud consultation
overnight     — consolidation and mesh updates
```

## ROS Topics

```
/scout/jetson/oak/rgb/image_raw
/scout/jetson/oak/stereo/image_raw
/scout/jetson/oak/imu/data          BNO085 9-axis @ 200Hz

/scout/pi/camera/...                PS3 Eye array from scout-pi

/headlight_cmd                      std_msgs/Int32
/pico/reboot_bootsel                service: trigger BOOTSEL
```

ROS_DOMAIN_ID=42
FastDDS restricted to LAN interfaces only (no UDP flooding)
Foxglove bridge: `ws://<scout-ip>:8765`

## oak-jazzy Container

Managed by `oak-jazzy.service` — starts on boot.

```
Image:    scout-jetson-ros2-jazzy:latest
Runtime:  nvidia
Network:  host
Devices:  /dev/bus/usb
Mounts:   fastdds_lan.xml, camera.yaml, h264_bridge.py

Launch sequence:
  1. Generate FastDDS XML restricted to current LAN IPs
  2. ros2 launch depthai_ros_driver camera.launch.py
  3. Wait for "Camera ready"
  4. ros2 launch foxglove_bridge foxglove_bridge_launch.xml
```

## Pico W — Current Firmware

```
GP0   Left headlight   (active LOW)
GP1   Right headlight  (active LOW)
GP25  Onboard LED      (status)

micro-ROS over serial @ 115200
Waits up to 2 minutes for agent ping on boot
```

## ROSbag Pipeline

```
Scout leaves dock
  ROSbag starts — all topics, full fidelity

Self-directed observation run
  Workstation directing attention (Phase 4+)

Scout docks
  ROSbag closes, immutable
  Bag transferred to workstation automatically

Overnight
  Synology/Proxmox ingestion watcher fires
  Jobs fanned out: audio (iPad), sensor (iPhone), visual (workstation)
  moonLander cross-modal integration
  Model fine-tune pass
  Dawn deployment — scout wakes up slightly different
```

## Image Registry

```
192.168.0.156:5001/scout-jetson-ros2-jazzy:latest
```

Rebuild and push:
```bash
cd ~/code/scout
docker build -t scout-jetson-ros2-jazzy:latest boards/jetson/
docker tag scout-jetson-ros2-jazzy:latest 192.168.0.156:5001/scout-jetson-ros2-jazzy:latest
docker push 192.168.0.156:5001/scout-jetson-ros2-jazzy:latest
```
