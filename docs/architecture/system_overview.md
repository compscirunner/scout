# Robot System Architecture & Pico Pinout

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    JETSON (Main ROS 2 Brain)                │
│  - ROS 2 Humble                                             │
│  - Navigation & Localization (robot_localization EKF)      │
│  - Sensor Fusion (GPS + IMU + Odometry)                    │
│  - RTK GPS Processing                                       │
│                                                              │
│  Connections:                                               │
│  • USB → OAK-D Camera (depth + IMU)                        │
│  • /dev/ttyUSB0 → u-blox F9P #1 (Rover GPS)                │
│  • /dev/ttyUSB1 → u-blox F9P #2 (Heading GPS)              │
│  • /dev/ttyACM3 → Pico (micro-ROS agent)                   │
│  • Network → Pi 4 (camera streams)                         │
└─────────────────────────────────────────────────────────────┘
         ↕ USB (DepthAI)              ↕ Network (ROS topics)
┌──────────────────────────┐   ┌───────────────────────────────┐
│   OAK-D CAMERA (Jetson)  │   │  RASPBERRY PI 4 (Camera Srv)  │
│  - Stereo depth          │   │  - PlayStation Eye cameras    │
│  - RGB camera            │   │  - Video streaming to ROS     │
│  - BNO085 IMU (9-axis)   │   │  - Topics: /camera/image_raw  │
│  - Topics: /oak/imu/data │   └───────────────────────────────┘
│            /oak/rgb/image│
│            /oak/stereo/* │              ↕ USB Serial (micro-ROS)
└──────────────────────────┘   ┌───────────────────────────────┐
                               │  RASPBERRY PI PICO (Low-level)│
                               │  - micro-ROS client (115200)  │
                               │  - GPIO control (headlights,  │
                               │    relays, light tower)       │
                               │  - AS5600 encoders (I2C)      │
                               │  - Topics: /headlight_cmd,    │
                               │    /encoder_left, /encoder_rt │
                               └───────────────────────────────┘
```

## Sensor Fusion Architecture

```
┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│   F9P #1    │  │   F9P #2    │  │   OAK-D     │  │    Pico     │
│ (Rover GPS) │  │ (Heading)   │  │   IMU       │  │  Encoders   │
└──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘
       │ /gps/fix       │ /gps/hdg       │ /oak/imu       │ /odom
       │                │                │                │
       └────────────────┴────────────────┴────────────────┘
                              ↓
                    ┌─────────────────────┐
                    │ robot_localization  │
                    │   EKF Filter Node   │
                    └─────────┬───────────┘
                              ↓
                        /odometry/filtered
                        (fused pose estimate)
                              ↓
                    ┌─────────────────────┐
                    │   Nav2 Stack        │
                    │  - AMCL/Cartographer│
                    │  - Path Planning    │
                    │  - Controller       │
                    └─────────────────────┘
```

## Pico - Current Implementation

### Headlights
- **GP0** - Left headlight LED (active LOW - 0=ON, 1=OFF)
- **GP1** - Right headlight LED (active LOW - 0=ON, 1=OFF)
  - ROS Topic: `/headlight_cmd` (std_msgs/Int32)
  - Commands: 0=off, 1=left, 2=right, 3=alternate

## Planned Implementation

### Light Tower
- **GP2** - Red light (active LOW)
- **GP3** - Green light (active LOW)
- **GP4** - Beeper (active LOW or PWM)
  - ROS Topic: `/light_tower_cmd` (std_msgs/Int32)
  - Commands TBD

### Relay Board (8 channels)
- **GP5** - Relay 1
- **GP6** - Relay 2
- **GP7** - Relay 3
- **GP8** - Relay 4
- **GP9** - Relay 5
- **GP10** - Relay 6
- **GP11** - Relay 7
- **GP12** - Relay 8
  - ROS Topic: `/relay_cmd` (std_msgs/UInt8 for bitmask?)

### Encoders (AS5600 - I2C Magnetic)
**I2C Bus 0:**
- **GP14** - I2C0 SDA (Encoder 1 & 2 on same bus)
- **GP15** - I2C0 SCL (Encoder 1 & 2 on same bus)
  - Note: AS5600 has configurable I2C address (0x36 default)
  - May need address programming for two encoders on same bus
  - Alternative: Use I2C1 for second encoder
  - ROS Topics: `/encoder_left`, `/encoder_right` (std_msgs/Int32 or sensor_msgs/JointState)

## Pin Summary
| Pin   | Function          | Type    | Notes                    |
|-------|-------------------|---------|--------------------------|
| GP0   | Left Headlight    | GPIO    | Active LOW               |
| GP1   | Right Headlight   | GPIO    | Active LOW               |
| GP2   | Red Light         | GPIO    | Active LOW (planned)     |
| GP3   | Green Light       | GPIO    | Active LOW (planned)     |
| GP4   | Beeper            | GPIO    | Active LOW (planned)     |
| GP5   | Relay 1           | GPIO    | Planned                  |
| GP6   | Relay 2           | GPIO    | Planned                  |
| GP7   | Relay 3           | GPIO    | Planned                  |
| GP8   | Relay 4           | GPIO    | Planned                  |
| GP9   | Relay 5           | GPIO    | Planned                  |
| GP10  | Relay 6           | GPIO    | Planned                  |
| GP11  | Relay 7           | GPIO    | Planned                  |
| GP12  | Relay 8           | GPIO    | Planned                  |
| GP14  | I2C0 SDA          | I2C     | AS5600 Encoders          |
| GP15  | I2C0 SCL          | I2C     | AS5600 Encoders          |
| GP16+ | Available         | -       | Reserved for future use  |

## Firmware Notes
- Built with micro-ROS for ROS 2 Humble
- Serial communication: /dev/ttyACM3 @ 115200 baud
- micro-ROS agent running in Docker container `ros2-pico`
- Source: `/tmp/micro_ros_raspberrypi_pico_sdk/pico_micro_ros_example.c`
- Build: `/tmp/micro_ros_raspberrypi_pico_sdk/build/pico_micro_ros_example.uf2`

## AS5600 Encoder Notes
- I2C magnetic rotary position sensor
- Default address: 0x36
- 12-bit resolution (4096 positions per revolution)
- Can be used for wheel odometry
- For two encoders on same bus, one needs address reprogramming
- Alternative: Use I2C1 (GP18/GP19 or GP26/GP27) for second encoder

## RTK GPS Setup (Jetson)

### Hardware: Dual u-blox F9P
**F9P #1 - Rover (Main Position):**
- Connection: USB-to-serial adapter → Jetson `/dev/ttyUSB0`
- Baud rate: 38400 or 115200
- Provides: GPS position, velocity, time
- ROS topic: `/gps/fix` (sensor_msgs/NavSatFix)

**F9P #2 - Heading (Dual Antenna RTK):**
- Connection: USB-to-serial adapter → Jetson `/dev/ttyUSB1`
- Baud rate: 38400 or 115200
- Provides: Heading/orientation from baseline
- ROS topic: `/gps/heading` (sensor_msgs/Imu or custom)

### RTK Correction Sources
- NTRIP client (internet-based RTK corrections)
- Radio link to base station
- State/local CORS network

### ROS 2 Integration
**Recommended driver:** `ublox_gps` (ROS 2 package)
```bash
sudo apt install ros-humble-ublox-gps
# or build from source for latest features
```

**Configuration files needed:**
- `f9p_rover.yaml` - Main GPS config
- `f9p_heading.yaml` - Heading GPS config

**Launch example:**
```bash
ros2 launch ublox_gps ublox_gps_node-launch.py \
  node_name:=gps_rover \
  config_file:=f9p_rover.yaml
```

### Benefits of Dual F9P
- RTK-level accuracy (cm-level positioning)
- Direct heading measurement (no need for compass/magnetometer)
- Eliminates GPS heading ambiguity at low speeds
- Better localization for nav2

## OAK-D IMU (BNO085)

### Hardware Specs
- **Model**: BNO085 9-axis IMU
- **Sensors**:
  - 3-axis accelerometer
  - 3-axis gyroscope
  - 3-axis magnetometer
- **Update Rate**: Up to 400 Hz
- **Connection**: Built into OAK-D, accessible via DepthAI SDK

### ROS 2 Topics (via depthai-ros)
```bash
/oak/imu/data           # sensor_msgs/Imu
  - orientation (quaternion)
  - angular_velocity
  - linear_acceleration

/oak/imu/mag            # sensor_msgs/MagneticField
  - magnetic field vector
```

### Enable IMU in depthai-ros
Edit your OAK-D launch file or create config:
```yaml
# oak_d_config.yaml
camera:
  i_enable_imu: true
  i_imu_rate: 200  # Hz (100, 200, or 400)
```

Launch with IMU enabled:
```bash
ros2 launch depthai_examples stereo_inertial_node.launch.py
```

## Sensor Fusion with robot_localization

### Installation
```bash
sudo apt install ros-humble-robot-localization
```

### Basic EKF Configuration
Create `/config/ekf.yaml`:
```yaml
ekf_filter_node:
  ros__parameters:
    frequency: 30.0
    sensor_timeout: 0.1
    two_d_mode: true  # For ground robot

    # Which sensors to use
    odom0: /odom                    # Wheel odometry from Pico encoders
    odom0_config: [false, false, false,  # x, y, z
                   false, false, false,  # roll, pitch, yaw
                   true,  true,  false,  # vx, vy, vz
                   false, false, true,   # vroll, vpitch, vyaw
                   false, false, false]  # ax, ay, az

    imu0: /oak/imu/data             # OAK-D IMU
    imu0_config: [false, false, false,
                  true,  true,  true,   # Use orientation
                  false, false, false,
                  true,  true,  true,   # Use angular velocity
                  true,  true,  true]   # Use linear acceleration

    pose0: /gps/fix                 # GPS position (converted to odom)
    pose0_config: [true,  true,  false,  # Use x, y (from GPS)
                   false, false, false,
                   false, false, false,
                   false, false, false,
                   false, false, false]
```

### Launch robot_localization
```bash
ros2 launch robot_localization ekf.launch.py \
  params_file:=/path/to/ekf.yaml
```

### Expected Output Topic
```
/odometry/filtered - nav_msgs/Odometry
  - Fused estimate combining GPS + IMU + Wheel Odometry
  - High rate (30 Hz) smooth position/velocity
  - Used by Nav2 for navigation
```

### Integration with Nav2
In your Nav2 params, set:
```yaml
global_costmap:
  robot_base_frame: base_link
  global_frame: map

local_costmap:
  robot_base_frame: base_link
  global_frame: odom  # Use /odometry/filtered

controller_server:
  odom_topic: /odometry/filtered  # Use fused odometry
```

## Remote Dashboard Options

### Option 1: VNC/Remote Desktop to Jetson
**Recommended Tools:**
- NoMachine (https://www.nomachine.com/)
- RealVNC (https://www.realvnc.com/)
- x11vnc (lightweight)

**Pros:**
- Lower bandwidth (compressed display stream)
- Everything runs locally on Jetson (low latency)
- Simple setup

**Cons:**
- Display resolution limited
- Can be laggy with graphics

### Option 2: Web-based Dashboard (Recommended)
Run dashboard on Jetson, access via web browser from any device.

**Foxglove (Modern ROS 2 visualization):**
```bash
# Run on Jetson:
docker run -p 8765:8765 --network=host \
  ghcr.io/foxglove/foxglove-bridge:latest

# Access from browser:
http://jetson-ip:8765
```

**Rosboard (Lightweight alternative):**
```bash
pip3 install rosboard
rosboard

# Access at: http://jetson-ip:8888
```

**Pros:**
- Low bandwidth (only data updates, not full video)
- Responsive UI on any device
- Multiple viewers can connect
- Camera streams use WebRTC/MJPEG compression

**Cons:**
- Requires web server setup
- Limited compared to full RViz

### Recommended Hybrid Approach
- **Foxglove** for remote monitoring and control
- **VNC** for development and RViz when needed
- **Camera streams** via WebRTC or mjpeg-streamer

### Camera Streaming Options
```bash
# mjpeg-streamer (lightweight):
sudo apt install mjpeg-streamer
mjpg_streamer -i "input_uvc.so -d /dev/video0" -o "output_http.so -p 8080"

# Access at: http://jetson-ip:8080/?action=stream
```

## Next Steps
1. Swap headlight wiring (GP0 = left physical LED, GP1 = right physical LED)
2. Add light tower control (GP2, GP3, GP4)
3. Add relay board control (GP5-GP12)
4. Add AS5600 encoder reading (GP14, GP15)
5. Set up Foxglove dashboard for remote monitoring
6. Configure camera streaming
