#!/bin/bash
# Build Pico firmware inside Docker container

CONTAINER="ros2-pico"
SOURCE_FILE="/home/dave/robot/firmware/pico/src/pico_firmware_current.c"
OUTPUT_FILE="/home/dave/robot/firmware/pico/build/pico_firmware_$(date +%Y%m%d_%H%M%S).uf2"

echo "=== Pico Firmware Build Script ==="
echo "Source: $SOURCE_FILE"
echo "Output: $OUTPUT_FILE"
echo ""

if [ ! -f "$SOURCE_FILE" ]; then
    echo "Error: Source file not found: $SOURCE_FILE"
    exit 1
fi

# Copy source to container
echo "[1/4] Copying source to container..."
docker cp "$SOURCE_FILE" \
  ${CONTAINER}:/tmp/micro_ros_raspberrypi_pico_sdk/pico_micro_ros_example.c

if [ $? -ne 0 ]; then
    echo "Error: Failed to copy source to container"
    exit 1
fi

# Clean and prepare build directory
echo "[2/4] Preparing build directory..."
docker exec ${CONTAINER} bash -c "
  cd /tmp/micro_ros_raspberrypi_pico_sdk && \
  rm -rf build && \
  mkdir build
"

# Build firmware
echo "[3/4] Building firmware with CMake..."
docker exec ${CONTAINER} bash -c "
  cd /tmp/micro_ros_raspberrypi_pico_sdk/build && \
  export PICO_SDK_PATH=/tmp/pico-sdk && \
  cmake .. && \
  make
"

if [ $? -ne 0 ]; then
    echo ""
    echo "=== Build Failed ==="
    echo "Check the error messages above"
    echo ""
    echo "Common issues:"
    echo "  - Syntax errors in source code"
    echo "  - Missing headers or dependencies"
    echo "  - CMake configuration issues"
    echo ""
    echo "To debug inside container:"
    echo "  docker exec -it ${CONTAINER} bash"
    echo "  cd /tmp/micro_ros_raspberrypi_pico_sdk/build"
    exit 1
fi

# Copy firmware out
echo "[4/4] Copying firmware to host..."
docker cp ${CONTAINER}:/tmp/micro_ros_raspberrypi_pico_sdk/build/pico_micro_ros_example.uf2 \
  "$OUTPUT_FILE"

if [ $? -ne 0 ]; then
    echo "Error: Failed to copy firmware from container"
    exit 1
fi

# Also copy to standard location
cp "$OUTPUT_FILE" /home/dave/robot/firmware/pico/build/pico_firmware_latest.uf2

echo ""
echo "=== Build Complete ==="
ls -lh "$OUTPUT_FILE"
echo ""
echo "Firmware also copied to: pico_firmware_latest.uf2"
echo ""
echo "To flash firmware:"
echo "  /home/dave/robot/firmware/pico/scripts/pico_flash.sh \"$OUTPUT_FILE\""
echo ""
echo "Or use latest:"
echo "  /home/dave/robot/firmware/pico/scripts/pico_flash.sh /home/dave/robot/firmware/pico/build/pico_firmware_latest.uf2"
