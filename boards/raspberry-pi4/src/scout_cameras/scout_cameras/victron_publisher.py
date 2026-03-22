#!/usr/bin/env python3
"""Publishes Victron BatteryProtect data as ROS 2 topics via BLE."""
import asyncio
import threading

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, Bool, String

from victron_ble.scanner import Scanner

DEVICE_ADDRESS = "CF:77:8A:C4:86:AA"
ENCRYPTION_KEY = "34ee8237d7c59ef521251abd008ea874"


class VictronPublisher(Node):
    def __init__(self):
        super().__init__('victron_publisher')

        self.pub_input_v  = self.create_publisher(Float32, '/scout/battery/input_voltage',  10)
        self.pub_output_v = self.create_publisher(Float32, '/scout/battery/output_voltage', 10)
        self.pub_state    = self.create_publisher(String,  '/scout/battery/state',          10)
        self.pub_alarm    = self.create_publisher(Bool,    '/scout/battery/alarm',           10)

        self._loop = asyncio.new_event_loop()
        threading.Thread(target=self._loop.run_forever, daemon=True).start()
        asyncio.run_coroutine_threadsafe(self._run_scanner(), self._loop)

        self.get_logger().info(f'Victron BLE publisher started, scanning {DEVICE_ADDRESS}')

    async def _run_scanner(self):
        scanner = Scanner({DEVICE_ADDRESS: ENCRYPTION_KEY})
        scanner.set_callback(self._on_advertisement)
        await scanner.start()

    def _on_advertisement(self, device, data, advertisement):
        try:
            payload = data.get_data()

            msg = Float32()
            msg.data = float(payload.get('input_voltage') or 0.0)
            self.pub_input_v.publish(msg)

            msg = Float32()
            msg.data = float(payload.get('output_voltage') or 0.0)
            self.pub_output_v.publish(msg)

            msg = String()
            msg.data = str(payload.get('device_state') or 'unknown')
            self.pub_state.publish(msg)

            msg = Bool()
            msg.data = (payload.get('alarm_reason') or 'no_alarm') != 'no_alarm'
            self.pub_alarm.publish(msg)

        except Exception as e:
            self.get_logger().warn(f'Failed to parse Victron data: {e}')


def main():
    rclpy.init()
    node = VictronPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
