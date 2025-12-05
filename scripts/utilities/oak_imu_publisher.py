#!/usr/bin/env python3
"""
OAK-D IMU Publisher Node
Reads BNO085 IMU data from OAK-D and publishes to ROS 2
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu, MagneticField
import depthai as dai
import numpy as np

class OakImuPublisher(Node):
    def __init__(self):
        super().__init__('oak_imu_publisher')

        # Publishers
        self.imu_pub = self.create_publisher(Imu, '/oak/imu/data', 10)
        self.mag_pub = self.create_publisher(MagneticField, '/oak/imu/mag', 10)

        # DepthAI pipeline
        self.pipeline = dai.Pipeline()

        # Create IMU node
        imu = self.pipeline.create(dai.node.IMU)
        xout_imu = self.pipeline.create(dai.node.XLinkOut)
        xout_imu.setStreamName("imu")

        # Enable IMU sensors at 200 Hz
        imu.enableIMUSensor([
            dai.IMUSensor.ACCELEROMETER_RAW,
            dai.IMUSensor.GYROSCOPE_RAW,
            dai.IMUSensor.ROTATION_VECTOR,
            dai.IMUSensor.MAGNETOMETER_RAW
        ], 200)

        # Batch reports for reduced latency
        imu.setBatchReportThreshold(1)
        imu.setMaxBatchReports(10)

        # Link IMU to output
        imu.out.link(xout_imu.input)

        # Start device
        self.device = dai.Device(self.pipeline)
        self.imu_queue = self.device.getOutputQueue(name="imu", maxSize=10, blocking=False)

        # Timer to poll IMU data
        self.timer = self.create_timer(0.005, self.timer_callback)  # 200 Hz

        self.get_logger().info('OAK-D IMU Publisher started')

    def timer_callback(self):
        imu_data = self.imu_queue.tryGet()
        if imu_data is None:
            return

        imu_packets = imu_data.packets

        for packet in imu_packets:
            accel = None
            gyro = None
            rotation = None
            mag = None

            # Extract sensor data
            if packet.acceleroMeter:
                accel = packet.acceleroMeter
            if packet.gyroscope:
                gyro = packet.gyroscope
            if packet.rotationVector:
                rotation = packet.rotationVector
            if packet.magneticField:
                mag = packet.magneticField

            # Publish IMU message (orientation + angular velocity + linear acceleration)
            if rotation and gyro and accel:
                imu_msg = Imu()
                imu_msg.header.stamp = self.get_clock().now().to_msg()
                imu_msg.header.frame_id = 'oak_imu_frame'

                # Orientation (from rotation vector - quaternion)
                imu_msg.orientation.x = rotation.i
                imu_msg.orientation.y = rotation.j
                imu_msg.orientation.z = rotation.k
                imu_msg.orientation.w = rotation.real

                # Angular velocity (rad/s)
                imu_msg.angular_velocity.x = gyro.x
                imu_msg.angular_velocity.y = gyro.y
                imu_msg.angular_velocity.z = gyro.z

                # Linear acceleration (m/s^2)
                imu_msg.linear_acceleration.x = accel.x
                imu_msg.linear_acceleration.y = accel.y
                imu_msg.linear_acceleration.z = accel.z

                # Covariance (unknown, set to -1)
                imu_msg.orientation_covariance = [-1.0] * 9
                imu_msg.angular_velocity_covariance = [-1.0] * 9
                imu_msg.linear_acceleration_covariance = [-1.0] * 9

                self.imu_pub.publish(imu_msg)

            # Publish magnetometer message
            if mag:
                mag_msg = MagneticField()
                mag_msg.header.stamp = self.get_clock().now().to_msg()
                mag_msg.header.frame_id = 'oak_imu_frame'

                # Magnetic field (microTesla)
                mag_msg.magnetic_field.x = mag.x
                mag_msg.magnetic_field.y = mag.y
                mag_msg.magnetic_field.z = mag.z

                # Covariance (unknown)
                mag_msg.magnetic_field_covariance = [-1.0] * 9

                self.mag_pub.publish(mag_msg)

    def destroy_node(self):
        self.device.close()
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = OakImuPublisher()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
