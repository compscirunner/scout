#!/usr/bin/env python3
"""
Publish host resource metrics as ROS2 Float32 topics at 1 Hz.

Topics (all std_msgs/msg/Float32):
  /scout/pi/resources/cpu_pct        — overall CPU %
  /scout/pi/resources/mem_pct        — RAM used %
  /scout/pi/resources/temp_cpu       — CPU temperature °C
  /scout/pi/resources/throttle_bits  — Pi throttle flags (vcgencmd, 0 if unavailable)
"""

import subprocess
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32

try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False


def _cpu_temp() -> float:
    """Read CPU temp from thermal zone or vcgencmd."""
    try:
        with open('/sys/class/thermal/thermal_zone0/temp') as f:
            return int(f.read().strip()) / 1000.0
    except Exception:
        return 0.0


def _throttle_bits() -> float:
    """Read Pi throttle flags via vcgencmd (returns 0 if unavailable)."""
    try:
        out = subprocess.check_output(
            ['vcgencmd', 'get_throttled'], timeout=1, stderr=subprocess.DEVNULL
        ).decode()
        # output: "throttled=0x50000"
        return float(int(out.strip().split('=')[1], 16))
    except Exception:
        return 0.0


class ResourcesPublisher(Node):
    def __init__(self):
        super().__init__('resources_publisher')

        ns = '/scout/pi/resources'
        self._pubs = {
            'cpu_pct':       self.create_publisher(Float32, f'{ns}/cpu_pct', 1),
            'mem_pct':       self.create_publisher(Float32, f'{ns}/mem_pct', 1),
            'temp_cpu':      self.create_publisher(Float32, f'{ns}/temp_cpu', 1),
            'throttle_bits': self.create_publisher(Float32, f'{ns}/throttle_bits', 1),
        }

        if not HAS_PSUTIL:
            self.get_logger().warn('psutil not available — cpu_pct and mem_pct will be 0')

        self.create_timer(1.0, self._publish)
        self.get_logger().info('Resources publisher started')

    def _publish(self):
        cpu  = float(psutil.cpu_percent(interval=None)) if HAS_PSUTIL else 0.0
        mem  = float(psutil.virtual_memory().percent)   if HAS_PSUTIL else 0.0
        temp = _cpu_temp()
        throt = _throttle_bits()

        for key, val in [('cpu_pct', cpu), ('mem_pct', mem),
                         ('temp_cpu', temp), ('throttle_bits', throt)]:
            msg = Float32()
            msg.data = val
            self._pubs[key].publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = ResourcesPublisher()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
