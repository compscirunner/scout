#!/bin/bash
# Automated Pico firmware flash script
# Uses ROS service to trigger BOOTSEL mode remotely

FIRMWARE=$1

if [ -z "$FIRMWARE" ]; then
    echo "Usage: $0 <firmware.uf2>"
    echo "Example: $0 /tmp/pico_with_bootsel.uf2"
    exit 1
fi

if [ ! -f "$FIRMWARE" ]; then
    echo "Error: Firmware file not found: $FIRMWARE"
    exit 1
fi

echo "=== Automated Pico Flash Script ==="
echo "Firmware: $FIRMWARE"
echo ""

echo "[1/5] Triggering BOOTSEL mode via ROS service..."
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && ros2 service call /pico/reboot_bootsel std_srvs/srv/Trigger" 2>/dev/null

if [ $? -ne 0 ]; then
    echo "Warning: Service call failed. Pico may not be connected or service not available."
    echo "You may need to manually press BOOTSEL button."
fi

echo "[2/5] Waiting for BOOTSEL device to appear..."
sleep 3

# Find Pico device (RPI-RP2 boot volume is 128M)
DEVICE=""
for i in {1..10}; do
    DEVICE=$(lsblk -o NAME,SIZE | grep "128M" | awk '{print $1}' | tail -1)
    if [ -n "$DEVICE" ]; then
        break
    fi
    echo "  Waiting... (attempt $i/10)"
    sleep 1
done

if [ -z "$DEVICE" ]; then
    echo "Error: Pico not found in BOOTSEL mode"
    echo "Please manually press BOOTSEL button and reconnect USB"
    exit 1
fi

echo "  Found device: /dev/$DEVICE"

echo "[3/5] Mounting Pico from /dev/${DEVICE}..."
sudo mkdir -p /mnt/pico
sudo mount /dev/${DEVICE} /mnt/pico

if [ $? -ne 0 ]; then
    echo "Error: Failed to mount Pico"
    exit 1
fi

echo "[4/5] Flashing firmware..."
sudo cp "$FIRMWARE" /mnt/pico/
sync

echo "  Firmware copied. Pico will auto-reboot..."

echo "[5/5] Unmounting and cleaning up..."
sleep 2
sudo umount /mnt/pico 2>/dev/null

echo ""
echo "=== Flash Complete ==="
echo "Waiting for Pico to reconnect to micro-ROS agent..."
sleep 5

echo ""
echo "Checking ROS connection:"
docker exec ros2-pico bash -c "source /ros2_ws/install/setup.bash && ros2 topic list | grep -E '(headlight|pico)'" 2>/dev/null

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ Success! Pico reconnected to ROS"
else
    echo ""
    echo "Note: Pico may still be connecting. Check with:"
    echo "  docker exec ros2-pico bash -c 'source /ros2_ws/install/setup.bash && ros2 topic list'"
fi
