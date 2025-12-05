# Scout - Autonomous Farm Robot Project

ROS 2 Humble based autonomous agricultural robot with RTK GPS navigation, multi-camera perception, and micro-ROS integration.

## Hardware Overview

- **Main Computer**: NVIDIA Jetson (ROS 2 Humble)
- **Camera Server**: Raspberry Pi 4 (3x PlayStation Eye cameras)
- **Microcontroller**: Raspberry Pi Pico (micro-ROS for low-level GPIO/sensors)
- **Chassis**: Best Choice Products Kids Jeep (development platform)
- **Motor Control**: Pololu controllers (PWM/UART hybrid control)
- **Remote Control**: Flysky i6X (iBUS protocol, E-stop integration)

## Perception System (7 Cameras)

1. **3x PlayStation Eye** - Front bumper (left/center/right hazard detection)
2. **1x OAK-D** - Elevated forward view (depth, RGB, BNO085 IMU)
3. **1x Logitech C910** - Rear view
4. **1x Vaddio PTZ** - Long-range zoom for teleoperation
5. **1x Future weeding camera** - Planned

## Localization Sensors

- **Dual u-blox F9P RTK GPS** - cm-level positioning + heading
- **OAK-D BNO085 IMU** - 9-axis orientation/acceleration
- **AS5600 Encoders** - Wheel odometry (planned)
- **robot_localization EKF** - Sensor fusion

## Directory Structure

```
robot/
├── firmware/
│   ├── pico/
│   │   ├── src/              # Pico firmware source code
│   │   ├── build/            # Compiled .uf2 firmware files
│   │   └── scripts/          # Flash scripts and utilities
│   └── motor_controllers/    # Motor controller configs
│
├── config/
│   ├── sensors/
│   │   ├── gps/             # RTK GPS configs (ublox_gps)
│   │   ├── imu/             # OAK-D IMU settings
│   │   └── cameras/         # Camera calibration & configs
│   ├── navigation/          # Nav2 parameter files
│   ├── localization/        # robot_localization EKF configs
│   └── controllers/         # Motor/teleop controller params
│
├── docs/
│   ├── architecture/        # System diagrams & overview
│   ├── pinouts/            # GPIO assignments & wiring
│   └── wiring/             # Electrical diagrams
│
├── launch/                  # ROS 2 launch files
├── scripts/
│   ├── deployment/         # Startup & deployment scripts
│   ├── testing/            # Test utilities
│   └── utilities/          # Helper scripts
│
└── data/
    ├── maps/               # Saved navigation maps
    ├── logs/               # Robot logs & diagnostics
    └── calibration/        # Calibration data
```

## Quick Start

### Pico Firmware

**Flash firmware:**
```bash
# Manual flash (first time)
# 1. Press BOOTSEL button while connecting USB
# 2. Copy firmware to mounted device

# Automated flash (after first firmware flash)
/home/dave/robot/firmware/pico/scripts/pico_flash.sh \
  /home/dave/robot/firmware/pico/build/pico_with_bootsel.uf2
```

**Current firmware features:**
- Headlight control via `/headlight_cmd` (std_msgs/Int32)
- Remote BOOTSEL trigger via `/pico/reboot_bootsel` (std_srvs/Trigger)
- micro-ROS agent: /dev/ttyACM3 @ 115200 baud

### OAK-D IMU

**Run IMU publisher:**
```bash
# Inside the ROS 2 container
docker exec -d ros2-pico bash -c "source /ros_entrypoint.sh && python3 /home/dave/robot/scripts/utilities/oak_imu_publisher.py"

# Or using launch file
ros2 launch /home/dave/robot/launch/oak_imu.launch.py
```

**Topics published:**
- `/oak/imu/data` - 9-axis IMU @ 200 Hz (orientation, gyro, accel)
- `/oak/imu/mag` - Magnetometer @ 200 Hz

### ROS Topics

**Pico (micro-ROS):**
- `/headlight_cmd` - Headlight control (0=off, 1=left, 2=right, 3=alternate)
- `/pico/reboot_bootsel` - Service to trigger BOOTSEL mode

**Planned:**
- `/light_tower_cmd` - Red/green/beeper control
- `/relay_cmd` - 8-channel relay control
- `/encoder_left`, `/encoder_right` - AS5600 encoder readings

**GPS (ublox_gps):**
- `/gps/fix` - Main position (NavSatFix)
- `/gps/heading` - Dual-antenna heading

**IMU (OAK-D):**
- `/oak/imu/data` - 9-axis IMU (Imu)
- `/oak/imu/mag` - Magnetometer (MagneticField)

**Localization:**
- `/odometry/filtered` - Fused odometry (GPS+IMU+encoders)

## Next Steps

- [ ] Flash new Pico firmware with BOOTSEL service
- [ ] Add light tower control (GP2-GP4)
- [ ] Add relay board control (GP5-GP12)
- [ ] Add AS5600 encoder reading (I2C on GP14-GP15)
- [ ] Configure dual RTK GPS
- [ ] Set up robot_localization EKF
- [ ] Implement iBUS RC integration
- [ ] Set up Foxglove dashboard

## Documentation

See `/home/dave/robot/docs/architecture/system_overview.md` for detailed system architecture, pinouts, and sensor fusion configuration.
