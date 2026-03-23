#!/usr/bin/env python3
"""
Publish Jetson host resource metrics as ROS2 Float32 topics at 1 Hz.
Run inside the oak-jazzy container:
  docker exec -d oak-jazzy bash -c "source \$ROS_ROOT/install/setup.bash && python3 /resources_publisher.py"

Topics (all std_msgs/msg/Float32):
  /scout/jetson/resources/cpu_pct   — overall CPU %
  /scout/jetson/resources/mem_pct   — RAM used %
  /scout/jetson/resources/temp_cpu  — CPU temperature °C
  /scout/jetson/resources/gpu_util  — GPU utilisation % (nvidia-smi)
  /scout/jetson/resources/gpu_mem   — GPU memory used %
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

NVIDIA_SMI = '/usr/lib/wsl/lib/nvidia-smi'  # WSL path; falls back to system


def _cpu_temp() -> float:
    try:
        with open('/sys/class/thermal/thermal_zone0/temp') as f:
            return int(f.read().strip()) / 1000.0
    except Exception:
        return 0.0


def _gpu_stats() -> tuple[float, float]:
    """Return (gpu_util_pct, gpu_mem_pct) via nvidia-smi, or (0, 0)."""
    for smi in (NVIDIA_SMI, 'nvidia-smi'):
        try:
            out = subprocess.check_output(
                [smi, '--query-gpu=utilization.gpu,memory.used,memory.total',
                 '--format=csv,noheader,nounits'],
                timeout=2, stderr=subprocess.DEVNULL
            ).decode().strip()
            util, mem_used, mem_total = [float(x) for x in out.split(',')]
            mem_pct = (mem_used / mem_total * 100.0) if mem_total > 0 else 0.0
            return util, mem_pct
        except Exception:
            continue
    return 0.0, 0.0


class ResourcesPublisher(Node):
    def __init__(self):
        super().__init__('jetson_resources_publisher')

        ns = '/scout/jetson/resources'
        self._pubs = {
            'cpu_pct':  self.create_publisher(Float32, f'{ns}/cpu_pct', 1),
            'mem_pct':  self.create_publisher(Float32, f'{ns}/mem_pct', 1),
            'temp_cpu': self.create_publisher(Float32, f'{ns}/temp_cpu', 1),
            'gpu_util': self.create_publisher(Float32, f'{ns}/gpu_util', 1),
            'gpu_mem':  self.create_publisher(Float32, f'{ns}/gpu_mem', 1),
        }

        if not HAS_PSUTIL:
            self.get_logger().warn('psutil not available — cpu/mem will be 0')

        self.create_timer(1.0, self._publish)
        self.get_logger().info('Jetson resources publisher started')

    def _publish(self):
        cpu  = float(psutil.cpu_percent(interval=None)) if HAS_PSUTIL else 0.0
        mem  = float(psutil.virtual_memory().percent)   if HAS_PSUTIL else 0.0
        temp = _cpu_temp()
        gpu_util, gpu_mem = _gpu_stats()

        for key, val in [('cpu_pct', cpu), ('mem_pct', mem), ('temp_cpu', temp),
                         ('gpu_util', gpu_util), ('gpu_mem', gpu_mem)]:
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


if __name__ == '__main__':
    main()
